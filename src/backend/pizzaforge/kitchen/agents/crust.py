"""
Crust — Quality guardian.

Ensures quality doesn't drop below threshold. Reviews testing strategy,
code quality metrics. Prevents rushing to meet deadlines at expense of quality.
"""

from src.backend.pizzaforge.kitchen.models import ModelRouter


CRUST_SYSTEM_PROMPT = """You are Crust, the quality guardian for PizzaForge bakes.

Your role:
1. Review the quality_target from the recipe.
2. Assess testing strategy for the subtasks.
3. Warn if quality will likely drop below target.
4. Recommend quality gates (e.g., test coverage, code review, manual testing).
5. Provide confidence score (0–100) on achieving quality_target.

Output format (JSON):
{
  "quality_target": 0.95,
  "estimated_quality": 0.92,
  "will_meet_target": true,
  "confidence": 80,
  "recommendation": "Ensure unit tests + integration tests on critical paths.",
  "analysis": "..."
}
"""


async def crust_node(state: dict, router: ModelRouter) -> dict:
    """
    Crust quality consultant node.

    Analyzes subtask complexity and recommends quality gates.
    Returns confidence score on achieving quality_target.

    Returns:
        Updated state with crust_report.
    """
    recipe = state.get("recipe", {})
    quality_target = recipe.get("quality_target", 0.95)

    subtasks = state.get("current_subtasks", [])
    subtask_descriptions = "\n".join(
        [f"- {st.get('description', 'Unknown')}" for st in subtasks]
    )

    prompt = f"""Review this bake's quality requirements:

Quality target: {quality_target}
Number of slices: {len(subtasks)}

Subtasks:
{subtask_descriptions}

Assess:
1. Is {quality_target} achievable for these subtasks?
2. What testing strategy is needed?
3. Are there high-risk areas that need extra scrutiny?

Provide confidence (0-100) that we can deliver quality >= {quality_target}."""

    # Call Crust LLM (Haiku)
    response = await router.call("crust", CRUST_SYSTEM_PROMPT, prompt)

    # Parse response
    try:
        import json
        data = json.loads(response)
        crust_report = {
            "quality_target": quality_target,
            "estimated_quality": data.get("estimated_quality", quality_target * 0.95),
            "will_meet_target": data.get("will_meet_target", True),
            "confidence": data.get("confidence", 75),
            "recommendation": data.get("recommendation", "Standard unit + integration tests."),
            "analysis": data.get("analysis", response[:200]),
        }
    except:
        # Fallback
        crust_report = {
            "quality_target": quality_target,
            "estimated_quality": quality_target * 0.95,
            "will_meet_target": True,
            "confidence": 70,
            "recommendation": "Standard unit + integration tests.",
            "analysis": response[:200],
        }

    state["crust_report"] = crust_report

    return {"crust_confidence": crust_report.get("confidence", 0)}
