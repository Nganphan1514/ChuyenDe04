# SOFTWARE ARCHITECTURE OVERVIEW — SLEEPALERT

> **Phase:** PHASE 4 – System Architecture (`P5.1`)  
> **Phụ trách:** `MEMBER_01`  
> **Kiến trúc tổng thể:** **Edge-First + Clean Modular Monolith** (FastAPI 3 lớp + PostgreSQL + React SPA + Decoupled Edge Python)

---

## 1. Sơ đồ Kiến trúc Tổng thể (System Context & Container Diagram)

```mermaid
flowchart LR
    subgraph Cabin["In-Cabin Edge Vision Unit (Python)"]
        CAM["Camera 720p/30FPS"] --> CV["MediaPipe + Calibration 3s + Rule Analyzer"]
        CV --> AUDIO["AsyncAudioEngine (Queue + pygame/TTS <= 500ms)"]
        CV --> OUTBOX["SQLite Offline Outbox (UUID event_id + JPEG)"]
        CV --> HB["Heartbeat Worker (20s)"]
        OUTBOX --> CLIENT["EdgeApiClient (HTTPS/REST + X-Device-Key)"]
        HB --> CLIENT
    end

    subgraph Backend["Central Backend (FastAPI Clean Modular Monolith)"]
        ROUTER["API Routers (/api/v1/* + SSE)"]
        SERVICE["Business Services (Auth, Driver/QR, Fleet, Alert, SSEManager)"]
        REPO["Repositories (SQLAlchemy 2.0 ORM)"]
        FS["Local Snapshot Storage (storage/snapshots/*.jpg)"]
        ROUTER --> SERVICE --> REPO
        SERVICE --> FS
    end

    DB[("PostgreSQL 16 (Docker)\n10 Normalized Tables")]
    REPO --> DB
    CLIENT -- "POST /internal/alerts\nPOST /internal/heartbeat" --> ROUTER

    subgraph Web["React + Vite + Tailwind Web Responsive"]
        ADMIN["Admin Fleet Portal (Desktop-first)\nLive SSE • Alerts • Devices • QR CCCD"]
        DRIVER["Driver Portal (Mobile-first 375px)\nSchedules • Alerts • Incidents • Profile"]
    end

    ADMIN -- "REST (JWT) + SSE Stream" --> ROUTER
    DRIVER -- "REST (JWT, IDOR-guarded)" --> ROUTER
```

---

## 2. Cấu trúc Phân tầng Backend (3-Layer Clean Modular Monolith)

Khắc phục triệt để lỗi God-file (`mysql_service.py` 2.566 dòng ở `DACN1`), Backend tách rõ 3 tầng trách nhiệm đơn lẻ:

1. **Presentation / Router Layer (`backend/app/api/v1/`):**
   - Chỉ nhận request, kiểm tra Pydantic schema, gọi dependency xác thực (`get_current_user`, `require_role`, `verify_device_key`), chuyển tiếp sang Service và trả HTTP status code chuẩn.
   - Không chứa SQL query hoặc business logic phức tạp.
2. **Business Service Layer (`backend/app/services/`):**
   - `auth_service.py`: Xác thực `bcrypt`, phát hành/thu hồi JWT (`token_version`).
   - `cccd_parser.py` & `driver_service.py`: Parse chuỗi QR CCCD Việt Nam, tạo atomic `user + driver`, che CCCD (`079******345`).
   - `fleet_service.py`: CRUD phương tiện, kiểm tra chồng chéo lịch chạy `[start_time, end_time)` trên cả `driver_id` & `vehicle_id`, quản lý sự cố & thông báo.
   - `alert_service.py` & `sse_manager.py`: Tiếp nhận cảnh báo idempotent (`event_id`), quản lý vòng đời `NEW → ACKNOWLEDGED → RESOLVED / FALSE_ALARM`, ghi `audit_logs`, phát sự kiện SSE thời gian thực.
3. **Data Access / Repository & Models Layer (`backend/app/models/`, `backend/app/repositories/`):**
   - SQLAlchemy 2.0 declarative models + Alembic migrations.
   - Tách riêng cấu hình DB (`core/database.py`), logging (`core/logging.py`), exception handlers (`core/exceptions.py`).

---

## 3. Cấu trúc Phân hệ Edge AI (`edge_core/`)

- `edge_core/config/`: Nạp cấu hình từ biến môi trường (ngưỡng EAR/MAR/PERCLOS, `BACKEND_URL`, `DEVICE_CODE`, `DEVICE_KEY`).
- `edge_core/detection/`: Pure Computer Vision (`calibration.py`, `head_pose.py`, `mediapipe_tracker.py`, `analyzer.py`) — **không phụ thuộc DB, HTTP hay UI**, dễ viết Unit Test.
- `edge_core/alerts/`: `voice_engine.py` (non-blocking worker queue), `rest_stop_service.py` (async cache + offline fallback), `snapshot.py`.
- `edge_core/sync/`: `offline_outbox.py` (SQLite bền vững, retry, `DEAD_LETTER`), `api_client.py` (chỉ gọi REST API).
- `edge_core/hud/` & `edge_core/main.py`: Giao diện HUD Night-mode và vòng lặp điều phối gọn nhẹ (`< 250` dòng).

---

## 4. Design Patterns áp dụng có chọn lọc

| Pattern | Vị trí áp dụng | Vấn đề giải quyết |
| :--- | :--- | :--- |
| **Transactional Outbox** | `edge_core/sync/offline_outbox.py` | Chống mất sự kiện khi xe đi qua hầm/vùng mất sóng 4G; kết hợp `event_id` UUID đảm bảo idempotent. |
| **Producer–Consumer Queue** | `edge_core/alerts/voice_engine.py` | Tách phát còi/TTS khỏi vòng lặp camera, đảm bảo $\ge 25$ FPS và độ trễ $\le 500$ms. |
| **Observer / Pub-Sub (SSE)** | `backend/app/services/sse_manager.py` | Đẩy cảnh báo tức thì tới mọi tab `ADMIN` đang mở mà không cần polling liên tục. |
| **Dependency Injection** | `backend/app/api/deps.py` (FastAPI `Depends`) | Tiêm DB session, JWT fail-closed guard, RBAC guard và `X-Device-Key` guard nhất quán, dễ mock khi test. |
| **Repository / Service Split** | `backend/app/services/` & `models/` | Tránh God-file, tách luật nghiệp vụ khỏi chi tiết truy vấn SQLAlchemy. |
