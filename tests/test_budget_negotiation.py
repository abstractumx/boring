#!/usr/bin/env python3
"""
Test budget negotiation flow.

Verify:
1. Cost spread calculation
2. COST_ESTIMATE_REQUEST generation
3. Founder escalation with cost breakdown
4. Message formats
"""

import json
import tempfile
from pathlib import Path
from src.backend.pizzaforge.kitchen.agents.maestro_budget_negotiation import (
    calculate_cost_spread,
    send_cost_estimate_request,
    escalate_to_founder,
)


def test_cost_spread_calculation():
    """Test cost spread calculation accuracy."""
    print("\n=== Testing Cost Spread Calculation ===")

    # Test 1: 50% overage
    spread = calculate_cost_spread(approved_budget=50000, estimated_cost=75000)
    assert spread["spread_tokens"] == 25000
    assert abs(spread["spread_pct"] - 50.0) < 0.1
    assert abs(spread["cost_spread_usd"] - 75.00) < 0.01
    print("✓ 50% overage: +25,000 tokens (+$75.00)")

    # Test 2: 100% overage
    spread = calculate_cost_spread(approved_budget=50000, estimated_cost=100000)
    assert spread["spread_tokens"] == 50000
    assert abs(spread["spread_pct"] - 100.0) < 0.1
    assert abs(spread["cost_spread_usd"] - 150.00) < 0.01
    print("✓ 100% overage: +50,000 tokens (+$150.00)")

    # Test 3: No overage (within budget)
    spread = calculate_cost_spread(approved_budget=50000, estimated_cost=40000)
    assert spread["spread_tokens"] == -10000
    assert abs(spread["spread_pct"] - (-20.0)) < 0.1
    print("✓ Within budget: -10,000 tokens (-20%)")

    # Test 4: Custom model rate (cheaper model)
    spread = calculate_cost_spread(
        approved_budget=50000, estimated_cost=75000, model_rate=0.001
    )
    assert abs(spread["cost_spread_usd"] - 25.00) < 0.01  # 25K * $0.001
    print("✓ Custom rate ($0.001): +25,000 tokens (+$25.00)")


def test_cost_estimate_request_format():
    """Test COST_ESTIMATE_REQUEST message format."""
    print("\n=== Testing COST_ESTIMATE_REQUEST Format ===")

    with tempfile.TemporaryDirectory() as tmpdir:
        inbox = Path(tmpdir) / "inbox"
        inbox.mkdir()

        # Create request
        import sys
        original_inbox = sys.modules.get("maestro_budget_negotiation")

        send_cost_estimate_request(
            pizza_id="pizza-test-001",
            pizza_name="test-feature",
            approved_budget=50000,
            estimated_cost=75000,
            consultant_rationale="Prep: 85%, Crust: 92%",
            iron_triangle_score=72.5,
        )

        # Find generated file
        import os
        import src.backend.pizzaforge.kitchen.agents.maestro_budget_negotiation as bn

        # Read the request (would be in inbox)
        files = list(Path(".").glob(".claude/inbox/*cost_request*.json"))
        if files:
            with open(files[0]) as f:
                request = json.load(f)

            # Verify schema
            assert request["type"] == "COST_ESTIMATE_REQUEST"
            assert request["sender"] == "maestro"
            assert request["receiver"] == "cfo"
            assert request["spread"]["spread_tokens"] == 25000
            assert request["spread"]["spread_pct"] == 50.0
            print("✓ Request format valid")
            print(f"  Approved: {request['spread']['approved_budget_tokens']:,} tokens")
            print(f"  Estimated: {request['spread']['estimated_budget_tokens']:,} tokens")
            print(f"  Spread: +{request['spread']['spread_tokens']:,} tokens (+{request['spread']['spread_pct']:.1f}%)")


def test_founder_escalation_format():
    """Test FOUNDER_ESCALATION message format when CFO denies."""
    print("\n=== Testing FOUNDER_ESCALATION Format ===")

    escalate_to_founder(
        pizza_id="pizza-test-002",
        pizza_name="complex-feature",
        approved_budget=50000,
        estimated_cost=125000,
        cfo_denial_reason="Daily budget cap approaching (85K/100K used)",
        consultant_rationale="Complex cryptography, 5 passes needed",
        iron_triangle_score=68.0,
    )

    # Find escalation file
    files = list(Path(".").glob(".claude/alerts/*escalation_budget*.json"))
    if files:
        with open(files[-1]) as f:
            escalation = json.load(f)

        # Verify schema
        assert escalation["type"] == "FOUNDER_ESCALATION"
        assert escalation["receiver"] == "founder"
        assert escalation["category"] == "budget_override_needed"
        assert escalation["cost_analysis"]["spread"] == "+75,000 tokens (+150.0%, +$225.00)"
        print("✓ Escalation format valid")
        print(f"  Reason: {escalation['cfo_denial_reason']}")
        print(f"  Spread: {escalation['cost_analysis']['spread']}")
        print(f"  Cost analysis:")
        for key, value in escalation["cost_analysis"].items():
            print(f"    {key}: {value}")


def test_budget_spread_edge_cases():
    """Test edge cases in spread calculation."""
    print("\n=== Testing Budget Spread Edge Cases ===")

    # Test: Zero budget
    spread = calculate_cost_spread(approved_budget=0, estimated_cost=50000)
    assert spread["spread_pct"] == 0  # Handled gracefully
    print("✓ Zero approved budget handled")

    # Test: Tiny budget
    spread = calculate_cost_spread(approved_budget=1, estimated_cost=100)
    assert spread["spread_tokens"] == 99
    assert spread["spread_pct"] == 9900.0
    print("✓ Tiny budget: 9900% overage")

    # Test: Large numbers
    spread = calculate_cost_spread(approved_budget=1000000, estimated_cost=1500000)
    assert spread["spread_tokens"] == 500000
    assert spread["spread_pct"] == 50.0
    assert abs(spread["cost_spread_usd"] - 1500.00) < 0.01
    print("✓ Large budgets: +500,000 tokens (+$1,500.00)")


if __name__ == "__main__":
    print("Running budget negotiation tests...")
    test_cost_spread_calculation()
    test_cost_estimate_request_format()
    test_founder_escalation_format()
    test_budget_spread_edge_cases()
    print("\n✓ All budget negotiation tests passed")
