# AI-ASSISTED CODE REVIEW REPORT — SLEEPALERT

> **Phase:** PHASE 7 – Refactoring & Code Review (`P7.1`)  
> **Phạm vi rà soát (`MEMBER_01`):** `backend/app/` & `edge_core/`  
> **Phạm vi rà soát (`MEMBER_02`):** `frontend/src/` (`D5-03 / P7.2`)

---

## Bảng Phát hiện Chi tiết — Backend & Edge Core (`MEMBER_01`)

| Mã | Mức độ | Vị trí File & Dòng | Vấn đề phát hiện | Ảnh hưởng | Phương án khắc phục |
| :---: | :---: | :--- | :--- | :--- | :--- |
| **CR-01** | **HIGH** | `backend/app/api/v1/alerts.py` (`receive_edge_alert`, dòng 55) | `await snapshot.read()` đọc toàn bộ file tải lên không giới hạn dung lượng và không kiểm tra header định dạng ảnh (JPEG/PNG). | Nguy cơ DoS bộ nhớ hoặc tải file độc hại không phải ảnh lên `storage/snapshots/`. | Giới hạn tối đa `5 MB` (`413`/`400`) và kiểm tra magic bytes (`\xff\xd8\xff` hoặc `\x89PNG`). |
| **CR-02** | **HIGH** | `backend/app/services/driver_service.py`, `fleet_service.py`, `alert_service.py` (`list_*`) | Truy cập relationship (`driver.user`, `s.vehicle`, `a.driver.user`) trong vòng lặp danh sách mà không dùng `joinedload`. | Phát sinh **SQL N+1 queries**, làm chậm API danh sách khi đội xe tăng số lượng bản ghi. | Dùng `sqlalchemy.orm.joinedload` trên các hàm `list_drivers`, `list_vehicles`, `list_schedules`, `list_alerts`, `list_devices`, `list_incidents_for_user`. |
| **CR-03** | **HIGH** | `backend/app/core/config.py` (`Settings.jwt_secret_key`, dòng 18) | Cho phép dùng chuỗi `jwt_secret_key` mặc định ngay cả khi `APP_ENV=production`. | Lộ chữ ký JWT nếu triển khai production mà quên cấu hình biến môi trường. | Bổ sung hàm kiểm tra fail-fast `validate_production_secrets()` trong `create_app()` khi `app_env == "production"`. |
| **CR-04** | **MEDIUM** | `edge_core/sync/offline_outbox.py` (`_init_schema`, dòng 36) | SQLite chưa bật `PRAGMA journal_mode=WAL` và `PRAGMA busy_timeout=5000`. | Dễ gặp lỗi `database is locked` giữa luồng camera và luồng flush hoặc hỏng file khi xe tắt nguồn đột ngột. | Bật `WAL` mode và `busy_timeout=5000` (với file DB trên đĩa). |
| **CR-05** | **MEDIUM** | `backend/app/services/fleet_service.py` (`_assert_no_schedule_conflict`, dòng 115) | Chưa chuẩn hóa UTC khi so sánh `start_time`/`end_time` nếu client gửi lẫn datetime có/không có timezone. | Có thể gây lỗi so sánh hoặc lệch múi giờ giữa PostgreSQL và SQLite test. | Chuẩn hóa `start_time`/`end_time` về UTC trước khi kiểm tra giao khoảng và lưu DB. |
| **CR-06** | **MEDIUM** | `edge_core/alerts/voice_engine.py` (`trigger_critical_siren`, dòng 99) | Nếu hàng đợi `_queue` đầy cảnh báo nhẹ (`WARNING`), sự kiện `SIREN` khẩn cấp có thể bị bỏ qua (`queue.Full`). | Giảm độ tin cậy đánh thức tài xế trong tình huống dồn nhiều cảnh báo liên tiếp. | Xả 1 phần tử cũ trong queue để ưu tiên đẩy `SIREN` vào ngay lập tức. |
| **CR-07** | **LOW** | `backend/app/services/fleet_service.py` (dòng 5) | Import thừa `and_` từ `sqlalchemy` không sử dụng. | Cảnh báo lint PEP 8 (`F401`). | Xóa import thừa `and_`. |
| **CR-08** | **HIGH** | `frontend/src/hooks/useAlertStream.js` (dòng 27), `backend/app/api/deps.py` (`get_current_user_or_query_token`), `backend/app/api/v1/alerts.py` (`/events/stream`) | Truyền JWT Access Token qua query string `?token=<jwt>` cho `EventSource` SSE. | Lộ JWT trong access log Nginx/Uvicorn, proxy log và lịch sử trình duyệt (trái với nguyên tắc đã khắc phục ở `FE-03`). | **RESOLVED (`50d01c9`)**: Chuyển `useAlertStream.js` sang `fetch()` streaming gửi `Authorization: Bearer`, đổi `/events/stream` sang `require_role("ADMIN")` và xóa bỏ `get_current_user_or_query_token`. |

