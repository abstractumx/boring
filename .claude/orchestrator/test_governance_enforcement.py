#!/usr/bin/env python3
"""
Integration test for governance enforcement loop.

Tests CFO, CISO, and CRO enforcement agents.
"""

import json
import os
import tempfile
import shutil
from pathlib import Path
from datetime import datetime

def create_test_pizza_status(pizza_id: str, status_type: str = "normal") -> dict:
    """Create a test PIZZA_STATUS message."""
    now = datetime.utcnow()
    timestamp = now.isoformat() + "Z"

    if status_type == "budget_warning":
        tokens_used = 45000
        remaining = 50000
    elif status_type == "budget_critical":
        tokens_used = 52000
        remaining = 50000
    elif status_type == "quality_low":
        tokens_used = 20000
        quality_score = 0.70
    elif status_type == "slow_progress":
        elapsed = 6000
        slices_in_progress = 2
        slices_completed = 0
    else:  # normal
        tokens_used = 20000
        remaining = 50000
        quality_score = 0.93
        elapsed = 1800
        slices_completed = 2
        slices_in_progress = 0

    status = {
        "type": "PIZZA_STATUS",
        "timestamp": timestamp,
        "sender": "maestro",
        "receiver": "orchestrator",
        "pizza_id": pizza_id,
        "pizza_name": "test-pizza",
        "status": "baking",
        "phase": "dev_loop",
        "progress": {
            "slices_assigned": 3,
            "slices_completed": locals().get("slices_completed", 0),
            "slices_in_progress": locals().get("slices_in_progress", 1)
        },
        "active_turtles": ["leonardo", "donatello"],
        "idle_turtles": ["raphael", "michelangelo"],
        "metrics": {
            "total_tokens_used": locals().get("tokens_used", 0),
            "remaining_tokens": locals().get("remaining", 0),
            "estimated_tokens_to_complete": 10000,
            "current_quality_score": locals().get("quality_score", 0.93),
            "target_quality_score": 0.93,
            "elapsed_seconds": locals().get("elapsed", 1800),
            "estimated_seconds_remaining": 3600
        },
        "slice_results": []
    }
    return status

def test_cfo_enforcement():
    """Test CFO budget enforcement."""
    print("\n=== Testing CFO Budget Enforcement ===")

    inbox = Path(".claude/inbox")
    inbox.mkdir(parents=True, exist_ok=True)

    # Simulate PIZZA_STATUS messages
    test_files = []
    for status_type in ["normal", "budget_warning", "budget_critical"]:
        status = create_test_pizza_status(f"pizza-{status_type}", status_type)
        filename = f"{status['timestamp'].replace(':', '-')}_maestro_msg_orchestrator_{status_type}.json"
        filepath = inbox / filename
        with open(filepath, "w") as f:
            json.dump(status, f)
        test_files.append(filepath)

    try:
        # Import and run CFO enforcement
        import sys
        sys.path.insert(0, str(Path(__file__).parent))
        from cfo_budget_enforcement import enforce_budget
        enforce_budget({"pizza-budget_warning": 50000, "pizza-budget_critical": 50000})

        # Check if PIZZA_ALERT files were created
        alerts = list(inbox.glob("*_cfo_alert_*.json"))
        print(f"✓ Created {len(alerts)} CFO alerts")

        vetoes = list(inbox.glob("*_cfo_veto_*.json"))
        print(f"✓ Created {len(vetoes)} CFO vetoes")

        if vetoes:
            with open(vetoes[0]) as f:
                veto = json.load(f)
                print(f"  Veto reason: {veto.get('reason')}")
    finally:
        # Cleanup test files and generated alerts/vetoes
        for f in test_files:
            if f.exists():
                f.unlink()
        for f in inbox.glob("*_cfo_*.json"):
            if f.exists():
                f.unlink()

def test_ciso_enforcement():
    """Test CISO security enforcement."""
    print("\n=== Testing CISO Security Enforcement ===")

    inbox = Path(".claude/inbox")
    inbox.mkdir(parents=True, exist_ok=True)

    # Create a PIZZA_STATUS without CISO approval
    status = create_test_pizza_status("pizza-security-test")
    status["approvals"] = {"cfo": True, "ciso": False}
    filename = f"{status['timestamp'].replace(':', '-')}_maestro_msg_orchestrator_security.json"
    filepath = inbox / filename
    with open(filepath, "w") as f:
        json.dump(status, f)

    try:
        import sys
        sys.path.insert(0, str(Path(__file__).parent))
        from ciso_security_enforcement import enforce_security
        enforce_security({})

        # Check if PIZZA_ALERT or PIZZA_CANCELLED was created
        alerts = list(inbox.glob("*_ciso_alert_*.json"))
        vetoes = list(inbox.glob("*_ciso_veto_*.json"))

        print(f"✓ Created {len(alerts)} CISO alerts")
        print(f"✓ Created {len(vetoes)} CISO vetoes")
    finally:
        if filepath.exists():
            filepath.unlink()
        for f in inbox.glob("*_ciso_*.json"):
            if f.exists():
                f.unlink()

def test_cro_enforcement():
    """Test CRO SLA/risk enforcement."""
    print("\n=== Testing CRO SLA Enforcement ===")

    inbox = Path(".claude/inbox")
    inbox.mkdir(parents=True, exist_ok=True)

    # Create a PIZZA_STATUS with SLA breach
    status = create_test_pizza_status("pizza-sla-test", "slow_progress")
    filename = f"{status['timestamp'].replace(':', '-')}_maestro_msg_orchestrator_sla.json"
    filepath = inbox / filename
    with open(filepath, "w") as f:
        json.dump(status, f)

    try:
        import sys
        sys.path.insert(0, str(Path(__file__).parent))
        from cro_risk_enforcement import enforce_sla
        enforce_sla({"max_time_seconds": 7200})

        # Check if PIZZA_ALERT was created
        alerts = list(inbox.glob("*_cro_alert_*.json"))
        print(f"✓ Created {len(alerts)} CRO alerts")
    finally:
        if filepath.exists():
            filepath.unlink()
        for f in inbox.glob("*_cro_*.json"):
            if f.exists():
                f.unlink()

if __name__ == "__main__":
    print("Running governance enforcement integration tests...")
    test_cfo_enforcement()
    test_ciso_enforcement()
    test_cro_enforcement()
    print("\n✓ All governance enforcement tests completed")
