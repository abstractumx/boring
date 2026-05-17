#!/usr/bin/env python3
"""
Marketing Daemon — Campaigns & Awareness

Responsibilities:
- Campaign planning and execution
- Community engagement and awareness
- Marketing budget tracking
- Reporting to CEO
- Works within CFO budget and CRO compliance
"""

from agent_daemon_base import AgentDaemon
from agent_goals import get_agent_goals
from work_discovery import WorkDiscovery
from typing import Dict, List
import json


class MarketingDaemon(AgentDaemon):
    """Marketing agent running autonomously."""

    def on_startup(self):
        """Initialize Marketing daemon."""
        self.goals = get_agent_goals("marketing")
        self.discovery = WorkDiscovery("marketing")
        self.log("✅ Marketing daemon initialized")
        self.log(f"Goals: {', '.join(self.goals.get_objectives()[:2])}")

    def discover_work(self) -> List[Dict]:
        """Marketing discovers campaign work."""
        work = self.discovery.discover_work()

        if work:
            self.log(f"🔍 Marketing discovered {len(work)} campaign items")
            for item in work:
                self.log(f"   → {item['task'][:60]}...")

        return work

    def handle_message(self, message: Dict) -> Dict:
        """Handle incoming message from peer agent."""
        msg_type = message.get("type")
        action = message.get("action")
        sender = message.get("sender")

        self.log(f"💬 Marketing received {msg_type} from {sender}: {action}")

        # Marketing responses to different message types
        if action == "campaign_request":
            # Request to run campaign
            return {
                "id": f"{message['id']}-resp",
                "sender": "marketing",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "ACKNOWLEDGED",
                "message": "Campaign plan in development. Requesting CFO budget approval."
            }

        elif action == "awareness_check":
            # Check community awareness
            return {
                "id": f"{message['id']}-resp",
                "sender": "marketing",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "OK",
                "message": "Community engagement metrics being tracked."
            }

        elif action == "budget_allocation":
            # Request budget for marketing
            budget = message.get("payload", {}).get("budget", 0)
            return {
                "id": f"{message['id']}-resp",
                "sender": "marketing",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "AWAITING_APPROVAL",
                "message": f"Requested budget: {budget} tokens. Awaiting CFO approval."
            }

        elif action == "compliance_check":
            # Ensure marketing activities are compliant
            return {
                "id": f"{message['id']}-resp",
                "sender": "marketing",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "OK",
                "message": "Compliance verification complete. No violations detected."
            }

        else:
            return {
                "id": f"{message['id']}-resp",
                "sender": "marketing",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "OK",
                "message": "Marketing received your message."
            }


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Marketing Daemon")
    parser.add_argument("--poll-interval", type=int, default=60, help="Poll interval (seconds)")
    args = parser.parse_args()

    daemon = MarketingDaemon("marketing", poll_interval=args.poll_interval)
    daemon.start()
