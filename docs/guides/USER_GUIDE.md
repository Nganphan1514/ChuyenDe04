# Hướng dẫn sử dụng SleepAlert

## Mở cổng Web

Khởi động hệ thống theo [hướng dẫn cài đặt](INSTALLATION_GUIDE.md) rồi mở `http://localhost:5173` khi chạy Vite cục bộ. Khi triển khai, dùng địa chỉ do quản trị viên cung cấp.

| Vai trò | Tên đăng nhập seed | Mật khẩu seed | Khu vực sau đăng nhập |
| --- | --- | --- | --- |
| Quản lý | `admin` | `Admin@123` | Tổng quan đội xe |
| Tài xế | `driver01` | `Driver@123` | Trang chủ Tài xế |

Các tài khoản trên dùng cho môi trường demo cục bộ. Mỗi người dùng dùng tài khoản được cấp ở môi trường triển khai. Bấm **Đăng xuất** khi dùng xong.

## Quản lý

1. **Tổng quan** hiển thị số cảnh báo, tình trạng camera và các sự kiện gần đây. Khi SSE đang kết nối, cảnh báo mới có thể hiện thông báo trực tiếp. Xem **Thiết bị** để kiểm tra mã camera, FPS, lượng chờ gửi và heartbeat.
2. **Cảnh báo** lọc theo trạng thái rồi bấm **Chi tiết / Xử lý**. Kiểm tra dữ liệu, ảnh nếu có và ghi chú. Có thể xác nhận đã tiếp nhận, đánh dấu đã xử lý hoặc báo cảnh báo nhầm tùy trạng thái.
3. **Tài xế** → **Thêm tài xế** → **Quét QR CCCD**. Cho phép camera nếu dùng chế độ quét, hoặc bấm **Dùng chuỗi mẫu** → **Điền thông tin**. Kiểm tra dữ liệu rồi điền thông tin đăng nhập và lưu. Có thể **Nhập tay**, khóa/mở khóa tài khoản và **Gửi thông báo**. Danh sách che số CCCD.
4. **Phương tiện** → **Thêm phương tiện**. Nhập biển số, thông tin xe và tài xế mặc định nếu có. Có thể sửa hoặc chọn tài xế khác cho xe đã gán. API hiện giữ gán cũ khi nhận giá trị trống.
5. **Lịch chạy** → **Tạo lịch chạy**. Chọn xe, tài xế, tuyến, giờ đi và giờ kết thúc theo giờ Việt Nam. Nếu hệ thống báo trùng ca, chọn khoảng khác. Dùng thao tác hủy khi chuyến không chạy để giữ lịch sử.
6. **Sự cố** hiển thị báo cáo của tài xế. Mở mục cần xử lý, nhập phản hồi và chọn trạng thái phù hợp. Tài xế xem lại phản hồi ở cổng cá nhân.

## Tài xế

1. Mở **Trang chủ** để xem chuyến gần nhất và thông báo. Bấm **Đánh dấu đã đọc** sau khi xem thông báo.
2. **Lịch chạy** hiển thị tuyến, phương tiện, thời gian và trạng thái của các lịch đã phân công.
3. **Cảnh báo** hiển thị lịch sử của tài khoản. Bấm **Xem ảnh cảnh báo** nếu có ảnh. Nếu ảnh không tải được, dùng **Thử lại**.
4. **Sự cố** cho phép nhập tiêu đề, mô tả và gửi. Có thể xem trạng thái và phản hồi của quản lý ngay trên trang đó.
5. **Hồ sơ** cho phép cập nhật số điện thoại và địa chỉ. Dùng **Lưu thay đổi** và đợi thông báo xác nhận.

## Khi cần xử lý sự cố

| Tình huống | Cách kiểm tra |
| --- | --- |
| QR không mở camera | Kiểm tra quyền camera và dùng localhost/HTTPS. Nếu vẫn lỗi, dán chuỗi demo hoặc nhập tay. |
| Dashboard không nhận cảnh báo mới | Kiểm tra trạng thái kết nối SSE, heartbeat và đường truyền Edge đến backend. Có thể mở trang Cảnh báo để đối chiếu dữ liệu đã lưu. |
| Cảnh báo đã phát tại Edge nhưng chưa xuất hiện trên Web | Kiểm tra hàng chờ Outbox và đợi lần đồng bộ sau khi backend có thể truy cập trở lại. |
| Tài xế thiếu lịch hoặc thông báo | Đối chiếu đúng tài khoản và người nhận với quản lý. |
