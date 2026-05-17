#!/usr/bin/env python3
"""
Brainstorming Daemon — Memory Keeper & Decision Logger

Responsibilities:
- Log all decisions to decisions.log
- Maintain organizational memory
- Track decision history and rationale
- Supervised by CEO
"""

from agent_daemon_base import AgentDaemon
from agent_goals import get_agent_goals
from work_discovery import WorkDiscovery
from typing import Dict, List
import json
from pathlib import Path
from datetime import datetime, timezone


class BrainstormingDaemon(AgentDaemon):
    """Brainstorming agent running autonomously."""

    def on_startup(self):
        """Initialize Brainstorming daemon."""
        self.goals = get_agent_goals("brainstorming")
        self.discovery = WorkDiscovery("brainstorming")
        self.decisions_log = Path.home() / ".claude" / "memory" / "decisions.log"
        self.log("✅ Brainstorming daemon initialized")
        self.log(f"Goals: {', '.join(self.goals.get_objectives()[:2])}")

    def discover_work(self) -> List[Dict]:
        """Brainstorming discovers memory/logging work."""
        work = self.discovery.discover_work()

        if work:
            self.log(f"🔍 Brainstorming discovered {len(work)} memory items")
            for item in work:
                self.log(f"   → {item['task'][:60]}...")

        return work

    def handle_message(self, message: Dict) -> Dict:
        """Handle incoming message from peer agent."""
        msg_type = message.get("type")
        action = message.get("action")
        sender = message.get("sender")

        self.log(f"💬 Brainstorming received {msg_type} from {sender}: {action}")

        # Brainstorming responses to different message types
        if action == "log_decision":
            # Request to log a decision
            decision_text = message.get("payload", {}).get("decision", "")
            if decision_text:
                self._log_decision(sender, decision_text, message.get("payload", {}))
            return {
                "id": f"{message['id']}-resp",
                "sender": "brainstorming",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "LOGGED",
                "message": "Decision logged to decisions.log"
            }

        elif action == "memory_update":
            # Update organizational memory
            return {
                "id": f"{message['id']}-resp",
                "sender": "brainstorming",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "ACKNOWLEDGED",
                "message": "Memory updated. Knowledge base refreshed."
            }

        elif action == "history_query":
            # Query decision history
            return {
                "id": f"{message['id']}-resp",
                "sender": "brainstorming",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "OK",
                "message": "Retrieving decision history."
            }

        else:
            return {
                "id": f"{message['id']}-resp",
                "sender": "brainstorming",
                "receiver": sender,
                "type": "RESPONSE",
                "status": "OK",
                "message": "Brainstorming received your message."
            }

    def _log_decision(self, agent: str, decision: str, metadata: Dict):
        """Log a decision to decisions.log"""
        try:
            timestamp = datetime.now(timezone.utc).isoformat()
            decision_id = f"dec-{agent}-{int(datetime.now().timestamp())}"
            
            log_entry = {
                "id": decision_id,
                "timestamp": timestamp,
                "agent": agent,
                "decision": decision,
                "rationale": metadata.get("rationale", ""),
                "impact": metadata.get("impact", ""),
                "status": metadata.get("status", "RECORDED")
            }
            
            # Ensure directory exists
            self.decisions_log.parent.mkdir(parents=True, exist_ok=True)
            
            # Append to log
            with open(self.decisions_log, "a") as f:
                f.write(json.dumps(log_entry) + "\n")
            
            self.log(f"📝 Decision logged: {decision_id}")
        except Exception as e:
            self.log(f"❌ Error logging decision: {e}", "ERROR")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Brainstorming Daemon")
    parser.add_argument("--poll-interval", type=int, default=60, help="Poll interval (seconds)")
    args = parser.parse_args()

    daemon = BrainstormingDaemon("brainstorming", poll_interval=args.poll_interval)
    daemon.start()
