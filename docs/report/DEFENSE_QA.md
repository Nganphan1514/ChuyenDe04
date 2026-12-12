# Câu hỏi phản biện · SleepAlert

| Câu hỏi | Câu trả lời ngắn |
| --- | --- |
| AI trong tính năng phát hiện là phần nào? | MediaPipe Face Mesh đã huấn luyện sẵn trích landmark. Nhóm dùng các luật theo EAR, MAR, PERCLOS và Head Pose để phân loại trạng thái. |
| Tại sao cần hiệu chuẩn 3 giây? | EAR ở trạng thái mở mắt thay đổi theo từng người và góc đặt camera. Lấy median khi nhìn thẳng rồi dùng ngưỡng 0,75 × EAR cơ sở giúp ngưỡng bám theo mẫu cá nhân. |
| Nhắm mắt 1,5 giây nghĩa là gì? | Với dữ liệu đủ điều kiện, bộ luật dùng quãng thời gian liên tục dưới ngưỡng để nhận DROWSY. Đây là ngưỡng cấu hình của sản phẩm. |
| Nếu trời tối hoặc mặt ra ngoài khung? | Hệ thống phát hiện độ sáng thấp hoặc mất khuôn mặt kéo dài, hiển thị cảnh báo chất lượng đầu vào. Các ca này có kiểm thử bằng dữ liệu tổng hợp. |
| Còi có làm giảm tốc độ vòng camera? | Vòng camera gửi yêu cầu vào hàng đợi và worker phát âm thanh riêng. Đã đo lượt dispatch mô phỏng. Cần đo âm thanh bắt đầu trên thiết bị thật để kiểm tra ngưỡng 500 ms. |
| Mất 4G thì cảnh báo đến Admin thế nào? | Edge vẫn xử lý cục bộ và lưu SQLite Outbox. Khi kết nối lại, worker gửi theo cùng event_id. API nhận lại cùng ID sẽ trả bản ghi cũ. Hết retry chuyển DEAD_LETTER để xử lý tiếp. |
| Vì sao SSE phù hợp? | Dashboard chủ yếu nhận sự kiện một chiều từ máy chủ. Các thao tác cập nhật, truy vấn danh sách và gửi sự cố vẫn dùng REST. |
| Tài xế có thể thấy ảnh cảnh báo người khác không? | Backend xác định vai trò và quyền sở hữu từ phiên đăng nhập. Kết quả kiểm thử có ca xác minh truy cập ảnh ngoài phạm vi bị từ chối. |
| Vì sao chống trùng lịch ở backend? | Cùng một xe hay tài xế chỉ được xếp vào các khoảng thời gian không giao nhau. Backend kiểm tra dữ liệu có thẩm quyền và trả 409 khi trùng, kể cả khi thao tác đến từ client khác. |
| Có số liệu độ chính xác ngoài đường không? | Đợt này có unit test dữ liệu tổng hợp, kiểm thử API, các luồng nghiệp vụ và responsive. Muốn kết luận về độ chính xác cần video đã gán nhãn, nhiều điều kiện ánh sáng và đo false positives/false negatives. |
| Dùng AI để làm đồ án thì nhóm kiểm chứng thế nào? | Nhóm đọc lại yêu cầu, chọn đề xuất phù hợp, đối chiếu routes/UI, chạy test và ghi giới hạn. Smoke test Day 6 tìm được lỗi import mà suite ban đầu chưa phát hiện. |
| 70/30 dựa trên gì? | Tỷ trọng đi theo phân công. Báo cáo liệt kê đầu ra và commit của từng người để đối chiếu. |
