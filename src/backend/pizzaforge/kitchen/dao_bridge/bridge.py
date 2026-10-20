"""
DAO Bridge — Integration with Boring DAO Inbox and Workflow Economist.

Handles polling for ECONOMIST_TRADEOFF_DECISION, reading Iron Triangle parameters,
requesting CFO approval, and reporting cycle completion back to the Economist.
"""

import json
import os
from kitchen.paths import DAO_DIR
import time
from pathlib import Path
from typing import Optional, TypedDict
from datetime import datetime, timedelta


class EconomistDecision(TypedDict):
    """Parsed ECONOMIST_TRADEOFF_DECISION from DAO inbox."""
    cycle_id: str
    assigned_to: str
    task_scope: str
    cost_limit: int
    time_deadline: float
    quality_target: float
    project_name: str


class IronTriangle(TypedDict):
    """Iron Triangle recipe from DAO workflow state."""
    ingredient_budget: int       # tokens
    max_bake_time: float         # seconds
    quality_target: float        # 0.0–1.0
    cost_limit: int


class BakeReport(TypedDict, total=False):
    """Final bake report to send back to Economist."""
    pizza_id: str
    cycle_id: str
    bake_count: int
    status: str                  # "done", "burnt", "paused"
    tokens_used: int
    elapsed_seconds: float
    quality_score: float
    total_iron_triangle_score: float
    slice_results: list
    primary_bottleneck: Optional[str]
    next_bake_assigned: bool


