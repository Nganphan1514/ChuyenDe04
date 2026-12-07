import unittest

from edge_core.detection import calculate_ear, calculate_mar, calculate_perclos


class MetricsTests(unittest.TestCase):
    def test_ear_from_six_landmarks(self):
        points = [(0, 0), (1, 1), (3, 1), (4, 0), (3, -1), (1, -1)]
        self.assertAlmostEqual(calculate_ear(points), 0.5)

    def test_ear_rejects_incomplete_landmarks(self):
        with self.assertRaises(ValueError):
            calculate_ear([(0, 0)] * 5)

    def test_ear_handles_zero_eye_width(self):
        points = [(0, 0), (1, 1), (3, 1), (0, 0), (3, -1), (1, -1)]
        self.assertEqual(calculate_ear(points), 0.0)

    def test_mar_from_four_landmarks(self):
        points = [(2, 1), (2, -1), (0, 0), (4, 0)]
        self.assertAlmostEqual(calculate_mar(points), 0.5)

    def test_mar_rejects_incomplete_landmarks(self):
        with self.assertRaises(ValueError):
            calculate_mar([(0, 0)] * 3)

    def test_mar_handles_zero_mouth_width(self):
        points = [(2, 1), (2, -1), (0, 0), (0, 0)]
        self.assertEqual(calculate_mar(points), 0.0)

    def test_perclos_for_a_300_frame_history(self):
        cases = [(0, 0.0), (45, 0.15), (75, 0.25), (300, 1.0)]
        for closed_frames, expected_ratio in cases:
            with self.subTest(closed_frames=closed_frames):
                history = [True] * closed_frames + [False] * (300 - closed_frames)
                self.assertAlmostEqual(calculate_perclos(history), expected_ratio)

    def test_perclos_handles_empty_history(self):
        self.assertEqual(calculate_perclos([]), 0.0)
