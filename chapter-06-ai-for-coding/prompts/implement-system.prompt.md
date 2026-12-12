# P6.1 — Prompt Triển khai Full-Stack SleepAlert (Clean Modular Monolith + Edge Vision + Web Responsive)

## Vai trò & Ngữ cảnh
Đóng vai Kỹ sư phần mềm cao cấp triển khai hệ thống **SleepAlert** dựa trên `docs/architecture/ARCHITECTURE_OVERVIEW.md`, `DATABASE_DESIGN.md`, `API_SPECIFICATION.md` và `SECURITY_DESIGN.md`.

## Ràng buộc Bắt buộc
1. **Backend (`backend/app/`):**
   - Kiến trúc 3 lớp (`api/v1` → `services` → `models`), SQLAlchemy 2.0 ORM + Alembic migration 10 bảng chuẩn 3NF.
   - JWT Access/Refresh fail-closed (`bcrypt`, `token_version` revocation), Rate-limit đăng nhập (`429`), 2 vai trò (`ADMIN`, `DRIVER`), Anti-IDOR trên mọi endpoint `/me` và `/snapshots/{filename}`.
   - Idempotent ingest cảnh báo theo `event_id` (`201`/`200`), chống trùng lịch chạy (`409`), Parser QR CCCD Việt Nam, Thread-safe SSE (`loop.call_soon_threadsafe`).
2. **Edge Vision Core (`edge_core/`):**
   - Tuyệt đối không kết nối trực tiếp PostgreSQL; giao tiếp 100% qua REST + `X-Device-Key` + SQLite WAL Offline Outbox.
   - Hỗ trợ webcam/RTSP, `EyeCalibration` 3s, `DrowsinessAnalyzer` 4 trạng thái có `now` injectable cho unit test, âm thanh bất đồng bộ (`gTTS` MP3 cache + `pyttsx3` worker-local fallback).
3. **Frontend (`frontend/src/`):**
   - React 18 + Vite + Tailwind CSS, Axios interceptor tự refresh JWT trên `401`, Admin Portal (Desktop `1440px` + Live SSE + Quét QR CCCD trình duyệt) và Driver Portal (Mobile-first `375px+`, nút chạm $\ge 44$ px).

## Tiêu chí Nghiệm thu
- Không dùng dữ liệu mock/hardcoded trong tầng nghiệp vụ; toàn bộ màn hình nối API thật và vượt qua `pytest` + `npm run build`.
