"""
KitchenState — Complete bake state for PizzaForge.

This TypedDict represents the full state of a pizza (project) during a bake cycle.
It is persisted via LangGraph's SqliteSaver checkpoint.
"""

from typing import TypedDict, Optional, Any, Sequence, Annotated
from datetime import datetime


class RecipeDict(TypedDict, total=False):
    """Iron Triangle recipe from Boring DAO or recipe file."""
    ingredient_budget: int           # Token limit for this bake
    max_bake_time: int              # Seconds allowed
    project_objective: str          # What we're building
    quality_target: float           # Min quality score (0.0–1.0)
    dev_max_iterations: int         # Max iterations per Dev agent


class SubTask(TypedDict, total=False):
    """One module/feature that a Ninja Turtle will work on."""
    id: str                          # "slice_0", "slice_1", etc.
    description: str                # "Write backend API for auth"
    file_scope: list[str]           # ["src/api/", "src/models/"]
    status: str                     # "pending" | "in_progress" | "done" | "failed"
    assigned_to: Optional[str]      # "leonardo", "donatello", "raphael", "michelangelo"


class SliceResult(TypedDict, total=False):
    """Result from one Dev agent's work on a SubTask."""
    subtask_id: str
    iterations: int                 # How many loops did it take?
    quality_score: float            # 0.0–1.0
    tokens_used: int
    files_changed: list[str]
    git_commits: list[str]
    errors: list[str]
    success: bool


class SpecialistReport(TypedDict, total=False):
    """Consultation result from Prep, Crust, Probe, or Clock."""
    agent: str                      # "prep", "crust", "probe", "clock"
    analysis: str
    recommendation: str
    impact_estimate: dict[str, Any]
    confidence: float               # 0.0–1.0


class BakeResult(TypedDict, total=False):
    """Summary of one completed bake cycle."""
    bake_count: int
    status: str                     # "done" | "burnt" | "paused"
    duration_seconds: float
    tokens_used: int
    quality_score: float
    units_completed: int
    timestamp: str                  # ISO8601


class KitchenState(TypedDict):
    """
    Complete state of a Pizza during a Bake cycle.

    Persisted via LangGraph's SqliteSaver → oven_checkpoints.db
    """

    # ========== Pizza Identity ==========
    pizza_id: str                   # "Pizza+abc123def" (8-char hash)
    project_name: str               # From Economist decision or recipe
    bake_count: int                 # Current bake number (1, 2, 3...)
    pizza_dir: str                  # Absolute path to worktree dir

    # ========== Iron Triangle Recipe ==========
    recipe: RecipeDict              # Ingredient budget, max time, quality target, etc.

    # ========== Current Bake State ==========
    status: str                     # "preheating" | "consulting" | "baking" | "cooling" | "done" | "burnt"
    lifecycle_state: str             # "spawned"|"created"|"work_assigned"|"active"|"paused"|"suspended"|"error"|"work_done"|"timeout"|"retry"|"completed"|"cancelled"|"archived"
    current_subtasks: list[SubTask]
    active_dev_count: int           # How many Dev agents are currently working?
    slice_results: list[SliceResult]

    # ========== Iron Triangle Live Metrics ==========
    tokens_used: int                # Cumulative for this bake
    elapsed_seconds: float          # Wall-clock time since bake start
    quality_score: float            # Current weighted average across slices
    wait_to_work_ratio: float       # From Boring DAO SLAs (0.0–1.0)
    primary_bottleneck: Optional[str]  # "dev_capacity", "test_latency", etc.

    # ========== Lifecycle Tracking ==========
    bake_start_timestamp: Optional[float]  # Unix timestamp when bake started (for timeout detection)
    retry_count: int                # Number of times this pizza has been retried (0 on first attempt)

    # ========== Specialist Consultation Results ==========
    prep_report: Optional[SpecialistReport]
    crust_report: Optional[SpecialistReport]
    probe_report: Optional[SpecialistReport]
    clock_report: Optional[SpecialistReport]

    # ========== Perpetual Flow ==========
    next_bake_assigned: bool        # Is there a pending bake waiting?

    # ========== Recycled Resources Context ==========
    recycled_context: Optional[str] # Markdown context of reusable components from prior work

    # ========== History & Timestamps ==========
    bake_history: list[BakeResult]
    last_updated: str               # ISO8601 timestamp

    # ========== LangGraph Messages ==========
    messages: Annotated[Sequence[dict], "message_list"]


# Type alias for cleaner function signatures
KitchenStateDict = dict[str, Any]


def create_initial_kitchen_state(
    pizza_id: str,
    project_name: str,
    pizza_dir: str,
    recipe: RecipeDict,
) -> KitchenState:
    """
    Factory: Create a new KitchenState for a pizza about to be baked.
    """
    return {
        "pizza_id": pizza_id,
        "project_name": project_name,
        "bake_count": 1,
        "pizza_dir": pizza_dir,
        "recipe": recipe,
        "status": "preheating",
        "lifecycle_state": "spawned",
        "current_subtasks": [],
        "active_dev_count": 0,
        "slice_results": [],
        "tokens_used": 0,
        "elapsed_seconds": 0.0,
        "quality_score": 0.0,
        "wait_to_work_ratio": 0.0,
        "primary_bottleneck": None,
        "prep_report": None,
        "crust_report": None,
        "probe_report": None,
        "clock_report": None,
        "next_bake_assigned": False,
        "recycled_context": None,
        "bake_history": [],
        "last_updated": datetime.utcnow().isoformat(),
        "messages": [],
        "bake_start_timestamp": None,
        "retry_count": 0,
    }
