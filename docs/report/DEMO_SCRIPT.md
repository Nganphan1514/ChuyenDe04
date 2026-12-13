# Kịch bản demo SleepAlert · 7 phút

## Chuẩn bị trước giờ trình bày

- Khởi động backend, DB thử nghiệm và frontend theo [hướng dẫn cài đặt](../guides/INSTALLATION_GUIDE.md). Mở một cửa sổ Admin và một cửa sổ riêng cho Tài xế, để hai phiên đăng nhập độc lập.
- Dùng tài khoản demo `admin / Admin@123` và `driver01 / Driver@123`. Chuẩn bị một xe và một ca mẫu, cùng thiết bị `CAM-01` với khóa seed đã cấu hình như nhau ở backend và Edge.
- Chuẩn bị chuỗi QR giả dưới đây. Nếu demo tạo nhiều lần, làm mới dữ liệu thử hoặc dùng CCCD giả và username mới để tránh trùng.
- Kiểm tra webcam, loa, đủ sáng và quyền camera trên localhost/HTTPS. Phần nhắm mắt thực hiện tại bàn hoặc trong xe đỗ an toàn. Đặt sẵn phương án demo API nếu không có camera.

```text
000000000001||Nguyễn Văn Mẫu|15051995|Nam|Đà Nẵng|10012022
```

| Thời gian | Người trình bày | Thao tác và dấu hiệu cho người xem |
| --- | --- | --- |
| 0:00–0:40 | Member 1 | Nêu bài toán. Chỉ luồng camera → Edge → REST → backend → Web và vị trí SQLite Outbox. |
| 0:40–1:45 | Member 1 | Khởi động Edge, nhìn thẳng để hiệu chuẩn khoảng 3 s. Sau đó nhắm mắt liên tục khoảng 1,5 s hoặc lâu hơn một chút. Chỉ trạng thái DROWSY, còi nếu có và dòng cảnh báo ở Admin. |
| 1:45–2:55 | Member 1 | Ngắt đường từ Edge tới backend thử nghiệm, tạo đúng một sự kiện mới và quan sát Outbox có PENDING. Khôi phục đường truyền trước khi hết số retry, đợi một chu kỳ gửi rồi chỉ bản ghi SENT và một cảnh báo tương ứng trên Admin. Nếu để cả backend tắt, giữ Edge đang chạy. |
| 2:55–4:05 | Member 2 | Admin mở chi tiết cảnh báo, xác nhận tiếp nhận, nhập ghi chú và chuyển Đã xử lý. Chỉ trang Thiết bị và trạng thái heartbeat. |
| 4:05–5:15 | Member 2 | Tạo tài xế từ QR mẫu, chỉ phần CCCD bị che. Mở xe/lịch đã chuẩn bị và thử một khoảng thời gian trùng để thấy thông báo. |
| 5:15–6:25 | Member 2 | Chuyển sang cổng Tài xế ở 375 px. Xem lịch và thông báo, gửi sự cố, mở cổng Admin phản hồi rồi trở lại Tài xế xem kết quả. |
| 6:25–7:00 | Cả hai | Nêu số test thực chạy và phạm vi còn cần thử với camera/loa thật. Mở mục bàn giao và nhận câu hỏi. |

### Thử camera trên máy demo

Sau khi cài phụ thuộc theo [hướng dẫn](../guides/INSTALLATION_GUIDE.md), cấu hình khóa thiết bị demo trùng với backend đã seed. Dùng Outbox riêng cho lượt thử.

```powershell
$env:EDGE_BACKEND_URL = "http://127.0.0.1:8000/api/v1"
$env:EDGE_CAMERA_SOURCE = "0"
$env:EDGE_OUTBOX_DB = "storage/defense_outbox.sqlite3"
python -m edge_core.main
```

Tại bàn, nhìn thẳng khoảng 3 giây để hiệu chuẩn. Tiếp theo chớp mắt bình thường, nhắm mắt khoảng 2 giây, cúi đầu khoảng 3 giây và thử ánh sáng thấp. Ngân đọc trạng thái Edge, Ngọc ghi trạng thái dashboard. Chỉ đánh dấu điều thực sự quan sát được. Nhấn `q` để thoát. Nếu Edge chưa sẵn sàng sau 30 giây, chuyển sang phương án script để giữ đúng thời lượng.

