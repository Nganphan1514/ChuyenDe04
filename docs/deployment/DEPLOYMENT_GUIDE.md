# DEPLOYMENT GUIDE (DOCKER & PRODUCTION) — SLEEPALERT

> **Phụ trách:** `MEMBER_01` (Chương 9 — `P9.1`)

---

## 1. Kiến trúc Triển khai Đề xuất
- **Database:** PostgreSQL 16 chạy trong Docker container (`docker-compose.yml`) với persistent volume `sleepalert_pgdata`.
- **Backend API:** FastAPI chạy bằng `uvicorn` (hoặc `gunicorn -k uvicorn.workers.UvicornWorker` — lưu ý dùng 1 worker hoặc Redis Pub/Sub nếu scale nhiều instance SSE).
- **Frontend:** Build tĩnh (`npm run build` → `frontend/dist/`) phục vụ qua Nginx/Caddy với HTTPS (bắt buộc HTTPS khi truy cập từ IP LAN để trình duyệt cho phép mở camera Quét QR CCCD).
- **Edge Vision Unit:** Chạy trực tiếp trên máy tính nhúng/laptop có camera (Python `.venv`), cấu hình `EDGE_BACKEND_URL`, `EDGE_DEVICE_CODE`, `EDGE_DEVICE_KEY` trong `.env`.

---

## 2. Checklist Bảo mật Trước khi Deploy Production
1. Đặt `APP_ENV=production` và `JWT_SECRET_KEY` tối thiểu 32 ký tự ngẫu nhiên (`python -c "import secrets; print(secrets.token_hex(32))"`). Backend sẽ tự **fail-fast** nếu phát hiện secret mặc định.
2. Cấu hình `CORS_ORIGINS` đúng domain Frontend thực tế (không dùng `*`).
3. Bật HTTPS (Let's Encrypt / mkcert nội bộ) để trình duyệt cho phép `getUserMedia` cho tính năng Quét QR CCCD và bảo vệ JWT / `X-Device-Key` trên đường truyền.
4. Sao lưu định kỳ volume PostgreSQL (`pg_dump`) và thư mục `storage/snapshots/`.

---

## 3. Lệnh Triển khai Chuẩn
```powershell
# 1. Database
docker compose up -d db

# 2. Migrate schema
alembic -c backend/alembic.ini upgrade head

# 3. Backend (Production mode)
uvicorn backend.app.main:app --host 0.0.0.0 --port 8000

# 4. Build Frontend
cd frontend && npm ci && npm run build
```
