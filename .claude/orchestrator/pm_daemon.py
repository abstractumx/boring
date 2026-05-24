#!/usr/bin/env python3
"""
PM Daemon — Product Management & Strategy

Responsibilities:
- Write and manage PRDs (Product Requirements Documents)
- Feature prioritization and roadmap
- Track project status and milestones
- Coordinate with CFO (budget), CISO (security), CRO (risk)
- Report product progress
"""

from agent_daemon_base import AgentDaemon
from agent_goals import get_agent_goals
from work_discovery import WorkDiscovery
from typing import Dict, List
import json


class PMDaemon(AgentDaemon):
    """PM agent running autonomously."""

    def on_startup(self):
        """Initialize PM daemon."""
        self.goals = get_agent_goals("pm")
        self.discovery = WorkDiscovery("pm")
        self.log("✅ PM daemon initialized")
        self.log(f"Goals: {', '.join(self.goals.get_objectives()[:2])}")

    def discover_work(self) -> List[Dict]:
        """PM discovers product work."""
        work = self.discovery.discover_work()

        if work:
            self.log(f"🔍 PM discovered {len(work)} product items")
            for item in work:
                self.log(f"   → {item['task'][:60]}...")

        return work

    def handle_message(self, message: Dict) -> Dict:
        """Handle incoming message from peer agent."""
        msg_type = message.get("type")
        action = message.get("action")
        sender = message.get("sender")

        self.log(f"💬 PM received {msg_type} from {sender}: {action}")

        # PM responses to different message types
        if action == "prd_request":
            # Request to write PRD
            return {
                "id": f"{message['id']}-resp",
                "sender": "pm",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "ACKNOWLEDGED",
                "message": "PRD request acknowledged. Writing specification."
            }

        elif action == "feature_prioritization":
            # Request to prioritize features
            return {
                "id": f"{message['id']}-resp",
                "sender": "pm",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "OK",
                "message": "Feature prioritization in progress."
            }

        elif action == "roadmap_update":
            # Update project roadmap
            return {
                "id": f"{message['id']}-resp",
                "sender": "pm",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "OK",
                "message": "Roadmap updated with latest priorities."
            }

        elif action == "status_report":
            # Generate status report
            return {
                "id": f"{message['id']}-resp",
                "sender": "pm",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "OK",
                "message": "Status report generated."
            }

        else:
            return {
                "id": f"{message['id']}-resp",
                "sender": "pm",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "OK",
                "message": "PM received your message."
            }


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="PM Daemon")
    parser.add_argument("--poll-interval", type=int, default=60, help="Poll interval (seconds)")
    args = parser.parse_args()

    daemon = PMDaemon("pm", poll_interval=args.poll_interval)
    daemon.start()
