#!/usr/bin/env python3
"""
CRO Risk Enforcement Agent.

Monitors PIZZA_STATUS messages and enforces SLA/risk constraints.
Can send PIZZA_ALERT (warning) or PIZZA_CANCELLED (veto).
"""

import json
import os
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
INBOX_DIR = BASE_DIR / "inbox"

def read_pizza_status_messages():
    """Read all PIZZA_STATUS messages from Maestro."""
    statuses = []

    if not INBOX_DIR.exists():
        return statuses

    for msg_file in INBOX_DIR.glob("*.json"):
        try:
            with open(msg_file, "r") as f:
                msg = json.load(f)

            if (msg.get("type") == "PIZZA_STATUS" and
                msg.get("sender") == "maestro"):
                statuses.append({
                    "file": msg_file,
                    "message": msg
                })
        except (json.JSONDecodeError, KeyError):
            continue

    return statuses

def check_sla_breach(pizza_status: dict, sla_constraints: dict = None) -> tuple:
    """
    Check if pizza violates SLA/risk constraints.

    Returns: (is_violation, severity, message)
      severity: "warning" (approaching limit), "critical" (exceeded), "none"
    """
    if sla_constraints is None:
        sla_constraints = {}

    max_time = sla_constraints.get("max_time_seconds", 7200)
    max_retries = sla_constraints.get("max_retries", 3)
    quality_threshold = sla_constraints.get("quality_threshold", 0.80)

    # Check elapsed time
    elapsed = pizza_status.get("metrics", {}).get("elapsed_seconds", 0)
    if elapsed > max_time:
        return (True, "critical", f"SLA exceeded: {elapsed}s > {max_time}s max_time")
    elif elapsed > max_time * 0.85:
        return (True, "warning", f"SLA approaching: {elapsed}s / {max_time}s ({elapsed/max_time*100:.0f}%)")

    # Check quality against target
    current_quality = pizza_status.get("metrics", {}).get("current_quality_score", 1.0)
    target_quality = pizza_status.get("metrics", {}).get("target_quality_score", 0.93)
    if current_quality < quality_threshold:
        return (True, "critical", f"Quality SLA breach: {current_quality:.2f} < {quality_threshold:.2f} threshold")

    # Check if dev loop is stuck (no progress for too long)
    progress = pizza_status.get("progress", {})
    slices_in_progress = progress.get("slices_in_progress", 0)
    slices_completed = progress.get("slices_completed", 0)
    if slices_in_progress > 0 and slices_completed == 0 and elapsed > max_time * 0.5:
        return (True, "warning", f"Slow progress: {slices_in_progress} slices in progress, {elapsed}s elapsed (50% of SLA)")

    # Check for repeated failures (risk of infinite loop)
    slice_results = pizza_status.get("slice_results", [])
    failed_slices = [r for r in slice_results if not r.get("success", False)]
    if len(failed_slices) > max_retries:
        return (True, "critical", f"Excessive failures: {len(failed_slices)} failures > {max_retries} max_retries")

    return (False, "none", "SLA OK")

def send_sla_alert(pizza_id: str, pizza_name: str, severity: str, message: str):
    """Send PIZZA_ALERT to CRO with SLA warning."""
    try:
        now = datetime.utcnow()
        timestamp = now.isoformat() + "Z"

        alert = {
            "type": "PIZZA_ALERT",
            "timestamp": timestamp,
            "sender": "cro_enforcement",
            "receiver": "cro",
            "pizza_id": pizza_id,
            "severity": severity,
            "category": "sla_risk",
            "message": message,
            "recommended_action": "Monitor progress or cancel pizza to prevent SLA breach"
        }

        os.makedirs(INBOX_DIR, exist_ok=True)
        filename = f"{timestamp.replace(':', '-')}_cro_alert_{pizza_name}_{severity}.json"
        msg_file = INBOX_DIR / filename

        with open(msg_file, "w") as f:
            json.dump(alert, f, indent=2)

        return True
    except Exception as e:
        print(f"✗ Error sending SLA alert: {e}")
        return False

def send_pizza_cancelled(pizza_id: str, pizza_name: str, reason: str):
    """Send PIZZA_CANCELLED directive to Maestro (risk veto)."""
    try:
        now = datetime.utcnow()
        timestamp = now.isoformat() + "Z"

        cancellation = {
            "type": "PIZZA_CANCELLED",
            "timestamp": timestamp,
            "sender": "cro",
            "receiver": "maestro",
            "pizza_id": pizza_id,
            "pizza_name": pizza_name,
            "reason": "sla_breach",
            "detail": f"CRO veto: {reason}",
            "instructions": "Halt all turtles immediately. Archive in-progress work. Clean up branches."
        }

        os.makedirs(INBOX_DIR, exist_ok=True)
        filename = f"{timestamp.replace(':', '-')}_cro_veto_{pizza_name}.json"
        msg_file = INBOX_DIR / filename

        with open(msg_file, "w") as f:
            json.dump(cancellation, f, indent=2)

        print(f"✓ CRO VETO: Cancelled {pizza_name} — {reason}")
        return True
    except Exception as e:
        print(f"✗ Error sending SLA veto: {e}")
        return False

def enforce_sla(sla_constraints: dict = None):
    """
    Monitor all PIZZA_STATUS messages and enforce SLA/risk constraints.

    sla_constraints: dict with SLA policy (default: standard SLAs)
    """
    if sla_constraints is None:
        sla_constraints = {
            "max_time_seconds": 7200,
            "max_retries": 3,
            "quality_threshold": 0.80,
        }

    statuses = read_pizza_status_messages()

    if not statuses:
        print("No PIZZA_STATUS messages to review")
        return

    for status_msg in statuses:
        pizza_status = status_msg["message"]
        pizza_id = pizza_status.get("pizza_id", "unknown")
        pizza_name = pizza_status.get("pizza_name", "unknown")

        is_violation, severity, message = check_sla_breach(pizza_status, sla_constraints)

        if is_violation:
            print(f"⏱️  SLA/Risk violation detected: {pizza_name}")
            print(f"   {message}")

            if severity == "critical":
                # VETO: Cancel the pizza
                send_pizza_cancelled(
                    pizza_id, pizza_name,
                    f"SLA constraint violated: {message}"
                )
            else:
                # WARNING: Send alert to CRO
                send_sla_alert(pizza_id, pizza_name, severity, message)
        else:
            print(f"✓ SLA OK: {pizza_name}")

if __name__ == "__main__":
    sla_policy = {
        "max_time_seconds": 7200,
        "max_retries": 3,
        "quality_threshold": 0.80,
    }
    enforce_sla(sla_policy)
