"""3D Head Pose estimation (Pitch, Yaw) using OpenCV solvePnP from 6 canonical facial landmarks."""
from typing import Sequence, Tuple

import cv2
import numpy as np

# Canonical 3D face model points (nose tip, chin, left eye corner, right eye corner, mouth corners)
MODEL_POINTS_3D = np.array(
    [
        (0.0, 0.0, 0.0),          # Nose tip
        (0.0, -330.0, -65.0),     # Chin
        (-225.0, 170.0, -135.0),  # Left eye outer corner
        (225.0, 170.0, -135.0),   # Right eye outer corner
        (-150.0, -150.0, -125.0), # Left mouth corner
        (150.0, -150.0, -125.0),  # Right mouth corner
    ],
    dtype=np.float64,
)


def estimate_head_pose(
    image_points_2d: Sequence[Tuple[float, float]],
    frame_width: int,
    frame_height: int,
) -> Tuple[float, float]:
    """Return (pitch_degrees, yaw_degrees) via solvePnP. Negative pitch = nodding downward."""
    if len(image_points_2d) < 6:
        raise ValueError("Need 6 facial 2D landmarks to estimate head pose")

    points_2d = np.array(image_points_2d[:6], dtype=np.float64)
    focal_length = float(frame_width)
    center = (frame_width / 2.0, frame_height / 2.0)
    camera_matrix = np.array(
        [
            [focal_length, 0.0, center[0]],
            [0.0, focal_length, center[1]],
            [0.0, 0.0, 1.0],
        ],
        dtype=np.float64,
    )
    dist_coeffs = np.zeros((4, 1), dtype=np.float64)

    success, rotation_vec, _ = cv2.solvePnP(
        MODEL_POINTS_3D,
        points_2d,
        camera_matrix,
        dist_coeffs,
        flags=cv2.SOLVEPNP_ITERATIVE,
    )
    if not success:
        return 0.0, 0.0

    rotation_mat, _ = cv2.Rodrigues(rotation_vec)
    angles, _, _, _, _, _ = cv2.RQDecomp3x3(rotation_mat)
    pitch = float(angles[0])
    yaw = float(angles[1])
    return round(pitch, 2), round(yaw, 2)
