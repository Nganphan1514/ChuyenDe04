# HƯỚNG DẪN CÀI ĐẶT TỪ MÁY TRỐNG (INSTALLATION GUIDE) — SLEEPALERT

> **Phụ trách:** `MEMBER_01` (Chương 9 — `P9.1`)

---

## 1. Yêu cầu Môi trường
- **Python:** `3.11+`
- **Node.js:** `18+` (cho Frontend React Vite)
- **Docker Desktop:** Để chạy PostgreSQL 16 (hoặc chạy cục bộ bằng SQLite fallback khi phát triển nhanh)
- **Webcam:** Camera tích hợp laptop hoặc USB 720p (cho Edge Vision Unit và Quét QR CCCD)

---

## 2. Bước 1 — Clone Repository & Cấu hình `.env`
```powershell
git clone https://github.com/Nganphan1514/ChuyenDe04.git
cd ChuyenDe04
git checkout develop
copy .env.example .env
```
Mở `.env` và kiểm tra `DATABASE_URL`, `JWT_SECRET_KEY`, `CORS_ORIGINS`, `EDGE_DEVICE_KEY`.

---

## 3. Bước 2 — Khởi chạy PostgreSQL bằng Docker Compose
```powershell
docker compose up -d db
docker compose ps
```
Đợi trạng thái container `sleepalert-postgres` chuyển sang `healthy`.

*(Nếu máy không cài Docker, xóa/comment `DATABASE_URL` trong `.env` — Backend sẽ tự fallback sang `storage/sleepalert_dev.sqlite3` để chạy thử nghiệm cục bộ).*

---

## 4. Bước 3 — Cài đặt Python & Khởi tạo Database (Alembic + Seed)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Chạy migration tạo 10 bảng chuẩn hóa
alembic -c backend/alembic.ini upgrade head

# Nạp dữ liệu mẫu (admin, driver01, xe 43A-9999, camera CAM-01)
python -m backend.app.scripts.seed
```

---

## 5. Bước 4 — Khởi chạy Backend FastAPI
```powershell
uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --reload
```
Kiểm tra:
- Health Check: `http://localhost:8000/api/v1/health` → trả về `{"status": "ok", "database": "connected"}`.
- Swagger UI: `http://localhost:8000/docs`.

---

## 6. Bước 5 — Khởi chạy Frontend React (Vite + Tailwind CSS)
```powershell
cd frontend
npm install
npm run dev
```
Truy cập `http://localhost:5173` (đăng nhập `admin` / `Admin@123` hoặc `driver01` / `Driver@123`).

---

## 7. Bước 6 — Khởi chạy Thiết bị Biên (Edge Vision Unit)
Mở terminal mới (đã kích hoạt `.venv`):
```powershell
python -m edge_core.main
```
- Nhìn thẳng camera **3 giây** để hoàn tất hiệu chuẩn mắt cá nhân (`EyeCalibration`).
- Phím tắt điều khiển: `1` (Tạm dừng), `2` (Chạy lại & hiệu chuẩn lại 3s), `q` (Thoát an toàn).

---

## 8. Bước 7 — Chạy Bộ Kiểm thử Tự động
```powershell
pytest tests/unit/ tests/integration/ -v
```
