# REST API SPECIFICATION (`/api/v1`) — SLEEPALERT

> **Phase:** PHASE 4 – System Architecture (`P5.4`)  
> **Phụ trách:** `MEMBER_01`  
> **Base URL:** `http://localhost:8000/api/v1`  
> **Định dạng lỗi thống nhất:** `{"detail": "Mô tả lỗi rõ ràng"}`  
> **Status Codes chuẩn:** `200 OK`, `201 Created`, `400 Bad Request`, `401 Unauthorized`, `403 Forbidden`, `404 Not Found`, `409 Conflict`, `422 Unprocessable Entity`.

---

## 1. Health Check
- **`GET /api/v1/health`** (Public)
  - Response `200`: `{"status": "ok", "service": "sleepalert-api", "database": "connected"}`

---

## 2. Authentication (`/api/v1/auth`)
| Method | Endpoint | Quyền | Request / Response chính |
| :--- | :--- | :---: | :--- |
| `POST` | `/auth/login` | Public | Req: `{"username", "password"}` → Res `200`: `{"access_token", "refresh_token", "token_type": "bearer", "user": {"id", "username", "full_name", "role", "driver_id"}}` |
| `POST` | `/auth/refresh` | Public | Req: `{"refresh_token"}` → Res `200`: `{"access_token", "refresh_token", "token_type": "bearer"}` (`401` nếu revoked/hết hạn) |
| `POST` | `/auth/logout` | Auth | Tăng `token_version` trong DB (thu hồi ngay lập tức mọi token cũ) → Res `200`: `{"message": "Logged out"}` |
| `GET` | `/auth/me` | Auth | Res `200`: Thông tin user hiện tại (kèm `driver_id` nếu role=`DRIVER`). |

---

## 3. Drivers & Vietnamese QR CCCD (`/api/v1/drivers`)
| Method | Endpoint | Quyền | Chi tiết |
| :--- | :--- | :---: | :--- |
| `POST` | `/drivers/parse-cccd-qr` | `ADMIN` | Req: `{"raw_qr": "079200012345\|272123456\|NGUYEN VAN AN\|15051995\|Nam\|Quan 1, TP HCM\|10012022"}` → Res `200`: `{"cccd_number", "full_name", "date_of_birth": "1995-05-15", "gender", "address", "suggested_username"}` (`422` nếu sai định dạng). |
| `GET` | `/drivers` | `ADMIN` | Danh sách tài xế (**che số CCCD**: `079******345`, kèm `is_active`, `username`). |
| `POST` | `/drivers` | `ADMIN` | Req: `{"username", "password", "full_name", "cccd_number", "date_of_birth", "gender", "address", "phone", "license_number"}` → Tạo atomic `user + driver`, Res `201` (`409` nếu trùng username/CCCD). |
| `PUT` | `/drivers/{id}` | `ADMIN` | Cập nhật thông tin tài xế hoặc khóa/mở khóa (`is_active`, nếu khóa sẽ tăng `token_version`). |
| `DELETE` | `/drivers/{id}` | `ADMIN` | Vô hiệu hóa hoặc xóa tài xế không có lịch đang chạy. |
| `GET` | `/drivers/me` | `DRIVER` | Lấy hồ sơ cá nhân theo `driver_id` từ JWT (chống IDOR). |
| `PUT` | `/drivers/me` | `DRIVER` | Tài xế tự cập nhật `phone` và `address`. |

---

## 4. Vehicles & Conflict-Free Schedules (`/api/v1/vehicles`, `/api/v1/schedules`)
| Method | Endpoint | Quyền | Chi tiết |
| :--- | :--- | :---: | :--- |
| `GET` | `/vehicles` | `ADMIN` | Danh sách phương tiện (kèm thông tin `default_driver`). |
| `POST` | `/vehicles` | `ADMIN` | Req: `{"license_plate", "model", "vehicle_type", "status", "default_driver_id"}` → `201` (`409` trùng biển số). |
| `PUT` | `/vehicles/{id}` | `ADMIN` | Cập nhật xe / gán tài xế mặc định. |
| `DELETE` | `/vehicles/{id}` | `ADMIN` | Xóa xe. |
| `GET` | `/schedules` | `ADMIN` | Danh sách tất cả lịch chạy (hỗ trợ lọc `status`, `driver_id`, `vehicle_id`). |
| `GET` | `/schedules/me` | `DRIVER` | Chỉ trả về lịch chạy của chính tài xế đăng nhập (từ JWT). |
| `POST` | `/schedules` | `ADMIN` | Req: `{"driver_id", "vehicle_id", "route_name", "start_time", "end_time"}` → Kiểm tra chồng chéo `[start_time, end_time)` trên cả `driver_id` và `vehicle_id`. Trả `409 Conflict` nếu trùng. |
| `PUT` | `/schedules/{id}` | `ADMIN` | Cập nhật trạng thái hoặc thời gian lịch (có kiểm tra chống trùng). |
| `DELETE` | `/schedules/{id}` | `ADMIN` | Hủy/xóa lịch chạy. |

