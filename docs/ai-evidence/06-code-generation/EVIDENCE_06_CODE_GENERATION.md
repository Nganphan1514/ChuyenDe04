# MINH CHỨNG AI — PHASE 6: CODE GENERATION (CLO2 & CLO3)

> **Giai đoạn:** Phase 6 – AI-Assisted Implementation (Backend FastAPI + Edge Vision Core)  
> **Mã minh chứng:** `AI-EV-06`  
> **Thành viên thực hiện:** `MEMBER_01`

---

## 1. Mục tiêu triển khai
Sinh mã nguồn sạch, tách lớp rõ ràng cho cả 2 phân hệ lõi:
1. **Backend FastAPI (`backend/app/`):** 10 bảng PostgreSQL + Alembic migration, JWT fail-closed (`token_version`), 2-role RBAC, anti-IDOR, Parser QR CCCD Việt Nam, chống trùng lịch chạy `[start_time, end_time)`, cảnh báo idempotent theo `event_id`, Snapshot Guard, Heartbeat 3 mức và SSE Realtime.
2. **Edge Vision Core (`edge_core/`):** Hiệu chuẩn mắt 3s (`EyeCalibration`), phân tích đa chỉ số Rule-based (`DrowsinessAnalyzer`), âm thanh bất đồng bộ (`AsyncAudioEngine`), trạm dừng nghỉ cache/offline (`RestStopService`), **SQLite Offline Outbox** và `EdgeApiClient` (tách hoàn toàn khỏi DB).

## 2. Kiểm soát & Điều chỉnh của `MEMBER_01` trong quá trình AI sinh code (Human-in-the-loop)
1. **Phát hiện xung đột gói Python (`backend/app.py` vs `backend/app/`):**
   - Trong repo gốc có file prototype `backend/app.py`. Khi khởi tạo cấu trúc Clean Modular Monolith `backend/app/`, Python sẽ ưu tiên package và che khuất file cũ. `MEMBER_01` đã kiểm tra, xóa bỏ file prototype cũ chứa `allow_origins=["*"]` và chuyển sang `backend/app/main.py` chuẩn hóa.
2. **Khắc phục lỗi `.gitignore` chặn `docker-compose.yml`:**
   - File `.gitignore` gốc có dòng `*.yml` (dùng cho file model) vô tình chặn `docker-compose.yml`. `MEMBER_01` đã bổ sung `!docker-compose.yml` và chặn lưu nhầm `storage/`, `*.sqlite3`.
3. **Đảm bảo tính độc lập Unit Test cho Edge AI:**
   - Khi sinh `edge_core/detection/analyzer.py` và `calibration.py`, `MEMBER_01` yêu cầu truyền tham số `now: Optional[float]` để test định lượng các ngưỡng `1.5s`, `2.0s`, `3.0s` tức thì không cần `time.sleep`, đồng thời lazy-import `mediapipe` trong `mediapipe_tracker.py`.
4. **Bảo vệ chống Path Traversal & IDOR ở Snapshot:**
   - Kiểm tra tên file bằng regex `^[A-Za-z0-9_.-]+$`, kiểm tra `resolve()` nằm trong `storage_root`, và kiểm tra quyền sở hữu `AlertEvent.driver_id == current_driver.id` đối với `DRIVER`.

## 3. Kết quả kiểm chứng bước đầu
- Toàn bộ mã nguồn `backend/` và `edge_core/` vượt qua `python -m py_compile` 100% không lỗi cú pháp.
- `edge_core/main.py` giữ gọn nhẹ (< 200 dòng), không còn God-file như `DACN1`.
