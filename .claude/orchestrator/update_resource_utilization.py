#!/usr/bin/env python3
"""
Update resource_utilization.json based on actual agent activity from status folder.
Called by Orchestrator every 5 minutes.
"""

import json
import os
from datetime import datetime, timedelta
from pathlib import Path
from collections import defaultdict

BASE_DIR = Path(__file__).parent.parent
STATUS_DIR = BASE_DIR / "status"
UTILIZATION_FILE = BASE_DIR / "workflow_state" / "resource_utilization.json"

# All 16 core agents
ALL_AGENTS = [
    "ceo", "cto", "cfo", "ciso", "cio", "coo", "cro", "legal",  # C-Level
    "orchestrator", "pm", "marketing", "brainstorming", "lead_dev", "qa", "qa_verifier",  # Operational
    "workflow_economist"
]

def get_agent_activity():
    """
    Scan .claude/status/ for session_end_*.json files.
    Return dict: { agent_name: last_activity_timestamp }
    """
    activity = {}

    if not STATUS_DIR.exists():
        return activity

    for file in STATUS_DIR.glob("session_end_*.json"):
        try:
            with open(file) as f:
                record = json.load(f)
            agent_name = record.get("agent_name", "unknown")
            timestamp_str = record.get("timestamp")

            if agent_name and agent_name != "unknown" and timestamp_str:
                # Keep only the most recent activity per agent
                if agent_name not in activity or timestamp_str > activity[agent_name]:
                    activity[agent_name] = timestamp_str
        except (json.JSONDecodeError, KeyError):
            continue

    return activity

def calculate_utilization():
    """
    Calculate utilization for each agent based on last activity.
    Activity within 1 hour = "active"
    Activity within 24 hours = "recent"
    No activity in 24+ hours = "idle"
    """
    activity = get_agent_activity()
    now = datetime.utcnow()

    agents_data = []

    for agent_name in ALL_AGENTS:
        last_activity_str = activity.get(agent_name)

        if not last_activity_str:
            # No recorded activity
            agent_data = {
                "agent_name": agent_name.title(),
                "utilization_pct": 0,
                "status": "idle",
                "last_activity": None,
                "current_task": None,
                "capacity_note": "No recent activity"
            }
        else:
            try:
                last_activity = datetime.fromisoformat(last_activity_str.replace('Z', '+00:00'))
                time_since = now - last_activity

                # Determine status based on recency
                if time_since < timedelta(hours=1):
                    status = "active"
                    utilization = 75
                    note = "Recently active"
                elif time_since < timedelta(hours=4):
                    status = "recent"
                    utilization = 30
                    note = "Recently active (>1hr ago)"
                else:
                    status = "idle"
                    utilization = 0
                    note = f"Idle for {time_since.total_seconds()/3600:.1f} hours"

                agent_data = {
                    "agent_name": agent_name.title(),
                    "utilization_pct": utilization,
                    "status": status,
                    "last_activity": last_activity_str,
                    "current_task": None,
                    "capacity_note": note
                }
            except (ValueError, TypeError):
                agent_data = {
                    "agent_name": agent_name.title(),
                    "utilization_pct": 0,
                    "status": "idle",
                    "last_activity": last_activity_str,
                    "current_task": None,
                    "capacity_note": "Invalid timestamp"
                }

        agents_data.append(agent_data)

    # Calculate summary
    active_count = sum(1 for a in agents_data if a["status"] == "active")
    idle_count = sum(1 for a in agents_data if a["status"] == "idle")
    total_util = sum(a["utilization_pct"] for a in agents_data)
    avg_util = total_util // len(agents_data) if agents_data else 0

    # Build output
    output = {
        "schema_version": "1.0",
        "timestamp": now.isoformat() + "Z",
        "cycle_id": f"CYCLE-{now.strftime('%Y%m%d%H%M')}",
        "summary": {
            "total_agents": len(ALL_AGENTS),
            "average_utilization_pct": avg_util,
            "active_agents": active_count,
            "idle_agents": idle_count,
            "at_capacity_agents": 0,
            "status": "HEALTHY" if avg_util < 80 else "ELEVATED",
            "notes": f"Real-time: {active_count} active, {idle_count} idle. Updated by Orchestrator."
        },
        "agents": agents_data,
        "wait_to_work_ratio": 0.0,
        "wait_to_work_target": 0.10,
        "wait_to_work_hard_limit": 0.20,
        "recommendations": []
    }

    # Add recommendations if needed
    if active_count == 0:
        output["recommendations"].append("No agents active. System idle.")

    return output

def update_file():
    """Write the calculated utilization to file."""
    try:
        data = calculate_utilization()
        os.makedirs(UTILIZATION_FILE.parent, exist_ok=True)
        with open(UTILIZATION_FILE, 'w') as f:
            json.dump(data, f, indent=2)
        print(f"✓ Updated {UTILIZATION_FILE}: {data['summary']['active_agents']} active, {data['summary']['idle_agents']} idle")
        return True
    except Exception as e:
        print(f"✗ Error updating resource utilization: {e}", file=__import__('sys').stderr)
        return False

if __name__ == "__main__":
    update_file()
