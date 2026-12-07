# Luồng người dùng SleepAlert

Tài liệu thiết kế D1-06 cho hai vai trò web `ADMIN` và `DRIVER`, đồng bộ với Chương 4 cập nhật ở commit `4055447`. Driver Portal chạy trên web responsive. Thiết bị Edge xử lý cảnh báo tại cabin. Các bước yêu cầu backend trong tài liệu mô tả hành vi MVP. Prototype minh họa tương tác bằng dữ liệu mô phỏng.

## Đăng nhập và phân quyền

1. Người dùng mở trang đăng nhập và nhập thông tin tài khoản.
2. Server trả vai trò của phiên. `ADMIN` đến Tổng quan, `DRIVER` đến Trang chủ tài xế.
3. Đăng nhập sai giữ người dùng ở form và hiển thị lỗi. Phiên hết hạn yêu cầu đăng nhập lại. Trang bị giới hạn quyền hiển thị trạng thái từ chối và cho phép quay về trang chủ đúng vai trò.

## Admin tạo tài xế bằng QR CCCD

1. Từ **Quản lý → Tài xế**, chọn **Thêm tài xế**.
2. Admin chọn mở camera, dán chuỗi QR hoặc nhập tay. Khi camera thiếu quyền, không sẵn sàng hoặc QR không đọc được, giữ hai cách nhập thay thế trong cùng modal.
3. Khi đọc được QR, form điền họ tên, CCCD, ngày sinh, địa chỉ và gợi ý tên đăng nhập. Admin kiểm tra lại, bổ sung số điện thoại và mật khẩu trước khi xác nhận tạo tài khoản. Đóng cửa sổ quét thì dừng camera. Prototype hiện mô phỏng bước đọc bằng chuỗi mẫu và lưu vào bảng trên trang.
4. Nếu dữ liệu bị trùng, giữ form và báo tại trường liên quan. Khi lưu thành công, quay lại danh sách với số định danh đã che.

## Admin xử lý lịch, cảnh báo và sự cố

| Luồng | Thao tác chính | Khi lỗi hoặc thiếu dữ liệu |
|---|---|---|
| Lịch chạy | Chọn xe, tài xế và thời gian rồi lưu. | Nếu thời gian trùng, giữ dữ liệu và cho sửa khung giờ, xe hoặc tài xế. |
| Cảnh báo | Nhận toast qua SSE, mở sự kiện và ảnh nếu có. Xác nhận `NEW → ACKNOWLEDGED`, rồi chọn `RESOLVED` hoặc `FALSE_ALARM` kèm ghi chú. | Khi ảnh thiếu hoặc lỗi tải, giữ thông tin sự kiện. Khi mất kết nối, hiển thị tình trạng kết nối và cho tải lại. Prototype có thể minh họa nhánh `RESOLVED`. |
| Sự cố | Mở sự cố gửi từ Driver Portal, nhập phản hồi và cập nhật trạng thái xử lý. | Nếu lưu thất bại, giữ nội dung vừa nhập và thông báo kết quả. |
| Thiết bị | Xem FPS, số sự kiện Outbox và trạng thái `ONLINE_HEALTHY`, `ONLINE_DEGRADED` hoặc `OFFLINE`. | Phân biệt thiết bị ngoại tuyến với lỗi tải trang. |

## Tài xế dùng Driver Portal

1. Đăng nhập bằng trình duyệt điện thoại để xem công việc của mình, lịch chạy và thông báo liên quan.
2. Từ **Cảnh báo**, xem lịch sử và ảnh của mình nếu có. Từ thông báo, đánh dấu đã đọc khi cần. Server kiểm tra quyền truy cập dữ liệu theo phiên.
3. Từ **Sự cố**, điền mô tả và gửi. Chỉ hiển thị thành công sau khi máy chủ xác nhận. Giữ nội dung nếu gửi lỗi.
4. Từ **Hồ sơ**, xem thông tin cá nhân và cập nhật số điện thoại, địa chỉ theo quyền được cấp.

## Thiết bị Edge và màn hình cabin

Sau khi hiệu chuẩn mắt 3 giây, Edge theo dõi **AWAKE**, **FATIGUED**, **DISTRACTED** và **DROWSY**. Khi có sự kiện cần gửi, Edge phát tín hiệu tại cabin và ghi sự kiện vào SQLite Outbox. Nếu mất mạng, Edge tiếp tục cảnh báo tại chỗ và đồng bộ sau. Admin hiển thị sự kiện khi backend đã nhận, kèm mốc thời gian để phân biệt sự kiện vừa phát sinh với sự kiện gửi muộn. Prototype chỉ tăng và xóa bộ đếm mô phỏng.

Nguồn tham chiếu gồm [user flow Chương 4](../../chapter-04-ai-for-product-design/docs/user-flows.md) và [đặc tả tính năng](../../chapter-03-ai-for-requirements-product-analysis/docs/feature-specification.md).
