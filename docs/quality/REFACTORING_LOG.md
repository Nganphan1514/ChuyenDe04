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
| **CR-08** | `frontend/src/hooks/useAlertStream.js`, `backend/app/api/deps.py`, `backend/app/api/v1/alerts.py`, `backend/app/api/v1/snapshots.py` | Dùng `EventSource` truyền JWT Access Token trên URL `?token=...` và duy trì `get_current_user_or_query_token`. | Chuyển `useAlertStream.js` sang `fetch()` streaming với header `Authorization: Bearer` + `AbortController` + retry backoff 2s→5s; đổi `/events/stream` sang `require_role("ADMIN")` và `/snapshots/{filename}` sang `get_current_user`; xóa `get_current_user_or_query_token` và bổ sung test hồi quy Backend + Vitest (`50d01c9`). | **RESOLVED** |

---

## Nhật ký Refactoring — Frontend React (`MEMBER_02`)

| Mã | Trước | Sau |
| --- | --- | --- |
| FE-01 | Mỗi trang có effect riêng cho GET, tải lại và lỗi. | `useResource` dùng chung cho danh sách Admin, thông tin Tài xế, bộ lọc cảnh báo và polling thiết bị. Tự hủy yêu cầu khi đổi truy vấn hoặc rời trang. |
| FE-02 | Ba bảng Admin lặp phần tiêu đề và khung cuộn. Hộp xem cảnh báo dùng lớp phủ tùy chỉnh. | `DataTable` dùng chung ở Tổng quan, Cảnh báo và Thiết bị. Các hộp thoại dùng `Modal`, giữ hành vi focus của dialog native và có thể cuộn nội dung dài. |
| FE-03 | Hai cách gọi API ảnh, với token nằm trong URL ảnh ở Admin. | `AlertSnapshot` dùng API Axios có xác thực, hiển thị trạng thái tải và thử lại khi lỗi trên cả hai cổng. |
| FE-04 | Callback có thể khiến EventSource kết nối lại. Bảng và thẻ tự hiển thị trạng thái theo từng trang. | `useAlertStream` giữ kết nối theo token và gọi callback mới nhất. Các màn hình chia sẻ `StatusBadge`, `ResourceStatus` và `EmptyState`. |
| FE-05 | Cập nhật một hàng tại chỗ dù hàng không còn khớp bộ lọc. | Loại hàng khỏi bộ lọc cũ sau khi API lưu kết quả. Hiển thị lỗi ngay trong hộp chi tiết và ngăn gửi lặp khi đang lưu. |

### Kiểm chứng

- Chạy `npm --prefix frontend run build` trên nhánh xuất phát từ `main` tại commit `c2c5d98`.
- Chạy smoke test với FastAPI và SQLite tạm cho luồng thử lại, đổi bộ lọc nhanh, ảnh có xác thực, cập nhật trạng thái cảnh báo, làm mới thiết bị và các trang Tài xế. Kiểm tra lại luồng xe, lịch chạy và phản hồi sự cố. Sự kiện SSE được mô phỏng ở trình duyệt để kiểm tra cập nhật bảng, thông báo và đóng kết nối khi rời trang.
- Kiểm tra trang Cảnh báo trên Chromium ở 320, 640, 1024 và 1440 px. Xác nhận bố cục chuyển đúng breakpoint, bảng có vùng cuộn riêng và hộp chi tiết nằm trong khung nhìn.
