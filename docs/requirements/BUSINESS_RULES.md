# BUSINESS RULES — SLEEPALERT

> **Phase:** PHASE 2 – Requirement Engineering  
> **Mục đích:** Khóa chặt các quy tắc nghiệp vụ không thể vi phạm ở Backend, Edge và Frontend.

---

| Mã BR | Tên quy tắc | Quy định chi tiết | Hành động khi vi phạm |
| :---: | :--- | :--- | :--- |
| **BR-01** | **Phân quyền 2 vai trò** | Hệ thống chỉ có đúng 2 vai trò: `ADMIN` và `DRIVER` trong 1 tổ chức duy nhất. | Trả `403 Forbidden`. |
| **BR-02** | **Fail-closed Token Revocation** | Mọi Access/Refresh Token phải khớp `token_version` và `is_active = true` trong PostgreSQL. Nếu lỗi kết nối DB khi xác thực → coi như không hợp lệ. | Trả `401 Unauthorized`. |
| **BR-03** | **Chống IDOR tuyệt đối** | Mọi endpoint của `DRIVER` (`/drivers/me`, `/schedules/me`, `/alerts/me`, `/incidents`, `/snapshots/{file}`) bắt buộc lấy `driver_id` từ JWT, không tin tham số URL/body do client gửi. | Trả `403 Forbidden`. |
| **BR-04** | **Chuẩn hóa chuỗi QR CCCD Việt Nam** | Chuỗi QR CCCD hợp lệ gồm tối thiểu 6 trường phân cách bằng `|`: `SoCCCD (12 chữ số) | SoCMND | HoTen | NgaySinh (DDMMYYYY) | GioiTinh | DiaChi [| NgayCap]`. | Trả `422 Unprocessable Entity` và cho phép nhập tay. |
| **BR-05** | **Duy nhất Tài khoản, CCCD & Biển số** | `users.username`, `drivers.cccd_number`, `vehicles.license_plate` và `camera_devices.device_code` là duy nhất toàn hệ thống. | Trả `409 Conflict`. |
| **BR-06** | **Che dữ liệu nhạy cảm (PII Masking)** | Khi trả danh sách tài xế (`GET /api/v1/drivers`), số CCCD chỉ hiển thị 3 số đầu và 3 số cuối (ví dụ `079******345`). | Không trả full CCCD trong list endpoint. |
| **BR-07** | **Chống trùng lịch chạy** | Hai lịch chạy ở trạng thái `SCHEDULED` hoặc `IN_PROGRESS` bị coi là trùng nếu `new.start_time < existing.end_time AND new.end_time > existing.start_time` cho cùng `driver_id` HOẶC cùng `vehicle_id`. Đồng thời `end_time > start_time`. | Trả `409 Conflict` (trùng ca) hoặc `422` (`end <= start`). |
| **BR-08** | **Vòng đời Cảnh báo hợp lệ** | Trạng thái hợp lệ: `NEW → ACKNOWLEDGED → RESOLVED`, `NEW → ACKNOWLEDGED → FALSE_ALARM`, hoặc `NEW → RESOLVED / FALSE_ALARM`. Cảnh báo đã `RESOLVED` hoặc `FALSE_ALARM` không quay về `NEW`. Mọi chuyển trạng thái phải ghi `audit_logs`. | Trả `400 Bad Request`. |
| **BR-09** | **Đồng bộ Edge Idempotent** | Mỗi sự kiện cảnh báo từ Edge bắt buộc có `event_id` (UUID v4) duy nhất (`UNIQUE(event_id)`). Gửi lặp lại cùng `event_id` không tạo bản ghi mới và không bắn SSE trùng. | Trả `200 OK` (idempotent hit). |
| **BR-10** | **Tách biệt Edge ↔ Database** | Edge tuyệt đối không kết nối trực tiếp PostgreSQL; chỉ giao tiếp qua REST API với header `X-Device-Key` hợp lệ khớp với `camera_devices`. | Trả `401 Unauthorized` nếu sai/thiếu key. |
| **BR-11** | **Phân loại Sức khỏe Camera** | Dựa trên heartbeat cuối: `OFFLINE` nếu quá 60s không nhận heartbeat; `ONLINE_DEGRADED` nếu $\le 60$s nhưng `fps < 20` hoặc `outbox_pending >= 10` hoặc `camera_ok = false`; `ONLINE_HEALTHY` cho các trường hợp còn lại. | Tính động khi query `GET /api/v1/devices`. |
| **BR-12** | **Lưu trữ Snapshot an toàn** | Ảnh snapshot lưu file JPEG trên ổ đĩa (`storage/snapshots/`), không lưu `BYTEA` vào DB; tên file chỉ cho phép ký tự an toàn (chống path traversal `../`). | Trả `400` nếu tên file không hợp lệ, `403` nếu sai quyền. |
