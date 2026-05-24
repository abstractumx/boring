#!/usr/bin/env python3
"""
COO Daemon — Operational Leadership & Efficiency

Responsibilities:
- Manage operational efficiency
- Monitor task execution and bottlenecks
- Oversee Orchestrator coordination
- Track team productivity
- Report operational metrics
"""

from agent_daemon_base import AgentDaemon
from agent_goals import get_agent_goals
from work_discovery import WorkDiscovery
from typing import Dict, List
import json


class COODaemon(AgentDaemon):
    """COO agent running autonomously."""

    def on_startup(self):
        """Initialize COO daemon."""
        self.goals = get_agent_goals("coo")
        self.discovery = WorkDiscovery("coo")
        self.log("✅ COO daemon initialized")
        self.log(f"Goals: {', '.join(self.goals.get_objectives()[:2])}")

    def discover_work(self) -> List[Dict]:
        """COO discovers operational work."""
        work = self.discovery.discover_work()

        if work:
            self.log(f"🔍 COO discovered {len(work)} operational items")
            for item in work:
                self.log(f"   → {item['task'][:60]}...")

        return work

    def handle_message(self, message: Dict) -> Dict:
        """Handle incoming message from peer agent."""
        msg_type = message.get("type")
        action = message.get("action")
        sender = message.get("sender")

        self.log(f"💬 COO received {msg_type} from {sender}: {action}")

        # COO responses to different message types
        if action == "efficiency_report":
            # Agent reporting on operational efficiency
            return {
                "id": f"{message['id']}-resp",
                "sender": "coo",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "ACKNOWLEDGED",
                "message": "Efficiency report received. Analyzing bottlenecks."
            }

        elif action == "bottleneck_alert":
            # Critical bottleneck detected
            self.log(f"⚠️  BOTTLENECK ALERT from {sender}: {message.get('payload', {}).get('issue')}")
            return {
                "id": f"{message['id']}-resp",
                "sender": "coo",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "ESCALATED",
                "action": "Bottleneck prioritized. Allocating resources to resolve."
            }

        elif action == "productivity_check":
            # Request to assess team productivity
            return {
                "id": f"{message['id']}-resp",
                "sender": "coo",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "OK",
                "message": "Productivity assessment in progress."
            }

        else:
            return {
                "id": f"{message['id']}-resp",
                "sender": "coo",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "OK",
                "message": "COO received your message."
            }


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="COO Daemon")
    parser.add_argument("--poll-interval", type=int, default=60, help="Poll interval (seconds)")
    args = parser.parse_args()

    daemon = COODaemon("coo", poll_interval=args.poll_interval)
    daemon.start()
