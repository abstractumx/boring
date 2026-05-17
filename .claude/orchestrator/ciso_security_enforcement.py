#!/usr/bin/env python3
"""
CISO Security Enforcement Agent.

Monitors PIZZA_STATUS messages and enforces security constraints.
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

def check_security_violation(pizza_status: dict, security_requirements: dict = None) -> tuple:
    """
    Check if pizza violates security constraints.

    Returns: (is_violation, severity, message)
      severity: "warning" (policy mismatch), "critical" (approved_by missing), "none"
    """
    if security_requirements is None:
        security_requirements = {}

    # Check if maestro was approved by CISO before proceeding
    approvals = pizza_status.get("approvals", {})
    ciso_approved = approvals.get("ciso", False)

    # Check for sensitive file changes in violation
    slice_results = pizza_status.get("slice_results", [])
    sensitive_patterns = ["secrets", "credentials", "private_key", "token", "password"]
    files_changed = []
    for result in slice_results:
        files_changed.extend(result.get("files_changed", []))

    suspicious_changes = [f for f in files_changed if any(p in f.lower() for p in sensitive_patterns)]

    # Decision logic
    if not ciso_approved and pizza_status.get("status") == "baking":
        return (True, "critical", "CISO approval missing for bake execution")
    elif suspicious_changes and not security_requirements.get("allow_sensitive_changes", False):
        return (True, "warning", f"Sensitive files modified without explicit security review: {', '.join(suspicious_changes[:3])}")
    elif pizza_status.get("phase") == "dev_loop" and not pizza_status.get("security_checklist_passed", False):
        return (True, "warning", "Security checklist not yet passed during dev loop")

    return (False, "none", "Security OK")

def send_security_alert(pizza_id: str, pizza_name: str, severity: str, message: str):
    """Send PIZZA_ALERT to CISO with security warning."""
    try:
        now = datetime.utcnow()
        timestamp = now.isoformat() + "Z"

        alert = {
            "type": "PIZZA_ALERT",
            "timestamp": timestamp,
            "sender": "ciso_enforcement",
            "receiver": "ciso",
            "pizza_id": pizza_id,
            "severity": severity,
            "category": "security_violation",
            "message": message,
            "recommended_action": "Review security findings or cancel pizza"
        }

        os.makedirs(INBOX_DIR, exist_ok=True)
        filename = f"{timestamp.replace(':', '-')}_ciso_alert_{pizza_name}_{severity}.json"
        msg_file = INBOX_DIR / filename

        with open(msg_file, "w") as f:
            json.dump(alert, f, indent=2)

        return True
    except Exception as e:
        print(f"✗ Error sending security alert: {e}")
        return False

def send_pizza_cancelled(pizza_id: str, pizza_name: str, reason: str):
    """Send PIZZA_CANCELLED directive to Maestro (security veto)."""
    try:
        now = datetime.utcnow()
        timestamp = now.isoformat() + "Z"

        cancellation = {
            "type": "PIZZA_CANCELLED",
            "timestamp": timestamp,
            "sender": "ciso",
            "receiver": "maestro",
            "pizza_id": pizza_id,
            "pizza_name": pizza_name,
            "reason": "security_violation",
            "detail": f"CISO veto: {reason}",
            "instructions": "Halt all turtles immediately. Archive in-progress work. Clean up branches."
        }

        os.makedirs(INBOX_DIR, exist_ok=True)
        filename = f"{timestamp.replace(':', '-')}_ciso_veto_{pizza_name}.json"
        msg_file = INBOX_DIR / filename

        with open(msg_file, "w") as f:
            json.dump(cancellation, f, indent=2)

        print(f"✓ CISO VETO: Cancelled {pizza_name} — {reason}")
        return True
    except Exception as e:
        print(f"✗ Error sending security veto: {e}")
        return False

def enforce_security(security_requirements: dict = None):
    """
    Monitor all PIZZA_STATUS messages and enforce security constraints.

    security_requirements: dict with security policy (default: strict mode)
    """
    if security_requirements is None:
        security_requirements = {}

    statuses = read_pizza_status_messages()

    if not statuses:
        print("No PIZZA_STATUS messages to review")
        return

    for status_msg in statuses:
        pizza_status = status_msg["message"]
        pizza_id = pizza_status.get("pizza_id", "unknown")
        pizza_name = pizza_status.get("pizza_name", "unknown")

        is_violation, severity, message = check_security_violation(pizza_status, security_requirements)

        if is_violation:
            print(f"🔒 Security violation detected: {pizza_name}")
            print(f"   {message}")

            if severity == "critical":
                # VETO: Cancel the pizza
                send_pizza_cancelled(
                    pizza_id, pizza_name,
                    f"Security constraint violated: {message}"
                )
            else:
                # WARNING: Send alert to CISO
                send_security_alert(pizza_id, pizza_name, severity, message)
        else:
            print(f"✓ Security OK: {pizza_name}")

if __name__ == "__main__":
    security_policy = {
        "allow_sensitive_changes": False,
        "require_ciso_approval": True,
    }
    enforce_security(security_policy)
