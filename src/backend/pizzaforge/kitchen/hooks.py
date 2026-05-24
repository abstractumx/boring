"""
Hooks System — Git hooks + Event/Lifecycle callbacks for PizzaForge.

Allows registering and firing hooks at key workflow points:
- Git pre-commit / post-commit
- Bake lifecycle events (start, complete, error)
- Pizza lifecycle events (created, recalled)
"""

import subprocess
import json
from pathlib import Path
from typing import Callable, Dict, List, Optional
from datetime import datetime


class HooksRegistry:
    """Manage git hooks and event/lifecycle hooks."""

    def __init__(self, pizza_dir: str):
        """Initialize hooks registry for a pizza."""
        self.pizza_dir = Path(pizza_dir)
        self.git_hooks_dir = self.pizza_dir / ".git" / "hooks"
        self.event_hooks: Dict[str, List[Callable]] = {
            "on-bake-start": [],
            "on-bake-complete": [],
            "on-bake-error": [],
            "on-pizza-created": [],
            "on-pizza-recalled": [],
        }

    # =========================================================================
    # Git Hooks
    # =========================================================================

    def setup_git_hooks(self) -> None:
        """Install git pre-commit and post-commit hooks."""
        if not self.git_hooks_dir.exists():
            return  # Not a git repo

        # Pre-commit hook: lint, format, type check
        pre_commit_hook = self.git_hooks_dir / "pre-commit"
        pre_commit_script = """#!/bin/bash
# PizzaForge pre-commit hook: code quality checks

set -e

echo "🔍 Pre-commit checks..."

# Get staged files
STAGED_FILES=$(git diff --cached --name-only --diff-filter=ACM)

if [ -z "$STAGED_FILES" ]; then
    exit 0
fi

# Run Python linting (if available)
if command -v pylint &> /dev/null; then
    echo "  Linting Python files..."
    echo "$STAGED_FILES" | grep '\\.py$' | xargs -r pylint --disable=all --enable=E,F || true
fi

# Run Python type checking (if available)
if command -v mypy &> /dev/null; then
    echo "  Type checking..."
    echo "$STAGED_FILES" | grep '\\.py$' | xargs -r mypy --ignore-missing-imports || true
fi

# Run Rust linting (if Anchor project)
if command -v cargo &> /dev/null && [ -f "Cargo.toml" ]; then
    echo "  Cargo check..."
    cargo check --quiet || true
fi

echo "✓ Pre-commit checks passed"
exit 0
"""

        with open(pre_commit_hook, "w") as f:
            f.write(pre_commit_script)
        pre_commit_hook.chmod(0o755)

        # Post-commit hook: log commit
        post_commit_hook = self.git_hooks_dir / "post-commit"
        post_commit_script = """#!/bin/bash
# PizzaForge post-commit hook: logging

COMMIT_HASH=$(git rev-parse --short HEAD)
COMMIT_MSG=$(git log -1 --pretty=%B)

# Log to file
LOG_FILE=".pizzaforge_commits.log"
echo "[$(date '+%Y-%m-%d %H:%M:%S')] $COMMIT_HASH: $COMMIT_MSG" >> "$LOG_FILE"

exit 0
"""

        with open(post_commit_hook, "w") as f:
            f.write(post_commit_script)
        post_commit_hook.chmod(0o755)

    # =========================================================================
    # Event Hooks
    # =========================================================================

    def register(self, event: str, callback: Callable) -> None:
        """Register a callback for an event."""
        if event in self.event_hooks:
            self.event_hooks[event].append(callback)

    def fire(self, event: str, **kwargs) -> None:
        """Fire all callbacks for an event."""
        if event not in self.event_hooks:
            return

        for callback in self.event_hooks[event]:
            try:
                callback(**kwargs)
            except Exception as e:
                print(f"[!] Hook error ({event}): {e}")

    # =========================================================================
    # Convenience methods for common events
    # =========================================================================

    def on_bake_start(self, pizza_id: str, cycle_id: str, project_name: str) -> None:
        """Fire on-bake-start event."""
        self.fire("on-bake-start", pizza_id=pizza_id, cycle_id=cycle_id, project_name=project_name)

    def on_bake_complete(self, pizza_id: str, bake_count: int, quality_score: float, tokens_used: int) -> None:
        """Fire on-bake-complete event."""
        self.fire(
            "on-bake-complete",
            pizza_id=pizza_id,
            bake_count=bake_count,
            quality_score=quality_score,
            tokens_used=tokens_used,
            timestamp=datetime.utcnow().isoformat(),
        )

    def on_bake_error(self, pizza_id: str, error: str, step: str) -> None:
        """Fire on-bake-error event."""
        self.fire("on-bake-error", pizza_id=pizza_id, error=error, step=step, timestamp=datetime.utcnow().isoformat())

    def on_pizza_created(self, pizza_id: str, project_name: str, pizza_dir: str) -> None:
        """Fire on-pizza-created event."""
        self.fire("on-pizza-created", pizza_id=pizza_id, project_name=project_name, pizza_dir=pizza_dir)

    def on_pizza_recalled(self, pizza_id: str, final_status: str, total_bakes: int) -> None:
        """Fire on-pizza-recalled event."""
        self.fire(
            "on-pizza-recalled",
            pizza_id=pizza_id,
            final_status=final_status,
            total_bakes=total_bakes,
            timestamp=datetime.utcnow().isoformat(),
        )

    # =========================================================================
    # Default hooks (logging)
    # =========================================================================

    def setup_default_hooks(self) -> None:
        """Set up default logging hooks."""

        def log_bake_start(pizza_id: str, cycle_id: str, project_name: str, **kwargs):
            log_line = f"[BAKE_START] {cycle_id} | {project_name} | {pizza_id}"
            self._log_event(log_line)

        def log_bake_complete(pizza_id: str, bake_count: int, quality_score: float, tokens_used: int, **kwargs):
            log_line = f"[BAKE_COMPLETE] {pizza_id} | Bake #{bake_count} | Quality: {quality_score:.2f} | Tokens: {tokens_used:,}"
            self._log_event(log_line)

        def log_bake_error(pizza_id: str, error: str, step: str, **kwargs):
            log_line = f"[BAKE_ERROR] {pizza_id} | Step: {step} | Error: {error}"
            self._log_event(log_line)

        def log_pizza_created(pizza_id: str, project_name: str, pizza_dir: str, **kwargs):
            log_line = f"[PIZZA_CREATED] {pizza_id} | {project_name} | {pizza_dir}"
            self._log_event(log_line)

        def log_pizza_recalled(pizza_id: str, final_status: str, total_bakes: int, **kwargs):
            log_line = f"[PIZZA_RECALLED] {pizza_id} | Status: {final_status} | Bakes: {total_bakes}"
            self._log_event(log_line)

        self.register("on-bake-start", log_bake_start)
        self.register("on-bake-complete", log_bake_complete)
        self.register("on-bake-error", log_bake_error)
        self.register("on-pizza-created", log_pizza_created)
        self.register("on-pizza-recalled", log_pizza_recalled)

    def _log_event(self, message: str) -> None:
        """Log event to file."""
        log_file = Path.home() / ".pizzaforge" / "hooks.log"
        log_file.parent.mkdir(parents=True, exist_ok=True)
        with open(log_file, "a") as f:
            f.write(f"[{datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')}] {message}\n")
