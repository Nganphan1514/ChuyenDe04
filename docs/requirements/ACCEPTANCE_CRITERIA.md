# ACCEPTANCE CRITERIA (GHERKIN) — SLEEPALERT

> **Phase:** PHASE 2 – Requirement Engineering  
> **Định dạng:** Gherkin (`Given - When - Then`) phủ toàn bộ luồng nghiệp vụ trọng yếu (`MVP-01` → `MVP-14`).

---

## AC-01: Hiệu chuẩn mắt cá nhân 3 giây (`MVP-01`)
```gherkin
Given thiết bị Edge khởi động camera thành công và phát hiện khuôn mặt ổn định
When tài xế nhìn thẳng bình thường trong 3.0 giây liên tục
Then hệ thống tính EAR_base = median(EAR_samples) và đặt EAR_thresh = 0.75 * EAR_base
And chuyển sang trạng thái giám sát ACTIVE_MONITORING
```

## AC-02: Phân loại buồn ngủ & Phát còi không chặn FPS (`MVP-02`, `MVP-03`)
```gherkin
Given hệ thống Edge đang ở trạng thái ACTIVE_MONITORING ở tốc độ >= 25 FPS
When tài xế nhắm mắt (EAR < EAR_thresh) liên tục >= 1.5 giây hoặc PERCLOS >= 0.25
Then trạng thái chuyển sang DROWSY
And AsyncAudioEngine phát còi báo động khẩn cấp trong <= 500ms
And vòng lặp camera vẫn duy trì >= 25 FPS không bị treo
And khi tài xế mở mắt lại liên tục >= 0.5 giây thì còi tự động dừng
```

## AC-03: Fail-safe mất khuôn mặt & thiếu sáng (`MVP-05`)
```gherkin
Given hệ thống Edge đang giám sát
When không phát hiện khuôn mặt liên tục > 3.0 giây
Then hệ thống hiển thị trạng thái FACE_LOST và phát âm nhắc điều chỉnh camera
When độ sáng trung bình khung hình V_mean < 30
Then hệ thống hiển thị cảnh báo LOW_LIGHT trên HUD
```

## AC-04: SQLite Offline Outbox & Đồng bộ Idempotent (`MVP-06`, `MVP-10`)
```gherkin
Given Backend API đang tắt hoặc mất kết nối mạng
When thiết bị Edge phát sinh sự kiện DROWSY kèm ảnh snapshot
Then Edge vẫn phát còi tại cabin bình thường
And lưu bản ghi sự kiện với event_id (UUID) và trạng thái PENDING vào SQLite Outbox
When Backend API hoạt động trở lại
Then Outbox worker tự động gửi POST /api/v1/internal/alerts kèm X-Device-Key
And nếu cùng event_id bị gửi lại lần 2 thì Backend trả 200 OK và không tạo bản ghi trùng trong PostgreSQL
```

## AC-05: Xác thực JWT Fail-closed & Chống IDOR (`MVP-07`)
```gherkin
Given tài khoản driver01 đang có JWT Access Token còn hạn
When ADMIN khóa tài khoản driver01 (is_active = false hoặc tăng token_version)
And driver01 gọi GET /api/v1/drivers/me bằng token cũ
Then Backend trả về 401 Unauthorized ngay lập tức

Given driver01 đã đăng nhập hợp lệ
When driver01 cố gắng gọi API dành cho ADMIN (ví dụ GET /api/v1/drivers)
Then Backend trả về 403 Forbidden
When driver01 yêu cầu GET /api/v1/snapshots/{filename_cua_driver02}
Then Backend trả về 403 Forbidden
```

## AC-06: Quét QR CCCD Việt Nam & Tạo Tài xế (`MVP-08`)
```gherkin
Given ADMIN đang mở modal Quét QR CCCD trên Web Admin
When hệ thống nhận chuỗi QR hợp lệ "079200012345|272123456|NGUYEN VAN AN|15051995|Nam|Quan 1, TP HCM|10012022"
And gửi POST /api/v1/drivers/parse-cccd-qr
Then Backend trả về 200 OK với full_name="NGUYEN VAN AN", cccd_number="079200012345", date_of_birth="1995-05-15", address="Quan 1, TP HCM", suggested_username="nguyenvanan"
When ADMIN nhấn Lưu tài xế mới
Then Backend tạo đồng thời user (role=DRIVER) và driver trong 1 DB transaction
And nếu chuỗi QR sai định dạng thì Backend trả về 422 Unprocessable Entity và giao diện cho phép nhập tay
```

## AC-07: Lập lịch chạy chống trùng ca (`MVP-09`)
```gherkin
Given tài xế D1 và xe V1 đã có lịch chạy từ 08:00 đến 12:00 ngày 10/12/2026
When ADMIN tạo lịch mới cho tài xế D1 (hoặc xe V1) từ 10:00 đến 14:00 cùng ngày
Then Backend từ chối với HTTP 409 Conflict kèm thông báo chi tiết ca bị trùng
And không ghi bản ghi lịch trùng vào cơ sở dữ liệu
```

## AC-08: Cảnh báo SSE Realtime & Vòng đời Cảnh báo (`MVP-10`, `MVP-13`)
```gherkin
Given ADMIN đang mở trang Dashboard có kết nối SSE GET /api/v1/events/stream
When Edge gửi cảnh báo DROWSY mới lên POST /api/v1/internal/alerts
Then Web Admin nhận sự kiện SSE và hiển thị Toast kèm ảnh snapshot trong < 2 giây
When ADMIN bấm "Xác nhận" rồi "Đã xử lý" kèm ghi chú "Đã gọi nhắc tài xế dừng nghỉ"
Then trạng thái cảnh báo chuyển NEW -> ACKNOWLEDGED -> RESOLVED
And hệ thống ghi lại bản ghi audit_logs với actor_id, thời gian và ghi chú
```

## AC-09: Giám sát sức khỏe thiết bị Camera (`MVP-11`)
```gherkin
Given thiết bị CAM-01 gửi heartbeat mỗi 20 giây với FPS = 28 và outbox_pending = 0
Then trạng thái thiết bị hiển thị ONLINE_HEALTHY
When CAM-01 gửi heartbeat với FPS = 12 hoặc outbox_pending = 15
Then trạng thái thiết bị hiển thị ONLINE_DEGRADED
When CAM-01 ngừng gửi heartbeat quá 60 giây
Then trạng thái thiết bị tự động hiển thị OFFLINE
```

## AC-10: Driver Portal Mobile-first Responsive (`MVP-12`, `MVP-14`)
```gherkin
Given tài xế mở Web Driver Portal trên màn hình điện thoại rộng 375px
When tài xế chuyển đổi giữa các tab Trang chủ, Lịch chạy, Cảnh báo, Sự cố, Hồ sơ qua Bottom Navigation
Then không có thanh cuộn ngang bị tràn layout và nút thao tác có kích thước chạm >= 44px
And tài xế gửi được báo cáo sự cố mới và thấy trạng thái cập nhật khi ADMIN phản hồi
```
