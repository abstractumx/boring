#!/usr/bin/env python3
"""
Work Discovery Engine — How agents identify work to do.

Instead of waiting for tasks, agents can:
1. Analyze DAO/project state
2. Check their goals against current reality
3. Identify gaps and blockers
4. Generate tasks for themselves or peers
"""

from pathlib import Path
from datetime import datetime, timezone
from typing import List, Dict, Optional
import json

REPO_ROOT = Path(__file__).resolve().parent.parent
INBOX_DIR = REPO_ROOT / "inbox"
STATUS_DIR = REPO_ROOT / "status"
OUTPUTS_DIR = REPO_ROOT / "outputs"


class WorkDiscovery:
    """Discovers work based on agent goals and DAO state."""

    def __init__(self, agent_id: str):
        self.agent_id = agent_id

    def discover_work(self) -> List[Dict]:
        """
        Discover work this agent should do.
        Returns list of work items (tasks to create/execute).
        """
        work_items = []

        # Agent-specific discovery
        if self.agent_id == "ceo":
            work_items.extend(self._ceo_discover_work())
        elif self.agent_id == "cto":
            work_items.extend(self._cto_discover_work())
        elif self.agent_id == "cfo":
            work_items.extend(self._cfo_discover_work())
        elif self.agent_id == "ciso":
            work_items.extend(self._ciso_discover_work())
        elif self.agent_id == "cro":
            work_items.extend(self._cro_discover_work())
        elif self.agent_id == "legal":
            work_items.extend(self._legal_discover_work())

        return work_items

    def _get_project_state(self) -> Dict:
        """Get current state of project/DAO."""
        state = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "pending_tasks": 0,
            "completed_today": 0,
            "total_tokens_today": 0,
            "budget_remaining": 100000  # Daily cap
        }

        # Count pending tasks
        if INBOX_DIR.exists():
            state["pending_tasks"] = len(list(INBOX_DIR.glob("task_*.json")))

        # Count completed tasks
        if OUTPUTS_DIR.exists():
            state["completed_today"] = len(list(OUTPUTS_DIR.glob("*_result.md")))

        return state

    def _ceo_discover_work(self) -> List[Dict]:
        """CEO discovers work: financial health, tech velocity, strategic risks."""
        work = []
        state = self._get_project_state()

        # Check financial health
        if state.get("budget_remaining", 0) < 30000:
            work.append({
                "type": "DISCOVERY",
                "priority": "CRITICAL",
                "task": "Budget crisis detected - daily cap at risk. Review spending and identify cost cuts.",
                "assignee": "cfo",
                "reason": f"Only {state['budget_remaining']} tokens remaining (30% of daily budget)",
                "initiated_by": "ceo"
            })

        # Check for backlog
        if state["pending_tasks"] > 5:
            work.append({
                "type": "DISCOVERY",
                "priority": "HIGH",
                "task": f"High task backlog: {state['pending_tasks']} pending. Review priorities with CTO.",
                "assignee": "cto",
                "reason": f"Backlog has grown to {state['pending_tasks']} items",
                "initiated_by": "ceo"
            })

        # Check completion rate
        if state["completed_today"] < 2:
            work.append({
                "type": "DISCOVERY",
                "priority": "MEDIUM",
                "task": "Low completion rate today. Check for blockers affecting team velocity.",
                "assignee": "coo",
                "reason": f"Only {state['completed_today']} tasks completed so far",
                "initiated_by": "ceo"
            })

        return work

    def _cto_discover_work(self) -> List[Dict]:
        """CTO discovers work: code quality, tech debt, performance."""
        work = []

        # Placeholder: In reality, would check code metrics, CI/CD status, etc.
        work.append({
            "type": "DISCOVERY",
            "priority": "MEDIUM",
            "task": "Review code quality metrics and identify tech debt opportunities.",
            "assignee": "cto",
            "reason": "Regular tech health check",
            "initiated_by": "cto"
        })

        return work

    def _cfo_discover_work(self) -> List[Dict]:
        """CFO discovers work: budget monitoring, cost optimization."""
        work = []
        state = self._get_project_state()

        # Monitor spend rate
        burn_rate = 100000 - state.get("budget_remaining", 0)
        if burn_rate > 80000:
            work.append({
                "type": "DISCOVERY",
                "priority": "CRITICAL",
                "task": f"High daily spend: {burn_rate:,} tokens used. Analyze top spenders and optimize.",
                "assignee": "cfo",
                "reason": f"Burn rate at {burn_rate/1000:.0f}K tokens",
                "initiated_by": "cfo"
            })

        # Cost trend analysis
        work.append({
            "type": "DISCOVERY",
            "priority": "MEDIUM",
            "task": "Daily cost analysis: Review spending by agent and identify savings opportunities.",
            "assignee": "cfo",
            "reason": "Regular financial monitoring",
            "initiated_by": "cfo"
        })

        return work

    def _ciso_discover_work(self) -> List[Dict]:
        """CISO discovers work: security monitoring, compliance."""
        work = []

        # Check for security issues
        work.append({
            "type": "DISCOVERY",
            "priority": "HIGH",
            "task": "Security review of recent code changes and deployments.",
            "assignee": "ciso",
            "reason": "Regular security surveillance",
            "initiated_by": "ciso"
        })

        return work

    def _cro_discover_work(self) -> List[Dict]:
        """CRO discovers work: risk assessment, compliance monitoring."""
        work = []

        # Check emerging risks
        work.append({
            "type": "DISCOVERY",
            "priority": "MEDIUM",
            "task": "Risk assessment: Monitor for emerging threats and compliance issues.",
            "assignee": "cro",
            "reason": "Regular risk monitoring",
            "initiated_by": "cro"
        })

        return work

    def _legal_discover_work(self) -> List[Dict]:
        """Legal discovers work: license hygiene, pending legal reviews."""
        work = []

        work.append({
            "type": "DISCOVERY",
            "priority": "MEDIUM",
            "task": "Legal review: Check dependency licenses and pending LEGAL_REVIEW requests.",
            "assignee": "legal",
            "reason": "Regular license and legal hygiene",
            "initiated_by": "legal"
        })

        return work

    def create_task_from_discovery(self, work_item: Dict) -> str:
        """Create an actual task file in inbox from discovered work."""
        task_id = f"discovery-{self.agent_id}-{int(datetime.now().timestamp())}"

        task = {
            "id": task_id,
            "type": "DISCOVERED_TASK",
            "timestamp": datetime.now(timezone.utc).isoformat() + "Z",
            "sender": self.agent_id,
            "receiver": work_item.get("assignee", self.agent_id),
            "task": work_item.get("task", "Unknown"),
            "priority": work_item.get("priority", "MEDIUM"),
            "reason": work_item.get("reason", "Agent-discovered work"),
            "initiated_by": work_item.get("initiated_by", self.agent_id)
        }

        task_file = INBOX_DIR / f"{task_id}.json"
        with open(task_file, "w") as f:
            json.dump(task, f, indent=2)

        return task_id

    def __str__(self) -> str:
        """Pretty print discovered work."""
        work = self.discover_work()
        output = f"\n🔍 {self.agent_id.upper()} Work Discovery\n"
        output += f"{'=' * 50}\n\n"

        if not work:
            output += "No work items discovered.\n"
        else:
            for item in work:
                output += f"[{item.get('priority')}] {item.get('task')}\n"
                output += f"  → Assign to: {item.get('assignee')}\n"
                output += f"  → Reason: {item.get('reason')}\n\n"

        return output


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python work_discovery.py [agent_id]")
        print("Example: python work_discovery.py ceo")
        sys.exit(1)

    agent_id = sys.argv[1]
    discoverer = WorkDiscovery(agent_id)
    print(discoverer)
