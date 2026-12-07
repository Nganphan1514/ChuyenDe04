# KNOWN ISSUES & FUTURE ROADMAP — SLEEPALERT

> **Phụ trách:** `MEMBER_01` (Chương 9 — `P9.1`)  
> **Nguyên tắc:** Ghi nhận trung thực các giới hạn kỹ thuật hiện tại và hướng nâng cấp sau MVP.

---

## 1. Các Giới hạn Hiện tại (Known Issues)

1. **SSE In-Process Single-Worker Limitation:**
   - `SSEManager` lưu danh sách subscriber trong bộ nhớ RAM của tiến trình FastAPI. Khi chạy 1 worker (phù hợp quy mô MVP/demo), SSE hoạt động tức thì; nếu scale ngang nhiều worker/container cần thay bằng Redis Pub/Sub.
2. **Quyền Camera trình duyệt cho Quét QR CCCD trên HTTP LAN:**
   - Trình duyệt hiện đại chặn `getUserMedia()` trên kết nối HTTP khác `localhost`. Khi demo qua IP LAN không có HTTPS, Quản lý cần dùng chế độ **Fallback dán chuỗi QR mẫu hoặc nhập tay** đã tích hợp sẵn trong Modal.
3. **Độ chính xác EAR trong điều kiện đeo kính râm tối màu / ngược sáng mạnh:**
   - MediaPipe Face Mesh phụ thuộc ánh sáng nhìn thấy trên webcam RGB thông thường; kính râm đen hoàn toàn có thể che khuất mí mắt. Hệ thống đã có cảnh báo thiếu sáng ($V_{mean} < 30$) và `FACE_LOST > 3s`, nhưng triển khai thực tế trên xe đêm cần camera hồng ngoại (IR 850nm).
4. **Dịch vụ Trạm dừng nghỉ phụ thuộc tọa độ GPS đầu vào:**
   - Trên laptop demo không có module GPS phần cứng, `RestStopService` dùng tọa độ mặc định khu vực Đà Nẵng (QL1A) kết hợp cache 10 phút và danh sách trạm mẫu offline.

---

## 2. Hướng Phát triển Tiếp theo (Post-MVP Roadmap)
- Nâng cấp `SSEManager` hỗ trợ Redis Pub/Sub cho triển khai đa worker.
- Tích hợp module GPS USB (NMEA) thực tế trên thiết bị biên Raspberry Pi / Jetson Nano + Camera IR ban đêm.
- Bổ sung xuất báo cáo CSV/Excel định kỳ và thống kê biểu đồ khung giờ nguy cơ cao (00h–04h).
- Xem xét tích hợp Face Authentication 128D như một module tùy chọn (opt-in) ở phiên bản v2.0.
