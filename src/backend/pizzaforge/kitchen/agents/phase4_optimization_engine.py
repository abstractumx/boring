"""
Phase 4 Optimization Engine — Integrates all optimization components.

Coordinates:
1. Iron Triangle calibration from historical bakes
2. Ninja Turtle skill-based assignment
3. Resource recycling from pizza-archive
4. ML-based time/cost/success predictions

Produces optimized bake plan with cost savings and success probability.
"""

import json
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime

from src.backend.pizzaforge.kitchen.agents.maestro_iron_triangle_calibration import calibrate_iron_triangle
from src.backend.pizzaforge.kitchen.agents.ninja_turtle_assignment_optimizer import (
    assign_turtles_to_slices,
    estimate_parallel_time,
    print_assignment_report,
)
from src.backend.pizzaforge.kitchen.agents.maestro_resource_recycler import maestro_search_and_recycle
from src.backend.pizzaforge.kitchen.agents.maestro_bake_predictor import maestro_predict, generate_prediction_report


def run_phase4_optimization(
    state: dict,
    archive_dir: Path,
) -> Dict:
    """
    Run full Phase 4 optimization pipeline.

    Returns: {
        "optimization_timestamp": str,
        "iron_triangle_calibration": dict,
        "turtle_assignments": dict,
        "resource_recycling": dict,
        "predictions": dict,
        "optimized_bake_plan": dict,
        "cost_savings": int,
        "success_probability": float,
    }
    """
    print("\n" + "=" * 70)
    print("🚀 PHASE 4 OPTIMIZATION ENGINE")
    print("=" * 70)

    # Step 1: Calibrate Iron Triangle
    print("\n1️⃣  Calibrating Iron Triangle from historical bakes...")
    calibration = calibrate_iron_triangle(archive_dir)

    # Step 2: Optimize Ninja Turtle assignments
    print("\n2️⃣  Optimizing Ninja Turtle assignments...")
    subtasks = state.get("current_subtasks", [])
    turtle_assignments = assign_turtles_to_slices(subtasks)
    parallel_time, turtle_groups = estimate_parallel_time(turtle_assignments, subtasks)
    print_assignment_report(turtle_assignments, subtasks)

    # Step 3: Search and recycle resources
    print("\n3️⃣  Searching for recyclable resources...")
    recycling_result = maestro_search_and_recycle(state, archive_dir)

    if recycling_result["recycled"]:
        print(f"✓ Recycled from {recycling_result['sources'][0]}")
        print(f"  Token savings: {recycling_result['tokens_saved']:,} ({recycling_result['savings_pct']:.1f}%)")
    else:
        print("   No similar tasks found")

    # Step 4: Make ML predictions
    print("\n4️⃣  Making ML-based predictions...")
    predictions = maestro_predict(state, archive_dir)
    print(generate_prediction_report(state, predictions))

    # Step 5: Generate optimized bake plan
    print("\n5️⃣  Generating optimized bake plan...")
    optimized_plan = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "pizza_id": state.get("pizza_id", "unknown"),
        "pizza_name": state.get("project_name", "unknown"),
        "optimization_level": "phase4_full",
        "components": {
            "iron_triangle_weights": {
                "cost": calibration.get("cost_weight", 0.33),
                "time": calibration.get("time_weight", 0.33),
                "quality": calibration.get("quality_weight", 0.34),
                "success_threshold": calibration.get("success_threshold", 60),
            },
            "turtle_assignments": turtle_assignments,
            "parallel_execution_time": parallel_time,
            "recycled_from": state.get("recycled_from", None),
            "recycling_savings_tokens": recycling_result.get("tokens_saved", 0),
            "recycling_savings_pct": recycling_result.get("savings_pct", 0),
        },
        "predictions": {
            "estimated_time_seconds": predictions.get("estimated_seconds", 0),
            "estimated_tokens": predictions.get("estimated_tokens", 0),
            "success_probability": predictions.get("success_probability", 0.75),
            "recommendation": predictions.get("recommendation", ""),
            "quality_achievability": predictions.get("quality_probability", 0.8),
        },
        "financial_impact": {
            "original_budget": state.get("recipe", {}).get("ingredient_budget", 50000),
            "predicted_spend": predictions.get("estimated_tokens", 0),
            "recycling_savings": recycling_result.get("tokens_saved", 0),
            "net_spend_estimate": max(
                0,
                predictions.get("estimated_tokens", 0) - recycling_result.get("tokens_saved", 0),
            ),
        },
    }

    print("✓ Optimized bake plan generated")

    # Summary
    total_savings = recycling_result.get("tokens_saved", 0)
    success_prob = predictions.get("success_probability", 0.75)

    print("\n" + "=" * 70)
    print("📈 OPTIMIZATION SUMMARY")
    print("=" * 70)
    print(f"Iron Triangle Threshold: {calibration.get('success_threshold', 60):.0f}/100")
    print(f"Ninja Turtles Assigned: {len(set(turtle_assignments.values()))} (parallel)")
    print(f"Parallel Execution Time: {parallel_time:.0f}s ({parallel_time/60:.1f}min)")
    print(f"Resource Recycling Savings: {total_savings:,} tokens ({recycling_result.get('savings_pct', 0):.1f}%)")
    print(f"Predicted Cost: {predictions.get('estimated_tokens', 0):,} tokens")
    print(f"Success Probability: {success_prob:.0%}")
    print(f"Recommendation: {predictions.get('recommendation', 'Proceed')}")
    print("=" * 70)

    return {
        "optimization_timestamp": datetime.utcnow().isoformat() + "Z",
        "iron_triangle_calibration": calibration,
        "turtle_assignments": turtle_assignments,
        "resource_recycling": recycling_result,
        "predictions": predictions,
        "optimized_bake_plan": optimized_plan,
        "cost_savings": total_savings,
        "success_probability": success_prob,
    }


def write_optimization_report(
    optimization_result: Dict,
    output_dir: Path,
) -> Path:
    """Write optimization results to disk for Founder dashboard."""
    output_dir.mkdir(parents=True, exist_ok=True)

    pizza_id = optimization_result["optimized_bake_plan"].get("pizza_id", "unknown")
    timestamp = datetime.utcnow().isoformat().replace(":", "-").split(".")[0]

    report_file = output_dir / f"{timestamp}_optimization_{pizza_id}.json"

    with open(report_file, "w") as f:
        json.dump(optimization_result, f, indent=2)

    return report_file


if __name__ == "__main__":
    # Test optimization
    test_state = {
        "pizza_id": "pizza-test-001",
        "project_name": "test-feature",
        "recipe": {
            "task_scope": "Implement two-factor authentication",
            "ingredient_budget": 50000,
            "max_bake_time": 7200,
            "quality_target": 0.93,
        },
        "current_subtasks": [
            {
                "id": "slice-0",
                "description": "Refactor auth module",
                "file_scope": ["src/auth/"],
                "estimated_tokens": 15000,
                "estimated_time": 600,
            },
            {
                "id": "slice-1",
                "description": "Implement API endpoints",
                "file_scope": ["src/api/"],
                "estimated_tokens": 20000,
                "estimated_time": 900,
            },
            {
                "id": "slice-2",
                "description": "Write tests",
                "file_scope": ["tests/"],
                "estimated_tokens": 12000,
                "estimated_time": 480,
            },
        ],
    }

    archive_dir = Path("pizzaforge/pizza-archive")
    result = run_phase4_optimization(test_state, archive_dir)

    print(f"\n✓ Optimization complete!")
    print(f"  Cost savings: {result['cost_savings']:,} tokens")
    print(f"  Success probability: {result['success_probability']:.0%}")
