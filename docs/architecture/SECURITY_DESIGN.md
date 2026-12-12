# SECURITY DESIGN — SLEEPALERT

> **Phase:** PHASE 4 – System Architecture (`P5.4`)  
> **Phụ trách:** `MEMBER_01`  
> **Mục tiêu:** Loại bỏ triệt để mọi lỗ hổng bảo mật đã phát hiện trong `DACN1` (fail-open auth, thiếu kiểm soát IDOR, Edge nối thẳng DB, lộ dữ liệu nhạy cảm).

---

## 1. Xác thực Người dùng (JWT Fail-Closed)
- **Password Hashing:** `bcrypt` (cost factor mặc định $\ge 12$), tuyệt đối không lưu plain text hay MD5/SHA1.
- **Token Lifecycle:**
  - `Access Token`: JWT HS256, thời hạn **30 phút**, payload: `{"sub": user_id, "role": role, "tv": token_version, "type": "access", "exp": ...}`.
  - `Refresh Token`: JWT HS256, thời hạn **7 ngày**, payload: `{"sub": user_id, "tv": token_version, "type": "refresh", "exp": ...}`.
- **Thu hồi Token Fail-Closed (Khắc phục lỗi `DACN1`):**
  - Mỗi request được bảo vệ đều truy vấn `users` theo `sub` để kiểm tra `user.is_active == True` và `user.token_version == payload["tv"]`.
  - Khi người dùng `POST /auth/logout` hoặc `ADMIN` khóa tài khoản → tăng `token_version += 1` (và/hoặc đặt `is_active = False`). Mọi token cũ bị chặn `401` ngay lập tức.
  - **Fail-Closed Guarantee:** Nếu có bất kỳ ngoại lệ DB/giải mã nào xảy ra trong dependency xác thực → bắt buộc raise `HTTPException(401)`, tuyệt đối không trả về `True`.
  - **No JWT in URL (SSE & Snapshots):** Toàn bộ endpoint bảo vệ bao gồm `GET /api/v1/events/stream` (SSE) và `GET /api/v1/snapshots/{filename}` chỉ chấp nhận header `Authorization: Bearer <jwt>` (Frontend dùng `fetch()` streaming cho SSE và `axios` blob cho ảnh snapshot), loại bỏ hoàn toàn nguy cơ lộ JWT trong access log Nginx/Uvicorn, proxy log và lịch sử trình duyệt.

---

## 2. Phân quyền 2 Vai trò (RBAC) & Chống IDOR
- **RBAC:** Dependency `require_role("ADMIN")` và `require_role("DRIVER")` gắn trực tiếp trên từng router endpoint.
- **Anti-IDOR:**
  - Toàn bộ endpoint của `DRIVER` (`/drivers/me`, `/schedules/me`, `/alerts/me`, `/incidents`, `/notifications/me`) trích xuất `user.id` và `driver.id` **từ JWT phía server**, không bao giờ nhận `driver_id` từ query/body để lọc quyền.
  - Endpoint `GET /api/v1/snapshots/{filename}` kiểm tra:
    1. Tên file khớp regex an toàn `^[A-Za-z0-9_.-]+$` (chặn path traversal `../`).
    2. Nếu `user.role == "ADMIN"` → cho phép.
    3. Nếu `user.role == "DRIVER"` → chỉ cho phép nếu tồn tại bản ghi `alert_events` có `snapshot_path == filename` AND `driver_id == current_driver.id`; ngược lại trả `403 Forbidden`.

---

## 3. Xác thực Thiết bị Biên (`X-Device-Key`)
- Mỗi thiết bị Edge có cặp `(device_code, device_key)`. Trong PostgreSQL chỉ lưu `device_key_hash = SHA-256(device_key)`.
- Mọi request tới `/api/v1/internal/alerts` và `/api/v1/internal/heartbeat` bắt buộc kèm header `X-Device-Key`. Backend so sánh bằng `hmac.compare_digest` chống timing attack; sai hoặc thiếu trả `401 Unauthorized`.

---

## 4. Bảo vệ Dữ liệu Nhạy cảm (PII), CORS & Quản lý Secrets
- **Che số CCCD (PII Masking):** Trên `GET /api/v1/drivers`, số CCCD 12 chữ số được che thành `079******345` (chỉ giữ 3 số đầu và 3 số cuối).
- **CORS Whitelist:** Cấu hình `CORS_ORIGINS` tường minh từ `.env` (mặc định `http://localhost:5173`), không dùng `allow_origins=["*"]` kèm `allow_credentials=True`.
- **Quản lý Bí mật:** `SECRET_KEY`, `DATABASE_URL`, `DEVICE_BOOTSTRAP_KEY` đọc 100% từ `.env` (file `.env` nằm trong `.gitignore`, chỉ commit `.env.example`).
- **Audit Logging:** Mọi thao tác đổi trạng thái cảnh báo, khóa tài khoản đều ghi `audit_logs` (`actor_user_id`, `action`, `entity_type`, `entity_id`, `detail`, `created_at`).
