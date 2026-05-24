#!/usr/bin/env python3
"""
CFO Daemon — Financial Leadership & Budget Management

Responsibilities:
- Monitor daily token burn rate
- Approve expensive operations (>5K tokens)
- Track spending by agent/task
- Alert on budget breaches
- Financial veto over agents
"""

from agent_daemon_base import AgentDaemon
from agent_goals import get_agent_goals
from work_discovery import WorkDiscovery
from typing import Dict, List
import json


class CFODaemon(AgentDaemon):
    """CFO agent running autonomously."""

    def on_startup(self):
        """Initialize CFO daemon."""
        self.goals = get_agent_goals("cfo")
        self.discovery = WorkDiscovery("cfo")
        self.log("✅ CFO daemon initialized")
        self.log(f"Goals: {', '.join(self.goals.get_objectives()[:2])}")

    def discover_work(self) -> List[Dict]:
        """CFO discovers financial work."""
        work = self.discovery.discover_work()

        if work:
            self.log(f"🔍 CFO discovered {len(work)} financial items")
            for item in work:
                self.log(f"   → {item['task'][:60]}...")

        return work

    def handle_message(self, message: Dict) -> Dict:
        """Handle incoming message from peer agent."""
        msg_type = message.get("type")
        action = message.get("action")
        sender = message.get("sender")

        self.log(f"💬 CFO received {msg_type} from {sender}: {action}")

        # CFO responses to different message types
        if action == "cost_estimate_request":
            # Another agent requesting cost approval
            estimated_tokens = message.get("payload", {}).get("estimated_tokens", 0)
            if estimated_tokens > 5000:
                return {
                    "id": f"{message['id']}-resp",
                    "sender": "cfo",
                    "receiver": sender,
                    "type": "RESPONSE",
                    "status": "REQUIRES_APPROVAL",
                    "estimated_tokens": estimated_tokens,
                    "message": "High cost operation. Requires explicit CFO approval based on budget."
                }
            else:
                return {
                    "id": f"{message['id']}-resp",
                    "sender": "cfo",
                    "receiver": sender,
                    "type": "RESPONSE",
                    "status": "APPROVED",
                    "estimated_tokens": estimated_tokens,
                    "message": "Within budget threshold. Approved."
                }

        elif action == "budget_alert":
            # Critical budget issue
            self.log(f"🚨 BUDGET ALERT from {sender}: {message.get('payload', {}).get('issue')}")
            return {
                "id": f"{message['id']}-resp",
                "sender": "cfo",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "ESCALATED",
                "action": "Pause non-critical tasks and escalate to CEO."
            }

        elif action == "spending_report":
            # Report on spending patterns
            return {
                "id": f"{message['id']}-resp",
                "sender": "cfo",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "OK",
                "message": "Spending report received. Will update financial dashboard."
            }

        else:
            return {
                "id": f"{message['id']}-resp",
                "sender": "cfo",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "OK",
                "message": "CFO received your message."
            }


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="CFO Daemon")
    parser.add_argument("--poll-interval", type=int, default=60, help="Poll interval (seconds)")
    args = parser.parse_args()

    daemon = CFODaemon("cfo", poll_interval=args.poll_interval)
    daemon.start()
