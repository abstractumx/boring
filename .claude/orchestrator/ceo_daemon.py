#!/usr/bin/env python3
"""
CEO Daemon — Strategic Leadership & Oversight

Responsibilities:
- Monitor financial health (runway, burn rate)
- Track technical progress and velocity
- Spot strategic risks and opportunities
- Guide critical decisions
- Ensure company viability
"""

from agent_daemon_base import AgentDaemon
from agent_goals import get_agent_goals
from work_discovery import WorkDiscovery
from typing import Dict, List
import json


class CEODaemon(AgentDaemon):
    """CEO agent running autonomously."""

    def on_startup(self):
        """Initialize CEO daemon."""
        self.goals = get_agent_goals("ceo")
        self.discovery = WorkDiscovery("ceo")
        self.log("✅ CEO daemon initialized")
        self.log(f"Goals: {', '.join(self.goals.get_objectives()[:2])}")

    def discover_work(self) -> List[Dict]:
        """CEO discovers strategic work."""
        work = self.discovery.discover_work()

        if work:
            self.log(f"🔍 CEO discovered {len(work)} strategic items")
            for item in work:
                self.log(f"   → {item['task'][:60]}...")

        return work

    def handle_message(self, message: Dict) -> Dict:
        """Handle incoming message from peer agent."""
        msg_type = message.get("type")
        action = message.get("action")
        sender = message.get("sender")

        self.log(f"💬 CEO received {msg_type} from {sender}: {action}")

        # CEO responses to different message types
        if action == "escalate_decision":
            # Another agent needs strategic guidance
            return {
                "id": f"{message['id']}-resp",
                "sender": "ceo",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "ACKNOWLEDGED",
                "guidance": "Proceed with caution. Escalate if >5K tokens or security impact."
            }

        elif action == "get_strategic_direction":
            # Agent asking about strategy
            return {
                "id": f"{message['id']}-resp",
                "sender": "ceo",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "OK",
                "strategy": "Focus on financial sustainability first, then technical excellence."
            }

        elif action == "report_crisis":
            # Alert from another executive
            self.log(f"🚨 CRISIS REPORT from {sender}: {message.get('payload', {}).get('issue')}")
            return {
                "id": f"{message['id']}-resp",
                "sender": "ceo",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "ESCALATED",
                "action": "Create emergency task. CEO overriding normal approval process."
            }

        else:
            return {
                "id": f"{message['id']}-resp",
                "sender": "ceo",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "OK",
                "message": "CEO received your message."
            }


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="CEO Daemon")
    parser.add_argument("--poll-interval", type=int, default=60, help="Poll interval (seconds)")
    args = parser.parse_args()

    daemon = CEODaemon("ceo", poll_interval=args.poll_interval)
    daemon.start()
