#!/usr/bin/env python3
"""
Base Agent Daemon — Foundation for all autonomous agents.

Each agent (CEO, CTO, CFO, CISO, CRO) runs as a daemon that:
1. Continuously monitors its inbox
2. Identifies work to do (work discovery)
3. Communicates directly with peers
4. Executes tasks autonomously
5. Reports status

Usage:
    python agent_daemon_base.py --agent=ceo --poll-interval=60
"""

import json
import time
import os
import sys
from pathlib import Path
from datetime import datetime, timezone
from typing import Dict, Optional, List
from abc import ABC, abstractmethod

try:
    from anthropic import Anthropic
except ImportError:
    print("❌ Anthropic SDK not installed")
    sys.exit(1)

# Setup paths
REPO_ROOT = Path(__file__).resolve().parent.parent
AGENTS_DIR = REPO_ROOT / "agents"
AGENT_COMMS_DIR = REPO_ROOT / "agent_comms"
STATUS_DIR = REPO_ROOT / "status"
LOGS_DIR = REPO_ROOT / "logs"

AGENT_COMMS_DIR.mkdir(exist_ok=True)
STATUS_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)


class AgentDaemon(ABC):
    """Base class for autonomous agent daemons."""

    def __init__(self, agent_id: str, poll_interval: int = 60):
        """
        Initialize daemon.

        Args:
            agent_id: 'ceo', 'cto', 'cfo', 'ciso', 'cro', etc.
            poll_interval: Seconds between inbox checks
        """
        self.agent_id = agent_id
        self.poll_interval = poll_interval
        self.client = Anthropic()
        self.log_file = LOGS_DIR / f"agent_{agent_id}.log"
        self.status_file = STATUS_DIR / f"{agent_id}_status.json"
        self.running = True

    def log(self, message: str, level: str = "INFO"):
        """Log message to file and stdout."""
        timestamp = datetime.now(timezone.utc).isoformat()
        log_line = f"[{timestamp}] [{level}] {message}"
        print(log_line)
        with open(self.log_file, "a") as f:
            f.write(log_line + "\n")

    def update_status(self, status: str, work: str = "", activity: str = ""):
        """Update agent status file for dashboard."""
        try:
            status_data = {
                "agent": self.agent_id,
                "status": status,
                "current_work": work,
                "activity": activity,
                "timestamp": datetime.now(timezone.utc).isoformat() + "Z",
                "poll_interval": self.poll_interval
            }
            with open(self.status_file, "w") as f:
                json.dump(status_data, f, indent=2)
        except Exception as e:
            self.log(f"Error updating status: {e}", "WARN")

    def send_message(self, receiver: str, msg_type: str, action: str, payload: Dict = None) -> str:
        """Send message to another agent (direct communication)."""
        try:
            msg_id = f"msg-{self.agent_id}-to-{receiver}-{int(time.time() * 1000)}"
            message = {
                "id": msg_id,
                "sender": self.agent_id,
                "receiver": receiver,
                "type": msg_type,
                "action": action,
                "timestamp": datetime.now(timezone.utc).isoformat() + "Z",
                "payload": payload or {}
            }

            # Write message
            msg_file = AGENT_COMMS_DIR / f"{msg_id}.json"
            with open(msg_file, "w") as f:
                json.dump(message, f, indent=2)

            self.log(f"Sent {msg_type} to {receiver}: {action}")
            return msg_id
        except Exception as e:
            self.log(f"Error sending message: {e}", "ERROR")
            return ""

    def wait_for_response(self, msg_id: str, timeout_sec: int = 30) -> Optional[Dict]:
        """Wait for response from another agent."""
        response_file = AGENT_COMMS_DIR / f"{msg_id}-resp.json"
        start_time = time.time()

        while time.time() - start_time < timeout_sec:
            if response_file.exists():
                try:
                    with open(response_file) as f:
                        return json.load(f)
                except Exception:
                    pass
            time.sleep(1)

        self.log(f"No response to {msg_id} after {timeout_sec}s", "WARN")
        return None

    @abstractmethod
    def on_startup(self):
        """Called when daemon starts. Override to customize."""
        pass

    @abstractmethod
    def discover_work(self) -> List[Dict]:
        """Discover work this agent should do. Return list of task objects."""
        pass

    @abstractmethod
    def handle_message(self, message: Dict) -> Dict:
        """Handle incoming message from another agent. Return response."""
        pass

    def run_loop(self):
        """Main daemon loop."""
        self.log(f"🤖 {self.agent_id.upper()} daemon starting (poll every {self.poll_interval}s)")
        self.update_status("RUNNING", "Initializing...", "Starting up")

        try:
            self.on_startup()
            self.log(f"✅ {self.agent_id.upper()} ready")
            self.update_status("READY", "", "Waiting for work")
        except Exception as e:
            self.log(f"❌ Startup error: {e}", "ERROR")
            self.update_status("ERROR", "", f"Startup failed: {e}")
            return

        cycle = 0
        while self.running:
            try:
                cycle += 1
                self.update_status("POLLING", "", f"Cycle {cycle}")

                # 1. Discover work
                work_items = self.discover_work()
                if work_items:
                    self.log(f"📋 Found {len(work_items)} work items to do")
                    self.update_status("WORKING", f"{len(work_items)} tasks", "Executing work")

                    for work in work_items:
                        self.log(f"  → Executing: {work.get('task', '?')}")
                        # Agents override this to actually execute

                # 2. Check for incoming messages
                incoming = list(AGENT_COMMS_DIR.glob(f"msg-*-to-{self.agent_id}-*.json"))
                if incoming:
                    self.log(f"💬 Found {len(incoming)} incoming messages")
                    for msg_file in incoming:
                        try:
                            with open(msg_file) as f:
                                message = json.load(f)

                            # Handle message
                            response = self.handle_message(message)

                            # Send response
                            if response:
                                resp_file = AGENT_COMMS_DIR / f"{message['id']}-resp.json"
                                with open(resp_file, "w") as f:
                                    json.dump(response, f, indent=2)
                                self.log(f"✅ Responded to {message['id']}")
                        except Exception as e:
                            self.log(f"Error processing message: {e}", "ERROR")

                self.update_status("IDLE", "", f"Waiting (cycle {cycle})")
                time.sleep(self.poll_interval)

            except KeyboardInterrupt:
                self.log("🛑 Received interrupt signal")
                self.running = False
                self.update_status("STOPPED", "", "Interrupted")
            except Exception as e:
                self.log(f"❌ Error in main loop: {e}", "ERROR")
                self.update_status("ERROR", "", str(e))
                time.sleep(5)  # Wait before retrying

    def start(self):
        """Start the daemon."""
        self.run_loop()


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Agent Daemon Base")
    parser.add_argument("--agent", required=True, help="Agent ID (ceo, cto, cfo, etc)")
    parser.add_argument("--poll-interval", type=int, default=60, help="Poll interval in seconds")
    args = parser.parse_args()

    # This is just the base class. Subclasses implement on_startup, discover_work, handle_message.
    print("❌ Use agent-specific daemon (e.g., ceo_daemon.py), not base class directly")
    sys.exit(1)
