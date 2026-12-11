# Minh chứng debug D4-06

## Gán tài xế mặc định

Kiểm tra trên FastAPI với SQLite tạm. Sau khi gán tài xế cho xe, gửi `PUT /api/v1/vehicles/{id}` với `default_driver_id: null`. API trả thành công và vẫn giữ tài xế đã gán. [Dịch vụ phương tiện](../../../backend/app/services/fleet_service.py)

Form sửa xe đang gán tài xế chỉ cho giữ nguyên hoặc chọn một tài xế khác. Form tạo xe và form sửa xe chưa gán vẫn có lựa chọn để trống. Đã xác nhận danh sách hiển thị đúng tài xế sau khi tạo xe và lưu thay đổi. [Trang phương tiện](../../../frontend/src/pages/admin/VehiclesPage.jsx)

## Giờ chạy và xung đột lịch

`datetime-local` chỉ chứa ngày và giờ. Form diễn giải giá trị theo giờ Việt Nam và gửi ISO UTC. Kiểm tra vòng khứ hồi với `20:15:30 UTC` cho kết quả `03:15:30` ngày hôm sau, kể cả với thời gian SQLite trả về không kèm múi giờ. [Chuyển đổi thời gian](../../../frontend/src/services/fleetTime.js)

Tạo lịch trùng xe và tài xế với lịch có sẵn trả HTTP `409`. Form giữ dữ liệu người dùng đã nhập và hiển thị thông báo trùng ca. Đổi giờ có thể tạo lịch, sau đó sửa và hủy lịch. Lịch đã hủy vẫn hiển thị trong danh sách. [Trang lịch chạy](../../../frontend/src/pages/admin/SchedulesPage.jsx)

## Kiểm tra tích hợp

- Frontend build thành công với `npm run build`.
- Chạy giao diện trong DOM mô phỏng với API FastAPI và SQLite tạm. Đã kiểm tra tạo, gán tài xế, sửa và xóa xe chưa có lịch.
- Tài xế gửi sự cố qua API. Admin phản hồi và đổi trạng thái thành `RESOLVED`. API phía tài xế trả trạng thái đã xử lý. [Trang sự cố](../../../frontend/src/pages/admin/IncidentsPage.jsx)
