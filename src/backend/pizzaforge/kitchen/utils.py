"""
Utils — Iron Triangle scoring and After Bake Report (AAR) formatting.
"""

from datetime import datetime
from typing import Optional
from src.backend.pizzaforge.kitchen.state import KitchenState, SliceResult


def score_iron_triangle(
    cost_used: int,
    cost_limit: int,
    time_used: float,
    time_limit: float,
    quality: float,
    units_done: int,
) -> dict:
    """
    Score Iron Triangle (from Boring DAO formula).

    Formula:
        Score = (Cost_Score × 0.33) + (Time_Score × 0.33) + (Done_Score × 0.34)

    Args:
        cost_used: Tokens actually used
        cost_limit: Token budget
        time_used: Seconds elapsed
        time_limit: Max seconds allowed
        quality: Quality score (0.0–1.0)
        units_done: Number of units completed

    Returns:
        Dict with cost_score, time_score, done_score, total_score (0–100)
    """

    # Cost Score (0–100)
    # 0% increase = 100, +5% = 90, +15% = 75, +25% = 60, +50% = 20, exceeded = 0
    cost_ratio = cost_used / cost_limit if cost_limit > 0 else 0
    if cost_ratio <= 1.0:
        cost_score = max(0, 100 - (cost_ratio - 1.0) * 1000)  # Generous for under-budget
    elif cost_ratio <= 1.05:
        cost_score = 90
    elif cost_ratio <= 1.15:
        cost_score = 75
    elif cost_ratio <= 1.25:
        cost_score = 60
    elif cost_ratio <= 1.5:
        cost_score = 40
    else:
        cost_score = 0

    # Time Score (0–100)
    # -50% faster = 95, -30% = 85, -15% = 70, -5% = 60, baseline = 50, +10% = 40, +20% = 20
    time_ratio = time_used / time_limit if time_limit > 0 else 0
    if time_ratio <= 0.5:
        time_score = 95
    elif time_ratio <= 0.7:
        time_score = 85
    elif time_ratio <= 0.85:
        time_score = 70
    elif time_ratio <= 0.95:
        time_score = 60
    elif time_ratio <= 1.0:
        time_score = 50
    elif time_ratio <= 1.1:
        time_score = 40
    else:
        time_score = max(0, 50 - (time_ratio - 1.0) * 200)

    # Done Score (0–100) = 60% throughput + 40% quality
    # Throughput: 0 units = 0, 1 unit = 70, 2 units = 80, 3+ = 90
    if units_done == 0:
        throughput_score = 0
    elif units_done == 1:
        throughput_score = 70
    elif units_done == 2:
        throughput_score = 80
    else:
        throughput_score = 90

    # Quality: 0.90–1.0 = 70–100
    if quality < 0.90:
        quality_score = max(0, (quality / 0.90) * 70)
    else:
        quality_score = 70 + ((quality - 0.90) / 0.10) * 30

    done_score = (throughput_score * 0.6) + (quality_score * 0.4)

    # Total Iron Triangle Score
    total_score = (cost_score * 0.33) + (time_score * 0.33) + (done_score * 0.34)

    return {
        "cost_score": round(cost_score, 1),
        "time_score": round(time_score, 1),
        "done_score": round(done_score, 1),
        "total_score": round(total_score, 1),
    }


