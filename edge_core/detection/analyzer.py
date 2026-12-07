"""Pure rule-based multi-metric drowsiness & distraction analyzer (no SVM, no DB/UI coupling)."""
from collections import deque
from dataclasses import dataclass
import time
from typing import Deque, Optional

from edge_core.config.settings import SystemSettings, settings as default_settings
from edge_core.detection.metrics import calculate_perclos


@dataclass
class AnalysisResult:
    state: str  # AWAKE | DISTRACTED | FATIGUED | DROWSY
    severity: str  # LOW | MEDIUM | HIGH | CRITICAL
    ear: float
    mar: float
    perclos: float
    pitch: float
    yaw: float
    eyes_closed_seconds: float
    face_lost: bool
    low_light: bool
    reason: str


class DrowsinessAnalyzer:
    """Classify driver state into AWAKE, DISTRACTED, FATIGUED, DROWSY using deterministic rules."""

    def __init__(self, cfg: Optional[SystemSettings] = None) -> None:
        self.cfg = cfg or default_settings
        self._eye_window: Deque[bool] = deque(maxlen=self.cfg.PERCLOS_WINDOW_SIZE)
        self._eyes_closed_since: Optional[float] = None
        self._eyes_open_since: Optional[float] = None
        self._pitch_down_since: Optional[float] = None
        self._yaw_away_since: Optional[float] = None
        self._face_lost_since: Optional[float] = None
        self._yawn_frames: int = 0
        self._siren_latched: bool = False

    def reset(self) -> None:
        self._eye_window.clear()
        self._eyes_closed_since = None
        self._eyes_open_since = None
        self._pitch_down_since = None
        self._yaw_away_since = None
        self._face_lost_since = None
        self._yawn_frames = 0
        self._siren_latched = False

    def update(
        self,
        *,
        face_detected: bool,
        ear: float,
        mar: float,
        pitch: float,
        yaw: float,
        ear_threshold: float,
        v_mean: float = 100.0,
        now: Optional[float] = None,
    ) -> AnalysisResult:
        ts = time.monotonic() if now is None else now
        low_light = v_mean < self.cfg.LOW_LIGHT_V_MEAN

        if not face_detected:
            if self._face_lost_since is None:
                self._face_lost_since = ts
            lost_sec = ts - self._face_lost_since
            face_lost = lost_sec >= self.cfg.FACE_LOST_SECONDS
            return AnalysisResult(
                state="AWAKE",
                severity="MEDIUM" if face_lost else "LOW",
                ear=0.0,
                mar=0.0,
                perclos=self._current_perclos(),
                pitch=0.0,
                yaw=0.0,
                eyes_closed_seconds=0.0,
                face_lost=face_lost,
                low_light=low_light,
                reason="FACE_LOST" if face_lost else "FACE_SEARCHING",
            )

        self._face_lost_since = None

        # 1. Eye closure & PERCLOS tracking
        is_closed = ear < ear_threshold
        self._eye_window.append(is_closed)

        if is_closed:
            if self._eyes_closed_since is None:
                self._eyes_closed_since = ts
            self._eyes_open_since = None
            eyes_closed_sec = ts - self._eyes_closed_since
        else:
            eyes_closed_sec = 0.0
            self._eyes_closed_since = None
            if self._siren_latched:
                if self._eyes_open_since is None:
                    self._eyes_open_since = ts
                if (ts - self._eyes_open_since) >= self.cfg.EYE_REOPEN_RESET_SECONDS:
                    self._siren_latched = False

        perclos = self._current_perclos()

        # 2. Yawn tracking
        if mar > self.cfg.DEFAULT_MAR_THRESHOLD:
            self._yawn_frames += 1
        else:
            self._yawn_frames = 0

        # 3. Head Pose distraction tracking
        if pitch < self.cfg.PITCH_HEAD_DOWN_THRESHOLD:
            if self._pitch_down_since is None:
                self._pitch_down_since = ts
            pitch_down_sec = ts - self._pitch_down_since
        else:
            self._pitch_down_since = None
            pitch_down_sec = 0.0

        if abs(yaw) > self.cfg.YAW_DISTRACTION_THRESHOLD:
            if self._yaw_away_since is None:
                self._yaw_away_since = ts
            yaw_away_sec = ts - self._yaw_away_since
        else:
            self._yaw_away_since = None
            yaw_away_sec = 0.0

        # 4. Priority-ordered 4-state rule classification
        if (
            eyes_closed_sec >= self.cfg.DROWSY_TIME_THRESHOLD
            or perclos >= self.cfg.PERCLOS_CRITICAL_THRESHOLD
            or self._siren_latched
        ):
            self._siren_latched = True
            return AnalysisResult(
                state="DROWSY",
                severity="CRITICAL",
                ear=ear,
                mar=mar,
                perclos=perclos,
                pitch=pitch,
                yaw=yaw,
                eyes_closed_seconds=round(eyes_closed_sec, 2),
                face_lost=False,
                low_light=low_light,
                reason="MICROSLEEP_OR_CRITICAL_PERCLOS",
            )

        if (
            pitch_down_sec >= self.cfg.PITCH_DISTRACTION_SECONDS
            or yaw_away_sec >= self.cfg.YAW_DISTRACTION_SECONDS
        ):
            return AnalysisResult(
                state="DISTRACTED",
                severity="HIGH",
                ear=ear,
                mar=mar,
                perclos=perclos,
                pitch=pitch,
                yaw=yaw,
                eyes_closed_seconds=round(eyes_closed_sec, 2),
                face_lost=False,
                low_light=low_light,
                reason="HEAD_POSE_DISTRACTION",
            )

        if (
            perclos >= self.cfg.PERCLOS_WARNING_THRESHOLD
            or self._yawn_frames >= self.cfg.YAWN_CONSECUTIVE_FRAMES
        ):
            return AnalysisResult(
                state="FATIGUED",
                severity="MEDIUM",
                ear=ear,
                mar=mar,
                perclos=perclos,
                pitch=pitch,
                yaw=yaw,
                eyes_closed_seconds=round(eyes_closed_sec, 2),
                face_lost=False,
                low_light=low_light,
                reason="PERCLOS_OR_YAWNING",
            )

        return AnalysisResult(
            state="AWAKE",
            severity="LOW",
            ear=ear,
            mar=mar,
            perclos=perclos,
            pitch=pitch,
            yaw=yaw,
            eyes_closed_seconds=round(eyes_closed_sec, 2),
            face_lost=False,
            low_light=low_light,
            reason="NORMAL",
        )

    def _current_perclos(self) -> float:
        if len(self._eye_window) < self.cfg.PERCLOS_MIN_FRAMES:
            return 0.0
        return round(calculate_perclos(self._eye_window), 4)
