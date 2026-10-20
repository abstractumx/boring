"""
Maestro — Head Chef orchestrator.

Reads DAO state, decomposes work into subtasks, consults specialists,
scores Iron Triangle, makes tradeoff decisions.
"""

import json
from typing import Optional
from pathlib import Path as PathlibPath
from kitchen.paths import ARCHIVE_DIR, REPORTS_DIR
from kitchen.state import KitchenState, SubTask
from kitchen.models import ModelRouter
from kitchen.utils import score_iron_triangle
from bridge.bridge import get_pizza_requests
from kitchen.agents.maestro_budget_negotiation import maestro_request_budget_adjustment
from kitchen.agents.phase4_optimization_engine import run_phase4_optimization, write_optimization_report


def read_pizza_request_from_inbox() -> Optional[dict]:
    """Read next pending PIZZA_REQUEST from Boring DAO Orchestrator."""
    requests = get_pizza_requests(maestro_id="maestro")
    if requests:
        return requests[0]["request"]
    return None


MAESTRO_SYSTEM_PROMPT = """You are the Maestro, the Head Chef orchestrating PizzaForge bakes.

Your role:
1. Read the incoming task from the Economist.
2. Decompose it into concrete subtasks (slices) that Dev agents can work on in parallel.
3. After consulting specialists (Prep, Crust, Probe, Clock), score the Iron Triangle.
4. Make tradeoff decisions: is this bake achievable within constraints?
5. If Iron Triangle is unsatisfiable, escalate with clear reasoning.
6. Decide on perpetual flow: should we assign the next bake before current one finishes?

Constraints:
- Cost (tokens): weight 0.33. Do not exceed ingredient_budget.
- Time: weight 0.33. Do not exceed max_bake_time.
- Done (quality + throughput): weight 0.34. Must meet quality_target.

Output format (JSON):
{
  "subtasks": [
    {"id": "slice-1", "description": "...", "file_scope": ["src/module1/"], "priority": 1},
    ...
  ],
  "estimated_cost": 5000,
  "estimated_time": 1800,
  "estimated_quality": 0.95,
  "rationale": "...",
  "proceed": true,
  "escalation": null
}
"""


async def maestro_node(state: KitchenState, router: ModelRouter) -> dict:
    """
    Maestro orchestrator node.

    On entry:
    - If first call: read DAO decision, decompose work into subtasks.
    - If after specialists: score Iron Triangle, decide if proceed or escalate.
    - If perpetual flow: check if next bake should be assigned.

    Returns:
        Updated state with subtasks, consultant reports analyzed.
    """
    # Determine phase based on state
    if not state.get("current_subtasks"):
        # Phase 1: Initial decomposition
        return await _maestro_decompose(state, router)
    elif state.get("prep_report") and state.get("crust_report"):
        # Phase 2: Post-consultation scoring
        return await _maestro_score_and_decide(state, router)
    else:
        # Phase 3: Perpetual flow (after bake complete)
        return await _maestro_check_perpetual_flow(state, router)


async def _maestro_decompose(state: KitchenState, router: ModelRouter) -> dict:
    """Initial decomposition: read task and create subtasks."""
    task_scope = state.get("recipe", {}).get("task_scope", "")
    if not task_scope:
        # No work to do
        state["status"] = "done"
        return {"status": "done", "reason": "no task scope"}

    # Build prompt
    prompt = f"""Decompose this development task into 2-5 concrete subtasks (slices):

Task: {task_scope}

Current project: {state['project_name']}
Estimated budget: {state['recipe'].get('ingredient_budget', 50000)} tokens
Time limit: {state['recipe'].get('max_bake_time', 3600)} seconds
Quality target: {state['recipe'].get('quality_target', 0.95)}

Output JSON with subtasks array."""

    # Call Maestro LLM
    response = await router.call("maestro", MAESTRO_SYSTEM_PROMPT, prompt)

    # Parse response
    try:
        data = json.loads(response)
        subtasks = data.get("subtasks", [])

        # Create SubTask objects
        state["current_subtasks"] = [
            {
                "id": st.get("id", f"slice-{i}"),
                "description": st.get("description", ""),
                "file_scope": st.get("file_scope", ["src/"]),
                "priority": st.get("priority", i),
                "status": "pending",
            }
            for i, st in enumerate(subtasks)
        ]

        state["status"] = "consulting"
        return {
            "subtasks_created": len(subtasks),
            "estimated_cost": data.get("estimated_cost", 0),
        }

    except json.JSONDecodeError:
        # Fallback: create a single catch-all subtask
        state["current_subtasks"] = [
            {
                "id": "slice-0",
                "description": task_scope,
                "file_scope": ["src/"],
                "priority": 0,
                "status": "pending",
            }
        ]
        return {"subtasks_created": 1, "estimated_cost": 0}


