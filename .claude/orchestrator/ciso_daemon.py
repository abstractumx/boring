#!/usr/bin/env python3
"""
CISO Daemon — Security Leadership & Risk Management

Responsibilities:
- Monitor for security issues in code
- Review features for security impact
- Incident detection and response
- Compliance tracking
- Security veto on deployments
"""

from agent_daemon_base import AgentDaemon
from agent_goals import get_agent_goals
from work_discovery import WorkDiscovery
from typing import Dict, List
import json


class CISODaemon(AgentDaemon):
    """CISO agent running autonomously."""

    def on_startup(self):
        """Initialize CISO daemon."""
        self.goals = get_agent_goals("ciso")
        self.discovery = WorkDiscovery("ciso")
        self.log("✅ CISO daemon initialized")
        self.log(f"Goals: {', '.join(self.goals.get_objectives()[:2])}")

    def discover_work(self) -> List[Dict]:
        """CISO discovers security work."""
        work = self.discovery.discover_work()

        if work:
            self.log(f"🔍 CISO discovered {len(work)} security items")
            for item in work:
                self.log(f"   → {item['task'][:60]}...")

        return work

    def handle_message(self, message: Dict) -> Dict:
        """Handle incoming message from peer agent."""
        msg_type = message.get("type")
        action = message.get("action")
        sender = message.get("sender")

        self.log(f"💬 CISO received {msg_type} from {sender}: {action}")

        # CISO responses to different message types
        if action == "security_review_request":
            # Another agent requesting security review
            return {
                "id": f"{message['id']}-resp",
                "sender": "ciso",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "ACKNOWLEDGED",
                "message": "Security review initiated. Checking for vulnerabilities and compliance."
            }

        elif action == "vulnerability_report":
            # Critical security issue
            severity = message.get("payload", {}).get("severity", "MEDIUM")
            self.log(f"🚨 VULNERABILITY REPORTED by {sender}: Severity {severity}")
            return {
                "id": f"{message['id']}-resp",
                "sender": "ciso",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "ESCALATED",
                "action": f"Incident response initiated. {severity} severity incident."
            }

        elif action == "deployment_approval":
            # Request permission to deploy
            return {
                "id": f"{message['id']}-resp",
                "sender": "ciso",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "REQUIRES_APPROVAL",
                "message": "Deployment approval pending security assessment."
            }

        elif action == "compliance_check":
            # Compliance audit request
            return {
                "id": f"{message['id']}-resp",
                "sender": "ciso",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "OK",
                "message": "Compliance check scheduled."
            }

        else:
            return {
                "id": f"{message['id']}-resp",
                "sender": "ciso",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "OK",
                "message": "CISO received your message."
            }


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="CISO Daemon")
    parser.add_argument("--poll-interval", type=int, default=60, help="Poll interval (seconds)")
    args = parser.parse_args()

    daemon = CISODaemon("ciso", poll_interval=args.poll_interval)
    daemon.start()
