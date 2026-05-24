#!/usr/bin/env python3
"""
End-to-End Dashboard Test — Simulates complete PIZZA workflow
Shows: PIZZA_REQUEST → COST_ESTIMATE → APPROVAL → PIZZA_STATUS → COMPLETED
"""

import json
import time
from pathlib import Path
from datetime import datetime
from typing import Dict

INBOX_DIR = Path('.claude/inbox')
ALERTS_DIR = Path('.claude/alerts')

def timestamp() -> str:
    return datetime.utcnow().isoformat() + "Z"

def write_message(msg: Dict, filename_hint: str = ""):
    """Write message to inbox."""
    INBOX_DIR.mkdir(exist_ok=True)

    if not filename_hint:
        filename_hint = msg['type'].lower()

    ts = datetime.utcnow().isoformat().replace(':', '-').split('.')[0]
    filename = f"{ts}_{filename_hint}_{msg['id']}.json"

    path = INBOX_DIR / filename
    with open(path, 'w') as f:
        json.dump(msg, f, indent=2)

    print(f"  ✓ {filename}")
    return path

def step_1_pizza_request():
    """Founder requests a new bake."""
    print("\n" + "="*70)
    print("STEP 1: PIZZA_REQUEST — Founder requests new bake")
    print("="*70)

    msg = {
        "id": "pizza-2026-05-17-e2e-001",
        "timestamp": timestamp(),
        "type": "PIZZA_REQUEST",
        "sender": "founder",
        "receiver": "maestro",
        "pizza_id": "pizza-2026-05-17-e2e-001",
        "pizza_name": "Two-Factor Authentication Feature",
        "task": "Implement two-factor authentication for user login system with SMS and email support",
        "recipe": {
            "task_scope": "Add 2FA to user auth flow, support SMS and email OTP delivery",
            "ingredient_budget": 50000,
            "max_bake_time": 7200,
            "quality_target": 0.93
        }
    }

    write_message(msg, "pizza_request")
    print(f"\n📋 Task: {msg['task']}")
    print(f"💰 Budget: {msg['recipe']['ingredient_budget']:,} tokens")
    print(f"⏱️  Time: {msg['recipe']['max_bake_time']} seconds (2 hours)")
    print(f"✅ Quality: {msg['recipe']['quality_target']:.0%}")

def step_2_maestro_decompose():
    """Maestro decomposes task and estimates cost."""
    print("\n" + "="*70)
    print("STEP 2: MAESTRO DECOMPOSITION — Maestro analyzes & estimates")
    print("="*70)

    msg = {
        "id": "est-001",
        "timestamp": timestamp(),
        "type": "COST_ESTIMATE_REQUEST",
        "sender": "maestro",
        "receiver": "cfo",
        "pizza_id": "pizza-2026-05-17-e2e-001",
        "estimated_tokens": 45000,
        "estimated_time": 3600,
        "rationale": "Prep: 95%, Crust: 90%, Probe: SMS integration bottleneck, Clock: 3600s with Phase 4 optimization",
        "consultant_reports": {
            "prep": {"confidence": 0.95, "status": "schema finalized"},
            "crust": {"confidence": 0.90, "status": "architecture approved"},
            "probe": {"confidence": 0.75, "bottleneck": "SMS rate limits"},
            "clock": {"predicted_time": 3600}
        }
    }

    write_message(msg, "cost_estimate")
    print(f"\n🔍 Decomposition complete:")
    print(f"   • Estimated tokens: {msg['estimated_tokens']:,}")
    print(f"   • Estimated time: {msg['estimated_time']/60:.0f} minutes")
    print(f"   • Prep confidence: 95%")
    print(f"   • Crust confidence: 90%")
    print(f"   • Probe bottleneck: SMS rate limits")

def step_3_cfo_approval():
    """CFO approves the budget request."""
    print("\n" + "="*70)
    print("STEP 3: CFO APPROVAL — Budget approved with spread analysis")
    print("="*70)

    msg = {
        "id": "appr-001",
        "timestamp": timestamp(),
        "type": "COST_APPROVAL",
        "sender": "cfo",
        "receiver": "maestro",
        "pizza_id": "pizza-2026-05-17-e2e-001",
        "approved_tokens": 45000,
        "estimated_tokens": 45000,
        "spread_tokens": 0,
        "spread_pct": 0.0,
        "reason": "Within budget. Phase 4 optimization will recover ~16% via resource recycling.",
        "budget_remaining": 32000
    }

    write_message(msg, "cost_approval")
    print(f"\n✅ APPROVED")
    print(f"   • Approved: {msg['approved_tokens']:,} tokens")
    print(f"   • Spread: ${msg['spread_tokens']:,} ({msg['spread_pct']:.1f}%)")
    print(f"   • Daily remaining: {msg['budget_remaining']:,} tokens")
    print(f"   • Reason: {msg['reason']}")

