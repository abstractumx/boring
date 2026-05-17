#!/usr/bin/env python3
"""
CFO Budget Enforcement Agent.

Monitors PIZZA_STATUS messages and enforces token budget constraints.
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

def check_budget_violation(pizza_status: dict, approved_budget: int) -> tuple:
    """
    Check if pizza is exceeding budget.

    Returns: (is_violation, severity, message)
      severity: "warning" (75% budget), "critical" (100% budget), "none"
    """
    metrics = pizza_status.get("metrics", {})
    tokens_used = metrics.get("total_tokens_used", 0)
    remaining = metrics.get("remaining_tokens", approved_budget)

    budget_spent_pct = (tokens_used / approved_budget * 100) if approved_budget > 0 else 0

    if tokens_used > approved_budget:
        return (True, "critical", f"Budget EXCEEDED: {tokens_used} / {approved_budget} tokens")
    elif budget_spent_pct >= 90:
        return (True, "warning", f"Budget at {budget_spent_pct:.0f}%: {tokens_used} / {approved_budget} tokens")
    elif budget_spent_pct >= 75:
        return (True, "warning", f"Budget approaching limit: {budget_spent_pct:.0f}% used")

    return (False, "none", "Budget OK")

def send_budget_alert(pizza_id: str, pizza_name: str, severity: str, message: str):
    """Send PIZZA_ALERT to CFO (internal) with budget warning."""
    try:
        now = datetime.utcnow()
        timestamp = now.isoformat() + "Z"

        alert = {
            "type": "PIZZA_ALERT",
            "timestamp": timestamp,
            "sender": "cfo_enforcement",
            "receiver": "cfo",
            "pizza_id": pizza_id,
            "severity": severity,
            "category": "budget_pressure",
            "message": message,
            "recommended_action": "Review budget or cancel pizza"
        }

        os.makedirs(INBOX_DIR, exist_ok=True)
        filename = f"{timestamp.replace(':', '-')}_cfo_alert_{pizza_name}_{severity}.json"
        msg_file = INBOX_DIR / filename

        with open(msg_file, "w") as f:
            json.dump(alert, f, indent=2)

        return True
    except Exception as e:
        print(f"✗ Error sending budget alert: {e}")
        return False

def send_pizza_cancelled(pizza_id: str, pizza_name: str, reason: str):
    """Send PIZZA_CANCELLED directive to Maestro (budget veto)."""
    try:
        now = datetime.utcnow()
        timestamp = now.isoformat() + "Z"

        cancellation = {
            "type": "PIZZA_CANCELLED",
            "timestamp": timestamp,
            "sender": "cfo",
            "receiver": "maestro",
            "pizza_id": pizza_id,
            "pizza_name": pizza_name,
            "reason": "budget_exceeded",
            "detail": f"CFO veto: {reason}",
            "instructions": "Halt all turtles immediately. Archive in-progress work. Clean up branches."
        }

        os.makedirs(INBOX_DIR, exist_ok=True)
        filename = f"{timestamp.replace(':', '-')}_cfo_veto_{pizza_name}.json"
        msg_file = INBOX_DIR / filename

        with open(msg_file, "w") as f:
            json.dump(cancellation, f, indent=2)

        print(f"✓ CFO VETO: Cancelled {pizza_name} — {reason}")
        return True
    except Exception as e:
        print(f"✗ Error sending cancellation: {e}")
        return False

def enforce_budget(approved_budgets: dict = None):
    """
    Monitor all PIZZA_STATUS messages and enforce budget constraints.

    approved_budgets: dict mapping pizza_id → approved_tokens (default: 50000)
    """
    if approved_budgets is None:
        approved_budgets = {}

    statuses = read_pizza_status_messages()

    if not statuses:
        print("No PIZZA_STATUS messages to review")
        return

    for status_msg in statuses:
        pizza_status = status_msg["message"]
        pizza_id = pizza_status.get("pizza_id", "unknown")
        pizza_name = pizza_status.get("pizza_name", "unknown")

        approved_budget = approved_budgets.get(pizza_id, 50000)

        is_violation, severity, message = check_budget_violation(pizza_status, approved_budget)

        if is_violation:
            print(f"⚠️  Budget violation detected: {pizza_name}")
            print(f"   {message}")

            if severity == "critical":
                # VETO: Cancel the pizza
                send_pizza_cancelled(
                    pizza_id, pizza_name,
                    f"Token spend exceeded approved budget of {approved_budget}"
                )
            else:
                # WARNING: Send alert to CFO
                send_budget_alert(pizza_id, pizza_name, severity, message)
        else:
            print(f"✓ Budget OK: {pizza_name} ({message})")

if __name__ == "__main__":
    # Example: enforce budgets with specific approved amounts
    approved = {
        "pizza-2026-05-17-001": 50000,
        "pizza-2026-05-17-002": 75000,
    }
    enforce_budget(approved)
