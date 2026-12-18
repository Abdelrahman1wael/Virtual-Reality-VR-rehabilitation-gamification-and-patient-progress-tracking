from typing import List


def _linear_regression(values: List[float]) -> tuple[float, float]:
    n = len(values)
    if n < 2:
        return (values[0] if n == 1 else 0.0), 0.0
    mean_x = (n - 1) / 2.0
    mean_y = sum(values) / n
    num = sum((i - mean_x) * (y - mean_y) for i, y in enumerate(values))
    den = sum((i - mean_x) ** 2 for i in range(n))
    slope = num / den if den != 0 else 0.0
    intercept = mean_y - slope * mean_x
    return intercept, slope


def analyze_trends(results) -> dict:
    if not results:
        return {
            "accuracy_slope": 0.0,
            "next_estimated_accuracy": 0.0,
            "range_slope": 0.0,
            "next_estimated_range_cm": 0.0,
            "summary_text": "Insufficient session history for trend analysis.",
        }

    if len(results) == 1:
        r = results[0]
        return {
            "accuracy_slope": 0.0,
            "next_estimated_accuracy": round(r.accuracy_percent, 2),
            "range_slope": 0.0,
            "next_estimated_range_cm": round(r.movement_range_cm, 2),
            "summary_text": "Baseline recorded (1 session). Complete additional sessions to view trend projections.",
        }

    accs = [r.accuracy_percent for r in results]
    rngs = [r.movement_range_cm for r in results]

    acc_int, acc_slope = _linear_regression(accs)
    rng_int, rng_slope = _linear_regression(rngs)

    n = len(results)
    next_acc = max(0.0, min(100.0, acc_int + acc_slope * n))
    next_rng = max(0.0, rng_int + rng_slope * n)

    direction = "Improving" if acc_slope >= 0.5 else ("Declining" if acc_slope <= -0.5 else "Steady")
    summary = (
        f"{direction} accuracy trend (slope {acc_slope:+.2f}%/session; next est: {next_acc:.1f}%) | "
        f"Range trend ({rng_slope:+.2f} cm/session; next est: {next_rng:.1f} cm). "
        "[Statistical trend only; not a clinical recovery prediction.]"
    )

    return {
        "accuracy_slope": round(acc_slope, 2),
        "next_estimated_accuracy": round(next_acc, 2),
        "range_slope": round(rng_slope, 2),
        "next_estimated_range_cm": round(next_rng, 2),
        "summary_text": summary,
    }
