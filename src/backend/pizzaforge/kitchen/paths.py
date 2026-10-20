"""
Paths — single source of truth for repo-relative locations.

The repo root is taken from $BORING_ROOT if set, otherwise found by walking up
from this file to the first directory containing `.claude/config.yaml`.
Never hardcode absolute paths or rely on the current working directory.
"""

import os
from pathlib import Path


def _find_repo_root() -> Path:
    env = os.getenv("BORING_ROOT")
    if env:
        return Path(env).expanduser().resolve()
    for parent in Path(__file__).resolve().parents:
        if (parent / ".claude" / "config.yaml").is_file():
            return parent
    raise RuntimeError(
        "Cannot locate the BoringDAO repo root (no .claude/config.yaml above "
        f"{Path(__file__).resolve()}). Set BORING_ROOT."
    )


REPO_ROOT = _find_repo_root()
DAO_DIR = REPO_ROOT / ".claude"
CONFIG_FILE = DAO_DIR / "config.yaml"
INBOX_DIR = DAO_DIR / "inbox"
ALERTS_DIR = DAO_DIR / "alerts"
COST_LOGS_DIR = DAO_DIR / "cost_logs"
REPORTS_DIR = DAO_DIR / "orchestrator_reports"

PIZZAFORGE_DIR = REPO_ROOT / "src" / "backend" / "pizzaforge"
PIZZASLICE_DIR = PIZZAFORGE_DIR / "pizzaslice"
ARCHIVE_DIR = PIZZAFORGE_DIR / "pizza-archive"

RUNTIME_DIRS = (INBOX_DIR, ALERTS_DIR, COST_LOGS_DIR, REPORTS_DIR, PIZZASLICE_DIR, ARCHIVE_DIR)


def ensure_runtime_dirs() -> None:
    """Create the (gitignored) runtime directories if they are missing."""
    for d in RUNTIME_DIRS:
        d.mkdir(parents=True, exist_ok=True)


def resolve_pizza_dir(pizza_dir: str) -> Path:
    """Resolve a stored pizza_dir; relative values are relative to PIZZAFORGE_DIR."""
    p = Path(pizza_dir)
    return p if p.is_absolute() else PIZZAFORGE_DIR / p
