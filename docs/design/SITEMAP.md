# Sơ đồ trang SleepAlert

Tổ chức theo vai trò. Đây là cây điều hướng thiết kế. Tên đường dẫn chính thức sẽ lấy từ router React khi tích hợp.

| Điểm vào | Nhóm điều hướng | Trang và đích con |
|---|---|---|
| Công khai | Tài khoản | Đăng nhập, phiên hết hạn |
| `ADMIN` | Giám sát | Tổng quan đội xe, Cảnh báo → Chi tiết và ảnh sự kiện, Thiết bị → Tình trạng |
| `ADMIN` | Quản lý | Tài xế → Thêm, chi tiết, chỉnh sửa, quét QR hoặc nhập tay. Phương tiện → Danh sách, chi tiết. Lịch chạy → Danh sách, tạo hoặc sửa lịch. Sự cố → Chi tiết và phản hồi. |
| `ADMIN` | Tài khoản | Thông tin phiên, đăng xuất |
| `DRIVER` | Trang chủ | Xe được giao, ca sắp tới và thông báo liên quan |
| `DRIVER` | Lịch chạy | Lịch cá nhân, chi tiết ca chạy |
| `DRIVER` | Cảnh báo | Lịch sử cảnh báo cá nhân, xem ảnh của sự kiện khi được cấp quyền |
| `DRIVER` | Sự cố | Gửi sự cố, xem phản hồi nếu có |
| `DRIVER` | Hồ sơ | Thông tin cá nhân, cập nhật số điện thoại và địa chỉ |

### Điều hướng và trạng thái

- Admin dùng sidebar ở desktop và menu thu gọn ở màn hình hẹp. Cửa sổ quét QR nằm trong luồng tạo tài xế.
- Driver dùng thanh điều hướng dưới với năm mục **Trang chủ**, **Lịch chạy**, **Cảnh báo**, **Sự cố**, **Hồ sơ**. Đăng xuất nằm ở header theo wireframe Chương 4.
- HUD buồng lái thuộc thiết bị Edge và được mở trên thiết bị.
- Xác định đúng màn hình khi đang tải, dữ liệu rỗng, lỗi tải, phiên hết hạn và thiếu quyền.

Prototype có thanh chuyển nhanh giữa HUD, Admin và Driver để trình bày demo. Admin hiện minh họa dashboard, bảng cảnh báo, trạng thái thiết bị và bảng tài xế trên cùng một màn hình. Cây trang mô tả các màn hình riêng của bản triển khai.

Xem thêm [luồng người dùng](USER_FLOW.md) và [wireframe](WIREFRAME.md).
