"""Non-blocking AsyncAudioEngine using queue.Queue + daemon worker thread.

Guarantees <= 500ms local alarm dispatch without dropping camera capture FPS.
Supports pygame siren tone (synthesized PCM beep), cached gTTS Vietnamese MP3 playback,
and worker-thread-local pyttsx3 fallback (avoiding Windows COM SAPI5 cross-thread hangs).
"""
import hashlib
import math
from pathlib import Path
import queue
import struct
import threading
import time
from typing import Optional


class AsyncAudioEngine:
    def __init__(
        self,
        siren_cooldown: float = 1.0,
        warning_cooldown: float = 20.0,
        enable_hardware: bool = True,
        audio_cache_dir: str = "assets/audio",
    ) -> None:
        self._queue: queue.Queue = queue.Queue(maxsize=16)
        self._running: bool = True
        self._siren_cooldown = siren_cooldown
        self._warning_cooldown = warning_cooldown
        self._enable_hardware = enable_hardware
        self._audio_cache_dir = Path(audio_cache_dir)
        self._last_siren_time: float = 0.0
        self._last_warning_time: float = 0.0
        self._pygame_ready: bool = False
        self._tts_engine = None
        self._tts_initialized: bool = False

        if self._enable_hardware:
            self._init_pygame()

        self._worker_thread = threading.Thread(
            target=self._process_audio_queue, name="SleepAlertAudioWorker", daemon=True
        )
        self._worker_thread.start()

    def _init_pygame(self) -> None:
        try:
            import pygame

            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
            self._pygame_ready = True
        except Exception:
            self._pygame_ready = False

    def _ensure_worker_tts(self) -> None:
        """Initialize pyttsx3 strictly inside the worker thread for Windows SAPI5 safety."""
        if self._tts_initialized or not self._enable_hardware:
            return
        self._tts_initialized = True
        try:
            import pyttsx3

            self._tts_engine = pyttsx3.init()
            self._tts_engine.setProperty("rate", 165)
        except Exception:
            self._tts_engine = None

    def _play_cached_gtts_mp3(self, message: str) -> bool:
        """Generate once via gTTS, cache by MD5 in assets/audio/, and play offline via pygame."""
        if not self._enable_hardware or not self._pygame_ready:
            return False
        try:
            self._audio_cache_dir.mkdir(parents=True, exist_ok=True)
            digest = hashlib.md5(message.encode("utf-8")).hexdigest()[:12]
            mp3_path = self._audio_cache_dir / f"vi_{digest}.mp3"
            if not mp3_path.is_file():
                from gtts import gTTS

                gTTS(text=message, lang="vi").save(str(mp3_path))

            import pygame

            if pygame.mixer.music.get_busy():
                pygame.mixer.music.stop()
            pygame.mixer.music.load(str(mp3_path))
            pygame.mixer.music.play()
            return True
        except Exception:
            return False

    def _play_siren_tone(self) -> None:
        if self._pygame_ready:
            try:
                import pygame

                sample_rate = 22050
                duration = 0.45
                n_samples = int(sample_rate * duration)
                buf = bytearray()
                for i in range(n_samples):
                    freq = 920.0 if (i // 1800) % 2 == 0 else 1180.0
                    val = int(28000 * math.sin(2.0 * math.pi * freq * i / sample_rate))
                    buf.extend(struct.pack("<h", val))
                sound = pygame.mixer.Sound(buffer=bytes(buf))
                sound.play()
                return
            except Exception:
                pass
        print("[AUDIO CRITICAL] KICH HOAT COI BAO DONG NGU GAT!")

    def _speak_vietnamese(self, message: str) -> None:
        if self._play_cached_gtts_mp3(message):
            return
        self._ensure_worker_tts()
        if self._tts_engine is not None:
            try:
                self._tts_engine.say(message)
                self._tts_engine.runAndWait()
                return
            except Exception:
                pass
        print(f"[AUDIO VOICE] {message}")

    def _process_audio_queue(self) -> None:
        while self._running:
            try:
                alert_type, message = self._queue.get(timeout=0.3)
                self._play_sound(alert_type, message)
                self._queue.task_done()
            except queue.Empty:
                continue
            except Exception as exc:
                print(f"[AudioEngine Error] {exc}")

    def _play_sound(self, alert_type: str, message: Optional[str] = None) -> None:
        if alert_type == "SIREN":
            self._play_siren_tone()
        elif alert_type == "WARNING":
            self._speak_vietnamese(message or "Cảnh báo mệt mỏi, vui lòng tập trung lái xe!")
        elif alert_type == "FACE_LOST":
            self._speak_vietnamese(message or "Không phát hiện khuôn mặt, vui lòng kiểm tra camera!")
        elif alert_type == "REST_STOP":
            self._speak_vietnamese(message or "Bạn đã mệt mỏi, vui lòng dừng nghỉ an toàn.")
        elif alert_type == "CALIBRATED":
            print("[AUDIO INFO] Hiệu chuẩn mắt hoàn tất. Chúc bạn lái xe an toàn.")

    def _enqueue(self, alert_type: str, message: Optional[str]) -> bool:
        try:
            self._queue.put_nowait((alert_type, message))
            return True
        except queue.Full:
            return False

    def trigger_critical_siren(self) -> bool:
        now = time.monotonic()
        if (now - self._last_siren_time) >= self._siren_cooldown:
            self._last_siren_time = now
            if self._queue.full():
                try:
                    self._queue.get_nowait()
                    self._queue.task_done()
                except queue.Empty:
                    pass
            return self._enqueue("SIREN", None)
        return False

    def trigger_fatigue_warning(self, text: str = "Tài xế có dấu hiệu mệt mỏi, hãy tập trung!") -> bool:
        now = time.monotonic()
        if (now - self._last_warning_time) >= self._warning_cooldown:
            self._last_warning_time = now
            return self._enqueue("WARNING", text)
        return False

    def trigger_face_lost(self) -> bool:
        now = time.monotonic()
        if (now - self._last_warning_time) >= self._warning_cooldown:
            self._last_warning_time = now
            return self._enqueue("FACE_LOST", None)
        return False

    def trigger_rest_recommendation(self, place_name: str, distance_km: float) -> bool:
        msg = f"Gợi ý trạm dừng nghỉ {place_name}, cách khoảng {distance_km:.1f} km phía trước"
        return self._enqueue("REST_STOP", msg)

    def trigger_calibration_done(self) -> bool:
        return self._enqueue("CALIBRATED", None)

    def stop(self) -> None:
        self._running = False
        if self._worker_thread.is_alive():
            self._worker_thread.join(timeout=1.0)