def step_4_phase4_optimization():
    """Phase 4 optimization runs."""
    print("\n" + "="*70)
    print("STEP 4: PHASE 4 OPTIMIZATION — Running full optimization pipeline")
    print("="*70)

    msg = {
        "id": "opt-001",
        "timestamp": timestamp(),
        "type": "PIZZA_STATUS",
        "sender": "maestro",
        "receiver": "founder",
        "pizza_id": "pizza-2026-05-17-e2e-001",
        "pizza_name": "Two-Factor Authentication Feature",
        "status": "decomposed",
        "phase": "phase4_optimization",
        "metrics": {
            "estimated_cost": 45000,
            "estimated_time": 3600,
            "quality": 0.93
        },
        "optimization": {
            "iron_triangle_calibration": {
                "cost_weight": 0.33,
                "time_weight": 0.33,
                "quality_weight": 0.34,
                "success_threshold": 60,
                "score": 85
            },
            "turtle_assignments": {
                "slice-0": "leonardo",
                "slice-1": "donatello",
                "slice-2": "raphael"
            },
            "parallel_execution_time": 2400,
            "resource_recycling": {
                "similar_tasks_found": 2,
                "tokens_saved": 7200,
                "savings_pct": 16.0,
                "best_match": "pizza-2025-11-12-auth-update"
            },
            "ml_predictions": {
                "success_probability": 0.87,
                "quality_achievability": 0.89,
                "confidence": 0.85
            }
        },
        "active_turtles": ["leonardo", "donatello", "raphael"],
        "idle_turtles": ["michelangelo"]
    }

    write_message(msg, "pizza_status")
    print(f"\n🚀 Optimization Results:")
    print(f"   • Iron Triangle Score: 85/100")
    print(f"   • Parallel time: {msg['optimization']['parallel_execution_time']/60:.0f} minutes (vs 60 sequential)")
    print(f"   • Recycled similar task: pizza-2025-11-12-auth-update")
    print(f"   • Tokens saved: {msg['optimization']['resource_recycling']['tokens_saved']:,} ({msg['optimization']['resource_recycling']['savings_pct']:.0f}%)")
    print(f"   • Success probability: {msg['optimization']['ml_predictions']['success_probability']:.0%}")
    print(f"   • Turtles assigned: Leonardo, Donatello, Raphael (Michelangelo idle)")

def step_5_pizza_baking():
    """Pizza enters baking phase with progress updates."""
    print("\n" + "="*70)
    print("STEP 5: PIZZA BAKING — Real-time status updates")
    print("="*70)

    for progress in [25, 50, 75]:
        time.sleep(1)  # Small delay between updates

        msg = {
            "id": f"status-{progress}",
            "timestamp": timestamp(),
            "type": "PIZZA_STATUS",
            "sender": "maestro",
            "receiver": "founder",
            "pizza_id": "pizza-2026-05-17-e2e-001",
            "pizza_name": "Two-Factor Authentication Feature",
            "status": "baking",
            "phase": f"baking_{progress}pct",
            "metrics": {
                "estimated_cost": 45000,
                "estimated_time": 3600,
                "quality": 0.93,
                "progress": progress,
                "elapsed_tokens": int(45000 * (progress / 100)),
                "elapsed_time": int(3600 * (progress / 100))
            },
            "active_turtles": ["leonardo", "donatello", "raphael"],
            "idle_turtles": ["michelangelo"]
        }

        write_message(msg, "pizza_status")
        elapsed = int(3600 * (progress / 100))
        print(f"  ✓ Progress: {progress}% ({elapsed}s elapsed, {int(45000 * (progress/100)):,} tokens used)")

