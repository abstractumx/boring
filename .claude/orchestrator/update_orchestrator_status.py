#!/usr/bin/env python3
"""
Update orchestrator_status.json with current daemon and polling cycle metrics.
Called by scheduler.sh every 5 minutes.
"""

import json
import os
import subprocess
from datetime import datetime, timedelta
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
STATUS_FILE = BASE_DIR / "workflow_state" / "orchestrator_status.json"
LOG_FILE = BASE_DIR / "logs" / "orchestrator.log"
INBOX_DIR = BASE_DIR / "inbox"
STATUS_DIR = BASE_DIR / "status"

def check_daemon_running():
    """Check if Orchestrator daemon is loaded in launchctl."""
    try:
        result = subprocess.run(
            ["launchctl", "list"],
            capture_output=True,
            text=True,
            timeout=5
        )
        return "com.boringdao.orchestrator" in result.stdout
    except Exception:
        return False

def count_inbox_messages():
    """Count pending and processed messages."""
    pending = 0
    processed = 0

    if INBOX_DIR.exists():
        for file in INBOX_DIR.glob("*.json"):
            if "processed" in str(file.parent):
                processed += 1
            else:
                pending += 1

    return pending, processed

def count_agent_activity():
    """Count active vs idle agents from status folder."""
    from datetime import timezone
    now = datetime.now(timezone.utc)
    active_agents = []
    responsive_agents = []
    idle_agents = []
    stale_agents = []

    if not STATUS_DIR.exists():
        return 0, 0, 0, 0, []

    # Scan session_end files per agent
    agent_last_seen = {}
    for file in STATUS_DIR.glob("session_end_*.json"):
        try:
            with open(file) as f:
                record = json.load(f)
            agent_name = record.get("agent_name", "unknown")
            timestamp_str = record.get("timestamp")

            if agent_name and agent_name != "unknown" and timestamp_str:
                try:
                    last_seen = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
                    if agent_name not in agent_last_seen or last_seen > agent_last_seen[agent_name]:
                        agent_last_seen[agent_name] = last_seen
                except (ValueError, TypeError):
                    pass
        except (json.JSONDecodeError, KeyError):
            continue

    # Categorize agents
    for agent, last_seen in agent_last_seen.items():
        time_since = now - last_seen
        if time_since < timedelta(hours=1):
            active_agents.append(agent)
            responsive_agents.append(agent)
        elif time_since < timedelta(hours=24):
            responsive_agents.append(agent)
        else:
            stale_agents.append(agent)

    idle = 15 - len(active_agents)

    return len(active_agents), len(responsive_agents), idle, len(stale_agents), stale_agents

def parse_last_run():
    """Parse the last Orchestrator run from the log file."""
    if not LOG_FILE.exists():
        return None, None

    try:
        with open(LOG_FILE) as f:
            lines = f.readlines()

        # Find last scheduler line
        for line in reversed(lines):
            if "scheduler:" in line:
                # Extract timestamp (first token)
                parts = line.split()
                if parts and parts[0].startswith("["):
                    timestamp_str = parts[0].strip("[]")
                    return datetime.fromisoformat(timestamp_str), None
        return None, None
    except Exception:
        return None, None

def calculate_next_cycle():
    """Calculate when the next polling cycle runs."""
    from datetime import timezone
    now = datetime.now(timezone.utc)
    minute = now.minute
    hour = now.hour

    # Next 5-minute cycle (always)
    next_5min = now + timedelta(minutes=5)

    # Next 30-minute cycle
    if minute < 30:
        next_30min = now.replace(minute=30, second=0, microsecond=0)
    else:
        next_30min = (now + timedelta(hours=1)).replace(minute=0, second=0, microsecond=0)

    # Next 17:00 UTC daily report
    if hour < 17:
        next_daily = now.replace(hour=17, minute=0, second=0, microsecond=0)
    else:
        next_daily = (now + timedelta(days=1)).replace(hour=17, minute=0, second=0, microsecond=0)

    return next_5min.isoformat() + "Z", next_30min.isoformat() + "Z", next_daily.isoformat() + "Z"

def update_status():
    """Calculate and write orchestrator status."""
    from datetime import timezone
    now = datetime.now(timezone.utc)
    daemon_running = check_daemon_running()
    pending_msgs, processed_msgs = count_inbox_messages()
    active, responsive, idle, stale, stale_list = count_agent_activity()
    last_run, _ = parse_last_run()
    next_5min, next_30min, next_daily = calculate_next_cycle()

    # Determine health status
    health_status = "HEALTHY"
    issues = []
    recommendations = []

    if stale > 0:
        health_status = "DEGRADED"
        issues.append(f"{stale} agent(s) stale (no activity in 24h)")
        recommendations.append("Ping stale agents or investigate inactivity")

    if not daemon_running:
        health_status = "OFFLINE"
        issues.append("Orchestrator daemon not running")
        recommendations.append("Run: python3 .claude/orchestrator/daemon.py install")

    if pending_msgs > 10:
        health_status = "BUSY"
        recommendations.append(f"{pending_msgs} pending messages — high inbox load")

    output = {
        "schema_version": "1.0",
        "timestamp": now.isoformat() + "Z",
        "orchestrator_status": {
            "daemon_running": daemon_running,
            "daemon_pid": None,
            "last_cycle": last_run.isoformat() + "Z" if last_run else None,
            "next_cycle": next_5min,
            "cycles_completed": processed_msgs,
            "last_error": None
        },
        "polling_cycles": {
            "inbox_polling": {
                "interval_seconds": 300,
                "last_run": last_run.isoformat() + "Z" if last_run else None,
                "next_run": next_5min,
                "messages_processed": processed_msgs,
                "tasks_routed": 0
            },
            "agent_pinging": {
                "interval_seconds": 1800,
                "last_run": last_run.isoformat() + "Z" if last_run and (now - last_run).total_seconds() < 1800 else None,
                "next_run": next_30min,
                "agents_pinged": responsive,
                "unresponsive_agents": stale
            },
            "daily_reporting": {
                "interval": "17:00 UTC",
                "last_run": None,
                "next_run": next_daily,
                "reports_generated": 0
            }
        },
        "inbox_status": {
            "total_messages": pending_msgs + processed_msgs,
            "pending_messages": pending_msgs,
            "processed_messages": processed_msgs,
            "failed_messages": 0
        },
        "agent_monitoring": {
            "total_agents": 15,
            "active_agents": active,
            "responsive_agents": responsive,
            "idle_agents": idle,
            "unresponsive_agents": stale,
            "stale_agents": stale_list
        },
        "directives": {
            "budget_pause_active": False,
            "security_alert_active": False,
            "risk_alert_active": False,
            "enforced_agents": []
        },
        "health": {
            "status": health_status,
            "issues": issues,
            "recommendations": recommendations
        }
    }

    os.makedirs(STATUS_FILE.parent, exist_ok=True)
    with open(STATUS_FILE, 'w') as f:
        json.dump(output, f, indent=2)

    print(f"✓ Orchestrator status: {health_status} | daemon={'ON' if daemon_running else 'OFF'} | "
          f"active={active} idle={idle} stale={stale}")
    return True

if __name__ == "__main__":
    update_status()