### Phương án khi thiếu camera hoặc stream Edge

Giữ Admin ở Tổng quan rồi chạy ở thư mục repo, với backend demo đã seed và cấu hình khóa khớp:

```powershell
python -m scripts.demo_alert_flow --base-url http://127.0.0.1:8000
```

Nếu dùng khóa khác mặc định, đặt `EDGE_DEVICE_KEY` trong terminal theo cấu hình thiết bị thử. Script gửi một cảnh báo tổng hợp hai lần, in HTTP 201 lần đầu và HTTP 200 lần gửi lại với cùng bản ghi. Mở chi tiết sau khi dashboard nhận sự kiện. Cảnh báo từ script dùng để minh họa API, SSE và idempotency. Ca ngắt mạng xem kết quả cùng các giới hạn tại [QA-06](../testing/TEST_REPORT.md#kết-quả-theo-ca-hệ-thống).

## Tổng duyệt trước khi nộp

Thử tuần tự kịch bản trên máy demo. Xác nhận ca và camera được gán đúng, đồng hồ hiển thị giờ Việt Nam, có thể xem SSE, có thể chạy phương án fallback, và dùng bộ dữ liệu riêng cho buổi trình bày. Hẹn giờ 7 phút và ghi lại các bước còn vướng trước khi duyệt release.


## Kết quả tổng duyệt trên `2404036`

Lượt chạy ngày 13/12/2026 dùng bản build React, Chromium và FastAPI với SQLite tạm. Cảnh báo đến từ dữ liệu tổng hợp đi qua API và SSE thật.

| Bước | Trạng thái | Quan sát |
| --- | --- | --- |
| Benchmark Edge | **ĐÃ CHẠY** | 7/7 trạng thái đúng kỳ vọng trên 785 mẫu tín hiệu tổng hợp. Ngưỡng EAR hiệu chuẩn 0,2250. [Kết quả đo](../testing/AI_EVALUATION.md) |
| Worker âm thanh và trạm nghỉ | **ĐÃ CHẠY** | Hai yêu cầu âm thanh đến bộ ghi mô phỏng trong 0,42 ms. Callback trạm nghỉ trả fallback và lượt hai dùng cache. |
| Khởi chạy Edge với camera | **LỖI** | Môi trường thử thiếu `cv2`. Chưa đo camera hoặc loa thật. |
| Đánh giá video gán nhãn | **CHƯA XÁC MINH** | Chưa có clip gán nhãn được cung cấp. |
| Outbox khi mất kết nối | **ĐÃ CHẠY** | Mô phỏng kết nối bị từ chối. Cùng event_id vẫn PENDING sau khi mở lại SQLite, gửi lại thành công và chuyển SENT. API trả 201 rồi 200 cho cùng sự kiện. |
| Admin Dashboard 1440 px | **ĐÃ CHẠY** | SSE kết nối và toast hiển thị cảnh báo tổng hợp từ FastAPI. |
| Chi tiết và xử lý cảnh báo | **ĐÃ CHẠY** | Mở đúng cảnh báo mới, cập nhật NEW → ACKNOWLEDGED → RESOLVED. |
| Tài xế 375 px | **ĐÃ CHẠY** | Xem thông báo mẫu và ca Đà Nẵng – Huế. Gửi sự cố rồi thấy mục mới. Năm mục điều hướng cao ít nhất 44 px. |
| QR dán chuỗi và lịch trùng | **ĐÃ CHẠY** | Smoke test UI với FastAPI xác nhận chuỗi QR sai bị từ chối, chuỗi mẫu điền đúng dữ liệu, danh sách che CCCD, lịch trùng trả HTTP 409 và có thể sửa để lưu. |
| Quét QR bằng camera | **CHƯA XÁC MINH** | Dùng chuỗi QR giả hoặc nhập tay cho buổi demo nếu không chuẩn bị được webcam. |
