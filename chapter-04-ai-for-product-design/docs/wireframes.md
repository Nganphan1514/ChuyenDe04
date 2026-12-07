# SleepAlert UI Wireframes & Layout Architecture

> **Provenance**
> - **Source prompt:** [P4.2 — Create Wireframes](../prompts/create-wireframe.prompt.md)
> - **Artifact status:** `Accepted & Updated (MVP Locked — 2026-12-07)`
> - **Human action:** `MEMBER_01` aligned all wireframes with the locked MVP: Edge HUD (3s Calibration, no Face 128D), Admin Desktop Web (+ QR CCCD Scanner Modal & 3-tier Device Health), and Driver Mobile-first Web Responsive (`375px+`).

---

## 1. Phân hệ 1: In-Cabin Edge HUD (Buồng lái Giám sát — 16:9 Night Mode)

```text
┌─────────────────────────────────────────────────────────────────────────────┐
│ [EDGE HUD]  Xe: 43A-9999  |  Trạng thái: ACTIVE_MONITORING  |  FPS: 29.4    │
│             Outbox: 0 pending (SYNCED)   |   Phím: [1] Tạm dừng [2] Calib   │
├──────────────────────────────────────┬──────────────────────────────────────┤
│                                      │  CHỈ SỐ SINH HỌC THỜI GIAN THỰC      │
│         ┌──────────────────┐         │  EAR:     [████████████░░░░] 0.31    │
│         │   (O)      (O)   │         │  (Ngưỡng cá nhân: 0.22 - Calib 3s)   │
│         │        |         │         │  PERCLOS: [███░░░░░░░░░░░░░] 8.5%    │
│         │      \___/       │         │  MAR:     0.24 (Bình thường)         │
│         └──────────────────┘         │  HEAD:    Pitch -3.2° | Yaw +1.5°    │
│      [FACE LOCKED — ĐỦ SÁNG]         │  TRẠNG THÁI: [ 🟢 AWAKE ]            │
├──────────────────────────────────────┴──────────────────────────────────────┤
│ [TRẠM DỪNG] Gợi ý gần nhất: Trạm dừng chân Hải Vân — cách 4.2 km (QL1A)     │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Phân hệ 2: Admin Fleet Portal (Web Desktop-first `1440px`)

### 2.1. Dashboard Live SSE & Vòng đời Cảnh báo
```text
┌─────────────────────────────────────────────────────────────────────────────┐
│ [SLEEPALERT ADMIN]   SSE: ● Connected   [🔔 Toast: DROWSY - 43A-9999!]      │
├──────────────┬──────────────────────────────────────────────────────────────┤
│ 📊 Dashboard │ [Cảnh báo Mới: 2] [Camera Healthy: 5/6] [Ca đang chạy: 4]    │
│ 🚨 Cảnh báo  │                                                              │
│ 📷 Thiết bị  │ BẢNG CẢNH BÁO THỜI GIAN THỰC (Lọc: NEW / ACK / RESOLVED)     │
│ 👤 Tài xế    │ ┌──────────┬────────────┬─────────┬────────────┬───────────┐ │
│ 🚛 Phương tiện│ │ Xe       │ Tài xế     │ Loại    │ Trạng thái │ Hành động │ │
│ 📅 Lịch chạy │ ├──────────┼────────────┼─────────┼────────────┼───────────┤ │
│ ⚠️ Sự cố     │ │ 43A-9999 │ Nguyễn V.A │ DROWSY  │ 🔴 NEW     │ [Xem/ACK] │ │
│              │ │ 43B-5678 │ Trần V.H   │ FATIGUED│ 🟡 ACK     │ [Resolve] │ │
│              │ └──────────┴────────────┴─────────┴────────────┴───────────┘ │
└──────────────┴──────────────────────────────────────────────────────────────┘
```

### 2.2. Modal Quét QR CCCD Tạo Tài xế (Web Admin + Fallback)
```text
┌─────────────────────────────────────────────────────────────────┐
│ THÊM TÀI XẾ MỚI — QUÉT QR CCCD                             [X] │
├──────────────────────────────┬──────────────────────────────────┤
│ [KHUNG CAMERA HTML5-QRCODE]  │ Họ tên:     [NGUYEN VAN AN    ]  │
│  ┌────────────────────────┐  │ Số CCCD:    [079200012345     ]  │
│  │  Đưa mã QR mặt trước   │  │ Ngày sinh:  [1995-05-15       ]  │
│  │     CCCD vào khung     │  │ Địa chỉ:    [Quan 1, TP HCM   ]  │
│  └────────────────────────┘  │ Username:   [nguyenvanan      ]  │
│ [Dán chuỗi QR mẫu (Fallback)]│ SĐT:        [0901234567       ]  │
│ [Nhập tay không dùng camera] │ Mật khẩu:   [••••••••         ]  │
├──────────────────────────────┴──────────────────────────────────┤
│                                         [Hủy]   [Lưu tài xế]    │
└─────────────────────────────────────────────────────────────────┘
```

---

## 3. Phân hệ 3: Driver Portal (Web Responsive Mobile-first `375px`)

Truy cập trực tiếp bằng trình duyệt điện thoại, không cần cài App; tối ưu thao tác 1 tay với nút chạm $\ge 44$px:

```text
┌─────────────────────────────────────┐
│ SleepAlert Driver       [Đăng xuất] │
├─────────────────────────────────────┤
│ Xin chào, Nguyễn Văn An             │
│ Xe phụ trách: 43A-9999 (Xe tải 15T) │
├─────────────────────────────────────┤
│ [Ca sắp tới: 20:00 - 04:00 (ĐN-HN)] │
│ [Thông báo chưa đọc: 1]             │
├─────────────────────────────────────┤
│ CẢNH BÁO GẦN ĐÂY CỦA BẠN            │
│ • 02:15 — DROWSY (Đã xử lý) [Ảnh]   │
│ • 01:05 — FATIGUED (Đã xử lý)       │
├─────────────────────────────────────┤
│ [🏠Home] [📅Lịch] [🚨Alert] [⚠️Sự cố] [👤Tôi] │
└─────────────────────────────────────┘
```
