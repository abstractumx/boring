#!/usr/bin/env python3
"""
CRO Daemon — Risk Management & Governance

Responsibilities:
- Identify emerging risks
- Monitor regulatory changes
- Assess decisions for risk exposure
- Escalate critical risks to CEO
- Compliance oversight
"""

from agent_daemon_base import AgentDaemon
from agent_goals import get_agent_goals
from work_discovery import WorkDiscovery
from typing import Dict, List
import json


class CRODaemon(AgentDaemon):
    """CRO agent running autonomously."""

    def on_startup(self):
        """Initialize CRO daemon."""
        self.goals = get_agent_goals("cro")
        self.discovery = WorkDiscovery("cro")
        self.log("✅ CRO daemon initialized")
        self.log(f"Goals: {', '.join(self.goals.get_objectives()[:2])}")

    def discover_work(self) -> List[Dict]:
        """CRO discovers risk/compliance work."""
        work = self.discovery.discover_work()

        if work:
            self.log(f"🔍 CRO discovered {len(work)} risk items")
            for item in work:
                self.log(f"   → {item['task'][:60]}...")

        return work

    def handle_message(self, message: Dict) -> Dict:
        """Handle incoming message from peer agent."""
        msg_type = message.get("type")
        action = message.get("action")
        sender = message.get("sender")

        self.log(f"💬 CRO received {msg_type} from {sender}: {action}")

        # CRO responses to different message types
        if action == "risk_assessment_request":
            # Another agent requesting risk assessment
            return {
                "id": f"{message['id']}-resp",
                "sender": "cro",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "ACKNOWLEDGED",
                "message": "Risk assessment initiated. Evaluating regulatory and operational impact."
            }

        elif action == "compliance_violation":
            # Critical compliance issue
            self.log(f"🚨 COMPLIANCE VIOLATION from {sender}: {message.get('payload', {}).get('issue')}")
            return {
                "id": f"{message['id']}-resp",
                "sender": "cro",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "ESCALATED",
                "action": "Escalate to CEO immediately. Compliance violation requires urgent action."
            }

        elif action == "regulatory_update":
            # Notification of regulatory change
            return {
                "id": f"{message['id']}-resp",
                "sender": "cro",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "ACKNOWLEDGED",
                "message": "Regulatory change noted. Will assess impact on operations."
            }

        elif action == "risk_report":
            # Risk analysis report
            risk_level = message.get("payload", {}).get("risk_level", "MEDIUM")
            if risk_level == "CRITICAL":
                self.log(f"🚨 CRITICAL RISK: {message.get('payload', {}).get('description')}")
            return {
                "id": f"{message['id']}-resp",
                "sender": "cro",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "OK",
                "message": f"Risk report received. Risk level: {risk_level}"
            }

        else:
            return {
                "id": f"{message['id']}-resp",
                "sender": "cro",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "OK",
                "message": "CRO received your message."
            }


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="CRO Daemon")
    parser.add_argument("--poll-interval", type=int, default=60, help="Poll interval (seconds)")
    args = parser.parse_args()

    daemon = CRODaemon("cro", poll_interval=args.poll_interval)
    daemon.start()
