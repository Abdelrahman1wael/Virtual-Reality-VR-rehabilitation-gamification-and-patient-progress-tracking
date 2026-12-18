import math
from dataclasses import dataclass
from typing import List


@dataclass
class MotionSample:
    timestamp_ms: int
    pos_x: float
    pos_y: float
    pos_z: float
    target_x: float
    target_y: float
    target_z: float
    grip_strength: float = 0.0
    balance_shift_x: float = 0.0

    def distance_to_target_cm(self) -> float:
        return math.sqrt(
            (self.pos_x - self.target_x) ** 2
            + (self.pos_y - self.target_y) ** 2
            + (self.pos_z - self.target_z) ** 2
        )


def analyze_motion(
    samples: List[MotionSample],
    targets_hit: int,
    target_goal: int,
    base_points_reward: int,
) -> dict:
    if not samples or len(samples) < 2:
        return {
            "movement_range_cm": 0.0,
            "accuracy_percent": 0.0,
            "average_speed_cm_s": 0.0,
            "smoothness_score": 0.0,
            "completion_percent": 0.0,
            "points_earned": 0,
        }

    xs = [s.pos_x for s in samples]
    ys = [s.pos_y for s in samples]
    zs = [s.pos_z for s in samples]

    range_cm = math.sqrt(
        (max(xs) - min(xs)) ** 2 + (max(ys) - min(ys)) ** 2 + (max(zs) - min(zs)) ** 2
    )

    total_path = 0.0
    speeds = []
    sum_dist = 0.0

    for i, cur in enumerate(samples):
        sum_dist += cur.distance_to_target_cm()
        if i > 0:
            prev = samples[i - 1]
            step_dist = math.sqrt(
                (cur.pos_x - prev.pos_x) ** 2
                + (cur.pos_y - prev.pos_y) ** 2
                + (cur.pos_z - prev.pos_z) ** 2
            )
            total_path += step_dist
            dt_sec = max(0.01, (cur.timestamp_ms - prev.timestamp_ms) / 1000.0)
            speeds.append(step_dist / dt_sec)

    total_duration_sec = max(0.5, (samples[-1].timestamp_ms - samples[0].timestamp_ms) / 1000.0)
    avg_speed = total_path / total_duration_sec
    mean_dist = sum_dist / len(samples)
    accuracy = max(0.0, min(100.0, 100.0 - (mean_dist * 1.45)))

    smoothness = 75.0
    if len(speeds) > 1:
        mean_v = sum(speeds) / len(speeds)
        variance = sum((v - mean_v) ** 2 for v in speeds) / len(speeds)
        cv = math.sqrt(variance) / mean_v if mean_v > 0.1 else 1.0
        smoothness = max(20.0, min(100.0, 100.0 - cv * 35.0))

    completion = min(100.0, (targets_hit * 100.0) / target_goal) if target_goal > 0 else 100.0
    points = max(10, round(base_points_reward * (0.4 + 0.6 * (accuracy / 100.0)) * (completion / 100.0)))

    return {
        "movement_range_cm": round(range_cm, 2),
        "accuracy_percent": round(accuracy, 2),
        "average_speed_cm_s": round(avg_speed, 2),
        "smoothness_score": round(smoothness, 2),
        "completion_percent": round(completion, 2),
        "points_earned": int(points),
    }
