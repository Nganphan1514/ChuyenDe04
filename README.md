# SleepAlert — Edge-First Active Safety & Fleet Monitoring System (Chuyên đề 4)

> **Repository:** `https://github.com/Nganphan1514/ChuyenDe04`  
> **Học phần:** CS2028 – Chuyên đề 4: AI Product Development (End to End) — GVHD: **ThS. Lê Thành Công**  
> **Kiến trúc:** **Edge-First + Clean Modular Monolith** (FastAPI + PostgreSQL 16 + React Vite Tailwind + Edge Python)  
> **Nhóm thực hiện:** **Phan Thị Thanh Ngân** (`23IT179` – `23JIT`, `MEMBER_01`, 70%) & **Võ Xuân Ngọc** (`23IT180` – `23JIT`, `MEMBER_02`, 30%)

---

## 1. Tổng quan Hệ thống

**SleepAlert** giải quyết bài toán phát hiện buồn ngủ (`microsleep`), mệt mỏi tích lũy và mất tập trung của tài xế xe tải/xe khách đường dài bằng thiết bị biên cục bộ không phụ thuộc Internet, kết hợp nền tảng quản trị đội xe thời gian thực:

- **In-Cabin Edge Vision Unit (`edge_core/`):**
  - Hỗ trợ cả webcam cục bộ lẫn camera IP RTSP (`EDGE_CAMERA_SOURCE`), tự động nạp `.env`.
  - Hiệu chuẩn mắt cá nhân 3.0 giây (`EyeCalibration`: $EAR_{thresh} = 0.75 \times EAR_{base}$).
  - Phân tích đa chỉ số (`MediaPipe FaceMesh 468 landmarks` + `OpenCV solvePnP` + `EAR/MAR/PERCLOS`) phân loại 4 trạng thái: `AWAKE`, `DISTRACTED`, `FATIGUED`, `DROWSY` + Fail-safe (`FACE_LOST > 3s`, `LOW_LIGHT V_mean < 30`).
  - Cảnh báo âm thanh đa cấp bất đồng bộ (`AsyncAudioEngine` $\le 500$ ms, hỗ trợ giọng nói tiếng Việt `gTTS` cache MP3 offline + fallback `pyttsx3` an toàn trên Windows) & gợi ý trạm dừng nghỉ bất đồng bộ.
  - **SQLite Offline Outbox** (WAL mode, UUID `event_id` idempotent, retry → `DEAD_LETTER`) + **Device Heartbeat** 20s/lần qua REST API (`X-Device-Key`, **tuyệt đối không kết nối thẳng DB**).
- **Central Backend API (`backend/app/`):**
  - FastAPI 3 lớp (`Router → Service → SQLAlchemy 2.0 ORM`), 10 bảng PostgreSQL 16 chuẩn 3NF + Alembic migrations (`users`, `drivers`, `vehicles`, `camera_devices`, `schedules`, `driving_sessions`, `alert_events`, `incidents`, `notifications`, `audit_logs`).
  - Xác thực **JWT Access + Refresh Token** fail-closed (`bcrypt`, `token_version` revocation, Rate-limit đăng nhập `429`, đổi mật khẩu), phân quyền **2 vai trò (`ADMIN`, `DRIVER`)**, chống IDOR.
  - **Parser QR CCCD Việt Nam** (`POST /api/v1/drivers/parse-cccd-qr`), che số CCCD (`079******345`), lập lịch chạy chống trùng ca (`409 Conflict`), vòng đời cảnh báo (`NEW → ACKNOWLEDGED → RESOLVED / FALSE_ALARM`) + `audit_logs`, **Thread-Safe SSE Realtime** (`GET /api/v1/events/stream`) và Snapshot Guard (`GET /api/v1/snapshots/{filename}`).
- **Web Responsive Application (`frontend/`):**
  - **Admin Fleet Portal (Desktop-first `1440px`):** Dashboard Live SSE Toast, Vòng đời Cảnh báo, Sức khỏe & Đăng ký Camera (copy `device_key` 1 lần), Quản lý Tài xế + **Quét QR CCCD trình duyệt**, Xe, Lịch chạy, Sự cố, Thông báo & Lịch sử gửi.
  - **Driver Portal (Mobile-first `375px+`):** Bottom Navigation vùng chạm $\ge 44$ px, Lịch chạy, Cảnh báo + ảnh snapshot xác thực, Sự cố, Hồ sơ & Đổi mật khẩu.

---

## 2. Bản đồ Hồ sơ 9 Chương & Báo cáo Bảo vệ

