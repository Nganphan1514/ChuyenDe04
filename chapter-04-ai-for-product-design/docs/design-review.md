# SleepAlert AI Design Review & Ergonomic Assessment Report

> **Provenance**
> - **Source prompt:** [P4.4 — AI Design Review](../prompts/review-design.prompt.md)
> - **Artifact status:** `Accepted & Updated (MVP Locked — 2026-12-07)`
> - **Human action:** `MEMBER_01` re-audited Chapter 4 design against the locked MVP decisions, removed Face 128D & native Mobile App items, and verified QR CCCD fallback & Mobile-first Web usability.

---

## 1. Tiêu chuẩn Đối chiếu
- **NHTSA Driver Distraction Guidelines:** Thời gian liếc nhìn HUD $\le 1.0$s.
- **WCAG 2.1 AA/AAA:** Độ tương phản chữ/nền trên Night-mode `#090D16` đạt $\ge 7:1$ cho trạng thái cảnh báo.
- **Mobile Ergonomics:** Vùng chạm nút tối thiểu `44px × 44px`, không tràn ngang ở `375px`.

---

## 2. Bảng Thẩm định Thiết kế (Findings & Resolutions)

| ID | Lĩnh vực | Mức độ | Phát hiện | Cách khắc phục đã áp dụng |
| :---: | :--- | :---: | :--- | :--- |
| **F1** | Scope Alignment | **CRITICAL** | Bản thiết kế cũ còn chứa luồng FaceID 128D trên cabin và Mobile App riêng có màn hình Quét khuôn mặt. | Loại bỏ hoàn toàn Face 128D & Mobile Native; chuyển sang **Driver Mobile-first Web Responsive** và **Hiệu chuẩn mắt 3s** thuần túy. |
| **F2** | QR CCCD Resilience | **HIGH** | Nếu máy demo không có camera phụ hoặc chạy HTTP LAN, trình duyệt chặn `getUserMedia` khiến Admin không tạo được tài xế. | Bổ sung 2 cơ chế dự phòng ngay trong Modal QR CCCD: **Dán chuỗi QR mẫu** và **Nhập tay trực tiếp**. |
| **F3** | Night-Vision HUD | **HIGH** | Giao diện sáng gây chói mắt tài xế chạy đêm. | Áp dụng nền `#090D16`, viền màu trạng thái và phát còi/giọng nói bất đồng bộ $\le 500$ms. |
| **F4** | Alert Triage | **HIGH** | Quản lý dễ bỏ sót cảnh báo đỏ nếu phải tải lại trang thủ công. | Tích hợp SSE Realtime Toast + nút 1 chạm chuyển trạng thái `NEW → ACKNOWLEDGED → RESOLVED / FALSE_ALARM`. |
| **F5** | Device Visibility | **MEDIUM** | Admin không biết thiết bị camera trên xe bị rút nguồn hay tụt FPS. | Bổ sung bảng thiết bị với badge 3 mức sức khỏe (`ONLINE_HEALTHY`, `ONLINE_DEGRADED`, `OFFLINE`) + số sự kiện Outbox tồn đọng. |
| **F6** | Mobile Touch | **MEDIUM** | Bảng dữ liệu rộng bị vỡ layout trên điện thoại tài xế. | Chuyển sang bố cục Card dọc + Bottom Navigation 5 mục trên `DriverLayout`. |

---

## 3. Kết luận
Thiết kế Chương 4 và `prototype/index.html` đã khớp 100% với 14 yêu cầu MVP (`MVP-01` → `MVP-14`), sẵn sàng cho `MEMBER_02` đồng bộ `docs/design/` và bước sang Chương 5 (Kiến trúc & DB/API).
