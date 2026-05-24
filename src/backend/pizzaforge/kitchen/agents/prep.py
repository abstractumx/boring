"""
Prep — Resource allocator.

Tracks tokens used, remaining budget, warns of cost overruns.
Guides cost dimension of Iron Triangle.
"""

from src.backend.pizzaforge.kitchen.models import ModelRouter


PREP_SYSTEM_PROMPT = """You are Prep, the resource allocator for PizzaForge bakes.

Your role:
1. Review the current token budget (ingredient_budget).
2. Estimate tokens needed for this bake based on subtask complexity.
3. Warn if approaching or exceeding budget.
4. Recommend cost-saving measures (simpler approach, fewer agents, etc.).
5. Provide confidence score (0–100) on budget feasibility.

Output format (JSON):
{
  "tokens_remaining": 45000,
  "estimated_tokens_for_bake": 5000,
  "will_exceed": false,
  "confidence": 85,
  "recommendation": "Proceed. Budget is comfortable.",
  "analysis": "..."
}
"""


async def prep_node(state: dict, router: ModelRouter) -> dict:
    """
    Prep resource consultant node.

    Analyzes ingredient_budget vs. subtask complexity.
    Returns confidence score on cost feasibility.

    Returns:
        Updated state with prep_report.
    """
    recipe = state.get("recipe", {})
    budget = recipe.get("ingredient_budget", 50000)
    tokens_used = state.get("tokens_used", 0)
    tokens_remaining = budget - tokens_used

    # Build prompt with current state
    subtasks = state.get("current_subtasks", [])
    subtask_count = len(subtasks)

    prompt = f"""Review this bake's resource situation:

Total budget: {budget} tokens
Already used: {tokens_used} tokens
Remaining: {tokens_remaining} tokens
Number of subtasks (slices): {subtask_count}

Estimate tokens for this bake and assess if we can complete all {subtask_count} slices within budget.
Average tokens per slice: roughly {budget // max(1, subtask_count)}.

Provide confidence (0-100) that we can deliver quality work within budget."""

    # Call Prep LLM (Haiku for economy)
    response = await router.call("prep", PREP_SYSTEM_PROMPT, prompt)

    # Parse response (best effort)
    try:
        import json
        data = json.loads(response)
        prep_report = {
            "tokens_remaining": data.get("tokens_remaining", tokens_remaining),
            "estimated_tokens_for_bake": data.get("estimated_tokens_for_bake", budget // 3),
            "will_exceed": data.get("will_exceed", False),
            "confidence": data.get("confidence", 75),
            "recommendation": data.get("recommendation", "Proceed cautiously."),
            "analysis": data.get("analysis", response[:200]),
        }
    except:
        # Fallback if JSON parsing fails
        prep_report = {
            "tokens_remaining": tokens_remaining,
            "estimated_tokens_for_bake": budget // 3,
            "will_exceed": tokens_remaining < (budget // 3),
            "confidence": 70 if tokens_remaining > 0 else 0,
            "recommendation": "Proceed" if tokens_remaining > 0 else "Insufficient budget.",
            "analysis": response[:200],
        }

    state["prep_report"] = prep_report

    return {"prep_confidence": prep_report.get("confidence", 0)}
