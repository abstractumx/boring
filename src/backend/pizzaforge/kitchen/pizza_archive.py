"""
Pizza Archive — Git-first organization of delivered, recycled, and trashed pizzas.

When a pizza finishes (delivered, recycled, or trashed), its git branch is renamed and
the worktree is removed to free disk space. A single pizza-index.json file at the repo
root serves as the searchable catalog for recycled components.

No filesystem folders needed — git branches are the archive.
"""

import json
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional, Any


def _rename_branch(old_name: str, new_name: str, pizzaforge_dir: Path) -> bool:
    """
    Rename a git branch. Gracefully handles non-git repos.

    Args:
        old_name: e.g. "pizza/auth-module"
        new_name: e.g. "delivered/auth-module"
        pizzaforge_dir: Path to pizzaforge directory

    Returns:
        True if successful, False if git unavailable or branch doesn't exist
    """
    try:
        subprocess.run(
            ["git", "branch", "-m", old_name, new_name],
            cwd=pizzaforge_dir.parent,
            check=True,
            capture_output=True,
            timeout=10,
        )
        return True
    except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired):
        return False


def _remove_worktree(pizza_dir: Path, pizzaforge_dir: Path) -> bool:
    """
    Remove a git worktree or fallback to filesystem removal.

    Args:
        pizza_dir: Path to pizzaslice/<name>/
        pizzaforge_dir: Path to pizzaforge directory

    Returns:
        True if successful, False if already gone or not removable
    """
    if not pizza_dir.exists():
        return True

    # Try git worktree remove first (if it's a real worktree)
    try:
        subprocess.run(
            ["git", "worktree", "remove", str(pizza_dir)],
            cwd=pizzaforge_dir.parent,
            check=True,
            capture_output=True,
            timeout=10,
        )
        return True
    except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired):
        pass

    # Fallback: filesystem removal
    try:
        shutil.rmtree(pizza_dir)
        return True
    except Exception:
        return False


def _update_index(pizzaforge_dir: Path, category: str, entry: dict) -> bool:
    """
    Atomically update pizza-index.json with a new entry.

    Args:
        pizzaforge_dir: Path to pizzaforge directory
        category: "delivered", "recycled", or "trashed"
        entry: Dict to add/update in the category list

    Returns:
        True if successful
    """
    index_file = pizzaforge_dir / "pizza-index.json"

    # Initialize if doesn't exist
    if not index_file.exists():
        index = {"delivered": [], "recycled": [], "trashed": []}
    else:
        try:
            index = json.loads(index_file.read_text())
        except (json.JSONDecodeError, FileNotFoundError):
            index = {"delivered": [], "recycled": [], "trashed": []}

    # Ensure category exists
    if category not in index:
        index[category] = []

    # Append entry
    index[category].append(entry)

    # Write atomically
    try:
        tmp_file = index_file.parent / f"{index_file.name}.tmp"
        tmp_file.write_text(json.dumps(index, indent=2, default=str))
        tmp_file.replace(index_file)
        return True
    except Exception:
        return False


def archive_delivered(
    pizza_name: str,
    pizza_dir: Path,
    pizza_state: dict,
    pizzaforge_dir: Path,
    skip_git: bool = False,
) -> bool:
    """
    Archive a delivered (PIZZA_VERIFIED) pizza.

    Actions:
    1. Rename git branch pizza/<name> → delivered/<name>
    2. Remove worktree
    3. Update pizza-index.json
    4. Remove from kitchen-state.json registry

    Args:
        pizza_name: Name of the pizza (e.g., "auth-module")
        pizza_dir: Path to pizzaslice/<name>/
        pizza_state: Final pizza-state.json dict
        pizzaforge_dir: Path to pizzaforge directory
        skip_git: If True, skip git operations (for testing)

    Returns:
        True if successful
    """
    if not skip_git:
        _rename_branch(f"pizza/{pizza_name}", f"delivered/{pizza_name}", pizzaforge_dir)
        _remove_worktree(pizza_dir, pizzaforge_dir)

    # Update index
    entry = {
        "pizza_name": pizza_name,
        "branch": f"delivered/{pizza_name}",
        "delivered_at": datetime.now(timezone.utc).isoformat(),
        "quality_score": pizza_state.get("quality_score", 0.0),
        "bake_count": pizza_state.get("bake_count", 1),
        "tokens_used": pizza_state.get("tokens_used", 0),
        "files": _extract_files_from_state(pizza_state),
    }
    _update_index(pizzaforge_dir, "delivered", entry)

    # Remove from kitchen-state registry
    _remove_from_registry(pizza_name, pizzaforge_dir)

    return True