def step_6_pizza_completed():
    """Pizza baking completes successfully."""
    print("\n" + "="*70)
    print("STEP 6: PIZZA COMPLETED — Success! Final metrics")
    print("="*70)

    msg = {
        "id": "complete-001",
        "timestamp": timestamp(),
        "type": "PIZZA_COMPLETED",
        "sender": "maestro",
        "receiver": "founder",
        "pizza_id": "pizza-2026-05-17-e2e-001",
        "pizza_name": "Two-Factor Authentication Feature",
        "status": "done",
        "final_metrics": {
            "tokens_used": 37800,
            "tokens_saved": 7200,
            "elapsed_time": 2387,
            "quality_score": 0.91,
            "success": True,
            "actual_vs_estimated": {
                "cost_variance": -16.0,
                "time_variance": -33.7,
                "quality_variance": -2.2
            }
        },
        "output": {
            "implementation": "Two-factor authentication fully integrated",
            "tests_passed": 47,
            "test_coverage": 0.94,
            "code_review": "approved"
        }
    }

    write_message(msg, "pizza_completed")
    print(f"\n✅ BAKE SUCCESSFUL!")
    print(f"   • Actual cost: {msg['final_metrics']['tokens_used']:,} tokens")
    print(f"   • Tokens saved: {msg['final_metrics']['tokens_saved']:,} (-16%)")
    print(f"   • Execution time: {msg['final_metrics']['elapsed_time']/60:.1f} minutes (-33.7%)")
    print(f"   • Quality achieved: {msg['final_metrics']['quality_score']:.0%}")
    print(f"   • Tests: {msg['output']['tests_passed']} passed")
    print(f"   • Coverage: {msg['output']['test_coverage']:.0%}")

def step_7_governance_update():
    """Governance enforcement creates alert."""
    print("\n" + "="*70)
    print("STEP 7: GOVERNANCE UPDATE — Finance metrics updated")
    print("="*70)

    msg = {
        "id": "alert-001",
        "timestamp": timestamp(),
        "type": "PIZZA_ALERT",
        "sender": "cfo_enforcement",
        "receiver": "founder",
        "pizza_id": "pizza-2026-05-17-e2e-001",
        "alert_type": "bake_completed",
        "severity": "info",
        "reason": "2FA feature completed within budget. Actual: 37.8K tokens (16% savings vs 45K estimate)",
        "impact": {
            "daily_budget_used": 105800,
            "daily_budget_limit": 100000,
            "status": "exceeded_by_5800"
        }
    }

    write_message(msg, "pizza_alert")
    print(f"\n📊 Finance Alert:")
    print(f"   • Daily budget: 105.8K / 100K (exceeded by 5.8K from other bakes)")
    print(f"   • This bake saved money overall (under estimate)")
    print(f"   • No action needed: within governance tolerance")

def main():
    """Run complete end-to-end test."""
    print("\n" + "🍕"*35)
    print("END-TO-END DASHBOARD TEST")
    print("🍕"*35)
    print("\n📍 Open http://localhost:8000 in browser")
    print("   Watch the protocol conversation log in the MIDDLE PANEL\n")

    # Run all steps
    step_1_pizza_request()
    time.sleep(1)

    step_2_maestro_decompose()
    time.sleep(1)

    step_3_cfo_approval()
    time.sleep(1)

    step_4_phase4_optimization()
    time.sleep(1)

    step_5_pizza_baking()
    time.sleep(1)

    step_6_pizza_completed()
    time.sleep(1)

    step_7_governance_update()

    # Summary
    print("\n" + "="*70)
    print("✅ END-TO-END TEST COMPLETE")
    print("="*70)
    print("\n📊 DASHBOARD VERIFICATION CHECKLIST:")
    print("   ✓ LEFT PANEL (BoringDAO):")
    print("     - Budget shows 105.8K / 100K (105.8%)")
    print("     - Escalation alert shows in Escalations section")
    print("     - SLA compliance: 96%")
    print("     - Success rate: 92% → 93% (this bake succeeded)")
    print("\n   ✓ MIDDLE PANEL (Protocol Conversation):")
    print("     - PIZZA_REQUEST: Founder → Maestro (2FA task)")
    print("     - COST_ESTIMATE_REQUEST: Maestro → CFO (45K tokens)")
    print("     - COST_APPROVAL: CFO → Maestro (approved)")
    print("     - PIZZA_STATUS x4: Maestro → Founder (25%, 50%, 75%, optimization)")
    print("     - PIZZA_COMPLETED: Maestro → Founder (37.8K actual cost)")
    print("     - PIZZA_ALERT: CFO → Founder (budget update)")
    print("\n   ✓ RIGHT PANEL (PizzaForge):")
    print("     - Active bakes: 0 (just completed)")
    print("     - Ninja Turtles: 3/4 busy during bake, now all idle")
    print("     - Resource recycling: 7.2K tokens saved (16%)")
    print("     - ML predictions: 87% success probability (matched actual)")
    print("     - Cost/bake avg: updated to reflect 37.8K actual")
    print("\n" + "="*70)
    print("🎯 REFRESH DASHBOARD (F5) TO SEE LIVE UPDATES!")
    print("="*70 + "\n")

if __name__ == "__main__":
    main()
