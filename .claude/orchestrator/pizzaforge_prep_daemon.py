#!/usr/bin/env python3
"""
PizzaForge Prep Daemon — Ingredient Preparation

Responsibilities:
- Prepare ingredients and toppings
- Manage ingredient inventory
- Track prep time and quality
- Report prep metrics
"""

from agent_daemon_base import AgentDaemon
from typing import Dict, List
import json


class PizzaForgePrep(AgentDaemon):
    """PizzaForge Prep agent running autonomously."""

    def on_startup(self):
        """Initialize Prep daemon."""
        self.log("✅ PizzaForge Prep daemon initialized")
        self.log("   Managing ingredient preparation")

    def discover_work(self) -> List[Dict]:
        """Prep discovers preparation work."""
        work = []
        self.log("🔍 Prep checking ingredient inventory and readiness")
        return work

    def handle_message(self, message: Dict) -> Dict:
        """Handle incoming message."""
        action = message.get("action")
        sender = message.get("sender")
        
        self.log(f"💬 Prep received from {sender}: {action}")

        if action == "prep_status":
            return {
                "id": f"{message['id']}-resp",
                "sender": "pf_prep",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "READY",
                "message": "Ingredients prepared and ready."
            }
        
        return {
            "id": f"{message['id']}-resp",
            "sender": "pf_prep",
            "receiver": sender,
            "type": "RESPONSE",
            "status": "OK",
            "message": "Prep received your message."
        }


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="PizzaForge Prep Daemon")
    parser.add_argument("--poll-interval", type=int, default=60, help="Poll interval (seconds)")
    args = parser.parse_args()

    daemon = PizzaForgePrep("pf_prep", poll_interval=args.poll_interval)
    daemon.start()
