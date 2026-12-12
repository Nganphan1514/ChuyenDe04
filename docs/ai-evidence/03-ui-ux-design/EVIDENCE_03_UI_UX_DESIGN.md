# MINH CHỨNG AI — PHASE 3: UI/UX DESIGN & PROTOTYPE REVIEW (CLO2 & CLO3)

> **Giai đoạn:** Phase 3 – UI/UX Design & AI Design Review (`D1-05`, `D1-06`)  
> **Mã minh chứng:** `AI-EV-03`  
> **Thành viên thực hiện:** Võ Xuân Ngọc (`23IT180` – `MEMBER_02`) & Phan Thị Thanh Ngân (`23IT179` – `MEMBER_01`)

---

## 1. Prompt V1 (Rà soát Thiết kế UI/UX & Prototype)
> "Đối chiếu `user-flows.md`, `wireframes.md`, `product-design.md` và `prototype/index.html` Chương 4 với bản nháp `D1-06`. Kiểm tra số mục điều hướng của tài xế, phương án nhập thay thế cho QR CCCD, vòng đời cảnh báo và độ tương phản màu WCAG của các token CSS."

## 2. Đầu ra AI V1 & Phát hiện Phản biện của Nhóm (Human-in-the-loop)

| Phát hiện từ AI & Kiểm tra DOM | Phản biện & Quyết định của nhóm | Xác minh thực tế |
| :--- | :--- | :--- |
| Bản nháp ban đầu chỉ có 4 mục điều hướng cho Tài xế, trong khi `setMobileTab()` có 5 mục (thêm *Cảnh báo*). | Giữ đủ **5 mục Bottom Navigation** (`Trang chủ`, `Lịch chạy`, `Cảnh báo`, `Sự cố`, `Hồ sơ`), chiều cao vùng chạm $\ge 44$ px. | Xác minh trên DOM prototype và sau đó trên Chromium `375px` ở `DriverLayout.jsx`. |
| `parseSampleQr()` ở prototype xử lý chuỗi mẫu cục bộ, bỏ mất dấu tiếng Việt khi gợi ý username. | Giữ 2 chế độ fallback (dán chuỗi QR & nhập tay), chuyển logic parse & chuẩn hóa Unicode NFD về Backend `cccd_parser.py`. | Backend `POST /api/v1/drivers/parse-cccd-qr` chuyển chuẩn tên tiếng Việt có dấu sang username không dấu. |
| `advanceAlert()` ở prototype chỉ mô phỏng `NEW → ACKNOWLEDGED → RESOLVED`, thiếu nhánh `FALSE_ALARM`. | Bổ sung đầy đủ nhánh `FALSE_ALARM` và tách rõ mức mô phỏng prototype khỏi API thực. | Đã triển khai đủ 4 trạng thái & `audit_logs` ở `AlertsPage.jsx` + `alert_service.py`. |
| Kiểm tra tương phản màu CSS: chữ `#F8FAFC` trên nền `#090D16` đạt `18.57:1`, nhưng chữ trắng trên nút `#EF4444` chỉ đạt `3.76:1`. | Đồng bộ 10 token CSS và lưu ý điều chỉnh độ tương phản nút cảnh báo khi dựng component React. | Đã chuẩn hóa trong `frontend/src/styles/tokens.css` và `StatusBadge.jsx`. |

## 3. Prompt V2 (Cải tiến & Đồng bộ Hồ sơ Thiết kế)
> "Đồng bộ toàn bộ 4 tài liệu `USER_FLOW.md`, `SITEMAP.md`, `WIREFRAME.md`, `DESIGN_SYSTEM.md` với quyết định giữ 5 tab mobile tài xế, bổ sung nhánh `FALSE_ALARM`, và ghi rõ các hạng mục cần xác minh trên trình duyệt thật 375px/1440px."

## 4. Kết quả Xác minh Thực tế
- Đồng bộ đầy đủ tại `docs/design/` và `chapter-04-ai-for-product-design/` (commits `4055447`, `d28f890`, `docs/chapter-04-sync`).
- Kết quả dựng React thật đã vượt qua kiểm thử responsive tại `1440px` (Admin Portal) và `375px` (Driver Portal) không tràn ngang khung.

## 5. Bài học về Giới hạn của AI
AI có thể sinh prototype HTML bắt mắt nhanh chóng, nhưng dễ để lọt lỗi **tương phản màu accessibility (WCAG)** và **sai lệch luồng nghiệp vụ** (thiếu tab hoặc thiếu nhánh `FALSE_ALARM`) nếu không đối chiếu ngược với `PRD` và kiểm tra trực tiếp trên DOM.
