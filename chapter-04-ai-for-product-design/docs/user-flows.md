# SleepAlert User Flows & Interaction State Specification

> **Provenance**
> - **Source prompt:** [P4.1 — Create User Flows](../prompts/create-user-flow.prompt.md)
> - **Artifact status:** `Accepted & Updated (MVP Locked — 2026-12-07)`
> - **Human action:** `MEMBER_01` removed excluded legacy flows (Face 128D biometric login, standalone Mobile Expo app) and added locked MVP flows (**Browser QR CCCD Scanner with manual fallback**, **Driver Mobile-first Web Responsive**, **Alert Lifecycle & SSE**, **SQLite Offline Outbox**).

---

## 1. Tổng quan Hệ sinh thái & Tác nhân Trải nghiệm (3 Không gian MVP)

1. **In-Cabin Edge HUD (Thiết bị biên Python — OpenCV + MediaPipe):**
   - Khởi động → Hiệu chuẩn mắt cá nhân 3.0s → Giám sát đa chỉ số Rule-based (`EAR`, `MAR`, `PERCLOS`, `Head Pose`) → Phát còi/giọng nói bất đồng bộ ($\le 500$ms) → Lưu SQLite Offline Outbox & gửi Heartbeat qua REST API.
   - *(Không có xác thực khuôn mặt 128D trên cabin).*
2. **Admin Fleet Portal (Web Desktop-first — Vai trò `ADMIN`):**
   - Dashboard Live SSE (Toast + Snapshot), Quản lý Vòng đời Cảnh báo (`NEW → ACKNOWLEDGED → RESOLVED / FALSE_ALARM`), Sức khỏe Camera (3 mức), Quản lý Tài xế tích hợp **Quét QR CCCD trên trình duyệt**, Quản lý Xe, Lập lịch chống trùng ca, Xử lý Sự cố.
3. **Driver Portal (Web Responsive Mobile-first `375px+` — Vai trò `DRIVER`):**
   - Truy cập trực tiếp qua trình duyệt điện thoại (không cài Mobile App riêng).
   - Bottom Navigation 5 mục: **Trang chủ**, **Lịch chạy**, **Cảnh báo**, **Sự cố**, **Hồ sơ**.

---

## 2. Các Luồng Trải nghiệm Cốt lõi (Core User Flows)

### Flow 1: Khởi động Edge HUD, Hiệu chuẩn Mắt 3 Giây & Giám sát Đa chỉ số (`MVP-01` → `MVP-05`)

```mermaid
stateDiagram-v2
    [*] --> SystemBoot: Khởi động Edge Runner
    SystemBoot --> FaceSearching: Mở Camera 720p/30 FPS
    FaceSearching --> Calibrating: Phát hiện khuôn mặt ổn định
    Calibrating --> ActiveMonitoring: Đủ 3.0s -> EAR_thresh = 0.75 * EAR_base
    ActiveMonitoring --> Distracted: Pitch < -20° (>=2s) hoặc |Yaw| > 25° (>=2.5s)
    ActiveMonitoring --> Fatigued: 0.15 <= PERCLOS < 0.25 hoặc Ngáp >= 20 frames
    ActiveMonitoring --> Drowsy: Nhắm mắt >= 1.5s hoặc PERCLOS >= 0.25
    Drowsy --> ActiveMonitoring: Mở mắt liên tục >= 0.5s (tắt còi)
    ActiveMonitoring --> FaceLost: Mất khuôn mặt > 3.0s (Fail-safe)
    FaceLost --> ActiveMonitoring: Phát hiện lại khuôn mặt
```

### Flow 2: Cảnh báo Bất đồng bộ, SQLite Offline Outbox & SSE Realtime (`MVP-06`, `MVP-10`)

```mermaid
sequenceDiagram
    autonumber
    participant Edge as Edge Vision Unit
    participant Outbox as SQLite Offline Outbox
    participant API as FastAPI Backend
    participant Admin as Web Admin (SSE)

    Edge->>Edge: Phát hiện DROWSY -> Hú còi <= 500ms & chụp Snapshot JPEG
    Edge->>Outbox: Ghi PENDING (event_id = UUID v4)
    alt Có kết nối mạng
        Outbox->>API: POST /api/v1/internal/alerts (X-Device-Key + multipart)
        API->>API: Kiểm tra UNIQUE(event_id), lưu file & DB
        API-->>Admin: SSE push (GET /api/v1/events/stream)
        Admin-->>Admin: Hiện Toast đỏ + Snapshot (< 2s)
        Outbox->>Outbox: Đánh dấu SENT
    else Mất kết nối mạng
        Outbox->>Outbox: Giữ PENDING & tự retry mỗi 15s (tối đa 5 lần -> DEAD_LETTER)
    end
```

### Flow 3: Quản lý Quét QR CCCD Tạo Tài khoản Tài xế (`MVP-08`, `MVP-13`)

```mermaid
flowchart TD
    A[Admin mở trang Tài xế -> Thêm tài xế] --> B{Chọn phương thức nhập}
    B -- Quét QR CCCD (Camera trình duyệt) --> C[html5-qrcode đọc chuỗi QR]
    B -- Dán chuỗi QR mẫu (Fallback) --> C
    B -- Nhập tay (Fallback) --> F[Điền trực tiếp vào form]
    C --> D[POST /api/v1/drivers/parse-cccd-qr]
    D -- 200 OK --> E[Tự điền Họ tên, CCCD, Ngày sinh, Địa chỉ, gợi ý username]
    D -- 422 Lỗi định dạng --> G[Hiện thông báo lỗi & chuyển sang nhập tay]
    G --> F
    E --> H[Admin kiểm tra, nhập SĐT/mật khẩu -> Lưu]
    F --> H
    H --> I[POST /api/v1/drivers -> Tạo atomic user + driver]
```

### Flow 4: Vòng đời Xử lý Cảnh báo & Cổng Tài xế Mobile Web (`MVP-10`, `MVP-12`, `MVP-14`)
1. **Admin:** Nhận Toast SSE → mở chi tiết xem ảnh Snapshot → gọi nhắc tài xế → bấm `Xác nhận` (`ACKNOWLEDGED`) → bấm `Đã xử lý` (`RESOLVED`) hoặc `Báo giả` (`FALSE_ALARM`) kèm ghi chú (ghi `audit_logs`).
2. **Driver (trên trình duyệt điện thoại):** Đăng nhập JWT → xem xe & ca chạy hôm nay → xem lịch sử cảnh báo & ảnh của chính mình (chống IDOR) → đánh dấu đã đọc thông báo → gửi báo cáo sự cố khi gặp trục trặc.
