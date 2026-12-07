"""Dynamic 3-second eye calibration (EyeCalibration) to establish individualized EAR threshold."""
from statistics import median
import time
from typing import List, Optional


class EyeCalibration:
    """Collect valid EAR samples over duration_seconds and set EAR_thresh = ratio * median(EAR)."""

    def __init__(
        self,
        duration_seconds: float = 3.0,
        threshold_ratio: float = 0.75,
        default_threshold: float = 0.22,
        min_valid_ear: float = 0.12,
    ) -> None:
        self.duration_seconds = duration_seconds
        self.threshold_ratio = threshold_ratio
        self.default_threshold = default_threshold
        self.min_valid_ear = min_valid_ear

        self._samples: List[float] = []
        self._start_time: Optional[float] = None
        self.is_calibrated: bool = False
        self.ear_base: Optional[float] = None
        self.ear_threshold: float = default_threshold

    def reset(self) -> None:
        self._samples.clear()
        self._start_time = None
        self.is_calibrated = False
        self.ear_base = None
        self.ear_threshold = self.default_threshold

    def progress(self, now: Optional[float] = None) -> float:
        if self.is_calibrated:
            return 1.0
        if self._start_time is None:
            return 0.0
        current = time.monotonic() if now is None else now
        elapsed = max(0.0, current - self._start_time)
        return min(1.0, elapsed / max(self.duration_seconds, 1e-3))

    def update(self, ear_value: float, now: Optional[float] = None) -> bool:
        """Feed one EAR sample during calibration. Returns True once calibration finishes."""
        if self.is_calibrated:
            return True

        current = time.monotonic() if now is None else now
        if self._start_time is None:
            self._start_time = current

        if ear_value >= self.min_valid_ear:
            self._samples.append(float(ear_value))

        if (current - self._start_time) >= self.duration_seconds:
            if self._samples:
                self.ear_base = float(median(self._samples))
                self.ear_threshold = round(self.ear_base * self.threshold_ratio, 4)
            else:
                self.ear_base = round(self.default_threshold / self.threshold_ratio, 4)
                self.ear_threshold = self.default_threshold
            self.is_calibrated = True
            return True

        return False
