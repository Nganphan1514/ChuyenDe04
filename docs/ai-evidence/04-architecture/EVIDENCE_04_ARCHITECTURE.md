# MINH CHỨNG AI — PHASE 4: SOFTWARE ARCHITECTURE (CLO2 & CLO3)

> **Giai đoạn:** Phase 4 – System Architecture (`P5.1`)  
> **Mã minh chứng:** `AI-EV-04`  
> **Thành viên thực hiện:** `MEMBER_01`

---

## 1. Vấn đề cần giải quyết
Thiết kế kiến trúc phần mềm giải quyết triệt để 5 lỗi kiến trúc đã phát hiện ở `DACN1` (Edge kết nối trực tiếp DB, God-file `mysql_service.py`, fail-open auth, mất dữ liệu khi rớt mạng, không có đẩy realtime) mà vẫn phù hợp năng lực triển khai 6 ngày của nhóm 2 sinh viên.

## 2. Prompt sử dụng (`P5.1`)
> [design-architecture.prompt.md](../../../chapter-05-ai-for-software-architecture-design/prompts/design-architecture.prompt.md) — Yêu cầu thiết kế Clean Modular Monolith + Decoupled Edge, lập 5 ADR, tuyệt đối không overengineering (không Microservices, không Kafka, không Kubernetes).

## 3. Phân tích & Phản biện của `MEMBER_01` (Human-in-the-loop)
- **Đề xuất ban đầu của AI:** Gợi ý dùng WebSocket hai chiều + Redis Pub/Sub cho realtime dashboard và Celery + Redis cho hàng đợi nền.
- **Phản biện kỹ thuật của `MEMBER_01`:**
  - Dashboard chỉ cần đẩy cảnh báo 1 chiều từ Server → Web Admin; dùng **SSE (Server-Sent Events)** tích hợp sẵn trong FastAPI (`StreamingResponse`) đơn giản hơn WebSocket rất nhiều, tự động reconnect trên trình duyệt và không cần cài thêm Redis/Celery.
  - Ở phía Edge, **SQLite Offline Outbox** đã giải quyết triệt để bài toán hàng đợi bền vững khi mất mạng mà không cần message broker nặng nề.
- **Quyết định chốt:** Áp dụng **Clean Modular Monolith + SSE in-process + SQLite Outbox** và ghi thành 5 ADR chính thức trong [ADR.md](../../architecture/ADR.md).

## 4. Kết quả đầu ra
- [ARCHITECTURE_OVERVIEW.md](../../architecture/ARCHITECTURE_OVERVIEW.md) (Sơ đồ Mermaid, phân tầng 3 lớp, bảng Design Patterns).
- [ADR.md](../../architecture/ADR.md) (5 quyết định kiến trúc có đầy đủ Bối cảnh, Quyết định, Hệ quả và Đánh đổi).
