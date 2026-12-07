# Minh chứng AI review UI UX SleepAlert

**Task D1-06 · Member 2.** Đã đối chiếu bản nháp với kế hoạch nhóm 07–12/12, tài liệu Chương 4 của Member 1 tại commit `4055447` và prototype HTML có trong `develop` tại `d28f890`. Các thay đổi của phiên review nằm trong bốn tài liệu thiết kế và minh chứng này.

## Yêu cầu review

> Đối chiếu user flow, wireframe, product design và prototype Chương 4 với bản nháp D1-06. Kiểm tra số mục điều hướng của tài xế, phương án nhập thay thế cho QR CCCD, vòng đời cảnh báo và các màu dùng trong prototype. Gắn mỗi kết luận với mã nguồn, kết quả chạy hoặc điểm cần kiểm tra khi triển khai.

| Phát hiện và căn cứ | Quyết định đưa vào tài liệu | Kết quả kiểm tra hoặc việc còn lại |
|---|---|---|
| Bản nháp ghi bốn mục cho tài xế, còn `setMobileTab()` và wireframe mới có năm mục, gồm Cảnh báo. | Bổ sung Cảnh báo và dùng tên Hồ sơ như prototype. Giữ HUD là giao diện của thiết bị Edge. | Chạy JavaScript với DOM mô phỏng và xác nhận 5 mục đổi nội dung, mỗi lần chỉ có một mục được chọn. |
| `parseSampleQr()` dùng dữ liệu mẫu và xử lý trực tiếp trong trình duyệt. `saveDriverFromModal()` thêm hàng vào bảng hiện tại. | Giữ hai cách dự phòng là dán chuỗi và nhập tay. Ghi camera thật và tạo tài khoản qua API là phạm vi khi triển khai. | Parse chuỗi sai báo lỗi. Chuỗi tổng hợp điền được ngày sinh và tên đăng nhập mẫu. Khi lưu, CCCD đã che và modal đóng. Tên có dấu hiện bị bỏ ký tự có dấu khi gợi ý username. Giữ kiểm tra chuẩn hóa Unicode cho bản tích hợp. |
| `advanceAlert()` mô phỏng `NEW → ACKNOWLEDGED → RESOLVED`. `toggleOffline()` chỉ cập nhật bộ đếm trong trang. | Giữ nhánh `FALSE_ALARM`, SSE và SQLite Outbox trong luồng MVP, ghi mức mô phỏng hiện tại riêng. | JavaScript cho thấy hai lần chuyển trạng thái cảnh báo và bộ đếm từ 1 xuống 0 khi trở lại online. Chưa có kết quả đo độ trễ hoặc xác minh lưu bền. |
| CSS prototype dùng đúng 10 token. Với công thức tương phản độ chói tương đối, chữ `#F8FAFC` trên nền `#090D16` đạt khoảng 18,57:1. Chữ trắng trên nút `#EF4444` là khoảng 3,76:1. | Đồng bộ tên và giá trị token, giữ mức 7:1 là mục tiêu thiết kế Chương 4 và ghi nút đỏ cần chỉnh. | Kết quả được tính từ mã màu CSS. Kiểm tra lại cặp màu sau khi dựng component React. |

## Quyết định sau review

Đề xuất ban đầu là dùng bốn mục điều hướng để thanh dưới gọn hơn. Khi đối chiếu nguồn cập nhật của leader và kiểm tra các hàm JavaScript, chọn giữ đủ năm mục để lịch sử cảnh báo có lối vào riêng. Chưa thay đổi prototype Chương 4. Các điểm về username có dấu và tương phản nút đỏ được ghi để nhóm review trước khi triển khai frontend.

## Trạng thái nghiệm thu

Đã đồng bộ [User Flow](../../design/USER_FLOW.md), [Sitemap](../../design/SITEMAP.md), [Wireframe](../../design/WIREFRAME.md) và [Design System](../../design/DESIGN_SYSTEM.md). Kiểm tra JavaScript chạy trên Node với DOM mô phỏng. Các phép thử bố cục trên trình duyệt ở 375 px và 1440 px, focus bàn phím, camera thật và xác nhận route React vẫn chờ kiểm thử hiển thị hoặc tích hợp.

Nguồn đối chiếu gồm [prototype Chương 4](../../../chapter-04-ai-for-product-design/prototype/index.html), [đặc tả thiết kế](../../../chapter-04-ai-for-product-design/docs/product-design.md) và [luồng người dùng Chương 4](../../../chapter-04-ai-for-product-design/docs/user-flows.md).
