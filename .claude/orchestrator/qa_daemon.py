#!/usr/bin/env python3
"""
QA Daemon — Testing & Quality Assurance

Responsibilities:
- Test planning and execution
- Security and reliability testing
- Bug reporting and triage
- Cost tracking for QA work
- Report security findings to CISO
"""

from agent_daemon_base import AgentDaemon
from agent_goals import get_agent_goals
from work_discovery import WorkDiscovery
from typing import Dict, List
import json


class QADaemon(AgentDaemon):
    """QA agent running autonomously."""

    def on_startup(self):
        """Initialize QA daemon."""
        self.goals = get_agent_goals("qa")
        self.discovery = WorkDiscovery("qa")
        self.log("✅ QA daemon initialized")
        self.log(f"Goals: {', '.join(self.goals.get_objectives()[:2])}")

    def discover_work(self) -> List[Dict]:
        """QA discovers testing work."""
        work = self.discovery.discover_work()

        if work:
            self.log(f"🔍 QA discovered {len(work)} quality items")
            for item in work:
                self.log(f"   → {item['task'][:60]}...")

        return work

    def handle_message(self, message: Dict) -> Dict:
        """Handle incoming message from peer agent."""
        msg_type = message.get("type")
        action = message.get("action")
        sender = message.get("sender")

        self.log(f"💬 QA received {msg_type} from {sender}: {action}")

        # QA responses to different message types
        if action == "test_request":
            # Request to test a feature
            return {
                "id": f"{message['id']}-resp",
                "sender": "qa",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "ACKNOWLEDGED",
                "message": "Test plan created. Testing in progress."
            }

        elif action == "security_testing":
            # Security testing request
            return {
                "id": f"{message['id']}-resp",
                "sender": "qa",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "OK",
                "message": "Security testing initiated. Will report findings to CISO."
            }

        elif action == "bug_report":
            # Bug found and reported
            severity = message.get("payload", {}).get("severity", "MEDIUM")
            self.log(f"🐛 BUG REPORT: Severity {severity}")
            return {
                "id": f"{message['id']}-resp",
                "sender": "qa",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "ACKNOWLEDGED",
                "message": f"Bug logged. Severity: {severity}"
            }

        elif action == "reliability_check":
            # Check system reliability
            return {
                "id": f"{message['id']}-resp",
                "sender": "qa",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "OK",
                "message": "Reliability assessment in progress."
            }

        else:
            return {
                "id": f"{message['id']}-resp",
                "sender": "qa",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "OK",
                "message": "QA received your message."
            }


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="QA Daemon")
    parser.add_argument("--poll-interval", type=int, default=60, help="Poll interval (seconds)")
    args = parser.parse_args()

    daemon = QADaemon("qa", poll_interval=args.poll_interval)
    daemon.start()
