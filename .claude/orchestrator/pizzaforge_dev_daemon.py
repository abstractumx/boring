#!/usr/bin/env python3
"""
PizzaForge Dev Daemon — Development & Debugging

Responsibilities:
- Test new recipes and processes
- Debug kitchen issues
- Develop improvements
- Report dev metrics
"""

from agent_daemon_base import AgentDaemon
from typing import Dict, List
import json


class PizzaForgeDev(AgentDaemon):
    """PizzaForge Dev agent running autonomously."""

    def on_startup(self):
        """Initialize Dev daemon."""
        self.log("✅ PizzaForge Dev daemon initialized")
        self.log("   Testing recipes and kitchen improvements")

    def discover_work(self) -> List[Dict]:
        """Dev discovers development work."""
        work = []
        self.log("🔍 Dev checking for recipe improvements and bug fixes")
        return work

    def handle_message(self, message: Dict) -> Dict:
        """Handle incoming message."""
        action = message.get("action")
        sender = message.get("sender")
        
        self.log(f"💬 Dev received from {sender}: {action}")

        if action == "test_recipe":
            return {
                "id": f"{message['id']}-resp",
                "sender": "pf_dev",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "TESTING",
                "message": "Recipe test in progress."
            }
        
        return {
            "id": f"{message['id']}-resp",
            "sender": "pf_dev",
            "receiver": sender,
            "type": "RESPONSE",
            "status": "OK",
            "message": "Dev received your message."
        }


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="PizzaForge Dev Daemon")
    parser.add_argument("--poll-interval", type=int, default=60, help="Poll interval (seconds)")
    args = parser.parse_args()

    daemon = PizzaForgeDev("pf_dev", poll_interval=args.poll_interval)
    daemon.start()