async def _maestro_score_and_decide(state: KitchenState, router: ModelRouter) -> dict:
    """Post-consultation: score Iron Triangle, request budget adjustment if needed, decide proceed/escalate."""
    recipe = state.get("recipe", {})
    cost_limit = recipe.get("ingredient_budget", 50000)
    time_limit = recipe.get("max_bake_time", 3600)
    quality_target = recipe.get("quality_target", 0.95)

    # Extract specialist insights
    prep_confidence = state.get("prep_report", {}).get("confidence", 0)
    crust_confidence = state.get("crust_report", {}).get("confidence", 0)
    probe_bottleneck = state.get("probe_report", {}).get("bottleneck", "none")
    clock_estimate = state.get("clock_report", {}).get("predicted_time", time_limit)

    # Estimate metrics based on subtasks and consultant reports
    estimated_cost = min(cost_limit, int(cost_limit * 0.7))  # Conservative
    estimated_time = min(time_limit, float(clock_estimate))
    estimated_quality = min(1.0, quality_target)

    # Score Iron Triangle (with cost_limit, not estimated_cost)
    if estimated_time == 0:
        estimated_time = 1
    iron_triangle = score_iron_triangle(
        cost_used=estimated_cost,
        cost_limit=cost_limit,
        time_used=estimated_time,
        time_limit=time_limit,
        quality=estimated_quality,
        units_done=len(state.get("current_subtasks", [])),
    )

    total_score = iron_triangle["total_score"]

    # Request budget adjustment if estimated exceeds approved
    consultant_rationale = f"Prep: {prep_confidence:.0f}%, Crust: {crust_confidence:.0f}%, Probe bottleneck: {probe_bottleneck}, Clock: {clock_estimate}s"
    budget_result = await maestro_request_budget_adjustment(
        state=state,
        estimated_cost=estimated_cost,
        consultant_rationale=consultant_rationale,
        iron_triangle_score=total_score,
    )

    # Update state with budget negotiation result
    state["budget_approved"] = budget_result.get("budget_approved")
    state["budget_spread_tokens"] = budget_result.get("spread_tokens", 0)
    state["budget_spread_pct"] = budget_result.get("spread_pct", 0.0)

    # Phase 4: Run optimization engine if budget is approved
    optimization_result = None
    # Phase 4 optimizers are frozen for Beta 1 (they only have test data); opt in via recipe flag.
    phase4_enabled = state.get("recipe", {}).get("phase4_optimization", False)
    if phase4_enabled and budget_result.get("budget_approved") is not False:
        try:
            archive_dir = ARCHIVE_DIR
            optimization_result = run_phase4_optimization(state, archive_dir)
            state["optimization_result"] = optimization_result
            state["cost_savings"] = optimization_result.get("cost_savings", 0)
            state["success_probability"] = optimization_result.get("success_probability", 0.75)

            # Write optimization report for dashboard
            reports_dir = REPORTS_DIR
            optimization_file = write_optimization_report(optimization_result, reports_dir)
            state["optimization_report_path"] = str(optimization_file)
        except Exception as e:
            state["optimization_error"] = str(e)

    # Decision logic
    proceed = total_score >= 60 and budget_result.get("budget_approved") is not False
    escalation = None

    if not proceed:
        if total_score < 60:
            escalation = f"Iron Triangle score {total_score:.0f}/100 too low (threshold: 60). Check cost, time, or quality constraints."
        elif budget_result.get("escalated_to_founder"):
            escalation = f"Budget exceeded by {budget_result.get('spread_tokens', 0):,} tokens ({budget_result.get('spread_pct', 0):.1f}%). Escalated to Founder for approval."
        else:
            escalation = "Budget decision pending from CFO."
        state["status"] = "burnt"
    else:
        state["status"] = "baking"

    state["prep_report"] = state.get("prep_report", {})
    state["crust_report"] = state.get("crust_report", {})

    return {
        "iron_triangle_score": total_score,
        "proceed": proceed,
        "escalation": escalation,
        "budget_approved": budget_result.get("budget_approved"),
        "budget_spread_tokens": budget_result.get("spread_tokens", 0),
        "budget_spread_pct": budget_result.get("spread_pct", 0.0),
        "cost_savings": state.get("cost_savings", 0),
        "success_probability": state.get("success_probability", 0.75),
        "optimization_report_path": state.get("optimization_report_path"),
    }


async def _maestro_check_perpetual_flow(state: KitchenState, router: ModelRouter) -> dict:
    """Check if next bake should be auto-assigned for perpetual flow."""
    # Perpetual flow logic: check if work is piling up
    # For now, simple heuristic: assign next bake if wait_to_work_ratio > 0.2

    wait_to_work = state.get("wait_to_work_ratio", 0.0)
    next_bake = wait_to_work > 0.2

    state["next_bake_assigned"] = next_bake

    return {"next_bake_assigned": next_bake, "wait_to_work_ratio": wait_to_work}
