"""Automated Unit Tests for Rule-Based 4-State DrowsinessAnalyzer & Edge Fail-Safe."""
import unittest

from edge_core.config.settings import SystemSettings
from edge_core.detection.analyzer import DrowsinessAnalyzer


class TestDrowsinessAnalyzer(unittest.TestCase):
    def setUp(self):
        self.cfg = SystemSettings(
            PERCLOS_WINDOW_SIZE=20,
            PERCLOS_MIN_FRAMES=10,
            DROWSY_TIME_THRESHOLD=1.5,
            EYE_REOPEN_RESET_SECONDS=0.5,
            PITCH_DISTRACTION_SECONDS=2.0,
            YAW_DISTRACTION_SECONDS=2.5,
            YAWN_CONSECUTIVE_FRAMES=5,
            FACE_LOST_SECONDS=3.0,
            LOW_LIGHT_V_MEAN=30.0,
        )
        self.analyzer = DrowsinessAnalyzer(self.cfg)

    def test_normal_awake_state(self):
        res = self.analyzer.update(
            face_detected=True, ear=0.32, mar=0.20, pitch=0.0, yaw=0.0, ear_threshold=0.22, now=1.0
        )
        self.assertEqual(res.state, "AWAKE")
        self.assertFalse(res.face_lost)
        self.assertFalse(res.low_light)

    def test_microsleep_drowsy_after_1_5s_and_reset_on_reopen(self):
        self.analyzer.update(
            face_detected=True, ear=0.12, mar=0.20, pitch=0.0, yaw=0.0, ear_threshold=0.22, now=10.0
        )
        mid = self.analyzer.update(
            face_detected=True, ear=0.12, mar=0.20, pitch=0.0, yaw=0.0, ear_threshold=0.22, now=11.0
        )
        self.assertNotEqual(mid.state, "DROWSY")

        drowsy = self.analyzer.update(
            face_detected=True, ear=0.12, mar=0.20, pitch=0.0, yaw=0.0, ear_threshold=0.22, now=11.6
        )
        self.assertEqual(drowsy.state, "DROWSY")
        self.assertEqual(drowsy.severity, "CRITICAL")

        # Eyes reopen briefly (<0.5s) -> siren stays latched
        still_latched = self.analyzer.update(
            face_detected=True, ear=0.32, mar=0.20, pitch=0.0, yaw=0.0, ear_threshold=0.22, now=11.8
        )
        self.assertEqual(still_latched.state, "DROWSY")

        # Eyes stay open >= 0.5s -> resets to AWAKE
        recovered = self.analyzer.update(
            face_detected=True, ear=0.32, mar=0.20, pitch=0.0, yaw=0.0, ear_threshold=0.22, now=12.4
        )
        self.assertEqual(recovered.state, "AWAKE")

    def test_distracted_on_head_down_pitch(self):
        self.analyzer.update(
            face_detected=True, ear=0.30, mar=0.20, pitch=-24.0, yaw=0.0, ear_threshold=0.22, now=20.0
        )
        res = self.analyzer.update(
            face_detected=True, ear=0.30, mar=0.20, pitch=-24.0, yaw=0.0, ear_threshold=0.22, now=22.1
        )
        self.assertEqual(res.state, "DISTRACTED")

    def test_fatigued_on_yawning(self):
        res = None
        for i in range(5):
            res = self.analyzer.update(
                face_detected=True, ear=0.30, mar=0.72, pitch=0.0, yaw=0.0, ear_threshold=0.22, now=30.0 + i * 0.1
            )
        self.assertEqual(res.state, "FATIGUED")

    def test_failsafe_face_lost_and_low_light(self):
        self.analyzer.update(
            face_detected=False, ear=0.0, mar=0.0, pitch=0.0, yaw=0.0, ear_threshold=0.22, v_mean=20.0, now=40.0
        )
        res = self.analyzer.update(
            face_detected=False, ear=0.0, mar=0.0, pitch=0.0, yaw=0.0, ear_threshold=0.22, v_mean=20.0, now=43.2
        )
        self.assertTrue(res.face_lost)
        self.assertTrue(res.low_light)


if __name__ == "__main__":
    unittest.main()
