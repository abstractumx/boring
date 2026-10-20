"""
Maestro Bake Predictor — ML-based time and cost estimation from historical bakes.

Learns patterns from completed bakes to improve:
- Time-to-know (TTK) predictions
- Token cost estimates
- Quality probability forecasts
- Success likelihood

Uses simple linear regression (would be neural nets in production).
"""

import json
from kitchen.paths import ARCHIVE_DIR
from pathlib import Path
from typing import List, Dict, Tuple, Optional
from datetime import datetime


def load_training_data(archive_dir: Path, min_bakes: int = 10) -> List[Dict]:
    """Load completed bakes as training data."""
    bakes = []

    if not archive_dir.exists():
        return bakes

    for pizza_dir in archive_dir.glob("pizza-*"):
        metrics_file = pizza_dir / "metrics.json"

        if not metrics_file.exists():
            continue

        try:
            with open(metrics_file) as f:
                metrics = json.load(f)

                # Only use successful bakes for training
                if metrics.get("status") == "done":
                    bakes.append({
                        "task_description": metrics.get("task_description", ""),
                        "task_complexity": len(metrics.get("task_description", "")) / 100,  # proxy
                        "tokens_used": metrics.get("tokens_used", 0),
                        "elapsed_seconds": metrics.get("elapsed_seconds", 0),
                        "quality_score": metrics.get("quality_score", 0.9),
                        "slices_count": metrics.get("slices_completed", 1),
                        "iron_triangle_score": metrics.get("iron_triangle_score", 60),
                    })

        except (json.JSONDecodeError, IOError):
            continue

    return bakes[:100]  # Use latest 100 bakes


def predict_time_to_know(
    task_complexity: float,
    slices_count: int = 3,
    training_data: Optional[List[Dict]] = None,
) -> Tuple[float, float]:
    """
    Predict time-to-know (TTK) in seconds with confidence.

    Returns: (estimated_seconds, confidence_0_to_1)
    """
    if not training_data or len(training_data) < 5:
        # Default: 300 seconds per slice
        return slices_count * 300, 0.6

    # Simple linear regression on task_complexity vs elapsed_seconds
    x_values = [b.get("task_complexity", 0.5) for b in training_data]
    y_values = [b.get("elapsed_seconds", 1800) for b in training_data]

    if not x_values or not y_values:
        return slices_count * 300, 0.6

    # Calculate regression line: y = mx + b
    n = len(x_values)
    mean_x = sum(x_values) / n
    mean_y = sum(y_values) / n

    numerator = sum((x_values[i] - mean_x) * (y_values[i] - mean_y) for i in range(n))
    denominator = sum((x_values[i] - mean_x) ** 2 for i in range(n))

    slope = numerator / denominator if denominator > 0 else 600
    intercept = mean_y - slope * mean_x

    # Predict for given task_complexity
    predicted_time = slope * task_complexity + intercept

    # Scale by slices count
    predicted_time *= slices_count

    # Confidence based on R² (coefficient of determination)
    ss_res = sum((y_values[i] - (slope * x_values[i] + intercept)) ** 2 for i in range(n))
    ss_tot = sum((y_values[i] - mean_y) ** 2 for i in range(n))
    r_squared = 1 - (ss_res / ss_tot) if ss_tot > 0 else 0.5
    confidence = max(0.5, min(0.95, r_squared))

    return max(300, predicted_time), confidence


def predict_token_cost(
    task_complexity: float,
    quality_target: float = 0.93,
    training_data: Optional[List[Dict]] = None,
) -> Tuple[int, float]:
    """
    Predict token cost with confidence.

    Returns: (estimated_tokens, confidence_0_to_1)
    """
    if not training_data or len(training_data) < 5:
        # Default: 15 tokens per complexity unit
        return int(task_complexity * 50000), 0.6

    # Linear regression on task_complexity vs tokens_used
    x_values = [b.get("task_complexity", 0.5) for b in training_data]
    y_values = [b.get("tokens_used", 20000) for b in training_data]

    n = len(x_values)
    mean_x = sum(x_values) / n
    mean_y = sum(y_values) / n

    numerator = sum((x_values[i] - mean_x) * (y_values[i] - mean_y) for i in range(n))
    denominator = sum((x_values[i] - mean_x) ** 2 for i in range(n))

    slope = numerator / denominator if denominator > 0 else 50000
    intercept = mean_y - slope * mean_x

    # Predict for given task_complexity
    predicted_tokens = int(slope * task_complexity + intercept)

    # Adjust for quality target (higher quality = more tokens)
    quality_factor = 1.0 + (quality_target - 0.85) * 0.5
    predicted_tokens = int(predicted_tokens * quality_factor)

    # Calculate confidence
    ss_res = sum((y_values[i] - (slope * x_values[i] + intercept)) ** 2 for i in range(n))
    ss_tot = sum((y_values[i] - mean_y) ** 2 for i in range(n))
    r_squared = 1 - (ss_res / ss_tot) if ss_tot > 0 else 0.5
    confidence = max(0.5, min(0.95, r_squared))

    return max(5000, predicted_tokens), confidence


