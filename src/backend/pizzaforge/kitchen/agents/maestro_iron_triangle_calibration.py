"""
Iron Triangle Calibration — Fine-tune scoring weights based on historical bake data.

Analyzes completed bakes to optimize cost/time/quality weights.
Learns what score threshold actually predicts successful bakes.
"""

import json
from kitchen.paths import ARCHIVE_DIR
from pathlib import Path
from typing import Dict, List, Tuple
from datetime import datetime, timedelta


def load_historical_bakes(archive_dir: Path, days_back: int = 30) -> List[dict]:
    """Load completed bake reports from pizza-archive."""
    bakes = []
    cutoff_date = datetime.utcnow() - timedelta(days=days_back)

    if not archive_dir.exists():
        return bakes

    for bake_dir in archive_dir.glob("pizza-*"):
        # Read AAR (after-action report) if exists
        aar_file = bake_dir / "aar.md"
        metrics_file = bake_dir / "metrics.json"

        if metrics_file.exists():
            try:
                with open(metrics_file) as f:
                    metrics = json.load(f)
                    bakes.append(metrics)
            except (json.JSONDecodeError, IOError):
                continue

    return bakes


def calculate_calibration_metrics(bakes: List[dict]) -> Dict[str, float]:
    """
    Analyze historical bakes to determine optimal Iron Triangle weights.

    Returns calibrated weights and threshold.
    """
    if not bakes:
        return {
            "cost_weight": 0.33,
            "time_weight": 0.33,
            "quality_weight": 0.34,
            "success_threshold": 60,
        }

    # Extract metrics from successful vs failed bakes
    successful = [b for b in bakes if b.get("status") == "done"]
    failed = [b for b in bakes if b.get("status") == "burnt"]

    if not successful or not failed:
        return {
            "cost_weight": 0.33,
            "time_weight": 0.33,
            "quality_weight": 0.34,
            "success_threshold": 60,
        }

    # Calculate average Iron Triangle scores
    avg_success_score = sum(b.get("iron_triangle_score", 60) for b in successful) / len(successful)
    avg_failed_score = sum(b.get("iron_triangle_score", 40) for b in failed) / len(failed)

    # Success threshold = midpoint between average success and failure
    success_threshold = (avg_success_score + avg_failed_score) / 2

    # Analyze which factor (cost/time/quality) best predicts success
    cost_correlation = _calculate_correlation(
        [b.get("cost_score", 0) for b in successful],
        [1] * len(successful) + [0] * len(failed),
    )
    time_correlation = _calculate_correlation(
        [b.get("time_score", 0) for b in successful],
        [1] * len(successful) + [0] * len(failed),
    )
    quality_correlation = _calculate_correlation(
        [b.get("quality_score", 0) for b in successful],
        [1] * len(successful) + [0] * len(failed),
    )

    # Normalize correlations to weights
    total_correlation = abs(cost_correlation) + abs(time_correlation) + abs(quality_correlation)
    if total_correlation > 0:
        cost_weight = abs(cost_correlation) / total_correlation
        time_weight = abs(time_correlation) / total_correlation
        quality_weight = abs(quality_correlation) / total_correlation
    else:
        cost_weight = time_weight = quality_weight = 1 / 3

    return {
        "cost_weight": round(cost_weight, 2),
        "time_weight": round(time_weight, 2),
        "quality_weight": round(quality_weight, 2),
        "success_threshold": max(50, min(75, success_threshold)),  # Clamp 50-75
        "success_rate": len(successful) / len(bakes),
        "data_points": len(bakes),
    }


def _calculate_correlation(x: List[float], y: List[int]) -> float:
    """Simple Pearson correlation coefficient."""
    if len(x) < 2:
        return 0.0

    mean_x = sum(x) / len(x)
    mean_y = sum(y) / len(y)

    numerator = sum((x[i] - mean_x) * (y[i] - mean_y) for i in range(len(x)))
    denominator = (
        (sum((x[i] - mean_x) ** 2 for i in range(len(x))) ** 0.5)
        * (sum((y[i] - mean_y) ** 2 for i in range(len(y))) ** 0.5)
    )

    return numerator / denominator if denominator > 0 else 0.0


def write_calibration_report(calibration: Dict[str, float], output_file: Path) -> bool:
    """Write calibration metrics to file for use by maestro."""
    try:
        output_file.parent.mkdir(parents=True, exist_ok=True)

        report = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "type": "iron_triangle_calibration",
            "calibration": calibration,
            "recommendation": f"Use weights: cost={calibration['cost_weight']}, "
            f"time={calibration['time_weight']}, quality={calibration['quality_weight']}. "
            f"Success threshold: {calibration['success_threshold']:.0f}/100",
        }

        with open(output_file, "w") as f:
            json.dump(report, f, indent=2)

        return True
    except Exception as e:
        print(f"✗ Error writing calibration report: {e}")
        return False


def calibrate_iron_triangle(archive_dir: Path) -> Dict[str, float]:
    """
    Main calibration function.

    Analyzes historical bakes and returns optimized weights.
    """
    print("\n📊 Calibrating Iron Triangle from historical bakes...")

    bakes = load_historical_bakes(archive_dir)
    print(f"  Loaded {len(bakes)} historical bakes")

    if not bakes:
        print("  ⚠️  No historical data, using default weights")
        return {
            "cost_weight": 0.33,
            "time_weight": 0.33,
            "quality_weight": 0.34,
            "success_threshold": 60,
        }

    calibration = calculate_calibration_metrics(bakes)

    print(f"\n  ✓ Calibration Results:")
    print(f"    Cost weight:      {calibration['cost_weight']}")
    print(f"    Time weight:      {calibration['time_weight']}")
    print(f"    Quality weight:   {calibration['quality_weight']}")
    print(f"    Success threshold: {calibration['success_threshold']:.0f}/100")
    print(f"    Success rate:     {calibration.get('success_rate', 'N/A')}")
    print(f"    Data points:      {calibration.get('data_points', 'N/A')}")

    # Write to config file for maestro to use
    config_file = (
        archive_dir.parent.parent / ".claude" / "config" / "iron_triangle_calibration.json"
    )
    write_calibration_report(calibration, config_file)
    print(f"\n  ✓ Calibration saved to {config_file}")

    return calibration


if __name__ == "__main__":
    archive_dir = ARCHIVE_DIR
    calibration = calibrate_iron_triangle(archive_dir)
