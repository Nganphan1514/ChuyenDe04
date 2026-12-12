# MINH CHỨNG AI — PHASE 2: REQUIREMENT ANALYSIS (CLO2 & CLO3)

> **Giai đoạn:** Phase 2 – Requirement Engineering (`P3.1`, `P3.2`, `P3.3`)  
> **Mã minh chứng:** `AI-EV-02`  
> **Thành viên thực hiện:** Phan Thị Thanh Ngân (`23IT179` – `MEMBER_01`) & Võ Xuân Ngọc (`23IT180` – `MEMBER_02`)

---

## 1. Prompt V1 (Sinh Yêu cầu & Đặc tả Ban đầu — `P3.1`)
> "Dựa trên `project-context.md` và `PRODUCT_DISCOVERY.md` đã khóa 5 quyết định MVP, soạn bộ 7 tài liệu đặc tả yêu cầu (`PRD`, `USER_STORIES`, `ACCEPTANCE_CRITERIA`, `FEATURE_SPECIFICATION`, `BUSINESS_RULES`, `USE_CASES`, `NON_FUNCTIONAL_REQUIREMENTS`) phân loại MoSCoW và tiêu chí chấp nhận định dạng Gherkin cho SleepAlert."

## 2. Đầu ra AI V1 & Thiếu sót Phát hiện bởi Nhóm (Human-in-the-loop — `P3.2`)
Khi thực hiện **Review Gate `P3.2`**, nhóm đối chiếu đầu ra AI với `chapter-03` gốc và phát hiện **4 thiếu sót quan trọng**:
1. **Thiếu phạm vi Backend & Web trong `chapter-03` gốc:** Bản `product-requirements.md` ban đầu chỉ mô tả 8 FR của Edge (`FR-01` → `FR-08`), bỏ sót Auth JWT, RBAC 2 vai trò, Quét QR CCCD, chống trùng lịch chạy, SSE và Driver Mobile Web.
2. **Thiếu quy tắc toán học chống trùng lịch (`BR-07`):** AI chỉ ghi chung chung "không cho trùng lịch", chưa định nghĩa điều kiện giao khoảng `[start, end)`: `new.start < existing.end AND new.end > existing.start` áp dụng cho cả `driver_id` và `vehicle_id` và mã trả về `HTTP 409 Conflict`.
3. **Thiếu kịch bản Fallback cho QR CCCD trên HTTP LAN:** AI mặc định trình duyệt luôn mở được camera `getUserMedia()`, quên rằng trình duyệt chặn camera trên HTTP khác `localhost`.
4. **Chưa rõ cơ chế bảo vệ ảnh Snapshot (`BR-12`):** Chưa chỉ rõ lưu filesystem (không dùng `BYTEA`) và chặn path traversal `../`.

## 3. Prompt V2 (Cải tiến & Chuẩn hóa)
> "Cập nhật đồng bộ 7 tài liệu trong `docs/requirements/` và 2 file `chapter-03/docs/`: mở rộng đủ `MVP-01` → `MVP-14` theo MoSCoW, bổ sung công thức giao khoảng `BR-07` trả `409`, bổ sung fallback dán chuỗi QR/nhập tay vào `UC-04` & `AC-06`, và quy định lưu file ảnh + regex chống path traversal trong `BR-12`."

## 4. Kết quả Xác minh Thực tế
- Toàn bộ 7 file trong `docs/requirements/` và 2 file trong `chapter-03-ai-for-requirements-product-analysis/docs/` đã đồng bộ 100% (commit `f26bb48`), không còn sót tính năng ngoài phạm vi (Face 128D, SVM, Mobile Expo, 6 vai trò).
- Quy tắc `BR-07` và `BR-12` đã được ánh xạ trực tiếp sang code kiểm thử tự động trong `tests/integration/test_drivers_schedules.py` và `tests/integration/test_alerts_devices.py`.

## 5. Bài học về Giới hạn của AI
AI sinh tài liệu yêu cầu rất nhanh về mặt cấu trúc, nhưng hay bỏ qua **điều kiện biên nghiệp vụ (edge cases)** như giao khoảng thời gian hay hạn chế HTTPS camera của trình duyệt — bắt buộc sinh viên phải rà soát theo kịch bản vận hành thực tế.
