# NON-FUNCTIONAL REQUIREMENTS (NFR) — SLEEPALERT

> **Phase:** PHASE 2 – Requirement Engineering

---

| Mã NFR | Nhóm | Yêu cầu cụ thể | Cách kiểm chứng |
| :---: | :--- | :--- | :--- |
| **NFR-01** | **Hiệu năng Edge** | Tốc độ xử lý camera đạt $\ge 25$ FPS (720p) trên laptop/PC tiêu chuẩn; độ trễ từ lúc đạt ngưỡng ngủ gật đến khi phát âm thanh cục bộ $\le 500$ms. | Đo FPS trên HUD và đo timestamp phát hiện → phát âm thanh trong log. |
| **NFR-02** | **Hiệu năng Realtime Web** | Độ trễ từ khi Backend tiếp nhận `POST /internal/alerts` đến khi Web Admin hiển thị Toast SSE $< 2$ giây trong mạng cục bộ. | Kiểm thử E2E khi chạy đồng thời Edge + Backend + Web Admin. |
| **NFR-03** | **Độ tin cậy Offline** | Edge duy trì 100% chức năng cảnh báo tại cabin khi mất mạng; SQLite Outbox không mất dữ liệu khi tắt/mở lại chương trình và đồng bộ idempotent 100%. | Unit test `test_offline_outbox.py` + test tắt/bật Backend thực tế. |
| **NFR-04** | **Bảo mật Xác thực** | Mật khẩu băm `bcrypt` (cost $\ge 10$); JWT ký HS256 với secret lấy từ biến môi trường `.env`; kiểm tra `token_version` fail-closed. Không lưu secret cứng trong mã nguồn. | Integration test `test_auth_rbac_idor.py` + Code review bảo mật. |
| **NFR-05** | **Quyền riêng tư** | Không stream video thô lên máy chủ; ảnh snapshot chỉ phục vụ qua API có xác thực quyền sở hữu; số CCCD bị che khi hiển thị danh sách. | Kiểm thử IDOR trả `403` và kiểm tra payload API `GET /drivers`. |
| **NFR-06** | **Khả năng bảo trì** | Kiến trúc phân tầng sạch (`Router → Service → Repository`), mỗi file/module có trách nhiệm đơn lẻ (không còn God-file > 500 dòng như `DACN1`), tuân thủ PEP 8 và type hints. | Code Review (Chương 7) và `REFACTORING_LOG.md`. |
| **NFR-07** | **Khả năng sử dụng & Responsive** | Giao diện Night-mode dịu mắt (`#090D16`), độ tương phản văn bản đạt chuẩn dễ đọc; Web Driver hoạt động không tràn ngang ở kích thước mobile `375px`, nút chạm $\ge 44$px. | Kiểm thử Responsive trên DevTools (`375px` & `1440px`). |
| **NFR-08** | **Khả năng triển khai** | Khởi chạy PostgreSQL chỉ bằng 1 lệnh `docker compose up -d db`, migrate schema bằng `alembic upgrade head`, tạo dữ liệu mẫu bằng `seed.py`. | Chạy thử theo `INSTALLATION_GUIDE.md` trên môi trường sạch. |
