#!/usr/bin/env python3
"""
Maestro ↔ Boring DAO Orchestrator bridge.

Reads PIZZA_REQUEST from inbox, sends PIZZA_STATUS updates, PIZZA_COMPLETED reports.
Integrates with .claude/inbox/ message queue.
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any

DAO_ROOT = Path(__file__).parent.parent.parent / ".claude"
INBOX_DIR = DAO_ROOT / "inbox"

def get_pizza_requests(maestro_id: str = "maestro") -> list:
    """Read all pending PIZZA_REQUEST messages from inbox."""
    requests = []

    if not INBOX_DIR.exists():
        return requests

    for msg_file in INBOX_DIR.glob("*.json"):
        try:
            with open(msg_file, "r") as f:
                msg = json.load(f)

            if (msg.get("type") == "PIZZA_REQUEST" and
                msg.get("receiver") == maestro_id):
                requests.append({
                    "file": msg_file,
                    "request": msg
                })
        except (json.JSONDecodeError, KeyError):
            continue

    return requests

def get_pizza_cancellation(pizza_id: str) -> Optional[dict]:
    """Check if a pizza has been cancelled by governance (CFO, CISO, or CRO veto)."""
    if not INBOX_DIR.exists():
        return None

    for msg_file in INBOX_DIR.glob("*.json"):
        try:
            with open(msg_file, "r") as f:
                msg = json.load(f)

            if (msg.get("type") == "PIZZA_CANCELLED" and
                msg.get("receiver") == "maestro" and
                msg.get("pizza_id") == pizza_id):
                return msg
        except (json.JSONDecodeError, KeyError):
            continue

    return None

def send_pizza_status(pizza_id: str, pizza_name: str, status: str, metrics: Dict[str, Any]) -> bool:
    """Send PIZZA_STATUS update from Maestro back to Boring DAO Orchestrator."""
    try:
        now = datetime.utcnow()
        timestamp = now.isoformat() + "Z"

        pizza_status = {
            "type": "PIZZA_STATUS",
            "timestamp": timestamp,
            "sender": "maestro",
            "receiver": "orchestrator",
            "pizza_id": pizza_id,
            "pizza_name": pizza_name,
            "status": status,
            "phase": metrics.get("phase", "unknown"),
            "progress": metrics.get("progress", {}),
            "active_turtles": metrics.get("active_turtles", []),
            "idle_turtles": metrics.get("idle_turtles", []),
            "metrics": {
                "total_tokens_used": metrics.get("tokens_used", 0),
                "remaining_tokens": metrics.get("remaining_tokens", 0),
                "estimated_tokens_to_complete": metrics.get("estimated_remaining", 0),
                "current_quality_score": metrics.get("quality_score", 0.0),
                "target_quality_score": metrics.get("quality_target", 0.93),
                "elapsed_seconds": metrics.get("elapsed_seconds", 0),
                "estimated_seconds_remaining": metrics.get("estimated_time_remaining", 0)
            },
            "primary_bottleneck": metrics.get("bottleneck", None),
            "recommendations": metrics.get("recommendations", []),
            "alert": metrics.get("alert", None)
        }

        os.makedirs(INBOX_DIR, exist_ok=True)
        filename = f"{timestamp.replace(':', '-')}_maestro_msg_orchestrator_{pizza_name}.json"
        msg_file = INBOX_DIR / filename

        with open(msg_file, "w") as f:
            json.dump(pizza_status, f, indent=2)

        return True
    except Exception as e:
        print(f"✗ Error sending PIZZA_STATUS: {e}")
        return False

def send_pizza_completed(pizza_id: str, pizza_name: str, final_metrics: Dict[str, Any]) -> bool:
    """Send PIZZA_COMPLETED report from Maestro to QA Verifier."""
    try:
        now = datetime.utcnow()
        timestamp = now.isoformat() + "Z"

        pizza_completed = {
            "type": "PIZZA_COMPLETED",
            "timestamp": timestamp,
            "sender": "maestro",
            "receiver": "qa_verifier",
            "pizza_id": pizza_id,
            "pizza_name": pizza_name,
            "status": "delivered",
            "final_metrics": {
                "total_tokens_used": final_metrics.get("tokens_used", 0),
                "total_time_seconds": final_metrics.get("elapsed_seconds", 0),
                "final_quality_score": final_metrics.get("quality_score", 0.0),
                "slices_completed": final_metrics.get("slices_completed", 0),
                "slices_failed": final_metrics.get("slices_failed", 0)
            },
            "deliverables": {
                "git_branch": final_metrics.get("git_branch", ""),
                "git_commit": final_metrics.get("git_commit", ""),
                "files_changed": final_metrics.get("files_changed", 0),
                "tests_added": final_metrics.get("tests_added", 0),
                "coverage_increase": final_metrics.get("coverage_increase", "0%")
            },
            "archive_info": {
                "archive_location": final_metrics.get("archive_path", ""),
                "completeness_pct": final_metrics.get("completeness_pct", 100),
                "reusable_components": final_metrics.get("reusable_components", [])
            },
            "cost_summary": {
                "approved_budget": final_metrics.get("approved_budget", 0),
                "actual_spend": final_metrics.get("tokens_used", 0),
                "under_budget": final_metrics.get("under_budget", 0),
                "cost_efficiency": final_metrics.get("cost_efficiency", 0.0)
            },
            "next_steps": "Move to QA verification (qa_verifier)"
        }

        os.makedirs(INBOX_DIR, exist_ok=True)
        filename = f"{timestamp.replace(':', '-')}_maestro_msg_qa_verifier_{pizza_name}.json"
        msg_file = INBOX_DIR / filename

        with open(msg_file, "w") as f:
            json.dump(pizza_completed, f, indent=2)

        return True
    except Exception as e:
        print(f"✗ Error sending PIZZA_COMPLETED: {e}")
        return False

def send_pizza_alert(pizza_id: str, pizza_name: str, severity: str, category: str, message: str, recipient: str = "cfo") -> bool:
    """Send PIZZA_ALERT for constraint violations."""
    try:
        now = datetime.utcnow()
        timestamp = now.isoformat() + "Z"

        pizza_alert = {
            "type": "PIZZA_ALERT",
            "timestamp": timestamp,
            "sender": "maestro",
            "receiver": recipient,
            "pizza_id": pizza_id,
            "severity": severity,
            "category": category,
            "message": message,
            "recommended_action": f"Review {pizza_name} constraint violation"
        }

        os.makedirs(INBOX_DIR, exist_ok=True)
        filename = f"{timestamp.replace(':', '-')}_maestro_alert_{pizza_name}_{severity}.json"
        msg_file = INBOX_DIR / filename

        with open(msg_file, "w") as f:
            json.dump(pizza_alert, f, indent=2)

        return True
    except Exception as e:
        print(f"✗ Error sending PIZZA_ALERT: {e}")
        return False

if __name__ == "__main__":
    # Test: read pending requests
    reqs = get_pizza_requests()
    print(f"Found {len(reqs)} pending PIZZA_REQUEST(s)")
    for req in reqs:
        print(f"  - {req['request'].get('pizza_name', 'unknown')}")
