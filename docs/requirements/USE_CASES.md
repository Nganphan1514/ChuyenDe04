# USE CASES SPECIFICATION — SLEEPALERT

> **Phase:** PHASE 2 – Requirement Engineering  
> **Tác nhân (Actors):** `ADMIN` (Quản lý đội xe), `DRIVER` (Tài xế), `Edge Camera Unit` (Thiết bị AI tại cabin).

---

## Danh sách Use Cases Chính

| Mã UC | Tên Use Case | Tác nhân chính | Liên kết MVP |
| :---: | :--- | :---: | :---: |
| `UC-01` | Hiệu chuẩn mắt & Giám sát buồn ngủ tại cabin | `Edge Camera Unit`, `DRIVER` | `MVP-01` → `MVP-05` |
| `UC-02` | Lưu Offline Outbox & Đồng bộ Cảnh báo / Heartbeat | `Edge Camera Unit` | `MVP-06`, `MVP-11` |
| `UC-03` | Đăng nhập, Gia hạn & Đăng xuất JWT | `ADMIN`, `DRIVER` | `MVP-07` |
| `UC-04` | Tạo Tài xế bằng Quét QR CCCD (hoặc nhập tay) | `ADMIN` | `MVP-08`, `MVP-13` |
| `UC-05` | Quản lý Phương tiện & Lập lịch chạy chống trùng ca | `ADMIN` | `MVP-09`, `MVP-13` |
| `UC-06` | Nhận Cảnh báo SSE Realtime & Xử lý Vòng đời Cảnh báo | `ADMIN` | `MVP-10`, `MVP-13` |
| `UC-07` | Giám sát Sức khỏe Thiết bị Camera | `ADMIN` | `MVP-11`, `MVP-13` |
| `UC-08` | Xem Lịch chạy, Lịch sử Cảnh báo & Cập nhật Hồ sơ (Mobile Web) | `DRIVER` | `MVP-14` |
| `UC-09` | Gửi & Phản hồi Báo cáo Sự cố / Thông báo nội bộ | `DRIVER`, `ADMIN` | `MVP-12` |

---

## Đặc tả Chi tiết Các Use Cases Trọng yếu

### `UC-01`: Hiệu chuẩn mắt & Giám sát buồn ngủ tại cabin
- **Tiền điều kiện:** Thiết bị Edge đã bật nguồn, camera kết nối hợp lệ.
- **Luồng chính:**
  1. Edge mở camera 720p/30 FPS và dò khuôn mặt bằng MediaPipe Face Mesh.
  2. Thu thập mẫu EAR trong 3.0s đầu → tính $EAR_{base}$ và $EAR_{thresh} = 0.75 \times EAR_{base}$.
  3. Chuyển sang vòng lặp giám sát: tính `EAR`, `MAR`, `PERCLOS`, `Head Pose`.
  4. Khi phát hiện `FATIGUED` / `DISTRACTED`, đẩy thông điệp nhắc nhở vào `AsyncAudioEngine`.
  5. Khi phát hiện `DROWSY` (nhắm mắt $\ge 1.5$s hoặc `PERCLOS >= 0.25`), kích hoạt còi khẩn cấp trong $\le 500$ms, chụp ảnh snapshot và đẩy sự kiện vào SQLite Outbox.
- **Luồng ngoại lệ:** Mất khuôn mặt $> 3.0$s → phát âm nhắc `FACE_LOST`; thiếu sáng $V_{mean} < 30$ → hiện cảnh báo `LOW_LIGHT`.

### `UC-04`: Tạo Tài xế bằng Quét QR CCCD
- **Tiền điều kiện:** `ADMIN` đã đăng nhập vào Web Admin Portal.
- **Luồng chính:**
  1. `ADMIN` mở trang Tài xế → bấm "Thêm tài xế" → bấm "Quét QR CCCD".
  2. Trình duyệt mở camera (`html5-qrcode`) đọc chuỗi QR trên thẻ CCCD.
  3. Frontend gửi chuỗi thô tới `POST /api/v1/drivers/parse-cccd-qr`.
  4. Backend tách Họ tên, Số CCCD, Ngày sinh, Địa chỉ và gợi ý `username`.
  5. Form tự động điền thông tin; `ADMIN` kiểm tra, nhập SĐT/mật khẩu tạm và bấm Lưu.
  6. Backend tạo `user` + `driver` trong 1 transaction và trả `201 Created`.
- **Luồng thay thế:** Không có camera / trình duyệt chặn camera → `ADMIN` dán chuỗi QR mẫu hoặc nhập tay trực tiếp.

### `UC-06`: Nhận Cảnh báo SSE Realtime & Xử lý Vòng đời Cảnh báo
- **Tiền điều kiện:** `ADMIN` đang mở Dashboard có kết nối SSE (`/api/v1/events/stream`).
- **Luồng chính:**
  1. Backend nhận sự kiện mới từ `POST /api/v1/internal/alerts` (không trùng `event_id`).
  2. Backend phát sự kiện qua `SSEManager` tới toàn bộ phiên `ADMIN` đang kết nối.
  3. Giao diện `ADMIN` bật Toast cảnh báo đỏ + âm báo + nút xem nhanh ảnh snapshot.
  4. `ADMIN` gọi điện nhắc tài xế, sau đó bấm `Xác nhận` (`ACKNOWLEDGED`) → `Đã xử lý` (`RESOLVED`) hoặc `Báo giả` (`FALSE_ALARM`) kèm ghi chú.
  5. Backend cập nhật trạng thái cảnh báo và ghi `audit_logs`.
