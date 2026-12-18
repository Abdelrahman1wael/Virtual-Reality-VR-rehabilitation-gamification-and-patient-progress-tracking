# pyrefly: ignore[missing-import]
from django.test import TestCase

from therapy.models import ExerciseResult
from therapy.services.motion_analysis import MotionSample, analyze_motion
from therapy.services.progress_prediction import analyze_trends


class RehabServicesTests(TestCase):
    def test_analyze_motion_computes_range_accuracy_and_points(self):
        samples = [
            MotionSample(0, 0.0, 0.0, 0.0, 30.0, 0.0, 0.0, 0.2, 0.0),
            MotionSample(500, 15.0, 5.0, 0.0, 30.0, 0.0, 0.0, 0.5, 0.0),
            MotionSample(1000, 30.0, 0.0, 0.0, 30.0, 0.0, 0.0, 0.9, 0.0),
        ]
        result = analyze_motion(samples, targets_hit=3, target_goal=3, base_points_reward=100)
        self.assertGreaterEqual(result["movement_range_cm"], 30.0)
        self.assertGreater(result["accuracy_percent"], 50.0)
        self.assertEqual(result["completion_percent"], 100.0)
        self.assertGreaterEqual(result["points_earned"], 10)

    def test_progress_prediction_detects_positive_trend(self):
        r1 = ExerciseResult(accuracy_percent=70.0, movement_range_cm=35.0)
        r2 = ExerciseResult(accuracy_percent=78.0, movement_range_cm=40.0)
        r3 = ExerciseResult(accuracy_percent=86.0, movement_range_cm=45.0)
        trend = analyze_trends([r1, r2, r3])
        self.assertAlmostEqual(trend["accuracy_slope"], 8.0, places=2)
        self.assertAlmostEqual(trend["range_slope"], 5.0, places=2)
        self.assertGreater(trend["next_estimated_accuracy"], 86.0)
