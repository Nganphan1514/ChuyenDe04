"""Automated Unit Tests for Edge CV Metrics (EAR, MAR, PERCLOS) and 3-second EyeCalibration."""
import unittest

from edge_core.detection.calibration import EyeCalibration
from edge_core.detection.metrics import calculate_ear, calculate_mar, calculate_perclos


class TestEdgeMetricsAndCalibration(unittest.TestCase):
    def test_ear_open_eye_vs_closed_eye(self):
        open_eye = [(0, 0), (1, 1.5), (2, 1.5), (3, 0), (2, -1.5), (1, -1.5)]
        closed_eye = [(0, 0), (1, 0.2), (2, 0.2), (3, 0), (2, -0.2), (1, -0.2)]
        self.assertGreater(calculate_ear(open_eye), 0.30)
        self.assertLess(calculate_ear(closed_eye), 0.15)

    def test_ear_invalid_landmark_count_raises(self):
        with self.assertRaises(ValueError):
            calculate_ear([(0, 0), (1, 1)])

    def test_mar_yawn_vs_neutral(self):
        neutral = [(0, 0.2), (0, -0.2), (-2, 0), (2, 0)]
        yawn = [(0, 1.5), (0, -1.5), (-2, 0), (2, 0)]
        self.assertLess(calculate_mar(neutral), 0.25)
        self.assertGreater(calculate_mar(yawn), 0.60)

    def test_perclos_calculation(self):
        self.assertEqual(calculate_perclos([]), 0.0)
        history = [True] * 75 + [False] * 225
        self.assertAlmostEqual(calculate_perclos(history), 0.25, places=4)

    def test_eye_calibration_3_seconds_median_threshold(self):
        cal = EyeCalibration(duration_seconds=3.0, threshold_ratio=0.75)
        self.assertFalse(cal.is_calibrated)
        self.assertFalse(cal.update(0.30, now=10.0))
        self.assertFalse(cal.update(0.32, now=11.0))
        self.assertFalse(cal.update(0.28, now=12.0))
        self.assertTrue(cal.update(0.30, now=13.1))
        self.assertTrue(cal.is_calibrated)
        self.assertAlmostEqual(cal.ear_base, 0.30, places=3)
        self.assertAlmostEqual(cal.ear_threshold, 0.225, places=3)

    def test_eye_calibration_reset(self):
        cal = EyeCalibration(duration_seconds=1.0, default_threshold=0.22)
        cal.update(0.32, now=0.0)
        cal.update(0.32, now=1.2)
        self.assertTrue(cal.is_calibrated)
        cal.reset()
        self.assertFalse(cal.is_calibrated)
        self.assertEqual(cal.ear_threshold, 0.22)


if __name__ == "__main__":
    unittest.main()
