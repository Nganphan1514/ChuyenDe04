# MINH CHỨNG AI — PHASE 4: SOFTWARE ARCHITECTURE & UML (CLO2 & CLO3)

> **Giai đoạn:** Phase 4 – System Architecture & UML Modeling (`P5.1`, `P5.2`)  
> **Mã minh chứng:** `AI-EV-04`  
> **Thành viên thực hiện:** Phan Thị Thanh Ngân (`23IT179` – `MEMBER_01`) & Võ Xuân Ngọc (`23IT180` – `MEMBER_02`)

---

## 1. Prompt V1 (Thiết kế Kiến trúc & ADR — `P5.1`)
> [design-architecture.prompt.md](../../../chapter-05-ai-for-software-architecture-design/prompts/design-architecture.prompt.md) — "Thiết kế kiến trúc phần mềm cho SleepAlert giải quyết 5 lỗi của `DACN1` (Edge nối thẳng DB, God-file `mysql_service.py`, fail-open auth, mất dữ liệu khi rớt mạng, thiếu realtime), phù hợp nhóm 2 sinh viên trong 6 ngày."

## 2. Đầu ra AI V1 & Phản biện Kỹ thuật của Nhóm (Human-in-the-loop)
- **Đề xuất ban đầu của AI (Overengineering):** AI gợi ý triển khai Microservices tách 3 dịch vụ, dùng WebSocket hai chiều + Redis Pub/Sub cho realtime dashboard và Celery + RabbitMQ cho hàng đợi nền.
- **Phản biện kỹ thuật của nhóm:**
  1. **Loại bỏ Redis/Celery/WebSocket nặng nề ở MVP:** Dashboard Admin chỉ cần nhận cảnh báo 1 chiều từ Server → Browser; dùng **SSE (`StreamingResponse`)** tích hợp sẵn trong FastAPI nhẹ hơn, tự reconnect, không cần thêm hạ tầng broker.
  2. **Giữ SQLite Offline Outbox tại Edge:** Giải quyết triệt để bài toán mất mạng 4G trên đèo dốc bằng WAL mode + UUID `event_id` idempotent mà không phụ thuộc broker ngoài.
  3. **Chốt Clean Modular Monolith (`Router → Service → SQLAlchemy ORM`):** Dễ kiểm thử, dễ chạy 1 lệnh Docker, không phân mảnh codebase cho nhóm 2 người.

## 3. Prompt V2 (Cải tiến & Vẽ UML — `P5.2`)
> "Khóa kiến trúc Clean Modular Monolith + Decoupled Edge + SSE in-process + SQLite Outbox. Lập 5 ADR chính thức ghi rõ đánh đổi (trade-offs) trong `ADR.md`, và vẽ đủ 4 nhóm sơ đồ UML (Use Case, Sequence, Activity, Class) bám sát đúng 10 bảng & 2 vai trò."

## 4. Kết quả Xác minh Thực tế
- [ARCHITECTURE_OVERVIEW.md](../../architecture/ARCHITECTURE_OVERVIEW.md) & [ADR.md](../../architecture/ADR.md) (commit `9275211`).
- [UML_DIAGRAMS.md](../../architecture/UML_DIAGRAMS.md) do Võ Xuân Ngọc hoàn thiện (commit `82a9fee`, PR #26).
- Kiến trúc đã được hiện thực hóa nhất quán 100% trong `backend/app/`, `edge_core/` và `frontend/src/`.

## 5. Bài học về Giới hạn của AI
AI có xu hướng đề xuất kiến trúc **overengineering** (Microservices, Kafka, Celery) theo mẫu lý thuyết mà không cân nhắc quy mô nhóm và thời gian; kỹ sư phải chủ động cắt giảm hạ tầng thừa và ghi rõ đánh đổi vào ADR.