---

## Tóm tắt Mức độ (Backend & Edge Core)
- **Critical:** 0
- **High:** 4 (`CR-01`, `CR-02`, `CR-03`, `CR-08`) — **Đã xử lý 100%** (`506732f`, `50d01c9`)
- **Medium:** 3 (`CR-04`, `CR-05`, `CR-06`) — **Đã xử lý 100%** (`506732f`)
- **Low:** 1 (`CR-07`) — **Đã xử lý 100%** (`506732f`)


## Phát hiện Frontend React (`MEMBER_02`)

Rà soát luồng tải dữ liệu, cập nhật thời gian thực, hiển thị ảnh và thao tác bàn phím trên giao diện Admin và Tài xế.

| Mã | Mức độ | File trước refactor | Phát hiện và ảnh hưởng | Cách xử lý |
| --- | --- | --- | --- | --- |
| FE-01 | Trung bình | `opsShared.jsx`, `driverShared.jsx`, `DriversPage.jsx`, `DevicesPage.jsx`, `AlertsPage.jsx` | Nhiều trang tự quản lý GET, tải lại và lỗi. Cảnh báo có thể hiện dữ liệu của bộ lọc trước khi đổi nhanh. | Dùng `useResource` để hủy yêu cầu cũ khi đổi bộ lọc hoặc rời trang, giữ dữ liệu khi làm mới và phòng trùng polling. |
| FE-02 | Trung bình | `AlertsPage.jsx`, `DashboardPage.jsx`, `DevicesPage.jsx` | Bảng lặp markup. Hộp chi tiết cảnh báo thiếu hành vi bàn phím của hộp thoại và có thể vượt vùng nhìn trên màn hình nhỏ. | Dùng `DataTable` có tên vùng cuộn và tiêu đề cột. Dùng `Modal` với tiêu đề, đóng bằng Escape và giới hạn chiều cao. |
| FE-03 | Trung bình | `AlertsPage.jsx`, `DashboardPage.jsx`, `DriverAlertsPage.jsx` | Admin tải ảnh cảnh báo bằng token trong URL, trong khi Tài xế dùng header của API. | Dùng chung `AlertSnapshot` với client đã có chức năng làm mới JWT, hiển thị lỗi riêng và giải phóng URL ảnh khi rời trang. |
| FE-04 | Thấp | `useAlertStream.js`, các trang danh sách Admin và Tài xế | Vòng đời kết nối SSE phụ thuộc vào tham chiếu callback. Nhãn trạng thái và thông báo tải/lỗi/trống cũng được định kiểu nhiều nơi. | Giữ callback mới nhất riêng khỏi vòng đời SSE. Dùng `StatusBadge`, `ResourceStatus` và `EmptyState` trên các màn hình liên quan. |
| FE-05 | Trung bình | `AlertsPage.jsx` | Sau khi đổi trạng thái, cảnh báo vẫn xuất hiện trong bộ lọc cũ. Người dùng có thể gửi thêm thao tác trong lúc API đang xử lý. | Cập nhật danh sách theo bộ lọc hiện hành, giữ chi tiết bản ghi đã cập nhật và khóa nút khi đang lưu. |
