# Hệ thống thiết kế SleepAlert

Bảng token dùng chung cho frontend responsive và prototype. Tên token và mã màu dưới đây khớp CSS của prototype tại commit `4055447`. Quy ước bố cục React được ghi ở phần breakpoint.

## Màu và ngữ nghĩa

| Token CSS | Giá trị | Mục đích |
|---|---|---|
| `--surface-deep` | `#090D16` | Nền Night-mode cho HUD và các cổng web. |
| `--surface-card` | `#101726` | Thẻ KPI, bảng và nhóm nhập liệu. |
| `--surface-modal` | `#0F172A` | Modal QR CCCD và modal ảnh sự kiện. |
| `--border-subtle` | `#1E293B` | Viền ngăn cách. |
| `--status-safe` | `#10B981` | `AWAKE`, `ONLINE_HEALTHY`, `RESOLVED`. |
| `--status-warn` | `#F59E0B` | `FATIGUED`, `DISTRACTED`, `ONLINE_DEGRADED`, `ACKNOWLEDGED`. |
| `--status-danger` | `#EF4444` | `DROWSY`, `OFFLINE`, `NEW`. |
| `--accent-cyan` | `#06B6D4` | Hành động chính, trạng thái chọn và vùng quét QR. |
| `--text-primary` | `#F8FAFC` | Tiêu đề và dữ liệu chính. |
| `--text-muted` | `#94A3B8` | Thông tin phụ. |

Badge dùng màu kèm chữ hoặc biểu tượng. Tương phản chữ trắng trên nút đỏ hiện khoảng **3,76:1**, thấp hơn mục tiêu **7:1** trong tài liệu Chương 4. Khi triển khai, dùng màu đỏ làm dấu hiệu trạng thái và kiểm tra riêng cặp màu chữ/nền của nút. Xem [minh chứng review](../ai-evidence/03-ui-ux-design/EVIDENCE_03_UI_UX_DESIGN.md).

## Kiểu chữ và khoảng cách

| Nhóm | Đề xuất |
|---|---|
| Font | Prototype dùng Segoe UI và font hệ thống. Chỉ số HUD dùng chữ số độ rộng cố định để so sánh. |
| Cỡ chữ | Prototype dùng nhãn 12–13 px, nội dung bảng 13 px và chỉ số HUD 32 px. Frontend có thể bắt đầu với 14–16 px cho nội dung chính, rồi kiểm tra trên thiết bị. |
| Khoảng cách | Dùng thang 4, 8, 12, 16, 24, 32 px cho frontend. Prototype dùng lề nội dung Driver 14 px và khoảng cách thẻ bằng CSS cục bộ. |
| Thành phần | Dùng quy ước chung cho focus, lỗi biểu mẫu, trạng thái đang tải và dữ liệu rỗng. Nút chính của Driver Portal ưu tiên vùng bấm tối thiểu 44×44 px. |

## Breakpoint responsive

Các breakpoint dưới đây thuộc thiết kế frontend. Prototype dùng khung Driver `375px` có `max-width: 100%` và grid co giãn. Mức 375 px và 1440 px cần được kiểm tra trực tiếp trên trình duyệt trước khi kết luận đạt.

| Token | Từ | Ứng xử chính |
|---|---:|---|
| Cơ sở | 0 px | Một cột, menu quản trị thu gọn, thanh điều hướng dưới cho Driver. |
| `sm` | 640 px | Mở rộng khoảng cách và bộ lọc. |
| `md` | 768 px | Chia hai cột cho nội dung phù hợp. |
| `lg` | 1024 px | Hiển thị sidebar Admin thường trực, bảng có thêm cột. |
| `xl` | 1280 px | Hiển thị bảng đội xe và nhiều thẻ tổng quan cùng lúc. |

Phạm vi thiết kế liên kết với [product design Chương 4](../../chapter-04-ai-for-product-design/docs/product-design.md).
