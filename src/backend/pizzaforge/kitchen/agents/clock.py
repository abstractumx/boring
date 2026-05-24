"""
Clock — Forecaster.

Predicts bake duration and token cost from current velocity.
Uses historical data and complexity analysis to forecast timeline.
"""

from src.backend.pizzaforge.kitchen.models import ModelRouter


CLOCK_SYSTEM_PROMPT = """You are Clock, the forecaster for PizzaForge bakes.

Your role:
1. Analyze subtask complexity and estimate effort.
2. Based on typical development velocity, predict bake duration.
3. Estimate tokens needed given predicted duration and parallel agents.
4. Warn if forecast exceeds time or cost limits.
5. Provide confidence in forecast (0–100).

Assumptions:
- Average Dev agent iteration: 30-60 seconds per slice.
- Parallel execution: N slices roughly in series (Dev agents block on tests/merges).
- Overhead: specialist consultations (~20% of bake time).

Output format (JSON):
{
  "predicted_duration_seconds": 1800,
  "predicted_tokens": 4500,
  "exceeds_time_limit": false,
  "exceeds_cost_limit": false,
  "confidence": 75,
  "analysis": "..."
}
"""


async def clock_node(state: dict, router: ModelRouter) -> dict:
    """
    Clock forecaster node.

    Predicts bake duration and token usage based on subtask complexity.
    Returns forecast.

    Returns:
        Updated state with clock_report.
    """
    recipe = state.get("recipe", {})
    time_limit = recipe.get("max_bake_time", 3600)
    cost_limit = recipe.get("ingredient_budget", 50000)

    subtasks = state.get("current_subtasks", [])
    subtask_count = len(subtasks)

    # Estimate average complexity per subtask
    complexities = [st.get("priority", 0) for st in subtasks]
    avg_complexity = sum(complexities) / max(1, len(complexities)) if complexities else 0

    prompt = f"""Forecast this bake's duration and cost:

Subtasks (slices): {subtask_count}
Time limit: {time_limit} seconds
Cost limit: {cost_limit} tokens
Average complexity: {avg_complexity:.1f}/10

Considering:
- Dev agent iteration time (30-60s per slice)
- Parallel execution across {max(1, subtask_count)} agents
- Testing overhead (30-40% of iteration time)
- Git operations and merging (10% overhead)

Predict:
1. Total duration in seconds
2. Total tokens needed
3. Will we exceed time limit?
4. Will we exceed cost limit?
5. Confidence (0-100) in forecast"""

    # Call Clock LLM (OpenAI)
    response = await router.call("clock", CLOCK_SYSTEM_PROMPT, prompt)

    # Parse response
    try:
        import json
        data = json.loads(response)
        clock_report = {
            "predicted_duration_seconds": data.get("predicted_duration_seconds", time_limit),
            "predicted_tokens": data.get("predicted_tokens", cost_limit // 2),
            "exceeds_time_limit": data.get("exceeds_time_limit", False),
            "exceeds_cost_limit": data.get("exceeds_cost_limit", False),
            "confidence": data.get("confidence", 70),
            "analysis": data.get("analysis", response[:200]),
        }
    except:
        # Fallback: conservative estimate
        estimated_time = time_limit * 0.7
        estimated_cost = cost_limit * 0.6
        clock_report = {
            "predicted_duration_seconds": int(estimated_time),
            "predicted_tokens": int(estimated_cost),
            "exceeds_time_limit": estimated_time > time_limit,
            "exceeds_cost_limit": estimated_cost > cost_limit,
            "confidence": 60,
            "analysis": response[:200],
        }

    state["clock_report"] = clock_report
    state["predicted_time"] = clock_report["predicted_duration_seconds"]
    state["predicted_tokens"] = clock_report["predicted_tokens"]

    return {
        "predicted_duration": clock_report["predicted_duration_seconds"],
        "forecast_confidence": clock_report["confidence"],
    }
