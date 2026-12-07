"""Night-mode In-Cabin HUD renderer (1-Second Glanceability)."""
from typing import Optional

import cv2
import numpy as np

from edge_core.detection.analyzer import AnalysisResult

COLOR_SAFE = (129, 185, 16)     # #10B981 (BGR)
COLOR_WARN = (11, 158, 245)     # #F59E0B (BGR)
COLOR_DANGER = (68, 68, 239)    # #EF4444 (BGR)
COLOR_CYAN = (212, 182, 6)      # #06B6D4 (BGR)
COLOR_SURFACE = (22, 13, 9)     # #090D16 (BGR)
COLOR_TEXT = (252, 250, 248)


def render_hud(
    frame_bgr: np.ndarray,
    *,
    fps: float,
    device_code: str,
    paused: bool,
    calibrating: bool,
    calib_progress: float,
    ear_threshold: float,
    outbox_pending: int,
    result: Optional[AnalysisResult],
    rest_stop_banner: Optional[str] = None,
) -> np.ndarray:
    canvas = frame_bgr.copy()
    h, w = canvas.shape[:2]

    border_color = COLOR_SAFE
    status_label = "AWAKE"
    if paused:
        border_color = COLOR_CYAN
        status_label = "PAUSED ([2] Resume)"
    elif calibrating:
        border_color = COLOR_CYAN
        status_label = f"CALIBRATING {int(calib_progress * 100)}%"
    elif result is not None:
        status_label = result.state
        if result.state == "DROWSY":
            border_color = COLOR_DANGER
        elif result.state in ("FATIGUED", "DISTRACTED") or result.face_lost:
            border_color = COLOR_WARN

    # Outer safety status border
    cv2.rectangle(canvas, (0, 0), (w - 1, h - 1), border_color, 8)

    # Top Night-mode telemetry bar
    overlay = canvas.copy()
    cv2.rectangle(overlay, (0, 0), (w, 68), COLOR_SURFACE, -1)
    cv2.addWeighted(overlay, 0.78, canvas, 0.22, 0, canvas)

    cv2.putText(
        canvas,
        f"SleepAlert [{device_code}] | {status_label} | FPS: {fps:.1f} | Outbox: {outbox_pending}",
        (18, 28),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        border_color,
        2,
    )
    if result is not None:
        cv2.putText(
            canvas,
            f"EAR: {result.ear:.2f} (Thr {ear_threshold:.2f}) | PERCLOS: {result.perclos*100:.1f}% | "
            f"MAR: {result.mar:.2f} | Pitch: {result.pitch:.1f} | Yaw: {result.yaw:.1f}",
            (18, 56),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            COLOR_TEXT,
            1,
        )

    # Fail-safe & Rest-stop bottom banner
    banner_text = None
    if result and result.face_lost:
        banner_text = "FAIL-SAFE: KHONG PHAT HIEN KHUON MAT (>3s)!"
    elif result and result.low_light:
        banner_text = "CANH BAO: ANH SANG YEU (LOW LIGHT)"
    elif rest_stop_banner:
        banner_text = rest_stop_banner

    if banner_text:
        cv2.rectangle(canvas, (0, h - 42), (w, h), COLOR_SURFACE, -1)
        cv2.putText(canvas, banner_text, (18, h - 14), cv2.FONT_HERSHEY_SIMPLEX, 0.6, COLOR_WARN, 2)

    return canvas
