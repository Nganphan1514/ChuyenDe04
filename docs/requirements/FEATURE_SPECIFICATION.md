# FEATURE SPECIFICATION — SLEEPALERT

> **Phase:** PHASE 2 – Requirement Engineering (`P3.3`)  
> **Đồng bộ với:** [chapter-03/docs/feature-specification.md](../../chapter-03-ai-for-requirements-product-analysis/docs/feature-specification.md)

---

## 1. Phân hệ Edge AI Vision (`edge_core/`)

### 1.1 Hiệu chuẩn & Phân tích Đa chỉ số (`MVP-01`, `MVP-02`)
- **Đầu vào:** Webcam / Camera IR 720p @ 30 FPS qua OpenCV; trích xuất 468 landmarks bằng MediaPipe Face Mesh.
- **Hiệu chuẩn 3.0 giây (`EyeCalibration`):** Thu thập các mẫu EAR hợp lệ trong 3.0s khi tài xế nhìn thẳng → $EAR_{base} = \text{median}$, $EAR_{thresh} = 0.75 \times EAR_{base}$. Hỗ trợ hiệu chuẩn lại nhanh bằng phím `2`.
- **Các chỉ số thời gian thực:**
  - `EAR`: Tỷ lệ độ mở mắt trái/phải trung bình.
  - `MAR`: Tỷ lệ độ mở miệng (ngáp khi $MAR > 0.60$ liên tục $\ge 20$ frames).
  - `PERCLOS`: Tỷ lệ khung hình nhắm mắt trong cửa sổ trượt 300 frames (kích hoạt khi $\ge 120$ frames).
  - `Head Pose (Pitch/Yaw)`: Tính bằng `cv2.solvePnP` từ 6 điểm mốc khuôn mặt 3D.
- **Phân loại 4 trạng thái (Rule-based thuần, không SVM):**
  1. `AWAKE`: Bình thường.
  2. `DISTRACTED`: `Pitch < -20°` liên tục $\ge 2.0$s hoặc `|Yaw| > 25°` liên tục $\ge 2.5$s.
  3. `FATIGUED`: `0.15 <= PERCLOS < 0.25` hoặc ngáp liên tục.
  4. `DROWSY`: `EAR < EAR_thresh` liên tục $\ge 1.5$s hoặc `PERCLOS >= 0.25`.

### 1.2 Cảnh báo Âm thanh, Trạm dừng nghỉ & Fail-Safe (`MVP-03`, `MVP-04`, `MVP-05`)
- **Non-blocking Audio (`AsyncAudioEngine`):** Dùng `queue.Queue` + worker thread phát còi (`pygame`) và giọng tiếng Việt (`pyttsx3`/audio cache). Độ trễ phát $\le 500$ms, cooldown nhắc nhở mức 1 là 20s; còi mức 2 kêu liên tục đến khi mắt mở lại $\ge 0.5$s (15 frames).
- **Gợi ý Trạm dừng nghỉ (`RestStopService`):** Khi có $\ge 2$ cảnh báo mệt mỏi/buồn ngủ trong 15 phút, tra cứu bất đồng bộ (OpenStreetMap Nominatim + cache tọa độ 10 phút + fallback danh sách trạm mẫu cao tốc Việt Nam khi offline).
- **Fail-Safe:** `FACE_LOST` khi mất khuôn mặt $> 3.0$s; cảnh báo thiếu sáng khi $V_{mean} < 30$.

### 1.3 SQLite Offline Outbox, REST Sync & Heartbeat (`MVP-06`)
- Khi phát sinh cảnh báo `DROWSY` / `FATIGUED` / `DISTRACTED`, chụp ảnh JPEG gốc (un-annotated), sinh `event_id` (UUID v4) và lưu vào bảng `outbox_events` trong SQLite cục bộ (`status = PENDING`).
- Worker nền gửi `POST /api/v1/internal/alerts` (multipart + `X-Device-Key`) mỗi 15 giây; quá `MAX_RETRIES = 5` chuyển sang `DEAD_LETTER`.
- Heartbeat worker gửi `POST /api/v1/internal/heartbeat` mỗi 20 giây (FPS, trạng thái camera, `outbox_pending`).

---

## 2. Phân hệ Backend API (`backend/` — FastAPI + PostgreSQL)

### 2.1 Auth, RBAC & IDOR Guard (`MVP-07`)
- `POST /api/v1/auth/login`, `POST /api/v1/auth/refresh`, `POST /api/v1/auth/logout`, `GET /api/v1/auth/me`.
- Mật khẩu băm `bcrypt`; Access Token (30m) + Refresh Token (7d) chứa `sub`, `role`, `token_version`.
- Kiểm tra fail-closed trên mọi request: nếu tài khoản bị khóa (`is_active=false`), lệch `token_version`, hoặc lỗi DB → trả `401 Unauthorized`.

### 2.2 Quản lý Tài xế & Quét QR CCCD (`MVP-08`)
- `POST /api/v1/drivers/parse-cccd-qr`: Bóc tách chuỗi `SoCCCD|SoCMND|HoTen|NgaySinh(DDMMYYYY)|GioiTinh|DiaChi|NgayCap`, chuyển ngày sinh sang `YYYY-MM-DD`, gợi ý `username` không dấu.
- `GET/POST/PUT/DELETE /api/v1/drivers`: Tạo đồng thời `users` + `drivers` trong 1 transaction; che số CCCD/GPLX trên danh sách (`079******345`).
- `GET/PUT /api/v1/drivers/me`: Chỉ cho phép `DRIVER` tự xem/cập nhật SĐT và địa chỉ.

### 2.3 Quản lý Xe, Lịch chạy, Cảnh báo, Thiết bị, Sự cố & Thông báo (`MVP-09` → `MVP-12`)
- **Vehicles & Schedules:** Biển số unique; kiểm tra trùng lịch theo giao khoảng `[start_time, end_time)` cho cả `driver_id` và `vehicle_id` (trả `409 Conflict`).
- **Alerts & SSE:** `POST /api/v1/internal/alerts` chống trùng idempotent theo `UNIQUE(event_id)`; `PATCH /api/v1/alerts/{id}/status` ghi `audit_logs`; `GET /api/v1/events/stream` đẩy SSE tới các client `ADMIN`; `GET /api/v1/snapshots/{filename}` kiểm tra quyền sở hữu.
- **Devices:** `GET /api/v1/devices` tính trạng thái sức khỏe theo thời gian heartbeat cuối, FPS và số sự kiện tồn đọng.
- **Incidents & Notifications:** Driver tạo sự cố, Admin phản hồi đổi trạng thái; Admin gửi thông báo, Driver đánh dấu đã đọc.

---

## 3. Phân hệ Frontend Web Responsive (`frontend/` — React + Vite + Tailwind CSS)
- **Admin Portal (`MVP-13`):** Desktop-first sidebar layout (Night-mode `#090D16`), Dashboard Live SSE, Alerts Lifecycle, Device Health, Drivers + Modal Quét QR CCCD (`html5-qrcode` + fallback dán chuỗi/nhập tay), Vehicles, Schedules, Incidents.
- **Driver Portal (`MVP-14`):** Mobile-first Bottom Navigation (`375px+`, nút chạm $\ge 44$px): Trang chủ, Lịch chạy, Lịch sử cảnh báo (xem ảnh qua token), Thông báo, Sự cố, Hồ sơ cá nhân.
