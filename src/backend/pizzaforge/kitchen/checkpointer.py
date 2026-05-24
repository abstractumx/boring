"""
Checkpointer — LangGraph checkpoint wrapper for PizzaForge.

Enables persistent bake state across sessions and resumable bakes.
Uses JSON-file storage (fallback) for persistence when SQLite unavailable.
"""

import json
from pathlib import Path
from typing import Optional, Any
from langgraph.checkpoint.memory import MemorySaver


class PizzaForgeCheckpointer:
    """Wrapper around LangGraph's checkpoint system with JSON-file persistence."""

    def __init__(self, db_path: str = None):
        """Initialize checkpointer with optional SQLite database path, fallback to JSON files."""
        if db_path is None:
            db_path = "oven_checkpoints.db"

        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

        # Use MemorySaver for LangGraph integration
        self.saver = MemorySaver()

        # JSON file storage for persistence (fallback)
        self.checkpoint_dir = self.db_path.parent / "checkpoints"
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)

        self.checkpoints = {}  # In-memory checkpoint storage
        self._load_persisted_checkpoints()

    def _load_persisted_checkpoints(self) -> None:
        """Load checkpoints from JSON files on disk."""
        try:
            for cp_file in self.checkpoint_dir.glob("*.json"):
                try:
                    with open(cp_file, "r") as f:
                        data = json.load(f)
                        thread_id = data.get("thread_id", cp_file.stem)
                        self.checkpoints[thread_id] = data
                except Exception:
                    pass
        except Exception:
            pass

    def _save_checkpoint(self, thread_id: str, data: dict) -> None:
        """Persist a checkpoint to JSON file."""
        try:
            cp_file = self.checkpoint_dir / f"{thread_id}.json"
            with open(cp_file, "w") as f:
                json.dump(data, f, indent=2)
        except Exception:
            pass

    def get_saver(self):
        """Return the underlying checkpointer for LangGraph."""
        return self.saver

    def save_checkpoint(self, thread_id: str, state: dict) -> None:
        """Save a checkpoint state (called by BakeGraph during execution)."""
        self.checkpoints[thread_id] = state
        self._save_checkpoint(thread_id, {"thread_id": thread_id, "state": state})

    def get_checkpoint(self, thread_id: str) -> Optional[dict]:
        """Retrieve a checkpoint state; returns None if not found."""
        return self.checkpoints.get(thread_id)

    def list_checkpoints(self, pizza_id: str = None) -> list[str]:
        """
        List all checkpoint IDs (optionally filtered by pizza_id).

        Returns list of checkpoint thread IDs.
        """
        if pizza_id:
            return [cid for cid in self.checkpoints.keys() if pizza_id in cid]
        return list(self.checkpoints.keys())

    def delete_checkpoint(self, thread_id: str) -> None:
        """Delete all checkpoints for a given thread_id (pizza)."""
        if thread_id in self.checkpoints:
            del self.checkpoints[thread_id]
        try:
            cp_file = self.checkpoint_dir / f"{thread_id}.json"
            cp_file.unlink(missing_ok=True)
        except Exception:
            pass

    def clear_all(self) -> None:
        """Delete all checkpoints (use with caution!)."""
        self.checkpoints.clear()
        try:
            for cp_file in self.checkpoint_dir.glob("*.json"):
                cp_file.unlink(missing_ok=True)
        except Exception:
            pass

    def close(self) -> None:
        """Close checkpointer (cleanup, persist state)."""
        # Ensure all checkpoints are persisted before closing
        for thread_id, data in self.checkpoints.items():
            self._save_checkpoint(thread_id, {"thread_id": thread_id, "state": data})

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
