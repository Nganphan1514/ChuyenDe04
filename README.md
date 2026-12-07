# SleepAlert — Edge-First Active Safety & Fleet Monitoring System (Chuyên đề 4)

> **Repository:** `https://github.com/Nganphan1514/ChuyenDe04`  
> **Kiến trúc:** **Edge-First + Clean Modular Monolith** (FastAPI + PostgreSQL + React Vite Tailwind + Edge Python)  
> **Nhóm thực hiện:** `MEMBER_01` (Tech Lead / Backend + Edge + Core — 70%) & `MEMBER_02` (Frontend + UML + QA + Docs — 30%)

---

## 1. Tổng quan Hệ thống

**SleepAlert** giải quyết bài toán phát hiện buồn ngủ (`microsleep`), mệt mỏi tích lũy và mất tập trung của tài xế xe tải/xe khách đường dài bằng thiết bị biên cục bộ không phụ thuộc Internet, kết hợp nền tảng quản trị đội xe thời gian thực:

- **In-Cabin Edge Vision Unit (`edge_core/`):**
  - Hiệu chuẩn mắt cá nhân 3.0 giây (`EyeCalibration`: $EAR_{thresh} = 0.75 \times EAR_{base}$).
  - Phân tích đa chỉ số Rule-based (`EAR`, `MAR`, `PERCLOS 300 frames`, `Head Pose Pitch/Yaw`) phân loại 4 trạng thái: `AWAKE`, `DISTRACTED`, `FATIGUED`, `DROWSY`.
  - Cảnh báo âm thanh đa cấp bất đồng bộ (`AsyncAudioEngine` $\le 500$ms), gợi ý trạm dừng nghỉ bất đồng bộ, Fail-safe (`FACE_LOST > 3s`, `LOW_LIGHT V_mean < 30`).
  - **SQLite Offline Outbox** (WAL mode, UUID `event_id` idempotent, retry → `DEAD_LETTER`) + **Device Heartbeat** 20s/lần qua REST API (`X-Device-Key`, **tuyệt đối không kết nối thẳng DB**).
- **Central Backend API (`backend/app/`):**
  - FastAPI 3 lớp (`Router → Service → SQLAlchemy 2.0 ORM`), 10 bảng PostgreSQL 16 chuẩn 3NF + Alembic migrations.
  - Xác thực **JWT Access + Refresh Token** fail-closed (`bcrypt`, `token_version` revocation), phân quyền **2 vai trò (`ADMIN`, `DRIVER`)**, chống IDOR.
  - **Parser QR CCCD Việt Nam** (`POST /api/v1/drivers/parse-cccd-qr`), che số CCCD (`079******345`), lập lịch chạy chống trùng ca (`409 Conflict`), vòng đời cảnh báo (`NEW → ACKNOWLEDGED → RESOLVED / FALSE_ALARM`) + `audit_logs`, **SSE Realtime** (`GET /api/v1/events/stream`) và Snapshot Guard (`GET /api/v1/snapshots/{filename}`).
- **Web Responsive Application (`frontend/`):**
  - **Admin Fleet Portal (Desktop-first):** Dashboard Live SSE Toast, Vòng đời Cảnh báo, Sức khỏe Camera 3 mức (`ONLINE_HEALTHY` / `ONLINE_DEGRADED` / `OFFLINE`), Quản lý Tài xế + **Quét QR CCCD trình duyệt**, Xe, Lịch chạy, Sự cố.
  - **Driver Portal (Mobile-first `375px+`):** Truy cập trực tiếp qua trình duyệt điện thoại (Bottom Navigation, nút chạm $\ge 44$px).

---

## 2. Bản đồ Tài liệu 9 Chương Học phần

| Chương | Nội dung | Tài liệu chính |
| :---: | :--- | :--- |
| **Ch.1** | Product Discovery & Brief | [project-brief.md](chapter-01-ai-in-software-engineering/docs/project-brief.md), [PRODUCT_DISCOVERY.md](docs/analysis/PRODUCT_DISCOVERY.md) |
| **Ch.2** | Prompt Engineering & Context | [project-context.md](chapter-02-prompt-engineering/docs/project-context.md) |
| **Ch.3** | Requirements & Feature Spec | [PRD.md](docs/requirements/PRD.md), [USER_STORIES.md](docs/requirements/USER_STORIES.md), [ACCEPTANCE_CRITERIA.md](docs/requirements/ACCEPTANCE_CRITERIA.md), [BUSINESS_RULES.md](docs/requirements/BUSINESS_RULES.md) |
| **Ch.4** | UI/UX Design & Prototype | [user-flows.md](chapter-04-ai-for-product-design/docs/user-flows.md), [prototype/index.html](chapter-04-ai-for-product-design/prototype/index.html), `docs/design/` |
| **Ch.5** | Architecture, UML, DB & API | [ARCHITECTURE_OVERVIEW.md](docs/architecture/ARCHITECTURE_OVERVIEW.md), [ADR.md](docs/architecture/ADR.md), [DATABASE_DESIGN.md](docs/architecture/DATABASE_DESIGN.md), [API_SPECIFICATION.md](docs/architecture/API_SPECIFICATION.md), [SECURITY_DESIGN.md](docs/architecture/SECURITY_DESIGN.md) |
| **Ch.6** | AI-Assisted Coding | `backend/app/`, `edge_core/`, `frontend/src/` |
| **Ch.7** | Code Review & Refactoring | [CODE_REVIEW.md](docs/quality/CODE_REVIEW.md), [REFACTORING_LOG.md](docs/quality/REFACTORING_LOG.md) |
| **Ch.8** | Automated Testing & QA | `tests/unit/`, `tests/integration/`, `docs/testing/` |
| **Ch.9** | Technical Docs & Deployment | [INSTALLATION_GUIDE.md](docs/guides/INSTALLATION_GUIDE.md), [DEVELOPER_GUIDE.md](docs/guides/DEVELOPER_GUIDE.md), [DEPLOYMENT_GUIDE.md](docs/deployment/DEPLOYMENT_GUIDE.md), [KNOWN_ISSUES.md](docs/deployment/KNOWN_ISSUES.md) |

---

## 3. Khởi chạy Nhanh (Quickstart)

Xem hướng dẫn chi tiết từng bước tại [INSTALLATION_GUIDE.md](docs/guides/INSTALLATION_GUIDE.md).

```powershell
# 1. Sao chép cấu hình môi trường
copy .env.example .env

# 2. Khởi chạy PostgreSQL 16 (Docker)
docker compose up -d db

# 3. Cài đặt Python venv & migrate database
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
alembic -c backend/alembic.ini upgrade head
python -m backend.app.scripts.seed

# 4. Chạy Backend FastAPI (Swagger: http://localhost:8000/docs)
uvicorn backend.app.main:app --reload --port 8000

# 5. Chạy Edge Vision Unit (trên terminal khác)
python -m edge_core.main

# 6. Chạy Automated Tests
pytest tests/unit/ tests/integration/ -v
```

### Tài khoản Demo mặc định (sau khi chạy `seed.py`)
- **Admin:** `admin` / `Admin@123`
- **Driver:** `driver01` / `Driver@123`
- **Edge Camera:** `DEVICE_CODE=CAM-01`, `EDGE_DEVICE_KEY=sa_dev_demo_key_cam01`
