#!/usr/bin/env python3
"""
Agent Launcher — Start/stop all autonomous agent daemons.

Usage:
    python agent_launcher.py start      # Start all agents
    python agent_launcher.py stop       # Stop all agents
    python agent_launcher.py status     # Show status of all agents
    python agent_launcher.py restart    # Restart all agents
"""

import subprocess
import os
import time
import sys
import json
from pathlib import Path
from datetime import datetime, timezone

ORCHESTRATOR_DIR = Path(__file__).resolve().parent

# All agents (Boring DAO + PizzaForge)
AGENTS = [
    # BORING DAO - Executive Council (5)
    "ceo", "cto", "cfo", "ciso", "cro",
    # BORING DAO - Executive Operations (2)
    "coo", "cio",
    # BORING DAO - Operational (5)
    "pm", "qa", "marketing", "brainstorming", "developers",
    # PIZZAFORGE - Kitchen Agents (6)
    "pizzaforge_clock", "pizzaforge_crust", "pizzaforge_prep",
    "pizzaforge_probe", "pizzaforge_maestro", "pizzaforge_dev"
]

STATUS_DIR = Path.home() / ".claude_agents"
STATUS_DIR.mkdir(exist_ok=True)


def log(msg: str):
    """Log with timestamp."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] {msg}")


def start_agents(poll_interval: int = 60):
    """Start all agent daemons."""
    log(f"🚀 Starting {len(AGENTS)} agents with {poll_interval}s poll interval...")

    pids = {}
    for agent in AGENTS:
        daemon_file = ORCHESTRATOR_DIR / f"{agent}_daemon.py"
        if not daemon_file.exists():
            log(f"⚠️  {agent.upper()} daemon not found at {daemon_file}")
            continue

        try:
            log(f"  📍 Starting {agent.upper()} daemon...")
            proc = subprocess.Popen(
                [sys.executable, str(daemon_file), "--poll-interval", str(poll_interval)],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                cwd=str(ORCHESTRATOR_DIR)
            )
            pids[agent] = proc.pid
            log(f"  ✅ {agent.upper()} daemon started (PID: {proc.pid})")
            time.sleep(0.2)
        except Exception as e:
            log(f"  ❌ Error starting {agent.upper()}: {e}")

    # Save PIDs for later retrieval
    pids_file = STATUS_DIR / "agent_pids.json"
    with open(pids_file, "w") as f:
        json.dump(pids, f, indent=2)

    log(f"✅ All {len(pids)} agents started")
    log(f"📋 PIDs saved to {pids_file}")
    return pids


def stop_agents():
    """Stop all running agent daemons."""
    pids_file = STATUS_DIR / "agent_pids.json"

    if not pids_file.exists():
        log("⚠️  No agent PIDs found. Agents may not be running.")
        return

    try:
        with open(pids_file) as f:
            pids = json.load(f)
    except Exception as e:
        log(f"❌ Error reading PIDs: {e}")
        return

    log(f"🛑 Stopping {len(pids)} agents...")

    for agent, pid in pids.items():
        try:
            os.kill(pid, 15)  # SIGTERM
            log(f"  ✅ {agent.upper()} daemon stopped (PID: {pid})")
            time.sleep(0.1)
        except ProcessLookupError:
            log(f"  ⚠️  {agent.upper()} daemon not running (PID: {pid})")
        except Exception as e:
            log(f"  ❌ Error stopping {agent.upper()}: {e}")

    # Clear PIDs
    pids_file.unlink()
    log("✅ All agents stopped")


def status_agents():
    """Show status of all agent daemons."""
    pids_file = STATUS_DIR / "agent_pids.json"

    log("📊 Agent Daemon Status")
    log("=" * 70)

    if not pids_file.exists():
        log("No agents running")
        return

    try:
        with open(pids_file) as f:
            pids = json.load(f)
    except Exception as e:
        log(f"Error reading PIDs: {e}")
        return

    # Group agents by category
    boring_council = ["ceo", "cto", "cfo", "ciso", "cro"]
    boring_ops = ["coo", "cio"]
    boring_operational = ["pm", "qa", "marketing", "brainstorming", "developers"]
    pizzaforge = ["pizzaforge_clock", "pizzaforge_crust", "pizzaforge_prep",
                  "pizzaforge_probe", "pizzaforge_maestro", "pizzaforge_dev"]

    log("\n🏛️  BORING DAO - EXECUTIVE COUNCIL (5)")
    for agent in boring_council:
        if agent in pids:
            pid = pids[agent]
            log(f"  ✅ {agent.upper():<10} (PID: {pid})")
        else:
            log(f"  ⬜ {agent.upper():<10} - NOT STARTED")

    log("\n🏢 BORING DAO - EXECUTIVE OPERATIONS (2)")
    for agent in boring_ops:
        if agent in pids:
            pid = pids[agent]
            log(f"  ✅ {agent.upper():<10} (PID: {pid})")
        else:
            log(f"  ⬜ {agent.upper():<10} - NOT STARTED")

    log("\n⚙️  BORING DAO - OPERATIONAL AGENTS (5)")
    for agent in boring_operational:
        if agent in pids:
            pid = pids[agent]
            log(f"  ✅ {agent.upper():<15} (PID: {pid})")
        else:
            log(f"  ⬜ {agent.upper():<15} - NOT STARTED")

    log("\n🍕 PIZZAFORGE - KITCHEN AGENTS (6)")
    for agent in pizzaforge:
        if agent in pids:
            pid = pids[agent]
            display_name = agent.replace("pizzaforge_", "").upper()
            log(f"  ✅ {display_name:<15} (PID: {pid})")
        else:
            display_name = agent.replace("pizzaforge_", "").upper()
            log(f"  ⬜ {display_name:<15} - NOT STARTED")

    log("=" * 70)
    log(f"Total: {len(pids)}/18 agents running")
    log(f"Timestamp: {datetime.now(timezone.utc).isoformat()}")


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print("Usage: python agent_launcher.py [start|stop|status|restart]")
        print("  start   - Start all agent daemons (12 Boring DAO + 6 PizzaForge)")
        print("  stop    - Stop all agent daemons")
        print("  status  - Show status of all agents")
        print("  restart - Restart all agents")
        sys.exit(1)

    command = sys.argv[1].lower()

    if command == "start":
        poll_interval = int(sys.argv[2]) if len(sys.argv) > 2 else 60
        start_agents(poll_interval)
    elif command == "stop":
        stop_agents()
    elif command == "status":
        status_agents()
    elif command == "restart":
        stop_agents()
        time.sleep(2)
        start_agents()
    else:
        print(f"Unknown command: {command}")
        sys.exit(1)


if __name__ == "__main__":
    main()