| Chương / Hạng mục | Nội dung | Tài liệu chính |
| :---: | :--- | :--- |
| **Báo cáo Cuối kỳ** | Báo cáo tổng hợp, Demo & Câu hỏi bảo vệ | [FINAL_REPORT.md](docs/report/FINAL_REPORT.md), [DEMO_SCRIPT.md](docs/report/DEMO_SCRIPT.md), [DEFENSE_QA.md](docs/report/DEFENSE_QA.md) |
| **Minh chứng AI (CLO2/3)** | 10 hồ sơ Prompt Engineering & Phản biện AI | `docs/ai-evidence/01..10`, `.antigravity/skills/` |
| **Ch.1–3** | Discovery, Context & Requirements | [project-brief.md](chapter-01-ai-in-software-engineering/docs/project-brief.md), [PRD.md](docs/requirements/PRD.md), [ACCEPTANCE_CRITERIA.md](docs/requirements/ACCEPTANCE_CRITERIA.md) |
| **Ch.4** | UI/UX Design & Prototype | [user-flows.md](chapter-04-ai-for-product-design/docs/user-flows.md), [prototype/index.html](chapter-04-ai-for-product-design/prototype/index.html), `docs/design/` |
| **Ch.5** | Architecture, UML, DB, API & Security | [ARCHITECTURE_OVERVIEW.md](docs/architecture/ARCHITECTURE_OVERVIEW.md), [UML_DIAGRAMS.md](docs/architecture/UML_DIAGRAMS.md), [DATABASE_DESIGN.md](docs/architecture/DATABASE_DESIGN.md), [API_SPECIFICATION.md](docs/architecture/API_SPECIFICATION.md) |
| **Ch.6–7** | Implementation, Code Review & Refactoring | `backend/app/`, `edge_core/`, `frontend/src/`, [CODE_REVIEW.md](docs/quality/CODE_REVIEW.md), [REFACTORING_LOG.md](docs/quality/REFACTORING_LOG.md) |
| **Ch.8** | Testing, QA & Edge AI Benchmark | [AI_EVALUATION.md](docs/testing/AI_EVALUATION.md), [TEST_REPORT.md](docs/testing/TEST_REPORT.md), `tests/`, `scripts/benchmark_edge_cv.py` |
| **Ch.9** | Technical Docs, Guides & Deployment | [INSTALLATION_GUIDE.md](docs/guides/INSTALLATION_GUIDE.md), [USER_GUIDE.md](docs/guides/USER_GUIDE.md), [DEPLOYMENT_GUIDE.md](docs/deployment/DEPLOYMENT_GUIDE.md), [KNOWN_ISSUES.md](docs/deployment/KNOWN_ISSUES.md) |

---

## 3. Khởi chạy Nhanh (Quickstart)

### Cách 1: Chạy Full-Stack bằng Docker (Khuyên dùng khi Demo)
```powershell
copy .env.example .env
docker compose up -d --build
# Migrate & Seed dữ liệu mẫu
docker compose exec backend alembic -c backend/alembic.ini upgrade head
docker compose exec backend python -m backend.app.scripts.seed
# Mở Web Portal: http://localhost:8080 | Swagger API: http://localhost:8000/docs
```

### Cách 2: Chạy Phát triển Cục bộ (Windows PowerShell hoặc file `.bat` 1-click)
```powershell
# 1. Cấu hình môi trường & Database PostgreSQL 16
copy .env.example .env
docker compose up -d db

# 2. Cài đặt Python venv, migrate & seed
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
alembic -c backend/alembic.ini upgrade head
python -m backend.app.scripts.seed

# 3. Chạy Backend FastAPI (hoặc click run_backend.bat) -> http://localhost:8000/docs
uvicorn backend.app.main:app --reload --port 8000

# 4. Chạy Frontend React Vite (hoặc click run_frontend.bat) -> http://localhost:5173
cd frontend
npm install
npm run dev

# 5. Chạy Edge Vision Unit (hoặc click run_edge.bat)
python -m edge_core.main
```

### Kiểm thử Tự động & Benchmark AI
```powershell
# Unit & Integration Tests (đặt DISABLE_SQLALCHEMY_CEXT=1 nếu Windows App Control chặn .pyd)
$env:DISABLE_SQLALCHEMY_CEXT="1"
pytest tests/ -v

# Benchmark định lượng Edge CV (Precision, Recall, F1, FPR, FPS)
python scripts/benchmark_edge_cv.py

# Frontend Unit Tests (Vitest) & Production Build
npm --prefix frontend test
npm --prefix frontend run build
```

### Tài khoản Demo mặc định (sau khi chạy `seed.py`)
- **Admin:** `admin` / `Admin@123`
- **Driver:** `driver01` / `Driver@123`
- **Edge Camera:** `EDGE_DEVICE_CODE=CAM-01`, `EDGE_DEVICE_KEY=sa_dev_demo_key_cam01`
