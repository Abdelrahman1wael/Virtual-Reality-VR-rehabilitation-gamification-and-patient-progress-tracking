"""
Optional Python ML Service for VR-Based Cerebral Palsy Rehabilitation.
Analyzes historical session accuracy and range-of-motion trends using linear regression.
Note: Provides trend analysis only; does NOT claim to predict clinical recovery.
"""

import json
import sys
from typing import List, Dict


def linear_regression_trend(values: List[float]) -> Dict[str, float]:
    n = len(values)
    if n < 2:
        last_val = values[0] if n == 1 else 0.0
        return {"slope": 0.0, "next_estimate": round(last_val, 2), "confidence": 0.0}

    x = list(range(n))
    mean_x = sum(x) / n
    mean_y = sum(values) / n

    numerator = sum((xi - mean_x) * (yi - mean_y) for xi, yi in zip(x, values))
    denominator = sum((xi - mean_x) ** 2 for xi in x)

    slope = numerator / denominator if denominator != 0 else 0.0
    intercept = mean_y - slope * mean_x
    next_estimate = max(0.0, min(100.0, intercept + slope * n))

    # Simple R^2 as trend consistency indicator
    ss_tot = sum((yi - mean_y) ** 2 for yi in values)
    ss_res = sum((yi - (intercept + slope * xi)) ** 2 for xi, yi in zip(x, values))
    r_squared = 1.0 - (ss_res / ss_tot) if ss_tot > 0 else 0.0

    return {
        "slope": round(slope, 4),
        "next_estimate": round(next_estimate, 2),
        "confidence": round(max(0.0, r_squared), 3),
    }


if __name__ == "__main__":
    raw = sys.stdin.read().strip()
    if not raw:
        print(json.dumps({"error": "No input JSON provided"}))
        sys.exit(1)

    payload = json.loads(raw)
    accuracies = payload.get("accuracies", [])
    ranges = payload.get("ranges", [])

    result = {
        "accuracy_trend": linear_regression_trend(accuracies),
        "range_trend": linear_regression_trend(ranges),
        "disclaimer": "Statistical performance trend only; not a clinical recovery prediction.",
    }
    print(json.dumps(result))