def archive_recycled(
    pizza_name: str,
    pizza_dir: Path,
    pizza_state: dict,
    pizzaforge_dir: Path,
    skip_git: bool = False,
) -> bool:
    """
    Archive a recycled (max retries / timeout) pizza with useful partial work.

    Actions:
    1. Check if any code was written; if not, route to archive_trashed instead
    2. Rename git branch pizza/<name> → recycled/<name>
    3. Remove worktree
    4. Build keywords from recipe + file paths
    5. Update pizza-index.json
    6. Remove from kitchen-state.json registry

    Args:
        pizza_name: Name of the pizza
        pizza_dir: Path to pizzaslice/<name>/
        pizza_state: Final pizza-state.json dict
        pizzaforge_dir: Path to pizzaforge directory
        skip_git: If True, skip git operations (for testing)

    Returns:
        True if successful
    """
    # Check if any code was actually written
    files_changed = _extract_files_from_state(pizza_state)
    if not files_changed:
        # Nothing to recycle — route to trashed
        return archive_trashed(
            pizza_name, pizza_dir, pizza_state, pizzaforge_dir, skip_git=skip_git
        )

    if not skip_git:
        _rename_branch(f"pizza/{pizza_name}", f"recycled/{pizza_name}", pizzaforge_dir)
        _remove_worktree(pizza_dir, pizzaforge_dir)

    # Build keywords from recipe objective + file paths
    objective = pizza_state.get("recipe", {}).get("project_objective", "")
    keywords = _extract_keywords(objective, files_changed)

    # Extract reason for archiving
    lifecycle = pizza_state.get("lifecycle_state", "error")
    reason = "max_retries_exceeded" if lifecycle == "error" else "timeout"

    # Build components list from slice_results
    components = []
    for file_path in files_changed:
        components.append({"file": file_path, "status": "partial"})

    # Update index
    entry = {
        "pizza_name": pizza_name,
        "branch": f"recycled/{pizza_name}",
        "archived_at": datetime.now(timezone.utc).isoformat(),
        "reason": reason,
        "quality_achieved": pizza_state.get("quality_score", 0.0),
        "completeness_pct": int(pizza_state.get("quality_score", 0.0) * 100),
        "components": components,
        "keywords": keywords,
        "reuse_hint": f"Branch recycled/{pizza_name} contains {len(files_changed)} files written before failure. Use git show recycled/{pizza_name}:<file> to read.",
    }
    _update_index(pizzaforge_dir, "recycled", entry)

    # Remove from kitchen-state registry
    _remove_from_registry(pizza_name, pizzaforge_dir)

    return True


def archive_trashed(
    pizza_name: str,
    pizza_dir: Path,
    pizza_state: dict,
    pizzaforge_dir: Path,
    skip_git: bool = False,
) -> bool:
    """
    Archive a trashed (cancelled or abandoned) pizza.

    Actions:
    1. Optionally rename branch pizza/<name> → trash/<name> (or delete if no code)
    2. Remove worktree
    3. Update pizza-index.json with trash record
    4. Remove from kitchen-state.json registry

    Args:
        pizza_name: Name of the pizza
        pizza_dir: Path to pizzaslice/<name>/
        pizza_state: Final pizza-state.json dict
        pizzaforge_dir: Path to pizzaforge directory
        skip_git: If True, skip git operations (for testing)

    Returns:
        True if successful
    """
    if not skip_git:
        # If no code was written, just delete the branch; otherwise keep it as trash/<name>
        files = _extract_files_from_state(pizza_state)
        if files:
            _rename_branch(f"pizza/{pizza_name}", f"trash/{pizza_name}", pizzaforge_dir)
        else:
            # Delete branch (nothing to keep)
            subprocess.run(
                ["git", "branch", "-D", f"pizza/{pizza_name}"],
                cwd=pizzaforge_dir.parent,
                capture_output=True,
            )

        _remove_worktree(pizza_dir, pizzaforge_dir)

    # Update index
    entry = {
        "pizza_name": pizza_name,
        "branch": f"trash/{pizza_name}" if _extract_files_from_state(pizza_state) else None,
        "archived_at": datetime.now(timezone.utc).isoformat(),
        "reason": pizza_state.get("lifecycle_state", "cancelled"),
        "status_at_archive": pizza_state.get("status", "unknown"),
    }
    _update_index(pizzaforge_dir, "trashed", entry)

    # Remove from kitchen-state registry
    _remove_from_registry(pizza_name, pizzaforge_dir)

    return True


