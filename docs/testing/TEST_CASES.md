# Ca kiểm thử SleepAlert

**D6-01 · P8.1/P8.3 · Member 2**

Các mã ca liên kết với kết quả thực tế trong [TEST_REPORT.md](TEST_REPORT.md).

| Ca | MVP | Điều kiện và thao tác | Kết quả mong đợi |
| --- | --- | --- | --- |
| QA-01 | MVP-01 | Nạp mẫu EAR ổn định trong 3 giây, lấy median rồi hiệu chuẩn lại. | Ngưỡng bằng 0,75 × EAR cơ sở. Reset xóa dữ liệu mẫu cũ. |
| QA-02 | MVP-02 | Nạp mẫu mắt mở/nhắm, ngáp, 300 mẫu PERCLOS, góc cúi đầu và thiếu landmark. | EAR/MAR/PERCLOS cho kết quả đã định. Landmark thiếu bị từ chối. Analyzer nhận các trạng thái dự kiến và phục hồi khi mở mắt. |
| QA-03 | MVP-03 | Gửi cảnh báo nhẹ và còi vào hàng đợi với đầu phát mô phỏng. Sau đó chạy loa thật có đo thời gian. | Worker nhận đủ hai loại, luồng xử lý chính tiếp tục. Thời gian âm thanh bắt đầu trên phần cứng đạt yêu cầu ≤500 ms. |
| QA-04 | MVP-04 | Tạo lỗi mạng mô phỏng khi tra trạm nghỉ. Gọi tra cứu bất đồng bộ hai lần cùng tọa độ trong TTL. | Nhận trạm fallback, callback trả kết quả và lần sau dùng cache. |
| QA-05 | MVP-05 | Cho analyzer dữ liệu không thấy mặt quá 3 s và V_mean dưới 30. | Phát cảnh báo tương ứng và không dùng mẫu lỗi để kết luận tài xế đang tỉnh. |
| QA-06 | MVP-06 | Lưu alert vào SQLite, mô phỏng backend mất kết nối, mở lại Outbox, đồng bộ khi đường truyền phục hồi và gửi lại cùng event_id. Chạy test hết retry. | Bản ghi PENDING tồn tại qua lần mở lại. Sau đồng bộ chỉ có một alert trên backend, đánh dấu SENT. Hết retry chuyển DEAD_LETTER. |
| QA-07 | MVP-07 | Chạy ca xác thực, refresh, logout, thu hồi token, ràng buộc vai trò và quyền sở hữu ảnh trong bộ integration hiện có. | Phiên hợp lệ vào đúng cổng. Phiên thu hồi và truy cập ngoài quyền bị từ chối. |
| QA-08 | MVP-08 | Dán chuỗi QR giả hợp lệ và chuỗi sai. Tạo tài xế, kiểm tra CCCD hiển thị, khóa/mở khóa. Lặp lại với camera khi có. | Form điền đúng, chuỗi sai có lỗi, danh sách chỉ lộ phần số được phép. Tài khoản phản ánh trạng thái khóa. |
| QA-09 | MVP-09 | Thêm xe và gán tài xế. Tạo lịch, tạo ca trùng xe và trùng tài xế, sửa rồi hủy lịch. | Ca trùng bị chặn với HTTP 409. Sau khi sửa, giờ Việt Nam hiển thị đúng. Hủy lịch giữ lịch sử. |
| QA-10 | MVP-10 | Mở stream Admin, gửi alert có ảnh từ thiết bị thử, xem event SSE, đổi trạng thái bằng tài khoản Admin. Chạy ca backend về audit và gửi lặp. | Nhận alert mới và cập nhật qua stream, ảnh chỉ mở theo quyền. Trạng thái tiến đúng và có audit log, một event_id chỉ sinh một cảnh báo. |
| QA-11 | MVP-11 | Gửi heartbeat khỏe, suy giảm và kiểm tra thiết bị quá hạn heartbeat bằng fixture thời gian. | Thiết bị chuyển ONLINE_HEALTHY, ONLINE_DEGRADED, OFFLINE đúng theo dữ liệu. |
| QA-12 | MVP-12 | Tài xế báo sự cố, Admin phản hồi và gửi thông báo. Tài xế xem phản hồi, đánh dấu đã đọc. | Hai vai trò thấy nội dung phù hợp. Số thông báo chưa đọc giảm sau thao tác. |
| QA-13 | MVP-13 | Mở Admin Portal ở 1440 px. Đi qua dashboard, cảnh báo, thiết bị, tài xế, xe, lịch, sự cố. | Sidebar desktop và nội dung không tràn ngang toàn trang. Các trang và thao tác chính tải được. |
| QA-14 | MVP-14 | Mở cổng Tài xế ở 375 px. Đi qua Trang chủ, lịch, cảnh báo, sự cố, hồ sơ. Kiểm tra thông báo và báo lỗi khi API không sẵn sàng. | 5 đích điều hướng nhìn thấy, cao ít nhất 44 px, không tràn ngang. Các thao tác và màn hình lỗi hiển thị đúng. |

### Dữ liệu dùng lại

- QR giả: `000000000001||Nguyễn Văn Mẫu|15051995|Nam|Đà Nẵng|10012022`. Chuỗi này dành cho môi trường demo.
- Làm mới cơ sở dữ liệu giữa các lượt có ghi để tránh lỗi trùng dữ liệu từ lượt trước. Chỉ sử dụng tài khoản seed được hướng dẫn trong [hướng dẫn sử dụng](../guides/USER_GUIDE.md).
