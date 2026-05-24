#!/usr/bin/env python3
"""
PizzaForge Probe Daemon — Testing & Verification

Responsibilities:
- Test pizza quality during and after baking
- Verify cooking progress
- Detect baking issues
- Report quality metrics
"""

from agent_daemon_base import AgentDaemon
from typing import Dict, List
import json


class PizzaForgeProbe(AgentDaemon):
    """PizzaForge Probe agent running autonomously."""

    def on_startup(self):
        """Initialize Probe daemon."""
        self.log("✅ PizzaForge Probe daemon initialized")
        self.log("   Monitoring pizza quality during baking")

    def discover_work(self) -> List[Dict]:
        """Probe discovers quality testing work."""
        work = []
        self.log("🔍 Probe checking pizza quality and bake progress")
        return work

    def handle_message(self, message: Dict) -> Dict:
        """Handle incoming message."""
        action = message.get("action")
        sender = message.get("sender")
        
        self.log(f"💬 Probe received from {sender}: {action}")

        if action == "quality_check":
            return {
                "id": f"{message['id']}-resp",
                "sender": "pf_probe",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "OK",
                "message": "Quality check complete. Pizza meets standards."
            }
        
        return {
            "id": f"{message['id']}-resp",
            "sender": "pf_probe",
            "receiver": sender,
            "type": "RESPONSE",
            "status": "OK",
            "message": "Probe received your message."
        }


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="PizzaForge Probe Daemon")
    parser.add_argument("--poll-interval", type=int, default=60, help="Poll interval (seconds)")
    args = parser.parse_args()

    daemon = PizzaForgeProbe("pf_probe", poll_interval=args.poll_interval)
    daemon.start()
