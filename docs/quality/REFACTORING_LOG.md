# REFACTORING LOG — SLEEPALERT

> **Phase:** PHASE 7 – Refactoring & Code Review (`P7.2`)  
> **Đối chiếu:** [CODE_REVIEW.md](CODE_REVIEW.md)

---

## Nhật ký Refactoring — Backend & Edge Core (`MEMBER_01`)

| Mã CR | File đã chỉnh sửa | Trước Refactor | Sau Refactor | Trạng thái |
| :---: | :--- | :--- | :--- | :---: |
| **CR-01** | `backend/app/api/v1/alerts.py` | Đọc file `snapshot` không giới hạn kích thước và không kiểm tra header định dạng. | Bổ sung `_validate_snapshot_bytes()`: giới hạn tối đa `5 MB` (`413`) và bắt buộc magic bytes JPEG/PNG (`400`). | **DONE** |
| **CR-02** | `backend/app/services/driver_service.py`, `fleet_service.py`, `alert_service.py` | Truy vấn danh sách dùng lazy loading gây N+1 queries khi lấy `user`, `vehicle`, `device`. | Áp dụng `sqlalchemy.orm.joinedload` cho toàn bộ hàm `list_drivers`, `list_vehicles`, `list_schedules`, `list_alerts`, `list_devices`. | **DONE** |
| **CR-03** | `backend/app/core/config.py`, `backend/app/main.py` | Không chặn `jwt_secret_key` mặc định khi `APP_ENV=production`. | Thêm `validate_production_secrets()` fail-fast ngay khi khởi tạo `create_app()`. | **DONE** |
| **CR-04** | `edge_core/sync/offline_outbox.py` | SQLite mặc định dễ khóa khi 2 luồng cùng đọc/ghi và kém an toàn khi mất điện. | Bật `PRAGMA journal_mode=WAL` và `PRAGMA busy_timeout=5000` cho DB trên đĩa. | **DONE** |
| **CR-05** | `backend/app/services/fleet_service.py` | So sánh `start_time`/`end_time` trực tiếp chưa chuẩn hóa UTC. | Thêm helper `_to_utc()` chuẩn hóa toàn bộ mốc thời gian về UTC trước khi kiểm tra trùng ca. | **DONE** |
| **CR-06** | `edge_core/alerts/voice_engine.py` | `SIREN` bị bỏ qua nếu `_queue` đầy cảnh báo nhẹ. | Tự xả 1 mục cũ trong `_queue` khi đầy để ưu tiên tuyệt đối cho còi `SIREN`. | **DONE** |
| **CR-07** | `backend/app/services/fleet_service.py` | Import thừa `and_`. | Xóa import thừa `and_`. | **DONE** |

---

*(Phần Refactoring Frontend React của `MEMBER_02` sẽ được bổ sung tiếp tại task `D5-03`.)*
