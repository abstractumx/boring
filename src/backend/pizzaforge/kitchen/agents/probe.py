"""
Probe — Bottleneck scout.

Detects what's blocking progress, rates severity, recommends mitigation.
Uses OpenAI for different perspective on risk/blockers.
"""

from src.backend.pizzaforge.kitchen.models import ModelRouter


PROBE_SYSTEM_PROMPT = """You are Probe, the bottleneck scout for PizzaForge bakes.

Your role:
1. Identify what might block progress on this bake.
2. Assess severity of each bottleneck (low/medium/high/critical).
3. Recommend mitigation (parallelization, simplification, external help).
4. Rate overall risk (0–100).

Bottleneck sources:
- External dependencies (APIs, databases, services)
- Complex logic requiring expertise
- Integration with existing code
- Performance constraints
- Testing complexity

Output format (JSON):
{
  "bottleneck": "External API integration required; timeout risk.",
  "severity": "high",
  "mitigation": "Mock API in tests; implement exponential backoff.",
  "overall_risk": 65,
  "confidence": 75,
  "analysis": "..."
}
"""


async def probe_node(state: dict, router: ModelRouter) -> dict:
    """
    Probe bottleneck detection node.

    Uses OpenAI (different perspective) to identify risks/blockers.
    Returns risk assessment.

    Returns:
        Updated state with probe_report.
    """
    subtasks = state.get("current_subtasks", [])
    subtask_descriptions = "\n".join(
        [f"- {st.get('id', '?')}: {st.get('description', 'Unknown')}" for st in subtasks]
    )

    prompt = f"""Identify the biggest blockers/bottlenecks for this bake:

Subtasks to complete:
{subtask_descriptions}

For each major risk, assess:
1. Likelihood (how probable is this to happen?)
2. Impact (how much will it delay/damage the bake?)
3. Mitigation strategy

What's the primary bottleneck (the thing most likely to cause failure)?
Rate overall risk (0-100) that this bake will fail or miss quality due to blockers."""

    # Call Probe LLM (OpenAI gpt-4o-mini)
    response = await router.call("probe", PROBE_SYSTEM_PROMPT, prompt)

    # Parse response
    try:
        import json
        data = json.loads(response)
        probe_report = {
            "bottleneck": data.get("bottleneck", "No major blockers identified."),
            "severity": data.get("severity", "medium"),
            "mitigation": data.get("mitigation", "Standard development practices."),
            "overall_risk": data.get("overall_risk", 40),
            "confidence": data.get("confidence", 70),
            "analysis": data.get("analysis", response[:200]),
        }
    except:
        # Fallback
        probe_report = {
            "bottleneck": "Unable to parse bottleneck assessment.",
            "severity": "medium",
            "mitigation": "Proceed cautiously.",
            "overall_risk": 50,
            "confidence": 50,
            "analysis": response[:200],
        }

    state["probe_report"] = probe_report

    # Store primary bottleneck for later reporting
    if probe_report["severity"] == "critical":
        state["primary_bottleneck"] = probe_report["bottleneck"]

    return {"probe_risk": probe_report.get("overall_risk", 0)}
