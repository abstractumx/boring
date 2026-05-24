#!/usr/bin/env python3
"""
CTO Daemon — Technical Leadership & Architecture

Responsibilities:
- Monitor code quality and technical metrics
- Track tech debt and performance issues
- Guide architecture decisions
- Oversee Lead Developer
- Report technical progress to CEO
"""

from agent_daemon_base import AgentDaemon
from agent_goals import get_agent_goals
from work_discovery import WorkDiscovery
from typing import Dict, List
import json


class CTODaemon(AgentDaemon):
    """CTO agent running autonomously."""

    def on_startup(self):
        """Initialize CTO daemon."""
        self.goals = get_agent_goals("cto")
        self.discovery = WorkDiscovery("cto")
        self.log("✅ CTO daemon initialized")
        self.log(f"Goals: {', '.join(self.goals.get_objectives()[:2])}")

    def discover_work(self) -> List[Dict]:
        """CTO discovers technical work."""
        work = self.discovery.discover_work()

        if work:
            self.log(f"🔍 CTO discovered {len(work)} technical items")
            for item in work:
                self.log(f"   → {item['task'][:60]}...")

        return work

    def handle_message(self, message: Dict) -> Dict:
        """Handle incoming message from peer agent."""
        msg_type = message.get("type")
        action = message.get("action")
        sender = message.get("sender")

        self.log(f"💬 CTO received {msg_type} from {sender}: {action}")

        # CTO responses to different message types
        if action == "review_architecture":
            # Another agent requests architecture review
            return {
                "id": f"{message['id']}-resp",
                "sender": "cto",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "ACKNOWLEDGED",
                "feedback": "Architecture review initiated. Will assess gas costs and scalability."
            }

        elif action == "code_quality_check":
            # Request to review code quality
            return {
                "id": f"{message['id']}-resp",
                "sender": "cto",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "OK",
                "recommendation": "Run full test suite and gas profiling before merge."
            }

        elif action == "report_tech_debt":
            # Alert about technical debt
            self.log(f"⚠️  TECH DEBT REPORT from {sender}: {message.get('payload', {}).get('issue')}")
            return {
                "id": f"{message['id']}-resp",
                "sender": "cto",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "ACKNOWLEDGED",
                "action": "Add to technical roadmap. Priority assigned based on impact."
            }

        else:
            return {
                "id": f"{message['id']}-resp",
                "sender": "cto",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "OK",
                "message": "CTO received your message."
            }


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="CTO Daemon")
    parser.add_argument("--poll-interval", type=int, default=60, help="Poll interval (seconds)")
    args = parser.parse_args()

    daemon = CTODaemon("cto", poll_interval=args.poll_interval)
    daemon.start()