def predict_quality_probability(
    quality_target: float,
    training_data: Optional[List[Dict]] = None,
) -> float:
    """
    Predict probability of achieving quality target.

    Returns: probability (0-1)
    """
    if not training_data or len(training_data) < 5:
        # Default: 80% chance if target is reasonable
        return 0.80

    # Count how many bakes achieved quality_target
    achieved = sum(1 for b in training_data if b.get("quality_score", 0.9) >= quality_target)
    probability = achieved / len(training_data)

    return max(0.5, probability)  # Never below 50% (too pessimistic)


def predict_success_likelihood(
    estimated_tokens: int,
    estimated_seconds: float,
    quality_target: float = 0.93,
    cost_limit: int = 50000,
    time_limit: int = 7200,
    training_data: Optional[List[Dict]] = None,
) -> Tuple[float, str]:
    """
    Predict likelihood of successful bake (status=done).

    Returns: (success_probability_0_to_1, recommendation)
    """
    if not training_data or len(training_data) < 5:
        return 0.75, "Proceed (default confidence)"

    # Cost factor: probability decreases if exceeding budget
    cost_factor = 1.0
    if estimated_tokens > cost_limit:
        cost_factor = cost_limit / estimated_tokens

    # Time factor: probability decreases if exceeding time limit
    time_factor = 1.0
    if estimated_seconds > time_limit:
        time_factor = time_limit / estimated_seconds

    # Quality factor: probability decreases if quality target is aggressive
    quality_achieved = predict_quality_probability(quality_target, training_data)

    # Combined probability
    success_prob = cost_factor * time_factor * quality_achieved

    # Recommendation
    if success_prob >= 0.85:
        recommendation = "✓ High confidence, proceed"
    elif success_prob >= 0.7:
        recommendation = "⚠️  Medium confidence, monitor closely"
    elif success_prob >= 0.5:
        recommendation = "⚠️  Low confidence, request CFO/Founder review"
    else:
        recommendation = "✗ Very low confidence, defer or split task"

    return success_prob, recommendation


def generate_prediction_report(
    state: dict,
    predictions: Dict,
) -> str:
    """Generate human-readable prediction report."""
    report = f"""
📊 MAESTRO PREDICTIONS
═════════════════════════════════════════════

Time Estimate:
  Predicted: {predictions['estimated_seconds']:.0f} seconds ({predictions['estimated_seconds']/60:.1f} minutes)
  Confidence: {predictions['time_confidence']:.0%}

Cost Estimate:
  Predicted: {predictions['estimated_tokens']:,} tokens
  Confidence: {predictions['cost_confidence']:.0%}

Quality Target:
  {state.get('recipe', {}).get('quality_target', 0.93):.2f}
  Achievability: {predictions['quality_probability']:.0%}

Success Probability:
  {predictions['success_probability']:.0%}
  Recommendation: {predictions['recommendation']}

═════════════════════════════════════════════
"""
    return report


def maestro_predict(
    state: dict,
    archive_dir: Path,
) -> Dict:
    """
    Main prediction function for Maestro.

    Uses historical data to predict time, cost, and success probability.
    """
    # Load training data
    training_data = load_training_data(archive_dir)

    if not training_data:
        print("⚠️  No training data available, using defaults")
        return {
            "estimated_seconds": 1800,
            "estimated_tokens": 30000,
            "success_probability": 0.75,
            "recommendation": "Proceed (no historical data)",
            "time_confidence": 0.6,
            "cost_confidence": 0.6,
            "quality_probability": 0.8,
        }

    # Extract task info
    task_scope = state.get("recipe", {}).get("task_scope", "")
    quality_target = state.get("recipe", {}).get("quality_target", 0.93)
    cost_limit = state.get("recipe", {}).get("ingredient_budget", 50000)
    time_limit = state.get("recipe", {}).get("max_bake_time", 7200)

    # Estimate task complexity (proxy: task description length)
    task_complexity = len(task_scope) / 100
    task_complexity = min(1.0, max(0.1, task_complexity))  # Clamp 0.1-1.0

    # Count slices
    slices_count = len(state.get("current_subtasks", []))
    if slices_count == 0:
        slices_count = 3  # Default assumption

    # Make predictions
    estimated_seconds, time_confidence = predict_time_to_know(task_complexity, slices_count, training_data)
    estimated_tokens, cost_confidence = predict_token_cost(task_complexity, quality_target, training_data)
    quality_probability = predict_quality_probability(quality_target, training_data)
    success_probability, recommendation = predict_success_likelihood(
        estimated_tokens, estimated_seconds, quality_target, cost_limit, time_limit, training_data
    )

    return {
        "estimated_seconds": estimated_seconds,
        "estimated_tokens": estimated_tokens,
        "success_probability": success_probability,
        "recommendation": recommendation,
        "time_confidence": time_confidence,
        "cost_confidence": cost_confidence,
        "quality_probability": quality_probability,
        "training_data_points": len(training_data),
    }


if __name__ == "__main__":
    test_state = {
        "recipe": {
            "task_scope": "Implement two-factor authentication for user login system",
            "quality_target": 0.93,
            "ingredient_budget": 50000,
            "max_bake_time": 7200,
        },
        "current_subtasks": [
            {"id": "slice-0"},
            {"id": "slice-1"},
            {"id": "slice-2"},
        ],
    }

    archive_dir = ARCHIVE_DIR
    predictions = maestro_predict(test_state, archive_dir)

    print(generate_prediction_report(test_state, predictions))
