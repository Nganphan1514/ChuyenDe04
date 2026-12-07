# Wireframe theo màn hình SleepAlert

Mô tả thứ tự vùng và điểm tương tác để nhóm dựng React. Kiểm tra hai kích thước đại diện là 375 px cho Driver Portal và 1440 px cho Admin Portal.

| Màn hình | Vùng và thứ tự hiển thị | Thao tác và trạng thái |
|---|---|---|
| Đăng nhập | Tên SleepAlert → trường tài khoản và mật khẩu → nút Đăng nhập → thông báo lỗi gần form | Hỗ trợ bàn phím và hiển thị đang gửi. Điều hướng theo vai trò sau khi server xác nhận. |
| Admin tổng quan | Sidebar → tiêu đề và kết nối → thẻ tổng quan → danh sách cảnh báo mới và tình trạng thiết bị | Mở chi tiết sự kiện từ danh sách. Bảng thiết bị có FPS, Outbox và ba nhãn sức khỏe theo Chương 4. |
| Admin tài xế | Tiêu đề → tìm kiếm và nút Thêm tài xế → bảng hoặc thẻ tài xế → form tạo/sửa | CCCD đã che ở danh sách. Form báo lỗi gần trường tương ứng. |
| Modal quét QR | Tiêu đề và nút đóng → vùng camera hoặc hướng dẫn lỗi → nút dán chuỗi hoặc nhập tay → form đã điền → Lưu tài xế | Khi admin chọn camera mới xin quyền. Khi đóng, dừng camera và đưa focus về nút mở. Prototype có ô dán, nút parse giả lập, form chỉnh tay và nút lưu vào bảng mẫu. |
| Admin lịch chạy | Tiêu đề → bộ lọc xe/tài xế/ngày → danh sách lịch → form | Trùng ca hiển thị gần ô thời gian. Giữ dữ liệu đã nhập để sửa. |
| Admin cảnh báo và sự cố | Bộ lọc → danh sách theo thời điểm → chi tiết → thao tác xử lý | Nội dung chi tiết vẫn hiển thị khi ảnh lỗi. Badge có nhãn chữ, trạng thái xử lý có phản hồi sau khi lưu. |
| Driver trang chủ và lịch | Header → thẻ xe và ca sắp tới → danh sách thông báo hoặc lịch → thanh điều hướng dưới | Card một cột ở 375 px, thanh dưới chừa khoảng đệm đáy để khỏi che nội dung. Prototype có khung tối đa 375 px và năm nút điều hướng. |
| Driver cảnh báo | Header → thẻ lịch sử cá nhân → thời điểm, loại, trạng thái và thông tin ảnh → thanh điều hướng dưới | Khi triển khai, chỉ mở ảnh nếu phiên đăng nhập có quyền xem sự kiện. |
| Driver sự cố và hồ sơ | Tiêu đề → danh sách hoặc biểu mẫu → nút chính → thông báo gửi/lưu | Phân biệt lỗi nhập liệu, lỗi mạng và kết quả thành công. Prototype chỉ có phản hồi mô phỏng. |
| HUD cabin | Header thiết bị và Outbox → khung quan sát và nhóm chỉ số EAR/PERCLOS, MAR, hướng đầu → gợi ý trạm nghỉ | Nền tối, trạng thái lớn, chữ và biểu tượng đi cùng màu. Prototype có nút chuyển giữa bốn trạng thái và công tắc mô phỏng mất mạng. |

| Điểm cần kiểm tra | Kết quả mong đợi |
|---|---|
| 375 px | Các nút chính vẫn nhìn thấy, modal cuộn bên trong và nội dung trang không tràn ngang. |
| 1440 px | Sidebar và bảng có khoảng trống đủ đọc, ảnh/modal không che nút tác vụ. |
| Bàn phím | Có focus nhìn thấy, thứ tự Tab hợp lý, đóng modal trả focus về nút mở. |
| Quyền camera bị từ chối | Có đường tiếp tục bằng dán dữ liệu hoặc nhập tay. |

Xem [token và breakpoint](DESIGN_SYSTEM.md) và [wireframe Chương 4](../../chapter-04-ai-for-product-design/docs/wireframes.md).
