"""
Pizza Lifecycle State Machine — Formal state transitions for pizza bake cycles.

Maps the Founder's desired state machine diagram to PizzaForge's pizza-level state tracking.

Diagram:
  Spawned → Created → WorkAssigned → Active
                                    ↙  ↓  ↘  ↘
                             Paused Suspended Error WorkDone Timeout
                                ↘  ↙  ↘  ↙  ↘  ↙
                               Resume Retry Completed Archived

Each pizza transitions through these states. Only valid transitions are permitted.
"""

from enum import Enum


class LifecycleState(str, Enum):
    """Formal lifecycle state for a pizza bake cycle."""
    SPAWNED        = "spawned"         # Pizza dir created via `chef new`
    CREATED        = "created"         # pizza-state.json written
    WORK_ASSIGNED  = "work_assigned"   # Watch daemon called start()
    ACTIVE         = "active"          # Bake graph running (consulting/baking)
    PAUSED         = "paused"          # User paused via `chef pause`
    SUSPENDED      = "suspended"       # System suspended (resource, quota, etc.)
    ERROR          = "error"           # Exception or LLM failure
    WORK_DONE      = "work_done"       # Bake completed successfully
    TIMEOUT        = "timeout"         # Exceeded wall-clock max_bake_time
    RETRY          = "retry"           # Auto-retry after failure
    COMPLETED      = "completed"       # PIZZA_VERIFIED received from QA
    CANCELLED      = "cancelled"       # User cancelled via `chef cancel`
    ARCHIVED       = "archived"        # Terminal state (success/failure/cancel)


# Valid transitions: source state → set of valid target states
TRANSITIONS: dict[LifecycleState, set[LifecycleState]] = {
    LifecycleState.SPAWNED: {LifecycleState.CREATED},
    LifecycleState.CREATED: {LifecycleState.WORK_ASSIGNED},
    LifecycleState.WORK_ASSIGNED: {LifecycleState.ACTIVE},
    LifecycleState.ACTIVE: {
        LifecycleState.PAUSED,
        LifecycleState.SUSPENDED,
        LifecycleState.ERROR,
        LifecycleState.WORK_DONE,
        LifecycleState.TIMEOUT,
    },
    LifecycleState.PAUSED: {LifecycleState.ACTIVE},
    LifecycleState.SUSPENDED: {LifecycleState.ACTIVE},
    LifecycleState.ERROR: {LifecycleState.RETRY, LifecycleState.ARCHIVED},
    LifecycleState.WORK_DONE: {LifecycleState.COMPLETED, LifecycleState.RETRY},
    LifecycleState.TIMEOUT: {LifecycleState.COMPLETED, LifecycleState.RETRY, LifecycleState.ARCHIVED},
    LifecycleState.RETRY: {LifecycleState.ACTIVE, LifecycleState.ARCHIVED},
    LifecycleState.COMPLETED: {LifecycleState.ARCHIVED},
    LifecycleState.CANCELLED: {LifecycleState.ARCHIVED},
    LifecycleState.ARCHIVED: set(),  # Terminal state; no outgoing transitions
}


def transition(current: LifecycleState, target: LifecycleState) -> LifecycleState:
    """
    Validate and execute a lifecycle state transition.

    Args:
        current: Current lifecycle state
        target: Desired lifecycle state

    Returns:
        The target state if valid

    Raises:
        ValueError: If the transition is not valid (not in TRANSITIONS map)
    """
    if target not in TRANSITIONS.get(current, set()):
        raise ValueError(
            f"Invalid lifecycle transition: {current.value} → {target.value}. "
            f"Valid targets from {current.value}: {[s.value for s in TRANSITIONS.get(current, set())]}"
        )
    return target


def is_terminal(state: LifecycleState) -> bool:
    """Check if a state is terminal (no outgoing transitions)."""
    return len(TRANSITIONS.get(state, set())) == 0
