# MINH CHỨNG AI — PHASE 4/5: DATABASE, API & SECURITY DESIGN (CLO2 & CLO3)

> **Giai đoạn:** Phase 4 – Database Schema, REST API & Security Design (`P5.3`, `P5.4`)  
> **Mã minh chứng:** `AI-EV-05`  
> **Thành viên thực hiện:** Phan Thị Thanh Ngân (`23IT179` – `MEMBER_01`)

---

## 1. Prompt V1 (Thiết kế Schema 3NF & Hợp đồng REST API)
> "Thu gọn 29 bảng của `DACN1` về mô hình PostgreSQL chuẩn 3NF (~10 bảng) khớp 100% với 14 tính năng MVP, đồng thời đặc tả REST API `/api/v1/*` và thiết kế bảo mật JWT/RBAC/IDOR để Backend và Frontend phát triển song song."

## 2. Đầu ra AI V1 & Phản biện của Nhóm (Human-in-the-loop)
1. **Phản biện lưu ảnh Snapshot dạng `BYTEA`:** AI ban đầu đề xuất lưu trực tiếp ảnh nhị phân vào cột `BYTEA` của PostgreSQL cho tiện backup. Nhóm bác bỏ vì `DACN1` từng bị phình DB; chuyển sang lưu file JPEG tại `storage/snapshots/`, chỉ lưu `snapshot_path` trong `alert_events` và bảo vệ qua endpoint `GET /api/v1/snapshots/{filename}` kiểm tra quyền sở hữu + regex chống `../`.
2. **Phát hiện giới hạn xác thực `EventSource` SSE:** Đặc tả ban đầu của AI chỉ yêu cầu header `Authorization: Bearer` cho `/api/v1/events/stream`, nhưng `EventSource` chuẩn trên trình duyệt không hỗ trợ gắn custom header. Nhóm bổ sung cơ chế chấp nhận Bearer header **hoặc** query `?token=` (vẫn kiểm tra `ADMIN` & `token_version` fail-closed).
3. **Tối ưu truy vấn chống trùng lịch:** Bổ sung 2 composite index `(driver_id, start_time, end_time)` và `(vehicle_id, start_time, end_time)` cùng ràng buộc `CHECK (end_time > start_time)` trên bảng `schedules`.
4. **Rà soát hậu kiểm bảng `driving_sessions`:** Sau khi đối chiếu schema và router ở đợt rà soát cuối kỳ, nhóm bổ sung thêm router `backend/app/api/v1/sessions.py` để kích hoạt đầy đủ cả 10/10 bảng đã thiết kế.

## 3. Prompt V2 (Cải tiến & Khóa Hợp đồng)
> "Xuất bộ 3 tài liệu `DATABASE_DESIGN.md`, `API_SPECIFICATION.md` và `SECURITY_DESIGN.md` phản ánh đúng lưu file snapshot ngoài DB, hỗ trợ xác thực SSE hai đường, composite index cho `schedules` và che CCCD dạng `079******345`."

## 4. Kết quả Xác minh Thực tế
- [DATABASE_DESIGN.md](../../architecture/DATABASE_DESIGN.md) (commit `212e552`) khớp 100% với Alembic migration `backend/alembic/versions/0001_initial_schema.py`.
- [API_SPECIFICATION.md](../../architecture/API_SPECIFICATION.md) & [SECURITY_DESIGN.md](../../architecture/SECURITY_DESIGN.md) (commit `fcc1a57`).

## 5. Bài học về Giới hạn của AI
AI dễ bỏ sót giới hạn thực tế của chuẩn Web API (như `EventSource` không gửi được header `Authorization`) hoặc chọn phương án lưu trữ dễ phình DB (`BYTEA`) nếu không bị phản biện dựa trên kinh nghiệm vận hành.