def format_aar(
    state: KitchenState,
    iron_triangle_scores: dict,
    dao_decision_cycle: Optional[str] = None,
) -> str:
    """
    Generate After Bake Report (AAR) markdown.

    Args:
        state: Final KitchenState after bake
        iron_triangle_scores: From score_iron_triangle()
        dao_decision_cycle: Economist CYCLE_ID if from DAO

    Returns:
        Markdown-formatted AAR
    """

    report_lines = [
        f"# 🍕 After Bake Report — {state['project_name']}",
        "",
        f"**Bake #{state['bake_count']}** | {state['last_updated']}",
        "",
        f"**Pizza ID:** `{state['pizza_id']}`",
        f"**Status:** {state['status'].upper()}",
        f"**Duration:** {state['elapsed_seconds']:.0f}s ({state['elapsed_seconds']/60:.1f}m)",
        "",
    ]

    if dao_decision_cycle:
        report_lines.append(f"**From Economist:** `{dao_decision_cycle}`\n")

    # Iron Triangle Results
    report_lines.extend([
        "## 🎯 Iron Triangle",
        "",
        "| Dimension | Score | Notes |",
        "|-----------|-------|-------|",
        f"| **Cost** | {iron_triangle_scores['cost_score']}/100 | {state['tokens_used']} tokens used |",
        f"| **Time** | {iron_triangle_scores['time_score']}/100 | {state['elapsed_seconds']:.0f}s elapsed |",
        f"| **Done** | {iron_triangle_scores['done_score']}/100 | Q={state['quality_score']:.2f} |",
        f"| **TOTAL** | **{iron_triangle_scores['total_score']}/100** | — |",
        "",
    ])

    # Specialist Consultations
    if any([state.get('prep_report'), state.get('crust_report'),
            state.get('probe_report'), state.get('clock_report')]):
        report_lines.extend([
            "## 👨‍🍳 Kitchen Staff Consultations",
            "",
        ])

        for report_key, name in [
            ('prep_report', 'Prep (Resources)'),
            ('crust_report', 'Crust (Quality)'),
            ('probe_report', 'Probe (Bottlenecks)'),
            ('clock_report', 'Clock (Forecaster)'),
        ]:
            report = state.get(report_key)
            if report:
                confidence = report.get('confidence', '?')
                report_lines.extend([
                    f"### {name} (Confidence: {confidence}%)",
                    f"**Analysis:** {report.get('analysis', 'N/A')}",
                    f"**Recommendation:** {report.get('recommendation', 'N/A')}",
                    "",
                ])

    # Slice Results (Dev agents)
    if state['slice_results']:
        report_lines.extend([
            "## 🍌 Slices Completed",
            "",
        ])

        for i, result in enumerate(state['slice_results'], 1):
            report_lines.extend([
                f"### Slice {i} — {result.get('subtask_id', 'Unknown')}",
                f"- **Iterations:** {result.get('iterations', 0)}",
                f"- **Quality:** {result.get('quality_score', 0.0):.2f}",
                f"- **Tokens:** {result.get('tokens_used', 0)}",
                f"- **Success:** {'✅' if result.get('success') else '❌'}",
                f"- **Files:** {', '.join(result.get('files_changed', [])[:3])}",
                f"- **Commits:** {len(result.get('git_commits', []))}",
                "",
            ])

    # Bottleneck & Rationale
    if state['primary_bottleneck']:
        report_lines.extend([
            "## ⚠️ Bottlenecks Detected",
            f"- **Primary:** {state['primary_bottleneck']}",
            "",
        ])

    # Perpetual Flow
    report_lines.extend([
        "## 🔄 Perpetual Flow",
        f"- **Next Bake Assigned:** {'Yes ✅' if state['next_bake_assigned'] else 'No ❌'}",
        f"- **Wait-to-Work Ratio:** {state['wait_to_work_ratio']:.1%} (target: <20%)",
        "",
    ])

    # Footer
    report_lines.extend([
        "---",
        f"**Generated by PizzaForge** | [View Pizza Directory](./pizzaslice/{state['pizza_id']}/)",
    ])

    return "\n".join(report_lines)


def calculate_metrics_delta(
    estimated: dict,
    actual: dict,
) -> dict:
    """
    Calculate error percentages between estimated and actual metrics.

    Args:
        estimated: Dict with estimated cost, time, done, quality
        actual: Dict with actual cost, time, done, quality

    Returns:
        Dict with error_pct for each dimension
    """
    return {
        "cost_error_pct": (
            abs(actual.get('cost', 0) - estimated.get('cost', 1)) / max(1, estimated.get('cost', 1))
        ) * 100,
        "time_error_pct": (
            abs(actual.get('time', 0) - estimated.get('time', 1)) / max(1, estimated.get('time', 1))
        ) * 100,
        "done_error_pct": (
            abs(actual.get('done', 0) - estimated.get('done', 1)) / max(1, estimated.get('done', 1))
        ) * 100,
        "quality_error_pct": (
            abs(actual.get('quality', 0) - estimated.get('quality', 1)) * 100
        ),
    }
