# MINH CHỨNG AI — PHASE 2: REQUIREMENT ANALYSIS (CLO2 & CLO3)

> **Giai đoạn:** Phase 2 – Requirement Engineering (`P3.1`, `P3.2`, `P3.3`)  
> **Mã minh chứng:** `AI-EV-02`  
> **Thành viên thực hiện:** `MEMBER_01`

---

## 1. Vấn đề cần giải quyết
Chuyển hóa tài liệu Product Discovery (`MVP-01` → `MVP-14`) thành bộ đặc tả yêu cầu hoàn chỉnh gồm 7 tài liệu chuẩn hóa (`PRD`, `USER_STORIES`, `ACCEPTANCE_CRITERIA`, `FEATURE_SPECIFICATION`, `BUSINESS_RULES`, `USE_CASES`, `NON_FUNCTIONAL_REQUIREMENTS`), đồng bộ 100% với thư mục `chapter-03-ai-for-requirements-product-analysis/docs/`.

## 2. Prompt vòng 1 (`P3.1` — Sinh yêu cầu & Đặc tả)
> "Dựa trên `project-context.md` và `PRODUCT_DISCOVERY.md` đã khóa 5 quyết định MVP, soạn PRD phân loại MoSCoW, User Stories, Acceptance Criteria định dạng Gherkin, Business Rules, Use Cases và NFR cho SleepAlert."

## 3. Kết quả AI sinh ra & Kiểm duyệt tại Review Gate (`P3.2` — Human-in-the-loop)
Khi thực hiện **Review Gate `P3.2`** đối chiếu giữa `chapter-03` gốc và phạm vi MVP mới, `MEMBER_01` phát hiện và xử lý **4 mâu thuẫn / thiếu sót quan trọng**:
1. **Thiếu phạm vi Backend & Web trong `chapter-03` gốc:** Bản `product-requirements.md` ban đầu chỉ mô tả 8 FR của Edge (`FR-01` → `FR-08`), chưa bao phủ Auth JWT, RBAC 2 vai trò, Quét QR CCCD, chống trùng lịch chạy, SSE và Driver Mobile Web. → **Đã bổ sung đầy đủ `MVP-01` → `MVP-14` theo MoSCoW.**
2. **Thiếu quy tắc chống trùng khoảng thời gian lịch chạy (`BR-07`):** Cần định nghĩa rõ điều kiện giao khoảng `new.start < existing.end AND new.end > existing.start` áp dụng cho cả `driver_id` và `vehicle_id`, trả `409 Conflict`. → **Đã chuẩn hóa trong `BUSINESS_RULES.md` và `AC-07`.**
3. **Thiếu quy tắc Fallback khi trình duyệt không có camera quét QR CCCD:** Khi demo trên máy bàn hoặc HTTP LAN, `getUserMedia` có thể bị chặn. → **Đã thêm yêu cầu fallback dán chuỗi QR mẫu hoặc nhập tay vào `UC-04` và `AC-06`.**
4. **Ràng buộc lưu ảnh Snapshot & chống Path Traversal (`BR-12`):** Làm rõ ảnh lưu filesystem (không dùng `BYTEA`), kiểm tra quyền sở hữu và chặn ký tự `../` ở endpoint `/api/v1/snapshots/{filename}`.

## 4. Kết quả sau cải tiến (`P3.3`)
- Toàn bộ 7 file trong `docs/requirements/` và 2 file trong `chapter-03-ai-for-requirements-product-analysis/docs/` đã đồng bộ, nhất quán 100%, không còn sót tính năng bị loại bỏ (Face 128D, SVM, Mobile Expo, 6 vai trò).
- Sẵn sàng chuyển sang cập nhật **Chương 4 (UI/UX Design & Prototype)**.
