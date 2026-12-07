# USER STORIES — SLEEPALERT

> **Phase:** PHASE 2 – Requirement Engineering  
> **Mapping:** Mỗi User Story gắn trực tiếp với mã `MVP-01` → `MVP-14` trong [PRD.md](PRD.md).

---

## Epic 1: Giám sát An toàn tại Buồng lái (Edge AI — `MVP-01` → `MVP-06`)

- **US-01 (`MVP-01`):** Là **Tài xế**, tôi muốn hệ thống tự động hiệu chuẩn kích thước mắt cá nhân trong 3 giây đầu ca lái để không bị báo động giả do đặc điểm mắt nhỏ hoặc đeo kính.
- **US-02 (`MVP-02`):** Là **Tài xế**, tôi muốn hệ thống theo dõi đồng thời nhắm mắt (EAR/PERCLOS), ngáp (MAR) và cúi/quay đầu (Head Pose) để phân biệt rõ giữa mệt mỏi nhẹ, mất tập trung và ngủ gật nguy hiểm.
- **US-03 (`MVP-03`):** Là **Tài xế**, tôi muốn nhận cảnh báo giọng nói tiếng Việt nhẹ nhàng khi chớm mệt và còi hú lớn tức thì ($\le 500$ms) khi ngủ gật để tỉnh táo kịp thời mà không cần nhìn màn hình.
- **US-04 (`MVP-04`):** Là **Tài xế**, tôi muốn được gợi ý trạm dừng nghỉ gần nhất bằng giọng nói khi mệt mỏi lặp lại nhiều lần để biết nơi tấp vào nghỉ an toàn.
- **US-05 (`MVP-05`):** Là **Tài xế**, tôi muốn hệ thống nhắc nhở khi camera bị che khuất/mất mặt quá 3 giây hoặc cabin quá tối để tôi điều chỉnh tư thế/ánh sáng.
- **US-06 (`MVP-06`):** Là **Quản lý đội xe**, tôi muốn thiết bị Edge vẫn cảnh báo bình thường khi xe mất sóng 4G, tự lưu sự kiện vào bộ nhớ cục bộ và đồng bộ không trùng lặp khi có mạng lại.

---

## Epic 2: Xác thực, Phân quyền & Bảo mật (`MVP-07`)

- **US-07 (`MVP-07`):** Là **Người dùng (`ADMIN` / `DRIVER`)**, tôi muốn đăng nhập an toàn bằng tài khoản/mật khẩu và tự động gia hạn phiên làm việc (Refresh Token) để không bị gián đoạn thao tác.
- **US-08 (`MVP-07`):** Là **Quản lý đội xe (`ADMIN`)**, tôi muốn khi tôi khóa tài khoản một tài xế thì phiên đăng nhập hiện tại của họ bị vô hiệu hóa ngay lập tức (`401`) để bảo vệ dữ liệu đội xe.
- **US-09 (`MVP-07`):** Là **Tài xế (`DRIVER`)**, tôi chỉ được xem lịch chạy, cảnh báo và ảnh snapshot của chính mình và không thể truy cập dữ liệu của tài xế khác hay trang quản trị.

---

## Epic 3: Quản trị Đội xe & Quét QR CCCD (`MVP-08`, `MVP-09`, `MVP-13`)

- **US-10 (`MVP-08`):** Là **Quản lý đội xe (`ADMIN`)**, tôi muốn quét mã QR trên CCCD của tài xế bằng camera trình duyệt (hoặc dán chuỗi QR / nhập tay dự phòng) để hệ thống tự điền Họ tên, Số CCCD, Ngày sinh, Địa chỉ và tạo tài khoản nhanh không sai sót.
- **US-11 (`MVP-08`):** Là **Quản lý đội xe (`ADMIN`)**, tôi muốn số CCCD/GPLX hiển thị ở dạng che một phần trên danh sách để hạn chế lộ thông tin cá nhân trên màn hình điều hành.
- **US-12 (`MVP-09`):** Là **Quản lý đội xe (`ADMIN`)**, tôi muốn quản lý danh sách phương tiện (biển số duy nhất, gán tài xế mặc định) để biết xe nào đang hoạt động.
- **US-13 (`MVP-09`):** Là **Quản lý đội xe (`ADMIN`)**, tôi muốn lập lịch chạy cho tài xế và xe sao cho hệ thống tự động chặn nếu bị trùng khoảng thời gian của cùng tài xế hoặc cùng phương tiện.

---

## Epic 4: Giám sát Thời gian thực, Vòng đời Cảnh báo & Thiết bị (`MVP-10`, `MVP-11`, `MVP-13`)

- **US-14 (`MVP-10`):** Là **Quản lý đội xe (`ADMIN`)**, tôi muốn nhận thông báo cảnh báo tức thì (Toast + âm báo + ảnh snapshot) ngay trên Dashboard khi có tài xế ngủ gật mà không cần tải lại trang.
- **US-15 (`MVP-10`):** Là **Quản lý đội xe (`ADMIN`)**, tôi muốn cập nhật trạng thái xử lý cảnh báo (`NEW → ACKNOWLEDGED → RESOLVED / FALSE_ALARM`) kèm ghi chú và lưu lịch sử kiểm toán để theo dõi trách nhiệm điều phối.
- **US-16 (`MVP-11`):** Là **Quản lý đội xe (`ADMIN`)**, tôi muốn xem trạng thái sức khỏe từng camera trên xe (`ONLINE_HEALTHY`, `ONLINE_DEGRADED`, `OFFLINE`, FPS, số sự kiện chờ đồng bộ) để phát hiện sớm thiết bị hỏng hoặc bị rút nguồn.

---

## Epic 5: Cổng Tài xế Mobile-first, Sự cố & Thông báo (`MVP-12`, `MVP-14`)

- **US-17 (`MVP-14`):** Là **Tài xế (`DRIVER`)**, tôi muốn mở trình duyệt trên điện thoại để xem nhanh xe được giao, lịch chạy sắp tới, lịch sử cảnh báo (kèm ảnh) và cập nhật SĐT/địa chỉ với giao diện dễ bấm một tay.
- **US-18 (`MVP-12`):** Là **Tài xế (`DRIVER`)**, tôi muốn gửi báo cáo sự cố trên đường (hỏng xe, kẹt xe, camera lỗi) kèm mô tả và nhận phản hồi xử lý từ Quản lý.
- **US-19 (`MVP-12`):** Là **Quản lý đội xe (`ADMIN`)**, tôi muốn gửi thông báo trực tiếp cho tài xế và biết tài xế đã đọc hay chưa.
