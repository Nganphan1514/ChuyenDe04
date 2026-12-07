# MINH CHỨNG AI — PHASE 4/5: DATABASE & API DESIGN (CLO2 & CLO3)

> **Giai đoạn:** Phase 4 – Database Schema, REST API & Security Design (`P5.3`, `P5.4`)  
> **Mã minh chứng:** `AI-EV-05`  
> **Thành viên thực hiện:** `MEMBER_01`

---

## 1. Vấn đề cần giải quyết
Thu gọn 29 bảng cồng kềnh của `DACN1` về mô hình 3NF gọn nhẹ (~10 bảng) khớp 100% với 14 tính năng MVP, đồng thời khóa hợp đồng REST API `/api/v1/*` để `MEMBER_01` (Backend/Edge) và `MEMBER_02` (Frontend) code song song không lệch trường dữ liệu.

## 2. Quá trình thiết kế & Phản biện cùng AI (Human-in-the-loop)
1. **Rà soát lưu trữ ảnh Snapshot:**
   - AI từng đề xuất lưu ảnh trực tiếp dưới dạng `BYTEA` trong PostgreSQL để đơn giản hóa backup.
   - `MEMBER_01` phản biện: `DACN1` đã từng bị phình DB vì lưu ảnh nhị phân; chuyển sang lưu JPEG tại `storage/snapshots/` và chỉ lưu `snapshot_path` trong `alert_events`, kết hợp endpoint `GET /api/v1/snapshots/{filename}` kiểm tra quyền sở hữu + regex chống `../`.
2. **Rà soát SSE Authentication trên trình duyệt:**
   - `EventSource` chuẩn của trình duyệt không hỗ trợ gắn header `Authorization: Bearer ...` trực tiếp.
   - `MEMBER_01` bổ sung vào `API_SPECIFICATION.md`: `GET /api/v1/events/stream` hỗ trợ xác thực JWT qua header `Authorization` (cho `fetch`/curl/test) **hoặc** query `?token=...` (cho `EventSource` trên trình duyệt), vẫn kiểm tra `ADMIN` & `token_version` fail-closed.
3. **Rà soát chống trùng lịch chạy:**
   - Bổ sung 2 composite index `(driver_id, start_time, end_time)` và `(vehicle_id, start_time, end_time)` trên bảng `schedules` cùng ràng buộc `CHECK (end_time > start_time)`.

## 3. Đầu ra đã hoàn thiện
- [DATABASE_DESIGN.md](../../architecture/DATABASE_DESIGN.md) (ERD 10 bảng 3NF + PK/FK/UNIQUE/CHECK/INDEX).
- [API_SPECIFICATION.md](../../architecture/API_SPECIFICATION.md) (Đầy đủ hợp đồng `/api/v1/*`, status codes & JSON payload).
- [SECURITY_DESIGN.md](../../architecture/SECURITY_DESIGN.md) (JWT fail-closed, 2-role RBAC, anti-IDOR, `X-Device-Key`, PII masking).
