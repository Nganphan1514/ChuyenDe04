# PRODUCT REQUIREMENTS DOCUMENT (PRD) — SLEEPALERT

> **Phase:** PHASE 2 – Requirement Engineering (`P3.1`–`P3.2`)  
> **Phụ trách:** `MEMBER_01` (Đồng bộ với `chapter-03-ai-for-requirements-product-analysis/docs/product-requirements.md`)  
> **Phiên bản:** v1.0 (MVP Locked — 2026-12-07)

---

## 1. Mục tiêu Sản phẩm (Product Objective)
Xây dựng hệ thống **SleepAlert** theo kiến trúc **Edge-First + Clean Modular Monolith** gồm 3 phân hệ:
1. **Edge Vision Unit (Python):** Phát hiện buồn ngủ, mệt mỏi và mất tập trung 100% cục bộ ($\ge 25$ FPS, phản hồi âm thanh $\le 500$ms), hoạt động bền bỉ khi mất mạng nhờ **SQLite Offline Outbox**.
2. **Backend API (FastAPI + PostgreSQL):** Quản lý tập trung đội xe, xác thực JWT fail-closed (2 vai trò `ADMIN`, `DRIVER`), chống IDOR, tiếp nhận sự kiện idempotent và đẩy cảnh báo thời gian thực qua **SSE**.
3. **Web Application Responsive (React + Vite + Tailwind CSS):** Cổng Quản trị (`ADMIN`, Desktop-first, tích hợp **Quét QR CCCD**) và Cổng Tài xế (`DRIVER`, Mobile-first trên trình duyệt điện thoại).

---

## 2. Phân loại Yêu cầu Chức năng theo MoSCoW (`MVP-01` → `MVP-14`)

| Mã | Tên chức năng | Phân hệ | Ưu tiên (MoSCoW) | Mô tả ngắn |
| :---: | :--- | :---: | :---: | :--- |
| `MVP-01` | Hiệu chuẩn mắt cá nhân 3 giây | Edge | **Must Have** | Lấy mẫu EAR 3.0s tính $EAR_{base}$ và $EAR_{thresh} = 0.75 \times EAR_{base}$. |
| `MVP-02` | Phân tích đa chỉ số Rule-based | Edge | **Must Have** | Tính EAR, MAR, PERCLOS (300 frames), Head Pose (Pitch/Yaw) phân loại 4 trạng thái (`AWAKE`, `DISTRACTED`, `FATIGUED`, `DROWSY`). |
| `MVP-03` | Cảnh báo âm thanh đa cấp bất đồng bộ | Edge | **Must Have** | Non-blocking Queue phát giọng nói tiếng Việt (mức 1) và còi báo động (mức 2) trong $\le 500$ms. |
| `MVP-04` | Gợi ý trạm dừng nghỉ gần nhất | Edge | **Should Have** | Tra cứu bất đồng bộ (cache 10 phút + fallback offline) khi mệt mỏi lặp lại trong 15 phút. |
| `MVP-05` | Fail-safe tại biên | Edge | **Must Have** | Cảnh báo mất khuôn mặt (`FACE_LOST` > 3.0s) và cảnh báo thiếu sáng ($V_{mean} < 30$). |
| `MVP-06` | Snapshot + SQLite Outbox + Heartbeat | Edge | **Must Have** | Lưu bền vững sự kiện khi mất mạng, gửi REST API với `X-Device-Key` & `event_id` idempotent, gửi heartbeat 20s/lần. |
| `MVP-07` | Auth JWT Fail-closed, RBAC 2 vai trò & IDOR | Backend | **Must Have** | Login/Refresh/Logout, `bcrypt`, `token_version` fail-closed, `ADMIN`/`DRIVER`, bảo vệ IDOR. |
| `MVP-08` | Quản lý Tài xế & Quét QR CCCD | Backend/FE | **Must Have** | CRUD tài xế (atomic user+driver), che CCCD khi list, API parse chuỗi QR CCCD Việt Nam. |
| `MVP-09` | Quản lý Xe & Lịch chạy chống trùng ca | Backend/FE | **Must Have** | CRUD xe (biển số unique), CRUD lịch chạy chặn trùng `[start_time, end_time)` cho cả xe và tài xế (`409`). |
| `MVP-10` | Vòng đời Cảnh báo, Snapshot Guard & SSE | Backend | **Must Have** | Tiếp nhận alert idempotent, trạng thái `NEW → ACKNOWLEDGED → RESOLVED / FALSE_ALARM`, audit log, SSE realtime, chặn xem ảnh trái phép. |
| `MVP-11` | Giám sát sức khỏe thiết bị Camera | Backend/FE | **Must Have** | Phân loại `ONLINE_HEALTHY`, `ONLINE_DEGRADED`, `OFFLINE` từ heartbeat. |
| `MVP-12` | Báo cáo Sự cố & Thông báo nội bộ | Backend/FE | **Should Have** | Tài xế gửi sự cố, Admin phản hồi; Admin gửi thông báo, Tài xế đánh dấu đã đọc. |
| `MVP-13` | Web Admin Fleet Portal | Frontend | **Must Have** | Dashboard SSE realtime, Alerts, Devices, Drivers + QR CCCD Scanner, Vehicles, Schedules, Incidents. |
| `MVP-14` | Web Driver Portal (Mobile-first) | Frontend | **Must Have** | Giao diện responsive (`375px+`): Trang chủ, Lịch chạy, Lịch sử cảnh báo, Thông báo, Sự cố, Hồ sơ cá nhân. |

### Could Have (Sau MVP)
- Xuất CSV thống kê cảnh báo theo tháng.
- Tùy chỉnh ngưỡng nhạy riêng theo từng xe trên giao diện Admin.

### Won't Have (Loại bỏ khỏi MVP)
- Xác thực khuôn mặt 128D (`dlib`) / phát hiện sai tài xế.
- Mobile App riêng (React Native / Expo).
- Huấn luyện / chạy mô hình ML SVM.
- Đa công ty / đa chi nhánh / 6 vai trò RBAC.
- Khiếu nại vi phạm, Checklist trước chuyến, Xuất PDF, can thiệp phần cứng xe (AEB/CAN bus), stream video thô 24/7 lên Cloud.

---

## 3. Ràng buộc Kiến trúc Bắt buộc
1. **Cấm Edge kết nối trực tiếp DB:** Mọi dữ liệu từ Edge phải đi qua REST API của Backend với header `X-Device-Key`.
2. **Không lưu ảnh `BYTEA` trong PostgreSQL:** Lưu JPEG trên ổ đĩa (`storage/snapshots/`), DB chỉ lưu `snapshot_path`.
3. **Fail-closed Security:** Lỗi DB khi kiểm tra phiên JWT bắt buộc trả `401 Unauthorized`.
4. **Hiệu năng thời gian thực:** Tác vụ âm thanh, ghi đĩa, gửi mạng tuyệt đối không được chặn vòng lặp camera.