class DAOBridge:
    """
    Integration layer with Boring DAO Workflow Economist.

    Reads ECONOMIST_TRADEOFF_DECISION from .claude/inbox/,
    reports back with ECONOMIST_CYCLE_COMPLETE.
    Supports CFO approval polling for high-cost operations.
    """

    def __init__(
        self,
        inbox_dir: Optional[str] = None,
        state_file: Optional[str] = None,
        alerts_dir: Optional[str] = None,
        auto_approve_threshold: int = 5000,
    ):
        """
        Initialize bridge with DAO paths.

        Args:
            inbox_dir: Path to .claude/inbox/ (default: from DAO_INBOX_DIR env var)
            state_file: Path to current_cycle.json (default: from DAO_STATE_FILE env var)
            alerts_dir: Path to .claude/alerts/ (default: from DAO_ALERTS_DIR env var)
            auto_approve_threshold: Token limit for auto-approval; if estimated tokens <= threshold,
                                     CFO approval is granted automatically without polling inbox.
                                     Default 5000. Set to 0 to disable auto-approval.
        """
        # Try environment variables first, then sensible defaults
        dao_root = os.getenv("DAO_ROOT", str(DAO_DIR))
        self.inbox_dir = inbox_dir or os.getenv(
            "DAO_INBOX_DIR", f"{dao_root}/inbox/"
        )
        self.state_file = state_file or os.getenv(
            "DAO_STATE_FILE", f"{dao_root}/workflow_state/current_cycle.json"
        )
        self.alerts_dir = alerts_dir or os.getenv(
            "DAO_ALERTS_DIR", f"{dao_root}/alerts/"
        )
        self.auto_approve_threshold = auto_approve_threshold

        # Ensure directories exist
        Path(self.inbox_dir).mkdir(parents=True, exist_ok=True)
        Path(self.alerts_dir).mkdir(parents=True, exist_ok=True)

    def poll_for_decision(self) -> Optional[EconomistDecision]:
        """
        Scan .claude/inbox/ for ECONOMIST_TRADEOFF_DECISION with assigned_to='pizzaforge'.

        Returns oldest unprocessed decision (by mtime). Moves processed file to inbox/.processed/.

        Returns:
            EconomistDecision dict, or None if no new decisions.
        """
        inbox_path = Path(self.inbox_dir)
        if not inbox_path.exists():
            return None

        # Look for JSON files matching the decision pattern
        for decision_file in sorted(inbox_path.glob("ECONOMIST_TRADEOFF_DECISION_*.json")):
            try:
                with open(decision_file, "r") as f:
                    data = json.load(f)

                # Only accept decisions assigned to pizzaforge
                if data.get("assigned_to") != "pizzaforge":
                    continue

                # Extract decision details
                decision: EconomistDecision = {
                    "cycle_id": data.get("cycle_id", f"CYCLE-{int(time.time())}"),
                    "assigned_to": data.get("assigned_to"),
                    "task_scope": data.get("task_scope", ""),
                    "cost_limit": data.get("cost_limit", 50000),
                    "time_deadline": data.get("time_deadline", 3600),
                    "quality_target": data.get("quality_target", 0.95),
                    "project_name": data.get("project_name", "Unknown"),
                }

                # Mark as processed by moving to .processed/ subdirectory
                processed_dir = inbox_path / ".processed"
                processed_dir.mkdir(exist_ok=True)
                decision_file.rename(processed_dir / decision_file.name)

                return decision

            except (json.JSONDecodeError, KeyError) as e:
                # Skip malformed files
                continue

        return None

    def read_iron_triangle(self) -> IronTriangle:
        """
        Read current_cycle.json from .claude/workflow_state/ to extract Iron Triangle recipe.

        Returns dict with ingredient_budget, max_bake_time, quality_target, cost_limit.
        Returns sensible defaults if file not found.

        Returns:
            IronTriangle dict.
        """
        state_path = Path(self.state_file)

        if state_path.exists():
            try:
                with open(state_path, "r") as f:
                    data = json.load(f)
                    return {
                        "ingredient_budget": data.get("cost_limit", 50000),
                        "max_bake_time": data.get("time_deadline", 3600),
                        "quality_target": data.get("quality_target", 0.95),
                        "cost_limit": data.get("cost_limit", 50000),
                    }
            except (json.JSONDecodeError, KeyError):
                pass

        # Fallback to defaults
        return {
            "ingredient_budget": 50000,
            "max_bake_time": 3600,
            "quality_target": 0.95,
            "cost_limit": 50000,
        }

    def request_cfo_approval(
        self, tokens: int, task_description: str = "PizzaForge bake", timeout_seconds: int = 300
    ) -> bool:
        """
        Request CFO approval for high-cost operation.

        If tokens <= auto_approve_threshold, returns True immediately (auto-approved).
        Otherwise, writes COST_ESTIMATE_REQUEST to inbox and polls for COST_APPROVAL or COST_DENIAL.

        Args:
            tokens: Estimated tokens to use.
            task_description: Human-readable task description.
            timeout_seconds: Wait time for response (default 5 min).

        Returns:
            True if COST_APPROVAL received (or auto-approved), False if COST_DENIAL or timeout.
        """
        # Auto-approve for routine work if below threshold
        if self.auto_approve_threshold > 0 and tokens <= self.auto_approve_threshold:
            return True

        # Write cost estimate request
        request_id = f"cost_est_{int(time.time())}"
        request_file = Path(self.inbox_dir) / f"COST_ESTIMATE_REQUEST_{request_id}.json"

        request_payload = {
            "type": "COST_ESTIMATE_REQUEST",
            "sender": "pizzaforge",
            "receiver": "cfo",
            "request_id": request_id,
            "task": task_description,
            "estimated_tokens": tokens,
            "estimated_cost_usd": tokens * 0.000003,  # Rough estimate: $0.000003 per token
            "timestamp": datetime.utcnow().isoformat(),
        }

        with open(request_file, "w") as f:
            json.dump(request_payload, f, indent=2)

        # Poll for approval with timeout
        start_time = time.time()
        while time.time() - start_time < timeout_seconds:
            approval_file = Path(self.inbox_dir) / f"COST_APPROVAL_{request_id}.json"
            denial_file = Path(self.inbox_dir) / f"COST_DENIAL_{request_id}.json"

            if approval_file.exists():
                return True

            if denial_file.exists():
                return False

            time.sleep(2)  # Poll every 2 seconds

        # Timeout
        return False

    def report_progress(
        self, pizza_id: str, bake_count: int, progress_pct: float, current_step: str = ""
    ) -> None:
        """
        Write TASK_PROGRESS_UPDATE to inbox.

        Args:
            pizza_id: Pizza identifier.
            bake_count: Current bake number.
            progress_pct: Progress percentage (0–100).
            current_step: Human-readable current step (e.g., "consulting prep specialist").
        """
        progress_file = Path(self.inbox_dir) / f"TASK_PROGRESS_UPDATE_{pizza_id}_{int(time.time())}.json"

        payload = {
            "type": "TASK_PROGRESS_UPDATE",
            "sender": "pizzaforge",
            "pizza_id": pizza_id,
            "bake_count": bake_count,
            "progress_pct": progress_pct,
            "current_step": current_step,
            "timestamp": datetime.utcnow().isoformat(),
        }

        with open(progress_file, "w") as f:
            json.dump(payload, f, indent=2)

    def report_complete(self, results: BakeReport, cycle_id: str) -> None:
        """
        Write ECONOMIST_CYCLE_COMPLETE to inbox.

        Signals to Economist that a bake cycle has finished and reports final metrics.

        Args:
            results: Final BakeReport with all metrics.
            cycle_id: Cycle identifier (from original ECONOMIST_TRADEOFF_DECISION).
        """
        completion_file = (
            Path(self.inbox_dir)
            / f"ECONOMIST_CYCLE_COMPLETE_{results.get('pizza_id')}_{int(time.time())}.json"
        )

        payload = {
            "type": "ECONOMIST_CYCLE_COMPLETE",
            "sender": "pizzaforge",
            "cycle_id": cycle_id,
            "pizza_id": results.get("pizza_id"),
            "bake_count": results.get("bake_count"),
            "status": results.get("status", "done"),
            "tokens_used": results.get("tokens_used", 0),
            "elapsed_seconds": results.get("elapsed_seconds", 0),
            "quality_score": results.get("quality_score", 0.0),
            "total_iron_triangle_score": results.get("total_iron_triangle_score", 0),
            "slice_results": results.get("slice_results", []),
            "primary_bottleneck": results.get("primary_bottleneck"),
            "next_bake_assigned": results.get("next_bake_assigned", False),
            "timestamp": datetime.utcnow().isoformat(),
        }

        with open(completion_file, "w") as f:
            json.dump(payload, f, indent=2)

    def write_escalation(self, problem: str, severity: str = "HIGH") -> None:
        """
        Write escalation to .claude/alerts/ when Iron Triangle cannot be satisfied.

        Args:
            problem: Human-readable problem description.
            severity: Severity level (LOW, MEDIUM, HIGH, CRITICAL).
        """
        escalation_file = Path(self.alerts_dir) / f"ESCALATION_{int(time.time())}.txt"

        content = f"""ESCALATION | {datetime.utcnow().isoformat()} | pizzaforge | {severity}

Problem: {problem}

The Iron Triangle constraints cannot be satisfied. Manual intervention required.
Please review and provide override or updated constraints.
"""

        with open(escalation_file, "w") as f:
            f.write(content)

    def poll_for_message(self, message_type: str) -> Optional[dict]:
        """
        Poll inbox for a specific message type and consume it.

        Args:
            message_type: Type of message to look for (e.g., "PIZZA_VERIFIED", "PIZZA_REJECTED")

        Returns:
            Parsed message dict or None if not found.
        """
        try:
            inbox_dir = Path(self.inbox_dir)
            if not inbox_dir.exists():
                return None

            # Find message files matching the type
            for msg_file in sorted(inbox_dir.glob(f"*{message_type}*.json")):
                try:
                    with open(msg_file, "r") as f:
                        msg = json.load(f)

                    # Verify it's actually the right type
                    if msg.get("type") == message_type:
                        # Consume the message (rename or delete)
                        consumed_file = msg_file.with_stem(msg_file.stem + "_consumed")
                        msg_file.rename(consumed_file)
                        return msg
                except (json.JSONDecodeError, OSError):
                    pass

            return None

        except Exception as e:
            return None
