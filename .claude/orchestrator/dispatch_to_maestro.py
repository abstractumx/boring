#!/usr/bin/env python3
"""
Dispatch tasks to Maestro via .claude/inbox/ message bridge.

Called by Boring DAO Orchestrator when CEO approves a feature request.
Scans pending requests, prepares PIZZA_REQUEST message, sends to Maestro.
"""

import json
import os
import subprocess
from datetime import datetime, timedelta
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
INBOX_DIR = BASE_DIR / "inbox"
ALERTS_DIR = BASE_DIR / "alerts"

def read_pending_requests():
    """Read all pending requests from .claude/inbox/ that target Maestro."""
    pending = []

    if not INBOX_DIR.exists():
        return pending

    for msg_file in INBOX_DIR.glob("*.json"):
        try:
            with open(msg_file, "r") as f:
                msg = json.load(f)

            # Look for CEO/CTO requests to Maestro
            if (msg.get("receiver") == "maestro" and
                msg.get("type") == "TASK_REQUEST" and
                msg.get("sender") in ["ceo", "cto"]):
                pending.append({
                    "file": msg_file,
                    "message": msg
                })
        except (json.JSONDecodeError, KeyError):
            continue

    return pending

def prepare_pizza_request(task_request: dict) -> dict:
    """Convert TASK_REQUEST to PIZZA_REQUEST for Maestro."""
    now = datetime.utcnow()
    deadline = now + timedelta(hours=24)  # Default 24-hour deadline

    pizza_request = {
        "type": "PIZZA_REQUEST",
        "timestamp": now.isoformat() + "Z",
        "sender": task_request.get("sender", "ceo"),
        "receiver": "maestro",
        "pizza_name": task_request.get("title", "task").lower().replace(" ", "-"),
        "pizza_id": f"pizza-{now.strftime('%Y-%m-%d-%H%M%S')}",
        "project_objective": task_request.get("objective", task_request.get("title", "")),
        "task_scope": task_request.get("description", ""),
        "deadline": task_request.get("deadline", deadline.isoformat() + "Z"),
        "budget": {
            "ingredient_budget": task_request.get("estimated_tokens", 50000),
            "max_bake_time": task_request.get("time_limit_seconds", 7200),
            "quality_target": task_request.get("quality_target", 0.93)
        },
        "constraints": {
            "cfo_approved": task_request.get("cfo_approved", False),
            "ciso_approved": task_request.get("ciso_approved", False),
            "cro_approved": task_request.get("cro_approved", False),
            "approved_tokens": task_request.get("approved_tokens", 0),
            "security_requirements": task_request.get("security_requirements", []),
            "risk_level": task_request.get("risk_level", "medium")
        },
        "recycled_resources": task_request.get("recycled_resources", [])
    }

    return pizza_request

def send_pizza_request(pizza_request: dict) -> bool:
    """Write PIZZA_REQUEST to inbox for Maestro."""
    try:
        timestamp = pizza_request.get("timestamp", datetime.utcnow().isoformat() + "Z")
        sender = pizza_request.get("sender", "orchestrator")
        pizza_name = pizza_request.get("pizza_name", "task")

        filename = f"{timestamp.replace(':', '-')}_orchestrator_msg_maestro_{pizza_name}.json"
        msg_file = INBOX_DIR / filename

        os.makedirs(INBOX_DIR, exist_ok=True)
        with open(msg_file, "w") as f:
            json.dump(pizza_request, f, indent=2)

        print(f"✓ Dispatched PIZZA_REQUEST: {pizza_request['pizza_name']} ({pizza_request['pizza_id']})")
        return True
    except Exception as e:
        print(f"✗ Error sending PIZZA_REQUEST: {e}")
        return False

def dispatch_all():
    """Check for pending requests and dispatch to Maestro."""
    pending = read_pending_requests()

    if not pending:
        print("No pending requests for Maestro")
        return 0

    dispatched = 0
    for req in pending:
        print(f"Processing request: {req['message'].get('title', 'unknown')}")

        pizza_req = prepare_pizza_request(req["message"])
        if send_pizza_request(pizza_req):
            dispatched += 1
            # Optionally: move processed file to .processed subfolder
            # req["file"].rename(INBOX_DIR / "processed" / req["file"].name)

    return dispatched

if __name__ == "__main__":
    count = dispatch_all()
    print(f"Dispatched {count} task(s) to Maestro")