def search_recycled_resources(
    project_description: str, pizzaforge_dir: Path, limit: int = 5
) -> list[dict]:
    """
    Search pizza-index.json for recycled components matching project description.

    Uses simple keyword overlap scoring (no LLM).

    Args:
        project_description: Brief text describing the new project (e.g., "JWT authentication")
        pizzaforge_dir: Path to pizzaforge directory
        limit: Max number of results to return

    Returns:
        List of recycled entry dicts, scored and sorted by relevance
    """
    index_file = pizzaforge_dir / "pizza-index.json"
    if not index_file.exists():
        return []

    try:
        index = json.loads(index_file.read_text())
    except (json.JSONDecodeError, FileNotFoundError):
        return []

    recycled = index.get("recycled", [])
    if not recycled:
        return []

    # Score by keyword overlap
    query_words = set(project_description.lower().split())
    scored = []

    for entry in recycled:
        entry_words = set()

        # Words from project objective
        for word in entry.get("keywords", []):
            entry_words.add(word.lower())

        # Overlap score
        overlap = len(query_words & entry_words)
        if overlap > 0:
            scored.append((overlap, entry))

    # Sort by score, return top N
    scored.sort(key=lambda x: x[0], reverse=True)
    return [entry for _, entry in scored[:limit]]


def format_recycled_context(matches: list[dict]) -> str:
    """
    Format recycled resource matches into markdown for LLM context injection.

    Args:
        matches: List of recycled entry dicts from search_recycled_resources

    Returns:
        Markdown string describing available reusable components
    """
    if not matches:
        return ""

    lines = ["## Available Recycled Components\n"]

    for entry in matches:
        pizza_name = entry.get("pizza_name", "unknown")
        branch = entry.get("branch", "unknown")
        quality = entry.get("quality_achieved", 0.0)
        completeness = entry.get("completeness_pct", 0)
        hint = entry.get("reuse_hint", "")
        components = entry.get("components", [])

        lines.append(
            f"### {pizza_name} (branch: `{branch}`, quality: {quality:.2f}, completeness: {completeness}%)\n"
        )

        if components:
            lines.append("**Files available:**\n")
            for comp in components[:5]:  # Limit to 5 components per pizza
                file_path = comp.get("file", "unknown")
                status = comp.get("status", "unknown")
                lines.append(f"- `{file_path}` ({status})")
            lines.append("")

        if hint:
            lines.append(f"**Reuse hint:** {hint}\n")

    return "\n".join(lines)


# --- Helper functions ---


def _extract_files_from_state(pizza_state: dict) -> list[str]:
    """Extract all files_changed from slice_results."""
    files = set()
    for slice_result in pizza_state.get("slice_results", []):
        for file_path in slice_result.get("files_changed", []):
            files.add(file_path)
    return sorted(list(files))


def _extract_keywords(objective: str, file_paths: list[str]) -> list[str]:
    """Extract keywords from objective + file paths."""
    words = set()

    # Words from objective
    for word in objective.lower().split():
        if len(word) > 3 and word not in ("and", "the", "for", "with"):
            words.add(word.rstrip(".,;:"))

    # Extract from file paths (last 2 components)
    for path in file_paths:
        parts = Path(path).parts
        for part in parts[-2:]:
            clean = part.rstrip(".py").rstrip(".js").rstrip(".ts")
            if len(clean) > 2:
                words.add(clean.lower())

    return list(words)


def _remove_from_registry(pizza_name: str, pizzaforge_dir: Path) -> bool:
    """Remove pizza from kitchen-state.json registry."""
    registry_file = pizzaforge_dir / "kitchen-state.json"
    if not registry_file.exists():
        return True

    try:
        registry = json.loads(registry_file.read_text())
        if pizza_name in registry:
            del registry[pizza_name]
        registry_file.write_text(json.dumps(registry, indent=2, default=str))
        return True
    except Exception:
        return False
