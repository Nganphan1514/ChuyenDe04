# MINH CHỨNG AI — PHASE 6/8: DEBUGGING & SỬA LỖI VẬN HÀNH THỰC TẾ (CLO2 & CLO3)

> **Giai đoạn:** Phase 6–8 – AI-Assisted Debugging  
> **Mã minh chứng:** `AI-EV-07`  
> **Thành viên thực hiện:** Phan Thị Thanh Ngân (`23IT179`) & Võ Xuân Ngọc (`23IT180`)

---

## 1. Lỗi 1 — `SSEManager.publish_sync()` Không An toàn Luồng (Thread-Safety)
- **Prompt V1:** Yêu cầu AI thiết kế `SSEManager` in-process cho FastAPI phát sự kiện `alert_created` và `alert_updated`.
- **Đầu ra AI V1 & Lỗi sinh viên phát hiện:** AI gọi trực tiếp `queue.put_nowait(payload)` trong `publish_sync()`. Tuy nhiên route `PATCH /api/v1/alerts/{id}/status` là hàm đồng bộ (`def`) chạy trên AnyIO worker threadpool, nên gọi `asyncio.Queue.put_nowait()` từ thread khác event loop không đánh thức event loop ngay và có thể trễ tới 25 giây.
- **Prompt V2 (Cải tiến):** Yêu cầu lưu ánh xạ `queue -> asyncio.AbstractEventLoop` tại `subscribe()` và dùng `loop.call_soon_threadsafe()` khi `publish_sync()` được gọi từ thread khác.
- **Xác minh thực tế:** Đã sửa trong `backend/app/services/sse_manager.py` và bổ sung test đa luồng `test_sse_manager_publish_sync_is_thread_safe` trong `tests/integration/test_security_sessions_devices.py`.

## 2. Lỗi 2 — `pyttsx3` Im lặng / Treo Cross-Thread trên Windows SAPI5
- **Đầu ra AI V1 & Lỗi phát hiện:** AI khởi tạo `pyttsx3.init()` trong `__init__` (Main Thread) nhưng gọi `runAndWait()` trong `SleepAlertAudioWorker` (Background Thread). Trên Windows COM SAPI5, gọi cross-thread thường bị mất tiếng và Windows mặc định không có giọng tiếng Việt.
- **Cải tiến (Human-in-the-loop):** Bổ sung `gTTS` sinh file MP3 tiếng Việt cache theo MD5 vào `assets/audio/` phát offline qua `pygame.mixer.music`, đồng thời dời `pyttsx3.init()` vào bên trong worker thread làm fallback khi mất mạng (`edge_core/alerts/voice_engine.py`).

## 3. Lỗi 3 — `ImportError` Export Gói Âm thanh & Thiếu `load_dotenv()`
- **Phát hiện khi QA Smoke Test:** `edge_core/alerts/__init__.py` còn export tên cũ `audio_engine` thay vì `AsyncAudioEngine`; ngoài ra `seed.py` và `edge_core/config/settings.py` chưa gọi `load_dotenv()` khiến đổi `EDGE_DEVICE_KEY` trong `.env` bị lỗi `401`.
- **Xác minh:** Đã sửa export, bổ sung `load_dotenv()` ở cả 2 file, và đồng bộ `EDGE_DEVICE_KEY` trong `.env.example`.

## 4. Bài học về Giới hạn của AI
AI sinh mã chạy đúng trên kịch bản đơn luồng hoặc mock test, nhưng thường bỏ sót lỗi **concurrency giữa threadpool và asyncio event loop** cũng như đặc thù **COM threading trên Windows** — bắt buộc lập trình viên phải kiểm chứng thực tế bằng test đa luồng và smoke test.
