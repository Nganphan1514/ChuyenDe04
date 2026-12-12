"""Decoupled SleepAlert Edge Vision Unit Runner (< 220 lines, zero central DB dependencies).

Controls:
    [1] Pause monitoring
    [2] Resume & re-run 3-second dynamic eye calibration
    [q] Quit safely
"""
from datetime import datetime, timezone
import threading
import time
from typing import List, Optional
import uuid

import cv2

from edge_core.alerts.rest_stop_service import RestStop, RestStopService
from edge_core.alerts.snapshot import save_violation_snapshot
from edge_core.alerts.voice_engine import AsyncAudioEngine
from edge_core.config.settings import settings
from edge_core.detection.analyzer import AnalysisResult, DrowsinessAnalyzer
from edge_core.detection.calibration import EyeCalibration
from edge_core.detection.mediapipe_tracker import MediaPipeTracker
from edge_core.hud.renderer import render_hud
from edge_core.sync.api_client import EdgeApiClient
from edge_core.sync.offline_outbox import OfflineOutbox


class EdgeRunner:
    def __init__(self) -> None:
        self.tracker = MediaPipeTracker()
        self.calibrator = EyeCalibration(
            duration_seconds=settings.CALIBRATION_DURATION_SECONDS,
            threshold_ratio=settings.CALIBRATION_RATIO,
            default_threshold=settings.DEFAULT_EAR_THRESHOLD,
        )
        self.analyzer = DrowsinessAnalyzer(settings)
        self.audio = AsyncAudioEngine(
            siren_cooldown=settings.SIREN_COOLDOWN_SECONDS,
            warning_cooldown=settings.AUDIO_COOLDOWN_SECONDS,
        )
        self.rest_stop = RestStopService()
        self.outbox = OfflineOutbox(settings.OUTBOX_DB_PATH, max_retries=settings.MAX_OUTBOX_RETRIES)
        self.api_client = EdgeApiClient(
            base_url=settings.BACKEND_URL,
            device_code=settings.DEVICE_CODE,
            device_key=settings.DEVICE_KEY,
        )

        self._stop_event = threading.Event()
        self._current_fps: float = 0.0
        self._camera_ok: bool = True
        self._fatigue_timestamps: List[float] = []
        self._rest_stop_banner: Optional[str] = None
        self._last_event_enqueued_at: float = 0.0

    def _start_background_workers(self) -> None:
        threading.Thread(target=self._outbox_flush_loop, name="OutboxFlushWorker", daemon=True).start()
        threading.Thread(target=self._heartbeat_loop, name="HeartbeatWorker", daemon=True).start()

    def _outbox_flush_loop(self) -> None:
        while not self._stop_event.is_set():
            pending = self.outbox.fetch_pending(limit=10)
            for item in pending:
                ok, info = self.api_client.send_alert(item.payload, item.snapshot_path)
                if ok:
                    self.outbox.mark_sent(item.event_id)
                else:
                    self.outbox.mark_failed(item.event_id, info)
                    break  # Backend unreachable; retry on next flush cycle
            self._stop_event.wait(settings.OUTBOX_FLUSH_INTERVAL_SECONDS)

    def _heartbeat_loop(self) -> None:
        while not self._stop_event.is_set():
            pending_cnt = self.outbox.count_by_status("PENDING")
            self.api_client.send_heartbeat(
                fps=self._current_fps,
                outbox_pending=pending_cnt,
                camera_ok=self._camera_ok,
            )
            self._stop_event.wait(settings.HEARTBEAT_INTERVAL_SECONDS)

    def _on_rest_stop_found(self, stop: RestStop) -> None:
        self._rest_stop_banner = f"Goi y tram dung: {stop.name} ({stop.distance_km:.1f} km)"
        self.audio.trigger_rest_recommendation(stop.name, stop.distance_km)

    def _handle_result(self, frame_bgr, result: AnalysisResult) -> None:
        now = time.monotonic()
        if result.face_lost:
            self.audio.trigger_face_lost()
            self._enqueue_alert_event(
                frame_bgr, result, now, capture_snapshot=True, alert_type_override="FACE_LOST"
            )
            return

        if result.state == "DROWSY":
            self.audio.trigger_critical_siren()
            self._enqueue_alert_event(frame_bgr, result, now, capture_snapshot=True)
        elif result.state == "DISTRACTED":
            self.audio.trigger_fatigue_warning("Vui lòng chú ý quan sát đường phía trước!")
            self._enqueue_alert_event(frame_bgr, result, now, capture_snapshot=True)
        elif result.state == "FATIGUED":
            self.audio.trigger_fatigue_warning("Bạn có dấu hiệu mệt mỏi, hãy tập trung!")
            self._enqueue_alert_event(frame_bgr, result, now, capture_snapshot=False)
            self._record_fatigue_and_suggest_rest(now)

    def _record_fatigue_and_suggest_rest(self, now: float) -> None:
        self._fatigue_timestamps = [t for t in self._fatigue_timestamps if (now - t) <= 900.0]
        if not self._fatigue_timestamps or (now - self._fatigue_timestamps[-1]) > 30.0:
            self._fatigue_timestamps.append(now)
        if len(self._fatigue_timestamps) >= 2:
            self.rest_stop.find_nearest_async(self._on_rest_stop_found)
            self._fatigue_timestamps.clear()

    def _enqueue_alert_event(
        self,
        frame_bgr,
        result: AnalysisResult,
        now: float,
        capture_snapshot: bool,
        alert_type_override: Optional[str] = None,
    ) -> None:
        if (now - self._last_event_enqueued_at) < 5.0:
            return
        self._last_event_enqueued_at = now
        event_id = str(uuid.uuid4())
        snap_path = (
            save_violation_snapshot(frame_bgr, event_id, settings.SNAPSHOT_DIR)
            if capture_snapshot
            else None
        )
        payload = {
            "event_id": event_id,
            "alert_type": alert_type_override or result.state,
            "severity": result.severity,
            "ear_value": result.ear,
            "mar_value": result.mar,
            "perclos_value": result.perclos,
            "head_pitch": result.pitch,
            "head_yaw": result.yaw,
            "occurred_at": datetime.now(timezone.utc).isoformat(),
        }
        self.outbox.enqueue(payload, snapshot_path=snap_path, event_id=event_id)

    def run(self) -> None:
        cap = cv2.VideoCapture(settings.CAMERA_SOURCE)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, settings.FRAME_WIDTH)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, settings.FRAME_HEIGHT)
        if not cap.isOpened():
            self._camera_ok = False
            raise RuntimeError(f"Cannot open camera source {settings.CAMERA_SOURCE}")

        self._start_background_workers()
        paused = False
        prev_time = time.monotonic()

        try:
            while True:
                ok, frame = cap.read()
                if not ok:
                    self._camera_ok = False
                    break
                self._camera_ok = True

                now = time.monotonic()
                dt = max(now - prev_time, 1e-4)
                self._current_fps = 0.85 * self._current_fps + 0.15 * (1.0 / dt)
                prev_time = now

                result: Optional[AnalysisResult] = None
                if not paused:
                    obs = self.tracker.process_frame(frame)
                    if not self.calibrator.is_calibrated:
                        if obs.face_detected and self.calibrator.update(obs.ear, now=now):
                            self.audio.trigger_calibration_done()
                    else:
                        result = self.analyzer.update(
                            face_detected=obs.face_detected,
                            ear=obs.ear,
                            mar=obs.mar,
                            pitch=obs.pitch,
                            yaw=obs.yaw,
                            ear_threshold=self.calibrator.ear_threshold,
                            v_mean=obs.v_mean,
                            now=now,
                        )
                        self._handle_result(frame, result)

                hud_frame = render_hud(
                    frame,
                    fps=self._current_fps,
                    device_code=settings.DEVICE_CODE,
                    paused=paused,
                    calibrating=not self.calibrator.is_calibrated,
                    calib_progress=self.calibrator.progress(now=now),
                    ear_threshold=self.calibrator.ear_threshold,
                    outbox_pending=self.outbox.count_by_status("PENDING"),
                    result=result,
                    rest_stop_banner=self._rest_stop_banner,
                )
                cv2.imshow("SleepAlert Edge HUD", hud_frame)

                key = cv2.waitKey(1) & 0xFF
                if key == ord("q"):
                    break
                if key == ord("1"):
                    paused = True
                elif key == ord("2"):
                    paused = False
                    self.calibrator.reset()
                    self.analyzer.reset()
        finally:
            self._stop_event.set()
            cap.release()
            cv2.destroyAllWindows()
            self.tracker.close()
            self.audio.stop()
            self.outbox.close()


if __name__ == "__main__":
    EdgeRunner().run()
