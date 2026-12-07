"""MediaPipe Face Mesh (468 landmarks) tracker extracting EAR, MAR, Head Pose, and frame brightness."""
from dataclasses import dataclass
from typing import Optional

import cv2
import numpy as np

from edge_core.detection.head_pose import estimate_head_pose
from edge_core.detection.metrics import calculate_ear, calculate_mar

# MediaPipe Face Mesh landmark indices
LEFT_EYE_IDX = [33, 160, 158, 133, 153, 144]
RIGHT_EYE_IDX = [362, 385, 387, 263, 373, 380]
MOUTH_IDX = [13, 14, 78, 308]  # top, bottom, left, right
POSE_IDX = [1, 152, 33, 263, 61, 291]  # nose, chin, left eye, right eye, mouth corners


@dataclass
class BiometricObservation:
    face_detected: bool
    ear: float = 0.0
    mar: float = 0.0
    pitch: float = 0.0
    yaw: float = 0.0
    v_mean: float = 0.0


class MediaPipeTracker:
    """Thin wrapper around MediaPipe FaceMesh with zero DB or UI dependencies."""

    def __init__(self, max_num_faces: int = 1, refine_landmarks: bool = True) -> None:
        import mediapipe as mp  # Lazy import so unit tests without mediapipe still run

        self._face_mesh = mp.solutions.face_mesh.FaceMesh(
            max_num_faces=max_num_faces,
            refine_landmarks=refine_landmarks,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5,
        )

    @staticmethod
    def compute_brightness(frame_bgr: np.ndarray) -> float:
        hsv = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2HSV)
        return float(np.mean(hsv[:, :, 2]))

    def process_frame(self, frame_bgr: np.ndarray) -> BiometricObservation:
        height, width = frame_bgr.shape[:2]
        v_mean = self.compute_brightness(frame_bgr)
        rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        results = self._face_mesh.process(rgb)

        if not results.multi_face_landmarks:
            return BiometricObservation(face_detected=False, v_mean=round(v_mean, 2))

        landmarks = results.multi_face_landmarks[0].landmark

        def _pt(idx: int):
            lm = landmarks[idx]
            return (lm.x * width, lm.y * height)

        left_ear = calculate_ear([_pt(i) for i in LEFT_EYE_IDX])
        right_ear = calculate_ear([_pt(i) for i in RIGHT_EYE_IDX])
        avg_ear = (left_ear + right_ear) / 2.0
        mar = calculate_mar([_pt(i) for i in MOUTH_IDX])
        pitch, yaw = estimate_head_pose([_pt(i) for i in POSE_IDX], width, height)

        return BiometricObservation(
            face_detected=True,
            ear=round(avg_ear, 4),
            mar=round(mar, 4),
            pitch=pitch,
            yaw=yaw,
            v_mean=round(v_mean, 2),
        )

    def close(self) -> None:
        if self._face_mesh is not None:
            self._face_mesh.close()
