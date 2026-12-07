# SleepAlert Master Product Design Specification

> **Provenance**
> - **Source prompt:** [P4.3 — Create Prototype](../prompts/create-prototype.prompt.md)
> - **Artifact status:** `Accepted & Updated (MVP Locked — 2026-12-07)`
> - **Human action:** `MEMBER_01` aligned design tokens, responsive breakpoints, and UX guidelines across Edge HUD, Admin Desktop Web (+ QR CCCD), and Driver Mobile-first Web Responsive.

---

## 1. Triết lý Thiết kế 3 Không gian Trải nghiệm

1. **In-Cabin Edge HUD:**
   - **Liếc mắt $\le 1$ giây (1-Second Glanceability):** Dùng viền màu trạng thái (`#10B981` Xanh / `#F59E0B` Hổ phách / `#EF4444` Đỏ) và chỉ số EAR/PERCLOS cỡ lớn.
   - **Bảo vệ thị giác ban đêm:** Nền Deep Night `#090D16`, không dùng nền trắng chói.
   - **Ưu tiên âm thanh:** Khi tài xế nhắm mắt, còi báo động và giọng nói tiếng Việt bất đồng bộ ($\le 500$ms) là kênh cứu sinh chính.
2. **Admin Fleet Portal (Desktop-first `>= 1024px`):**
   - Sidebar cố định trái, mật độ dữ liệu tối ưu, nhận cảnh báo SSE tức thì dạng Toast + Modal Snapshot, quy trình Quét QR CCCD 1 chạm kèm fallback nhập tay.
3. **Driver Portal (Mobile-first Web Responsive `375px – 768px`):**
   - Truy cập trên trình duyệt điện thoại, điều hướng bằng **Bottom Navigation Bar** cố định đáy màn hình, mọi nút bấm có vùng chạm tối thiểu `44px × 44px`, không tràn cuộn ngang.

---

## 2. Hệ thống Design Tokens (Tailwind / CSS Variables)

| Tên Token | Mã Hex | Mục đích sử dụng |
| :--- | :--- | :--- |
| `--surface-deep` | `#090D16` | Nền chính Night-mode cho cả Edge HUD và Web |
| `--surface-card` | `#101726` | Nền thẻ KPI, bảng dữ liệu, khung form |
| `--surface-modal` | `#0F172A` | Nền Modal xem Snapshot & Modal Quét QR CCCD |
| `--border-subtle` | `#1E293B` | Viền phân tách mềm dịu mắt |
| `--status-safe` | `#10B981` | `AWAKE` / `ONLINE_HEALTHY` / `RESOLVED` |
| `--status-warn` | `#F59E0B` | `FATIGUED` / `DISTRACTED` / `ONLINE_DEGRADED` / `ACKNOWLEDGED` |
| `--status-danger` | `#EF4444` | `DROWSY` / `OFFLINE` / `NEW` |
| `--accent-cyan` | `#06B6D4` | Điểm nhấn hành động chính & khung quét QR CCCD |
| `--text-primary` | `#F8FAFC` | Văn bản chính (độ tương phản cao) |
| `--text-muted` | `#94A3B8` | Nhãn phụ, thời gian, đơn vị đo |

---

## 3. Breakpoints Responsive & Hệ thống Âm thanh

- **Responsive Breakpoints (Tailwind):** `sm` (`640px`), `md` (`768px`), `lg` (`1024px`), `xl` (`1280px`).
- **Acoustic Hierarchy:**
  - **Level 0 (Calibration Done):** Âm báo nhẹ 0.5s xác nhận hoàn tất hiệu chuẩn 3s.
  - **Level 1 (`FATIGUED` / `DISTRACTED`):** Giọng nói tiếng Việt nhắc nhở (cooldown 20s).
  - **Level 2 (`DROWSY`):** Còi hú khẩn cấp liên tục đến khi mắt mở lại $\ge 0.5$s.
