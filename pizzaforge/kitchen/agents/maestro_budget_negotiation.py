"""
Maestro Budget Negotiation — Request budget adjustments if task needs exceed BoringDAO assignment.

After consulting specialists, Maestro determines actual cost needed. If greater than approved:
1. Send COST_ESTIMATE_REQUEST to CFO with spread analysis
2. Wait for COST_APPROVAL or COST_DENIAL
3. If denied and critical: escalate to Founder with full cost breakdown
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any

DAO_ROOT = Path(__file__).parent.parent.parent.parent / ".claude"
INBOX_DIR = DAO_ROOT / "inbox"
ALERTS_DIR = DAO_ROOT / "alerts"


def calculate_cost_spread(
    approved_budget: int,
    estimated_cost: int,
    model_rate: float = 0.003,
) -> Dict[str, Any]:
    """
    Calculate token spread and cost impact.

    model_rate: cost per token (default: $0.003 for Claude Sonnet)
    """
    spread_tokens = estimated_cost - approved_budget
    spread_pct = (spread_tokens / approved_budget * 100) if approved_budget > 0 else 0

    approved_cost_usd = approved_budget * model_rate
    estimated_cost_usd = estimated_cost * model_rate
    cost_spread_usd = estimated_cost_usd - approved_cost_usd

    return {
        "approved_budget_tokens": approved_budget,
        "estimated_budget_tokens": estimated_cost,
        "spread_tokens": spread_tokens,
        "spread_pct": spread_pct,
        "approved_cost_usd": round(approved_cost_usd, 2),
        "estimated_cost_usd": round(estimated_cost_usd, 2),
        "cost_spread_usd": round(cost_spread_usd, 2),
    }


def send_cost_estimate_request(
    pizza_id: str,
    pizza_name: str,
    approved_budget: int,
    estimated_cost: int,
    consultant_rationale: str,
    iron_triangle_score: float,
) -> bool:
    """
    Send COST_ESTIMATE_REQUEST to CFO with budget spread analysis.

    Maestro has consulted specialists and determined actual cost needed.
    If exceeds BoringDAO assignment, request CFO approval for the spread.
    """
    try:
        now = datetime.utcnow()
        timestamp = now.isoformat() + "Z"

        spread = calculate_cost_spread(approved_budget, estimated_cost)

        request = {
            "type": "COST_ESTIMATE_REQUEST",
            "timestamp": timestamp,
            "sender": "maestro",
            "receiver": "cfo",
            "pizza_id": pizza_id,
            "pizza_name": pizza_name,
            "status": "budget_negotiation",
            "spread": spread,
            "details": {
                "approved_budget_tokens": spread["approved_budget_tokens"],
                "estimated_budget_tokens": spread["estimated_budget_tokens"],
                "spread_tokens": spread["spread_tokens"],
                "spread_pct": f"{spread['spread_pct']:.1f}%",
                "approved_cost_usd": f"${spread['approved_cost_usd']}",
                "estimated_cost_usd": f"${spread['estimated_cost_usd']}",
                "cost_spread_usd": f"${spread['cost_spread_usd']}",
            },
            "consultant_rationale": consultant_rationale,
            "iron_triangle_score": iron_triangle_score,
            "recommended_action": "Approve additional tokens or deny and return to Founder for override",
        }

        import os
        os.makedirs(INBOX_DIR, exist_ok=True)
        filename = f"{timestamp.replace(':', '-')}_maestro_cost_request_{pizza_name}.json"
        msg_file = INBOX_DIR / filename

        with open(msg_file, "w") as f:
            json.dump(request, f, indent=2)

        print(f"✓ Sent COST_ESTIMATE_REQUEST to CFO")
        print(f"  Approved: {spread['approved_budget_tokens']:,} tokens (${spread['approved_cost_usd']})")
        print(f"  Estimated: {spread['estimated_budget_tokens']:,} tokens (${spread['estimated_cost_usd']})")
        print(f"  Spread: +{spread['spread_tokens']:,} tokens (+{spread['spread_pct']:.1f}%, +${spread['cost_spread_usd']})")

        return True
    except Exception as e:
        print(f"✗ Error sending cost estimate request: {e}")
        return False


def read_cost_approval(pizza_id: str) -> Optional[dict]:
    """
    Check if CFO has responded with COST_APPROVAL or COST_DENIAL.

    Returns approval message if found, None otherwise.
    """
    if not INBOX_DIR.exists():
        return None

    for msg_file in INBOX_DIR.glob("*.json"):
        try:
            with open(msg_file, "r") as f:
                msg = json.load(f)

            if (msg.get("type") in ["COST_APPROVAL", "COST_DENIAL"] and
                msg.get("receiver") == "maestro" and
                msg.get("pizza_id") == pizza_id):
                return msg
        except (json.JSONDecodeError, KeyError):
            continue

    return None


def escalate_to_founder(
    pizza_id: str,
    pizza_name: str,
    approved_budget: int,
    estimated_cost: int,
    cfo_denial_reason: str,
    consultant_rationale: str,
    iron_triangle_score: float,
) -> bool:
    """
    Escalate budget decision to Founder when CFO denies and task is critical.

    Founder sees full cost breakdown and can override with authority.
    """
    try:
        now = datetime.utcnow()
        timestamp = now.isoformat() + "Z"

        spread = calculate_cost_spread(approved_budget, estimated_cost)

        escalation = {
            "type": "FOUNDER_ESCALATION",
            "timestamp": timestamp,
            "sender": "maestro",
            "receiver": "founder",
            "category": "budget_override_needed",
            "pizza_id": pizza_id,
            "pizza_name": pizza_name,
            "reason": f"CFO denied budget request: {cfo_denial_reason}",
            "cost_analysis": {
                "boringdao_approved": f"{spread['approved_budget_tokens']:,} tokens (${spread['approved_cost_usd']})",
                "maestro_estimated": f"{spread['estimated_budget_tokens']:,} tokens (${spread['estimated_cost_usd']})",
                "spread": f"+{spread['spread_tokens']:,} tokens (+{spread['spread_pct']:.1f}%, +${spread['cost_spread_usd']})",
            },
            "details": {
                "approved_budget_tokens": spread["approved_budget_tokens"],
                "estimated_budget_tokens": spread["estimated_budget_tokens"],
                "spread_tokens": spread["spread_tokens"],
                "spread_pct": f"{spread['spread_pct']:.1f}%",
                "approved_cost_usd": f"${spread['approved_cost_usd']}",
                "estimated_cost_usd": f"${spread['estimated_cost_usd']}",
                "cost_spread_usd": f"${spread['cost_spread_usd']}",
            },
            "consultant_rationale": consultant_rationale,
            "iron_triangle_score": iron_triangle_score,
            "cfo_denial_reason": cfo_denial_reason,
            "request": "Approve budget override (COST_APPROVAL) or decline (COST_DENIAL) with authority",
        }

        import os
        os.makedirs(ALERTS_DIR, exist_ok=True)
        filename = f"{timestamp.replace(':', '-')}_escalation_budget_{pizza_name}.json"
        alert_file = ALERTS_DIR / filename

        with open(alert_file, "w") as f:
            json.dump(escalation, f, indent=2)

        print(f"🚨 ESCALATED to Founder: Budget override needed for {pizza_name}")
        print(f"   BoringDAO approved: {spread['approved_budget_tokens']:,} tokens (${spread['approved_cost_usd']})")
        print(f"   Maestro estimated:  {spread['estimated_budget_tokens']:,} tokens (${spread['estimated_cost_usd']})")
        print(f"   Spread: +{spread['spread_tokens']:,} tokens (+{spread['spread_pct']:.1f}%, +${spread['cost_spread_usd']})")
        print(f"   Reason: {cfo_denial_reason}")

        return True
    except Exception as e:
        print(f"✗ Error escalating to Founder: {e}")
        return False


async def maestro_request_budget_adjustment(
    state: dict,
    estimated_cost: int,
    consultant_rationale: str,
    iron_triangle_score: float,
) -> dict:
    """
    Check if estimated cost exceeds approved budget.

    If yes: request CFO approval with spread analysis.
    If CFO denies: escalate to Founder.

    Returns:
        {
            "budget_approved": True | False,
            "approved_budget": int,
            "estimated_budget": int,
            "spread_tokens": int,
            "spread_pct": float,
        }
    """
    pizza_id = state.get("pizza_id", "unknown")
    pizza_name = state.get("project_name", "unknown")
    approved_budget = state.get("recipe", {}).get("ingredient_budget", 50000)

    # If estimated is within approved budget, proceed without negotiation
    if estimated_cost <= approved_budget:
        return {
            "budget_approved": True,
            "approved_budget": approved_budget,
            "estimated_budget": estimated_cost,
            "spread_tokens": 0,
            "spread_pct": 0.0,
        }

    # Budget exceeded: request CFO approval
    print(f"\n⚠️  Budget exceeds approved amount: {estimated_cost:,} > {approved_budget:,}")

    send_cost_estimate_request(
        pizza_id=pizza_id,
        pizza_name=pizza_name,
        approved_budget=approved_budget,
        estimated_cost=estimated_cost,
        consultant_rationale=consultant_rationale,
        iron_triangle_score=iron_triangle_score,
    )

    # Wait for CFO response (simplified: would be async in real system)
    # For now, return pending status
    approval = read_cost_approval(pizza_id)

    if not approval:
        print(f"⏳ Waiting for CFO decision on budget request...")
        return {
            "budget_approved": None,  # Pending
            "approved_budget": approved_budget,
            "estimated_budget": estimated_cost,
            "spread_tokens": estimated_cost - approved_budget,
            "spread_pct": (estimated_cost - approved_budget) / approved_budget * 100,
        }

    if approval.get("type") == "COST_APPROVAL":
        print(f"✓ CFO approved budget adjustment")
        new_approved = approval.get("approved_tokens", estimated_cost)
        return {
            "budget_approved": True,
            "approved_budget": new_approved,
            "estimated_budget": estimated_cost,
            "spread_tokens": 0,
            "spread_pct": 0.0,
        }

    else:  # COST_DENIAL
        print(f"✗ CFO denied budget request: {approval.get('reason', 'no reason given')}")

        # Escalate to Founder if task is critical
        escalate_to_founder(
            pizza_id=pizza_id,
            pizza_name=pizza_name,
            approved_budget=approved_budget,
            estimated_cost=estimated_cost,
            cfo_denial_reason=approval.get("reason", "CFO budget constraint"),
            consultant_rationale=consultant_rationale,
            iron_triangle_score=iron_triangle_score,
        )

        return {
            "budget_approved": False,
            "escalated_to_founder": True,
            "approved_budget": approved_budget,
            "estimated_budget": estimated_cost,
            "spread_tokens": estimated_cost - approved_budget,
            "spread_pct": (estimated_cost - approved_budget) / approved_budget * 100,
        }
