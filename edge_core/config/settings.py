"""Edge Vision Unit configuration loaded from environment variables (zero DB dependencies)."""
from dataclasses import dataclass
import os
from typing import Union

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass


def _env_float(name: str, default: float) -> float:
    try:
        return float(os.getenv(name, str(default)))
    except ValueError:
        return default


def _env_int(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, str(default)))
    except ValueError:
        return default


def _env_camera_source() -> Union[int, str]:
    raw = os.getenv("EDGE_CAMERA_SOURCE") or os.getenv("EDGE_CAMERA_INDEX", "0")
    raw = raw.strip()
    if raw.isdigit():
        return int(raw)
    return raw


@dataclass
class SystemSettings:
    # Camera settings (supports integer webcam index OR rtsp:// stream URL)
    CAMERA_INDEX: int = _env_int("EDGE_CAMERA_INDEX", 0)
    CAMERA_SOURCE: Union[int, str] = _env_camera_source()
    FRAME_WIDTH: int = _env_int("EDGE_FRAME_WIDTH", 1280)
    FRAME_HEIGHT: int = _env_int("EDGE_FRAME_HEIGHT", 720)
    FPS_TARGET: int = _env_int("EDGE_FPS_TARGET", 30)

    # Calibration & Detection Thresholds (Rule-based MVP)
    CALIBRATION_DURATION_SECONDS: float = _env_float("EDGE_CALIBRATION_SECONDS", 3.0)
    CALIBRATION_RATIO: float = _env_float("EDGE_CALIBRATION_RATIO", 0.75)
    DEFAULT_EAR_THRESHOLD: float = _env_float("EDGE_DEFAULT_EAR_THRESHOLD", 0.22)
    DEFAULT_MAR_THRESHOLD: float = _env_float("EDGE_DEFAULT_MAR_THRESHOLD", 0.60)
    PERCLOS_WINDOW_SIZE: int = _env_int("EDGE_PERCLOS_WINDOW_SIZE", 300)
    PERCLOS_MIN_FRAMES: int = _env_int("EDGE_PERCLOS_MIN_FRAMES", 120)
    PERCLOS_WARNING_THRESHOLD: float = _env_float("EDGE_PERCLOS_WARN", 0.15)
    PERCLOS_CRITICAL_THRESHOLD: float = _env_float("EDGE_PERCLOS_CRIT", 0.25)

    # Head Pose Thresholds (degrees & seconds)
    PITCH_HEAD_DOWN_THRESHOLD: float = _env_float("EDGE_PITCH_THRESHOLD", -20.0)
    PITCH_DISTRACTION_SECONDS: float = _env_float("EDGE_PITCH_SECONDS", 2.0)
    YAW_DISTRACTION_THRESHOLD: float = _env_float("EDGE_YAW_THRESHOLD", 25.0)
    YAW_DISTRACTION_SECONDS: float = _env_float("EDGE_YAW_SECONDS", 2.5)

    # Drowsiness & Fail-safe Thresholds
    DROWSY_TIME_THRESHOLD: float = _env_float("EDGE_DROWSY_SECONDS", 1.5)
    EYE_REOPEN_RESET_SECONDS: float = _env_float("EDGE_REOPEN_SECONDS", 0.5)
    YAWN_CONSECUTIVE_FRAMES: int = _env_int("EDGE_YAWN_FRAMES", 20)
    FACE_LOST_SECONDS: float = _env_float("EDGE_FACE_LOST_SECONDS", 3.0)
    LOW_LIGHT_V_MEAN: float = _env_float("EDGE_LOW_LIGHT_V_MEAN", 30.0)

    # Alert Cooldowns
    AUDIO_COOLDOWN_SECONDS: float = _env_float("EDGE_AUDIO_COOLDOWN", 20.0)
    SIREN_COOLDOWN_SECONDS: float = _env_float("EDGE_SIREN_COOLDOWN", 1.0)

    # REST API & Offline Outbox (Edge NEVER connects to PostgreSQL)
    BACKEND_URL: str = os.getenv("EDGE_BACKEND_URL", "http://127.0.0.1:8000/api/v1")
    DEVICE_CODE: str = os.getenv("EDGE_DEVICE_CODE", "CAM-01")
    DEVICE_KEY: str = os.getenv("EDGE_DEVICE_KEY", "sa_dev_demo_key_cam01")
    OUTBOX_DB_PATH: str = os.getenv("EDGE_OUTBOX_DB", "storage/edge_outbox.sqlite3")
    SNAPSHOT_DIR: str = os.getenv("EDGE_SNAPSHOT_DIR", "storage/edge_snapshots")
    OUTBOX_FLUSH_INTERVAL_SECONDS: float = _env_float("EDGE_OUTBOX_FLUSH_SECONDS", 15.0)
    HEARTBEAT_INTERVAL_SECONDS: float = _env_float("EDGE_HEARTBEAT_SECONDS", 20.0)
    MAX_OUTBOX_RETRIES: int = _env_int("EDGE_MAX_OUTBOX_RETRIES", 5)


settings = SystemSettings()
