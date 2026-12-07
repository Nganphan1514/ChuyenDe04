# ARCHITECTURE DECISION RECORDS (ADR) — SLEEPALERT

> **Phase:** PHASE 4 – System Architecture (`P5.1`)  
> **Phụ trách:** `MEMBER_01`

---

## ADR-01: Chọn FastAPI + SQLAlchemy 2.0 + PostgreSQL thay thế Flask + MySQL thuần
- **Trạng thái:** Accepted (2026-12-07)
- **Bối cảnh:** Dự án cũ `DACN1` dùng Flask + raw SQL `mysql-connector` gom vào 1 file 2.566 dòng, thiếu validation đầu vào và không có tài liệu OpenAPI tự động.
- **Quyết định:** Sử dụng **FastAPI** kết hợp **Pydantic v2**, **SQLAlchemy 2.0**, **Alembic** và **PostgreSQL 16 (Docker)**.
- **Hệ quả tích cực:** Tự động sinh `/docs` (Swagger), validation dữ liệu chặt chẽ, hỗ trợ async SSE gốc (`StreamingResponse`), dễ viết Integration Tests với `TestClient`.
- **Đánh đổi:** Cần thiết lập Alembic migration ngay từ đầu (chấp nhận được, tăng kỷ luật schema).

---

## ADR-02: Edge giao tiếp 100% qua REST API (`X-Device-Key`), cấm kết nối thẳng Database
- **Trạng thái:** Accepted (2026-12-07)
- **Bối cảnh:** Ở `DACN1`, thiết bị biên kết nối trực tiếp vào MySQL trung tâm, gây rò rỉ thông tin đăng nhập DB trên xe, mất tính đóng gói nghiệp vụ và lỗi khi rớt mạng.
- **Quyết định:** Cấm tuyệt đối `edge_core/` import SQLAlchemy hay kết nối PostgreSQL. Mọi sự kiện (`POST /api/v1/internal/alerts`) và heartbeat (`POST /api/v1/internal/heartbeat`) đi qua Backend REST API xác thực bằng header `X-Device-Key`.
- **Hệ quả tích cực:** Bảo mật tập trung tại Backend, dễ bắn SSE realtime ngay khi tiếp nhận alert, dễ thay đổi DB schema mà không vỡ thiết bị biên.

---

## ADR-03: Dùng SQLite Offline Outbox + UUID `event_id` Idempotent trên thiết bị biên
- **Trạng thái:** Accepted (2026-12-07)
- **Bối cảnh:** Xe tải/xe khách thường xuyên đi qua hầm, đèo, vùng mất sóng 4G. Nếu gửi HTTP đồng bộ trực tiếp sẽ làm đơ camera và mất dữ liệu cảnh báo.
- **Quyết định:** Mọi cảnh báo sinh UUID v4 `event_id` và ghi ngay vào SQLite cục bộ (`status = PENDING`). Worker nền gửi lại mỗi 15s (tối đa 5 lần → `DEAD_LETTER`). Backend đặt `UNIQUE(event_id)` trên bảng `alert_events`.
- **Hệ quả tích cực:** 0% mất dữ liệu ngay cả khi tắt máy hoặc mất mạng; gửi lặp lại nhiều lần không tạo bản ghi trùng và không bắn SSE trùng.

---

## ADR-04: Xác thực JWT Fail-Closed (`token_version`) & RBAC 2 vai trò (`ADMIN`, `DRIVER`)
- **Trạng thái:** Accepted (2026-12-07)
- **Bối cảnh:** `DACN1` trộn lẫn Flask Session và JWT, đồng thời có lỗ hổng bảo mật **fail-open** trong `auth_guard.py` (khi DB lỗi lại trả `True` cho qua xác thực) và phình to thành 6 vai trò không cần thiết.
- **Quyết định:** Chuẩn hóa 1 cơ chế duy nhất: **JWT Access (30m) + Refresh (7d)**, băm mật khẩu `bcrypt`, kiểm tra `is_active` và `token_version` trong DB theo nguyên tắc **fail-closed** (mọi ngoại lệ DB đều trả `401`). Rút gọn còn 2 vai trò (`ADMIN`, `DRIVER`), chống IDOR bằng cách luôn lấy `driver_id` từ JWT.
- **Hệ quả tích cực:** Khóa tài khoản hoặc đăng xuất sẽ vô hiệu hóa token ngay lập tức; loại bỏ hoàn toàn lỗ hổng fail-open và truy cập chéo dữ liệu.

---

## ADR-05: Thuật toán Rule-Based Đa chỉ số (EAR/MAR/PERCLOS/Head Pose) thay cho SVM trong MVP
- **Trạng thái:** Accepted (2026-12-07)
- **Bối cảnh:** Triển khai mô hình ML/SVM đòi hỏi tập dữ liệu nhãn lớn cho từng góc camera/ánh sáng và khó giải thích khi bảo vệ học phần.
- **Quyết định:** Dùng bộ phân tích **Rule-based đa chỉ số** kết hợp **Hiệu chuẩn mắt cá nhân 3 giây** (`EAR_thresh = 0.75 * EAR_base`) cùng `MAR`, `PERCLOS 300 frames`, `Head Pose (Pitch/Yaw)`.
- **Hệ quả tích cực:** Minh bạch 100%, chạy $\ge 25$ FPS trên CPU thông thường, dễ kiểm chứng bằng Unit Tests định lượng (`test_edge_analyzer.py`).