---

## 5. Alerts, SSE Realtime & Snapshot Guard (`/api/v1/alerts`, `/api/v1/internal/alerts`, `/api/v1/events/stream`, `/api/v1/snapshots`)
| Method | Endpoint | Quyền | Chi tiết |
| :--- | :--- | :---: | :--- |
| `POST` | `/internal/alerts` | `X-Device-Key` | Multipart form (`event_id`, `device_code`, `alert_type`, `severity`, `ear_value`, `mar_value`, `perclos_value`, `head_pitch`, `head_yaw`, `occurred_at`, file `snapshot` optional). Idempotent theo `event_id`: tạo mới → `201` + bắn SSE; trùng `event_id` → `200` (không ghi đúp, không bắn SSE trùng). |
| `GET` | `/alerts` | `ADMIN` | Danh sách cảnh báo, lọc theo `status` (`NEW`/`ACKNOWLEDGED`/`RESOLVED`/`FALSE_ALARM`), `alert_type`, `driver_id`. |
| `GET` | `/alerts/me` | `DRIVER` | Lịch sử cảnh báo của riêng tài xế đăng nhập (IDOR-safe). |
| `PATCH` | `/alerts/{id}/status` | `ADMIN` | Req: `{"status": "ACKNOWLEDGED\|RESOLVED\|FALSE_ALARM", "resolution_note": "..."}` → Kiểm tra chuyển trạng thái hợp lệ + ghi `audit_logs`. |
| `GET` | `/events/stream` | `ADMIN` (`Authorization: Bearer` header) | **Server-Sent Events (`text/event-stream`)** đẩy JSON sự kiện cảnh báo mới ngay khi có `POST /internal/alerts`. Client dùng `fetch()` streaming kèm `Authorization: Bearer` (tuyệt đối không truyền JWT qua URL query `?token=`). |
| `GET` | `/snapshots/{filename}` | `ADMIN` / Owner `DRIVER` | Trả file JPEG nếu user là `ADMIN` hoặc đúng `DRIVER` sở hữu cảnh báo gắn với `filename`. Chặn `../` (`400`) và sai quyền (`403`). |

---

## 6. Camera Devices & Heartbeat (`/api/v1/internal/heartbeat`, `/api/v1/devices`)
| Method | Endpoint | Quyền | Chi tiết |
| :--- | :--- | :---: | :--- |
| `POST` | `/internal/heartbeat` | `X-Device-Key` | Req: `{"device_code", "fps", "outbox_pending", "camera_ok"}` → Cập nhật `last_heartbeat_at`, `last_fps`, `outbox_pending`, `camera_ok`. |
| `GET` | `/devices` | `ADMIN` | Danh sách thiết bị kèm trường tính động `health_status`: `ONLINE_HEALTHY`, `ONLINE_DEGRADED`, `OFFLINE`. |
| `POST` | `/devices` | `ADMIN` | Đăng ký thiết bị mới gắn với `vehicle_id`, sinh và trả `device_key` 1 lần duy nhất. |

---

## 7. Incidents & Notifications (`/api/v1/incidents`, `/api/v1/notifications`)
| Method | Endpoint | Quyền | Chi tiết |
| :--- | :--- | :---: | :--- |
| `POST` | `/incidents` | `DRIVER` | Req: `{"vehicle_id", "title", "description"}` → Tạo sự cố gắn `driver_id` từ JWT (`201`). |
| `GET` | `/incidents` | `ADMIN` / `DRIVER` | `ADMIN` xem tất cả; `DRIVER` chỉ xem sự cố của chính mình. |
| `PATCH` | `/incidents/{id}` | `ADMIN` | Req: `{"status": "IN_PROGRESS\|RESOLVED", "admin_response": "..."}` → Cập nhật phản hồi quản lý. |
| `POST` | `/notifications` | `ADMIN` | Req: `{"recipient_user_id", "title", "message"}` → Gửi thông báo cho tài xế (`201`). |
| `GET` | `/notifications/me` | `DRIVER` / `ADMIN` | Danh sách thông báo gửi đến user hiện tại. |
| `PATCH` | `/notifications/{id}/read` | Owner | Đánh dấu `is_read = true` (chỉ chủ sở hữu mới đánh dấu được, `403` nếu khác user). |
