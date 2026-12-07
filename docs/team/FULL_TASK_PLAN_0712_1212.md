# KẾ HOẠCH FULL TASK CHI TIẾT 6 NGÀY (07/12 – 12/12) — SLEEPALERT (CHUYÊN ĐỀ 4)

> **Repository:** `https://github.com/Nganphan1514/ChuyenDe04`  
> **Dự án cũ tham chiếu (Read-only):** `D:\PROJECT\DACN1`  
> **Tỷ lệ phân công:** `MEMBER_01` (Bạn — Tech Lead / Backend + Edge + Core): **24 tasks / 24 commits (70.6%)** | `MEMBER_02` (Thành viên 2 — Frontend + UML + QA + Docs): **10 tasks / 10 commits (29.4%)**  
> **KPI Commit:** **34 commits / 6 ngày** — mỗi ngày **5–6 commits**, **mọi chương (Ch.1 → Ch.9) cả 2 thành viên đều có đóng góp & commit** *(Ch.1–4 `MEMBER_02` đã có commit gốc trên repo; `MEMBER_01` thực hiện các commit `update chương 1..4`)*.

---

## QUY TẮC GIT BẮT BUỘC TRƯỚC KHI BẮT ĐẦU

1. **Khởi tạo nhánh `develop` (làm 1 lần duy nhất):**
   ```powershell
   git checkout -b develop
   git push -u origin develop
   ```
2. **Quy tắc làm từng Task:**
   - Luôn tách nhánh mới từ `develop`: `git checkout develop && git pull origin develop && git checkout -b <ten-nhanh>`
   - **Không commit trực tiếp vào `main`.**
   - Sau khi xong task → `git add` đúng các file của task → `git commit -m "<commit-message>"` → `git push -u origin <ten-nhanh>` → Tạo Pull Request merge vào `develop`.
   - Không 2 người cùng sửa chung 1 file cùng lúc.

---

# NGÀY 1 — 07/12 (6 Commits: `MEMBER_01` = 5 | `MEMBER_02` = 1)
> **Mục tiêu Ngày 1:** Chốt Phase 0 Audit và hoàn thành toàn bộ **`update chương 1, 2, 3, 4`** theo 5 quyết định MVP đã khóa (bỏ Face 128D, Web Responsive cho Tài xế, giữ **Quét QR CCCD**, RBAC 2 vai trò `ADMIN`/`DRIVER`, Stack **FastAPI + PostgreSQL + React + Edge Python**).

### `[D1-01]` Phase 0 — Kiểm toán dự án cũ `DACN1` & Thiết lập quản trị nhóm
- **Phụ trách:** `MEMBER_01`
- **File tạo/sửa:**
  - `docs/analysis/OLD_PROJECT_AUDIT.md`
  - `docs/PROJECT_STATUS.md`
  - `docs/team/TEAM_ASSIGNMENT.md`
  - `docs/team/WORKFLOW.md`
  - `docs/team/PROGRESS_TRACKING.md`
  - `docs/team/FULL_TASK_PLAN_0712_1212.md`
- **Checklist công việc:**
  - [x] Khảo sát toàn bộ `D:\PROJECT\DACN1` (kiến trúc, 29 bảng DB, lỗi bảo mật fail-open, God-file `mysql_service.py` & `main.py`).
  - [x] Phân loại chức năng `KEEP / IMPROVE / REMOVE / ADD / UNKNOWN`.
  - [x] Khóa 5 quyết định MVP và lập kế hoạch 6 ngày 70/30.
- **Tiêu chí nghiệm thu (DoD):** Báo cáo audit đầy đủ, không đụng chạm source code `DACN1`.
- **Git & Commit:**
  ```powershell
  git checkout -b docs/phase-00-audit
  git add docs/analysis/OLD_PROJECT_AUDIT.md docs/PROJECT_STATUS.md docs/team/
  git commit -m "docs(phase-00): audit old DACN1 project and setup team assignment plan"
  ```

### `[D1-02]` Chương 1 (`P1.1`) — Update Project Brief & Product Discovery
- **Phụ trách:** `MEMBER_01`
- **File tạo/sửa:**
  - `chapter-01-ai-in-software-engineering/docs/project-brief.md`
  - `docs/analysis/PRODUCT_DISCOVERY.md`
  - `docs/ai-evidence/01-product-discovery/EVIDENCE_01_PRODUCT_DISCOVERY.md`
- **Checklist công việc:**
  - [ ] Cập nhật `project-brief.md` phản ánh đúng phạm vi MVP mới (có Quét QR CCCD, Web Responsive, không Face 128D, không Mobile App riêng).
  - [ ] Rà soát đủ 10 mục trong `PRODUCT_DISCOVERY.md` (Personas, 14 MVP, Non-goals, Risks, Success Metrics).
  - [ ] Hoàn thiện minh chứng AI `EVIDENCE_01_PRODUCT_DISCOVERY.md` (CLO2 & CLO3).
- **DoD:** `project-brief.md` và `PRODUCT_DISCOVERY.md` nhất quán 100%, không còn mâu thuẫn với DACN1 cũ.
- **Git & Commit:**
  ```powershell
  git checkout -b docs/chapter-01-update
  git add chapter-01-ai-in-software-engineering/docs/project-brief.md docs/analysis/PRODUCT_DISCOVERY.md docs/ai-evidence/01-product-discovery/
  git commit -m "docs(chapter-01): update chương 1 project-brief and product discovery for SleepAlert MVP (P1.1)"
  ```

### `[D1-03]` Chương 2 (`P2.1`) — Update Project Context
- **Phụ trách:** `MEMBER_01`
- **File tạo/sửa:**
  - `chapter-02-prompt-engineering/docs/project-context.md`
- **Checklist công việc:**
  - [ ] Cập nhật Product Boundary: Edge AI + FastAPI + PostgreSQL + React Web Responsive.
  - [ ] Ghi rõ Approved Decisions: RBAC 2 vai trò (`ADMIN`, `DRIVER`), Edge chỉ gọi REST API (cấm kết nối thẳng DB), SQLite Offline Outbox, Rule-based EAR/MAR/PERCLOS/Head Pose, Quét QR CCCD.
  - [ ] Ghi rõ Exclusions: không Face 128D, không SVM, không Mobile App riêng, không đa chi nhánh.
- **DoD:** Fresh session đọc riêng `project-context.md` có thể mô tả đúng biên giới dự án mà không đoán thêm tính năng.
- **Git & Commit:**
  ```powershell
  git checkout -b docs/chapter-02-update
  git add chapter-02-prompt-engineering/docs/project-context.md
  git commit -m "docs(chapter-02): update chương 2 project-context with locked MVP decisions and constraints (P2.1)"
  ```

### `[D1-04]` Chương 3 (`P3.1`–`P3.3`) — Update PRD, Feature Spec & Bộ 7 tài liệu Requirements
- **Phụ trách:** `MEMBER_01`
- **File tạo/sửa:**
  - `chapter-03-ai-for-requirements-product-analysis/docs/product-requirements.md`
  - `chapter-03-ai-for-requirements-product-analysis/docs/feature-specification.md`
  - `docs/requirements/PRD.md`
  - `docs/requirements/USER_STORIES.md`
  - `docs/requirements/ACCEPTANCE_CRITERIA.md`
  - `docs/requirements/FEATURE_SPECIFICATION.md`
  - `docs/requirements/BUSINESS_RULES.md`
  - `docs/requirements/USE_CASES.md`
  - `docs/requirements/NON_FUNCTIONAL_REQUIREMENTS.md`
  - `docs/ai-evidence/02-requirement-analysis/EVIDENCE_02_REQUIREMENTS.md`
- **Checklist công việc:**
  - [ ] Viết đầy đủ 14 yêu cầu chức năng (`MVP-01` → `MVP-14`) phân loại rõ `Must Have / Should Have / Could Have / Won't Have`.
  - [ ] Viết User Stories + Acceptance Criteria định dạng Gherkin (`Given-When-Then`) cho toàn bộ chức năng (bao gồm Quét QR CCCD, chống trùng lịch, vòng đời cảnh báo, SQLite Outbox, chống IDOR).
  - [ ] Chạy Review Gate `P3.2` phát hiện & xử lý mâu thuẫn, lưu minh chứng AI Phase 2.
- **DoD:** Đủ 7 file trong `docs/requirements/`, nhất quán hoàn toàn với `chapter-03-*`.
- **Git & Commit:**
  ```powershell
  git checkout -b docs/chapter-03-update
  git add chapter-03-ai-for-requirements-product-analysis/docs/ docs/requirements/ docs/ai-evidence/02-requirement-analysis/
  git commit -m "docs(chapter-03): update chương 3 PRD, user stories, acceptance criteria and feature spec (P3.1-P3.3)"
  ```

### `[D1-05]` Chương 4 (`P4.1`–`P4.4`) — Update User Flows, Wireframes & Prototype (Web Responsive + QR CCCD)
- **Phụ trách:** `MEMBER_01`
- **File tạo/sửa:**
  - `chapter-04-ai-for-product-design/docs/user-flows.md`
  - `chapter-04-ai-for-product-design/docs/wireframes.md`
  - `chapter-04-ai-for-product-design/docs/product-design.md`
  - `chapter-04-ai-for-product-design/docs/design-review.md`
  - `chapter-04-ai-for-product-design/prototype/index.html`
- **Checklist công việc:**
  - [ ] Loại bỏ luồng Face 128D & Mobile Expo riêng khỏi User Flows / Wireframes / Prototype.
  - [ ] Bổ sung luồng **Quét QR CCCD trên Web Admin** (kèm fallback nhập tay) và **Web Driver Responsive Mobile-first**.
  - [ ] Cập nhật `prototype/index.html` mô phỏng trực quan: In-Cabin HUD + Admin Fleet Portal (có modal quét QR CCCD) + Driver Web Mobile View.
- **DoD:** Mở `prototype/index.html` trên trình duyệt chạy mượt, phản ánh đúng 100% phạm vi MVP.
- **Git & Commit:**
  ```powershell
  git checkout -b feat/chapter-04-update
  git add chapter-04-ai-for-product-design/
  git commit -m "feat(chapter-04): update chương 4 user flows, wireframes and prototype for Web Responsive & QR CCCD (P4.1-P4.4)"
  ```

### `[D1-06]` Chương 4 (Review & Sync) — Đồng bộ `docs/design/` & Minh chứng AI Ch.4
- **Phụ trách:** `MEMBER_02`
- **File tạo/sửa:**
  - `docs/design/USER_FLOW.md`
  - `docs/design/SITEMAP.md`
  - `docs/design/WIREFRAME.md`
  - `docs/design/DESIGN_SYSTEM.md`
  - `docs/ai-evidence/03-ui-ux-design/EVIDENCE_03_UI_UX_DESIGN.md`
- **Checklist công việc:**
  - [ ] Tạo Sitemap hoàn chỉnh phân rõ cây trang của `ADMIN` và `DRIVER`.
  - [ ] Tổng hợp Design System (màu sắc Night-mode `#090D16`, Typography, Spacing, Responsive Breakpoints `sm/md/lg/xl`).
  - [ ] Lưu minh chứng phản biện UI/UX của AI (`EVIDENCE_03_UI_UX_DESIGN.md`).
- **DoD:** Đủ 4 file trong `docs/design/` + minh chứng AI, vượt qua Gate Phase 3.
- **Git & Commit:**
  ```powershell
  git checkout -b docs/chapter-04-sync
  git add docs/design/ docs/ai-evidence/03-ui-ux-design/
  git commit -m "docs(chapter-04): update chương 4 sitemap, design system tokens and UI/UX AI evidence"
  ```

---

# NGÀY 2 — 08/12 (6 Commits: `MEMBER_01` = 4 | `MEMBER_02` = 2)
> **Mục tiêu Ngày 2:** Hoàn thiện toàn bộ **Chương 5 (Kiến trúc, UML, Database, API, Security)** và **Khởi tạo dự án mới (Chương 6 — Backend + Frontend)**.

### `[D2-01]` Chương 5 (`P5.1`) — Software Architecture Overview, ADR & Design Patterns
- **Phụ trách:** `MEMBER_01`
- **File tạo/sửa:**
  - `chapter-05-ai-for-software-architecture-design/GUIDELINE.md`
  - `chapter-05-ai-for-software-architecture-design/prompts/design-architecture.prompt.md`
  - `docs/architecture/ARCHITECTURE_OVERVIEW.md`
  - `docs/architecture/ADR.md`
  - `docs/ai-evidence/04-architecture/EVIDENCE_04_ARCHITECTURE.md`
- **Checklist công việc:**
  - [ ] Vẽ sơ đồ kiến trúc Clean Modular Monolith (FastAPI 3 lớp `Router→Service→Repository`) + Decoupled Edge Client + React SPA.
  - [ ] Viết tối thiểu 5 ADR: (1) FastAPI thay Flask, (2) Edge REST-only thay vì kết nối DB trực tiếp, (3) SQLite Outbox idempotent `event_id`, (4) JWT Fail-closed thay dual Session/JWT, (5) Rule-based đa chỉ số cho MVP.
  - [ ] Lưu minh chứng AI Phase 4 (`EVIDENCE_04_ARCHITECTURE.md`).
- **DoD:** Kiến trúc rõ ràng, không overengineering, giải quyết triệt để mọi lỗi đã audit ở `DACN1`.
- **Git & Commit:**
  ```powershell
  git checkout -b docs/chapter-05-arch
  git add chapter-05-ai-for-software-architecture-design/ docs/architecture/ARCHITECTURE_OVERVIEW.md docs/architecture/ADR.md docs/ai-evidence/04-architecture/
  git commit -m "docs(chapter-05): create software architecture overview, ADRs and design patterns (P5.1)"
  ```

### `[D2-02]` Chương 5 (`P5.3`) — Thiết kế ERD & PostgreSQL Database Schema
- **Phụ trách:** `MEMBER_01`
- **File tạo/sửa:**
  - `docs/architecture/DATABASE_DESIGN.md`
- **Checklist công việc:**
  - [ ] Vẽ Mermaid ERD chuẩn hóa (~10 bảng tiếng Anh): `users`, `drivers`, `vehicles`, `schedules`, `driving_sessions`, `alert_events`, `camera_devices`, `incidents`, `notifications`, `audit_logs`.
  - [ ] Đặc tả chi tiết từng bảng: PK, FK (`ON DELETE`), `UNIQUE`, `CHECK`, `INDEX` (gồm index chống trùng lịch/phiên & `UNIQUE(event_id)`).
  - [ ] Ghi rõ nguyên tắc không lưu `BYTEA` ảnh trong DB (chỉ lưu `snapshot_path`).
- **DoD:** Schema chuẩn 3NF, khớp 100% với 14 tính năng MVP.
- **Git & Commit:**
  ```powershell
  git checkout -b docs/chapter-05-db
  git add docs/architecture/DATABASE_DESIGN.md
  git commit -m "docs(chapter-05): design normalized ERD and PostgreSQL database schema (P5.3)"
  ```

### `[D2-03]` Chương 5 (`P5.4`) — REST API Specification & Security Design
- **Phụ trách:** `MEMBER_01`
- **File tạo/sửa:**
  - `docs/architecture/API_SPECIFICATION.md`
  - `docs/architecture/SECURITY_DESIGN.md`
  - `docs/ai-evidence/05-database-api/EVIDENCE_05_DATABASE_API.md`
- **Checklist công việc:**
  - [ ] Đặc tả đầy đủ `/api/v1/*`: Auth (`/login`, `/refresh`, `/logout`, `/me`), Drivers (CRUD + `/parse-cccd-qr`), Vehicles, Schedules, Alerts (CRUD + `POST /internal/alerts` + `GET /events/stream` SSE), Devices (`POST /internal/heartbeat`, `GET /devices`), Incidents, Notifications, Snapshots (`GET /snapshots/{filename}`).
  - [ ] Ghi rõ HTTP Methods, Request/Response JSON, Status Codes (`200/201/400/401/403/404/409/422`).
  - [ ] Đặc tả bảo mật: JWT Access (30m) + Refresh (7d), `token_version` fail-closed, `bcrypt`, IDOR guard, `X-Device-Key`, CORS whitelist, che CCCD (`079******345`).
- **DoD:** Frontend và Backend có thể code song song dựa trên API Contract này mà không lệch field.
- **Git & Commit:**
  ```powershell
  git checkout -b docs/chapter-05-api
  git add docs/architecture/API_SPECIFICATION.md docs/architecture/SECURITY_DESIGN.md docs/ai-evidence/05-database-api/
  git commit -m "docs(chapter-05): define REST API specification, JWT auth and security design (P5.4)"
  ```

### `[D2-04]` Chương 5 (`P5.2`) — Vẽ bộ sơ đồ UML (Use Case, Sequence, Activity, Class)
- **Phụ trách:** `MEMBER_02`
- **File tạo/sửa:**
  - `docs/architecture/UML_DIAGRAMS.md`
- **Checklist công việc:**
  - [ ] Use Case Diagram cho 2 vai trò `ADMIN`, `DRIVER` và tác nhân `Edge Camera Unit`.
  - [ ] Sequence Diagram: (1) Edge phát hiện ngủ gật → Audio `< 500ms` → Outbox → FastAPI → SSE Admin; (2) Admin Quét QR CCCD → Parse → Tạo tài xế; (3) Đăng nhập JWT & Refresh Token.
  - [ ] Activity Diagram cho luồng xử lý vòng đời cảnh báo & lập lịch chống trùng ca.
  - [ ] Class Diagram các entity chính.
- **DoD:** Tất cả sơ đồ Mermaid render không lỗi cú pháp, khớp với API & DB Schema.
- **Git & Commit:**
  ```powershell
  git checkout -b docs/chapter-05-uml
  git add docs/architecture/UML_DIAGRAMS.md
  git commit -m "docs(chapter-05): add UML use case, sequence, activity and class diagrams (P5.2)"
  ```

### `[D2-05]` Chương 6 (`P6.1`) — Khởi tạo Backend FastAPI, SQLAlchemy, Alembic & Docker PostgreSQL
- **Phụ trách:** `MEMBER_01`
- **File tạo/sửa:**
  - `chapter-06-ai-for-coding/GUIDELINE.md`
  - `docker-compose.yml`, `.env.example`, `requirements.txt`
  - `backend/app/main.py`, `backend/app/core/config.py`, `backend/app/core/database.py`, `backend/app/core/logging.py`, `backend/app/core/exceptions.py`
  - `backend/app/models/*.py`, `backend/alembic/`
- **Checklist công việc:**
  - [ ] Thiết lập cấu trúc thư mục sạch (`api/v1/`, `core/`, `models/`, `schemas/`, `services/`, `repositories/`).
  - [ ] Tạo đầy đủ SQLAlchemy 2.0 models + migration đầu tiên qua Alembic.
  - [ ] Cấu hình `docker-compose.yml` cho PostgreSQL, `.env.example` (không lộ secret), endpoint `/api/v1/health`.
- **DoD:** `docker compose up -d db`, chạy `alembic upgrade head` và `uvicorn` trả về `200 OK` tại `/api/v1/health` và `/docs`.
- **Git & Commit:**
  ```powershell
  git checkout -b feature/chapter-06-init-be
  git add chapter-06-ai-for-coding/GUIDELINE.md docker-compose.yml .env.example requirements.txt backend/
  git commit -m "feat(chapter-06): initialize FastAPI backend, SQLAlchemy models, Alembic and Docker PostgreSQL"
  ```

### `[D2-06]` Chương 6 (`P6.1`) — Khởi tạo Frontend React + Vite + Tailwind CSS
- **Phụ trách:** `MEMBER_02`
- **File tạo/sửa:**
  - `frontend/package.json`, `frontend/vite.config.js`, `frontend/tailwind.config.js`, `frontend/index.html`
  - `frontend/src/styles/tokens.css`, `frontend/src/App.jsx`, `frontend/src/layouts/AdminLayout.jsx`, `frontend/src/layouts/DriverLayout.jsx`
- **Checklist công việc:**
  - [ ] Khởi tạo React 18 + Vite + Tailwind CSS + `react-router-dom` + `lucide-react` + `axios`.
  - [ ] Áp dụng bộ Design Tokens (`#090D16` deep surface, `#10B981` safe, `#F59E0B` warn, `#EF4444` danger).
  - [ ] Tạo khung `AdminLayout` (Sidebar desktop) và `DriverLayout` (Bottom Navigation mobile-first).
- **DoD:** `npm run dev` chạy sạch không lỗi console, responsive tốt ở 375px và 1440px.
- **Git & Commit:**
  ```powershell
  git checkout -b feature/chapter-06-init-fe
  git add frontend/
  git commit -m "feat(chapter-06): initialize React Vite Tailwind frontend with responsive Admin and Driver layouts"
  ```

---

# NGÀY 3 — 09/12 (6 Commits: `MEMBER_01` = 4 | `MEMBER_02` = 2)
> **Mục tiêu Ngày 3:** Hoàn thiện toàn bộ **Core Backend APIs** (`MVP-07` → `MVP-12`) và **Frontend Auth + Driver Portal Mobile-first** (`MVP-14`).

### `[D3-01]` Chương 6 (`P6.2`) — Authentication JWT, Fail-closed Revocation, RBAC & IDOR Guard (`MVP-07`)
- **Phụ trách:** `MEMBER_01`
- **File tạo/sửa:**
  - `backend/app/core/security.py`, `backend/app/api/deps.py`
  - `backend/app/schemas/auth.py`, `backend/app/services/auth_service.py`, `backend/app/api/v1/auth.py`
  - `backend/app/scripts/seed.py`
- **Checklist công việc:**
  - [ ] Cài đặt `bcrypt` hash/verify, JWT Access + Refresh Token có `token_version`.
  - [ ] Kiểm tra `token_version` và `is_active` **fail-closed** (lỗi DB → trả `401`, tuyệt đối không trả `True`).
  - [ ] Dependency `require_role("ADMIN")` / `require_role("DRIVER")`, chống IDOR (driver chỉ lấy `driver_id` từ JWT), xác thực `X-Device-Key` cho Edge.
  - [ ] Script seed tài khoản mẫu (`admin` / `driver01`).
- **DoD:** Test `/login`, `/refresh`, `/logout`, `/me` trên Swagger hoạt động chuẩn; khóa tài khoản là token bị chặn ngay `401`.
- **Git & Commit:**
  ```powershell
  git checkout -b feature/chapter-06-auth
  git add backend/app/core/security.py backend/app/api/deps.py backend/app/schemas/auth.py backend/app/services/auth_service.py backend/app/api/v1/auth.py backend/app/scripts/seed.py
  git commit -m "feat(chapter-06): implement JWT auth, fail-closed token revocation, 2-role RBAC and IDOR guard"
  ```

### `[D3-02]` Chương 6 (`P6.3`) — API Quản lý Tài xế & Parser QR CCCD Việt Nam (`MVP-08`)
- **Phụ trách:** `MEMBER_01`
- **File tạo/sửa:**
  - `backend/app/schemas/driver.py`, `backend/app/services/cccd_parser.py`, `backend/app/services/driver_service.py`, `backend/app/api/v1/drivers.py`
- **Checklist công việc:**
  - [ ] Viết `parse_vietnam_cccd_qr(raw_text)` bóc tách chuẩn định dạng `SoCCCD|SoCMND|HoTen|NgaySinh(DDMMYYYY)|GioiTinh|DiaChi|NgayCap`, gợi ý username không dấu.
  - [ ] API `POST /api/v1/drivers/parse-cccd-qr` + CRUD tài xế (tạo đồng thời `user` + `driver` trong 1 DB transaction, che số CCCD/GPLX khi trả list).
  - [ ] API `GET/PUT /api/v1/drivers/me` cho tài xế tự xem/cập nhật SĐT & địa chỉ (chống IDOR).
- **DoD:** Parse chính xác chuỗi QR CCCD mẫu, chặn trùng username/CCCD bằng `409 Conflict`.
- **Git & Commit:**
  ```powershell
  git checkout -b feature/chapter-06-drivers
  git add backend/app/schemas/driver.py backend/app/services/cccd_parser.py backend/app/services/driver_service.py backend/app/api/v1/drivers.py
  git commit -m "feat(chapter-06): implement drivers CRUD API with Vietnamese QR CCCD parser and data masking"
  ```

### `[D3-03]` Chương 6 (`P6.3`) — API Xe, Lịch chạy (Chống trùng ca), Sự cố & Thông báo (`MVP-09`, `MVP-12`)
- **Phụ trách:** `MEMBER_01`
- **File tạo/sửa:**
  - `backend/app/schemas/vehicle.py`, `backend/app/schemas/schedule.py`, `backend/app/schemas/incident.py`, `backend/app/schemas/notification.py`
  - `backend/app/services/fleet_service.py`, `backend/app/api/v1/vehicles.py`, `backend/app/api/v1/schedules.py`, `backend/app/api/v1/incidents.py`, `backend/app/api/v1/notifications.py`
- **Checklist công việc:**
  - [ ] CRUD Vehicles (biển số unique, gán `default_driver_id`).
  - [ ] CRUD Schedules có logic **chống trùng khoảng thời gian `[start_time, end_time)`** cho cả `driver_id` và `vehicle_id` (trả `409 Conflict` kèm chi tiết ca trùng).
  - [ ] API Driver gửi Incident + Admin phản hồi đổi trạng thái; Admin gửi Notification + Driver đánh dấu đã đọc.
- **DoD:** Tạo 2 lịch trùng giờ cho cùng xe hoặc cùng tài xế bị chặn `409` chính xác.
- **Git & Commit:**
  ```powershell
  git checkout -b feature/chapter-06-fleet
  git add backend/app/schemas/ backend/app/services/fleet_service.py backend/app/api/v1/vehicles.py backend/app/api/v1/schedules.py backend/app/api/v1/incidents.py backend/app/api/v1/notifications.py
  git commit -m "feat(chapter-06): implement vehicles, conflict-free schedules, incidents and notifications APIs"
  ```

### `[D3-04]` Chương 6 (`P6.4`) — Alerts Lifecycle, Snapshot Guard, Device Heartbeat & SSE Realtime (`MVP-10`, `MVP-11`)
- **Phụ trách:** `MEMBER_01`
- **File tạo/sửa:**
  - `backend/app/schemas/alert.py`, `backend/app/schemas/device.py`
  - `backend/app/services/alert_service.py`, `backend/app/services/sse_manager.py`
  - `backend/app/api/v1/alerts.py`, `backend/app/api/v1/devices.py`, `backend/app/api/v1/snapshots.py`
- **Checklist công việc:**
  - [ ] `POST /api/v1/internal/alerts` (xác thực `X-Device-Key`, chống trùng **idempotent** theo `event_id` UUID, lưu file snapshot vào `storage/snapshots/`).
  - [ ] `PATCH /api/v1/alerts/{id}/status` quản lý vòng đời `NEW → ACKNOWLEDGED → RESOLVED / FALSE_ALARM` + ghi `audit_logs`.
  - [ ] `GET /api/v1/events/stream` phát **SSE Realtime** mỗi khi có cảnh báo mới.
  - [ ] `POST /api/v1/internal/heartbeat` & `GET /api/v1/devices` phân loại 3 mức sức khỏe (`ONLINE_HEALTHY`, `ONLINE_DEGRADED`, `OFFLINE`).
  - [ ] `GET /api/v1/snapshots/{filename}` kiểm tra quyền (chỉ `ADMIN` hoặc đúng `DRIVER` sở hữu ảnh).
- **DoD:** Bắn 2 lần cùng `event_id` không tạo bản ghi trùng; SSE nhận event tức thì; tài xế A không xem được ảnh của tài xế B (`403`).
- **Git & Commit:**
  ```powershell
  git checkout -b feature/chapter-06-alerts
  git add backend/app/schemas/alert.py backend/app/schemas/device.py backend/app/services/alert_service.py backend/app/services/sse_manager.py backend/app/api/v1/alerts.py backend/app/api/v1/devices.py backend/app/api/v1/snapshots.py
  git commit -m "feat(chapter-06): implement idempotent alerts, lifecycle, snapshot guard, heartbeat and SSE stream"
  ```

### `[D3-05]` Chương 6 (`P6.6`) — Frontend Auth Context, Login & Protected Routes
- **Phụ trách:** `MEMBER_02`
- **File tạo/sửa:**
  - `frontend/src/services/api.js`, `frontend/src/context/AuthContext.jsx`
  - `frontend/src/components/ProtectedRoute.jsx`, `frontend/src/pages/LoginPage.jsx`
- **Checklist công việc:**
  - [ ] Cấu hình Axios interceptor tự gắn Bearer JWT và tự gọi `/auth/refresh` khi hết hạn `401`.
  - [ ] Trang Đăng nhập Night-mode, hiển thị lỗi rõ ràng, tự điều hướng `/admin/dashboard` (`ADMIN`) hoặc `/driver/home` (`DRIVER`).
  - [ ] Chặn truy cập chéo vai trò ở `ProtectedRoute`.
- **DoD:** Đăng nhập/đăng xuất trơn tru bằng cả 2 vai trò, reload trang không mất phiên.
- **Git & Commit:**
  ```powershell
  git checkout -b feature/chapter-06-fe-auth
  git add frontend/src/services/api.js frontend/src/context/AuthContext.jsx frontend/src/components/ProtectedRoute.jsx frontend/src/pages/LoginPage.jsx
  git commit -m "feat(chapter-06): implement frontend login, JWT auth context and role-based protected routes"
  ```

### `[D3-06]` Chương 6 (`P6.7`) — Driver Portal Mobile-first Responsive (`MVP-14`)
- **Phụ trách:** `MEMBER_02`
- **File tạo/sửa:**
  - `frontend/src/pages/driver/DriverHomePage.jsx`
  - `frontend/src/pages/driver/DriverSchedulesPage.jsx`
  - `frontend/src/pages/driver/DriverAlertsPage.jsx`
  - `frontend/src/pages/driver/DriverIncidentsPage.jsx`
  - `frontend/src/pages/driver/DriverProfilePage.jsx`
- **Checklist công việc:**
  - [ ] Trang chủ Tài xế: xe được giao, chuyến sắp tới, số thông báo chưa đọc.
  - [ ] Danh sách lịch chạy, lịch sử cảnh báo (xem ảnh snapshot qua token), thông báo (đánh dấu đã đọc), form gửi báo cáo sự cố, cập nhật hồ sơ cá nhân.
  - [ ] Tối ưu thao tác 1 tay (Bottom Nav, nút bấm ≥ 44px) trên màn hình điện thoại `375px`.
- **DoD:** Toàn bộ 5 màn hình Tài xế gọi API thật thành công, không tràn layout trên mobile.
- **Git & Commit:**
  ```powershell
  git checkout -b feature/chapter-06-driver-ui
  git add frontend/src/pages/driver/
  git commit -m "feat(chapter-06): build mobile-first Driver Portal pages and integrate driver APIs"
  ```

---

# NGÀY 4 — 10/12 (6 Commits: `MEMBER_01` = 4 | `MEMBER_02` = 2)
> **Mục tiêu Ngày 4:** Hoàn thiện toàn bộ **Edge AI Core (`MVP-01` → `MVP-06`)** và **Admin Fleet Portal + Quét QR CCCD (`MVP-13`)** — kết nối chạy thông **End-to-End**!

### `[D4-01]` Chương 6 (`P6.5`) — Edge CV Detector, 3s Calibration & Multi-metric Analyzer (`MVP-01`, `MVP-02`)
- **Phụ trách:** `MEMBER_01`
- **File tạo/sửa:**
  - `edge_core/config/settings.py`
  - `edge_core/detection/calibration.py`, `edge_core/detection/head_pose.py`, `edge_core/detection/mediapipe_tracker.py`, `edge_core/detection/analyzer.py`
- **Checklist công việc:**
  - [ ] `EyeCalibration`: lấy mẫu 3.0s tính `EAR_base` và `EAR_thresh = 0.75 * EAR_base`.
  - [ ] `MediaPipeTracker`: trích xuất 468 landmarks → EAR, MAR, Head Pose (Pitch/Yaw qua `cv2.solvePnP`), PERCLOS trượt 300 frames.
  - [ ] `DrowsinessAnalyzer` (Rule-based thuần, không SVM): phân loại 4 trạng thái `AWAKE`, `DISTRACTED` (Pitch < -20° ≥ 2s / |Yaw| > 25° ≥ 2.5s), `FATIGUED` (PERCLOS ≥ 0.15 hoặc ngáp liên tục), `DROWSY` (nhắm mắt ≥ 1.5s hoặc PERCLOS ≥ 0.25).
- **DoD:** Chạy ≥ 25 FPS, không phụ thuộc DB hay UI trong `edge_core/detection/`.
- **Git & Commit:**
  ```powershell
  git checkout -b feature/chapter-06-edge-cv
  git add edge_core/config/ edge_core/detection/
  git commit -m "feat(chapter-06): implement Edge CV detector, 3s eye calibration and multi-metric drowsiness analyzer"
  ```

### `[D4-02]` Chương 6 (`P6.5`) — Non-blocking Audio Engine, Async Rest Stop & Edge Fail-Safe (`MVP-03`, `MVP-04`, `MVP-05`)
- **Phụ trách:** `MEMBER_01`
- **File tạo/sửa:**
  - `edge_core/alerts/voice_engine.py`, `edge_core/alerts/rest_stop_service.py`, `edge_core/alerts/snapshot.py`
- **Checklist công việc:**
  - [ ] Nâng cấp `AsyncAudioEngine` dùng `queue.Queue` + worker thread phát còi (`pygame`) và giọng tiếng Việt (`pyttsx3`/cached audio) không block camera (`< 500ms`).
  - [ ] `RestStopService`: tra cứu trạm dừng nghỉ gần nhất (OpenStreetMap Nominatim chạy nền + cache tọa độ 10 phút + fallback danh sách trạm mẫu khi offline).
  - [ ] Fail-safe: cảnh báo mất mặt > 3s và thiếu sáng ($V_{mean} < 30$).
- **DoD:** Kích hoạt còi & giọng nói không làm tụt FPS camera.
- **Git & Commit:**
  ```powershell
  git checkout -b feature/chapter-06-edge-alert
  git add edge_core/alerts/
  git commit -m "feat(chapter-06): implement non-blocking audio engine, async rest-stop cache and edge fail-safe"
  ```

### `[D4-03]` Chương 6 (`P6.5`) — SQLite Offline Outbox, REST Sync Client, Heartbeat & Edge Runner (`MVP-06`)
- **Phụ trách:** `MEMBER_01`
- **File tạo/sửa:**
  - `edge_core/sync/offline_outbox.py`, `edge_core/sync/api_client.py`, `edge_core/hud/renderer.py`, `edge_core/main.py`
  - `docs/ai-evidence/06-code-generation/EVIDENCE_06_CODE_GENERATION.md`
- **Checklist công việc:**
  - [ ] `OfflineOutbox` (SQLite cục bộ): lưu bền vững sự kiện khi mất mạng (`PENDING` / `DEAD_LETTER`), `event_id` UUID, tự flush mỗi 15s khi có mạng.
  - [ ] `EdgeApiClient`: gửi alert + snapshot multipart và heartbeat mỗi 20s bằng `X-Device-Key` (tuyệt đối không import DB).
  - [ ] `edge_core/main.py` gọn nhẹ (< 250 dòng), phím `1` tạm dừng, `2` chạy lại/hiệu chuẩn, `q` thoát + HUD Night-mode.
  - [ ] Lưu minh chứng AI sinh code `EVIDENCE_06_CODE_GENERATION.md`.
- **DoD:** Tắt Backend → Edge vẫn hú còi & lưu SQLite → Bật Backend → Tự đẩy sự kiện lên không trùng.
- **Git & Commit:**
  ```powershell
  git checkout -b feature/chapter-06-edge-sync
  git add edge_core/sync/ edge_core/hud/ edge_core/main.py docs/ai-evidence/06-code-generation/
  git commit -m "feat(chapter-06): implement SQLite offline outbox, REST sync client, heartbeat and decoupled edge runner"
  ```

### `[D4-04]` Chương 6 (`P6.6`) — Admin Dashboard Live SSE, Alert Lifecycle & Device Health UI (`MVP-13`)
- **Phụ trách:** `MEMBER_01`
- **File tạo/sửa:**
  - `frontend/src/hooks/useAlertStream.js`
  - `frontend/src/pages/admin/DashboardPage.jsx`, `frontend/src/pages/admin/AlertsPage.jsx`, `frontend/src/pages/admin/DevicesPage.jsx`
- **Checklist công việc:**
  - [ ] Hook `useAlertStream` kết nối SSE `/api/v1/events/stream`, bật Toast cảnh báo khẩn cấp + ảnh snapshot + âm báo tức thì.
  - [ ] `AlertsPage`: lọc theo trạng thái (`NEW/ACKNOWLEDGED/RESOLVED/FALSE_ALARM`), modal xem ảnh vi phạm, nút 1 chạm chuyển trạng thái kèm ghi chú.
  - [ ] `DevicesPage`: hiển thị danh sách camera với badge 3 mức sức khỏe (`ONLINE_HEALTHY` xanh, `ONLINE_DEGRADED` vàng, `OFFLINE` đỏ) + FPS + Outbox pending.
- **DoD:** Chạy `edge_core/main.py` nhắm mắt 1.5s → Web Admin hiện Toast + ảnh vi phạm trong < 2 giây.
- **Git & Commit:**
  ```powershell
  git checkout -b feature/chapter-06-admin-live
  git add frontend/src/hooks/useAlertStream.js frontend/src/pages/admin/DashboardPage.jsx frontend/src/pages/admin/AlertsPage.jsx frontend/src/pages/admin/DevicesPage.jsx
  git commit -m "feat(chapter-06): build Admin live SSE dashboard, alert lifecycle actions and camera health monitor"
  ```

### `[D4-05]` Chương 6 (`P6.6`) — Admin Drivers Page + Quét QR CCCD trên trình duyệt (`MVP-13`)
- **Phụ trách:** `MEMBER_02`
- **File tạo/sửa:**
  - `frontend/src/components/QrCccdScannerModal.jsx`
  - `frontend/src/pages/admin/DriversPage.jsx`
- **Checklist công việc:**
  - [ ] Tích hợp `html5-qrcode` mở camera trình duyệt quét mã QR CCCD → gọi `POST /api/v1/drivers/parse-cccd-qr` → tự động điền Họ tên, CCCD, Địa chỉ, gợi ý username vào form tạo tài xế.
  - [ ] Bổ sung chế độ fallback: dán chuỗi QR mẫu hoặc nhập tay khi máy demo không có camera phụ.
  - [ ] Hiển thị danh sách tài xế (CCCD đã che), khóa/mở khóa tài khoản, gửi thông báo nhanh.
- **DoD:** Quét QR CCCD (hoặc dán chuỗi mẫu) tự điền đúng thông tin có dấu và tạo tài khoản tài xế đăng nhập được ngay.
- **Git & Commit:**
  ```powershell
  git checkout -b feature/chapter-06-qr-cccd
  git add frontend/src/components/QrCccdScannerModal.jsx frontend/src/pages/admin/DriversPage.jsx
  git commit -m "feat(chapter-06): build Admin Drivers page with browser QR CCCD scanner and manual fallback"
  ```

### `[D4-06]` Chương 6 (`P6.6`) — Admin Vehicles, Schedules & Incidents Pages (`MVP-13`)
- **Phụ trách:** `MEMBER_02`
- **File tạo/sửa:**
  - `frontend/src/pages/admin/VehiclesPage.jsx`
  - `frontend/src/pages/admin/SchedulesPage.jsx`
  - `frontend/src/pages/admin/IncidentsPage.jsx`
  - `docs/ai-evidence/07-debugging/EVIDENCE_07_DEBUGGING.md`
- **Checklist công việc:**
  - [ ] `VehiclesPage`: CRUD phương tiện, gán tài xế mặc định.
  - [ ] `SchedulesPage`: tạo/sửa/hủy lịch chạy, hiển thị rõ cảnh báo khi Backend trả `409` trùng ca xe/tài xế.
  - [ ] `IncidentsPage`: xem danh sách sự cố từ tài xế, nhập phản hồi và đổi trạng thái Đã xử lý.
  - [ ] Ghi lại minh chứng debug lỗi thực tế gặp phải (`EVIDENCE_07_DEBUGGING.md`).
- **DoD:** Toàn bộ luồng CRUD quản trị đội xe chạy thông suốt với Backend thật.
- **Git & Commit:**
  ```powershell
  git checkout -b feature/chapter-06-admin-ops
  git add frontend/src/pages/admin/VehiclesPage.jsx frontend/src/pages/admin/SchedulesPage.jsx frontend/src/pages/admin/IncidentsPage.jsx docs/ai-evidence/07-debugging/
  git commit -m "feat(chapter-06): build Admin Vehicles, Schedules and Incidents management pages"
  ```

---

# NGÀY 5 — 11/12 (5 Commits: `MEMBER_01` = 4 | `MEMBER_02` = 1)
> **Mục tiêu Ngày 5:** Hoàn thành **Chương 7 (AI Code Review & Refactoring)** cho cả 2 thành viên và triển khai bộ **Automated Tests (Chương 8)**.

### `[D5-01]` Chương 7 (`P7.1`) — AI Code Review Backend & Edge Core
- **Phụ trách:** `MEMBER_01`
- **File tạo/sửa:**
  - `chapter-07-refactoring-and-code-review/GUIDELINE.md`
  - `docs/quality/CODE_REVIEW.md`
  - `docs/ai-evidence/08-code-review/EVIDENCE_08_CODE_REVIEW.md`
- **Checklist công việc:**
  - [ ] Rà soát toàn bộ `backend/` và `edge_core/` theo checklist: Code duplication, Long methods, Tight coupling, Error handling, Security (JWT/IDOR/upload path traversal), SQL N+1, PEP 8 & type hints.
  - [ ] Ghi rõ từng phát hiện: Vị trí file/dòng → Mức độ (`Critical/High/Medium/Low`) → Ảnh hưởng → Phương án khắc phục.
- **DoD:** `CODE_REVIEW.md` chứa tối thiểu 6–8 phát hiện thực tế có căn cứ dòng code cụ thể.
- **Git & Commit:**
  ```powershell
  git checkout -b docs/chapter-07-review
  git add chapter-07-refactoring-and-code-review/ docs/quality/CODE_REVIEW.md docs/ai-evidence/08-code-review/
  git commit -m "docs(chapter-07): complete AI-assisted code review for backend and edge core (P7.1)"
  ```

### `[D5-02]` Chương 7 (`P7.2`) — Refactor Backend & Edge Core + Refactoring Log
- **Phụ trách:** `MEMBER_01`
- **File tạo/sửa:**
  - Các file `backend/` & `edge_core/` liên quan phát hiện Review
  - `docs/quality/REFACTORING_LOG.md`
- **Checklist công việc:**
  - [ ] Khắc phục 100% lỗi `Critical` và `High` từ `CODE_REVIEW.md` (không sửa vô cớ code đang chạy tốt).
  - [ ] Ghi rõ Trước / Sau và kết quả kiểm tra lại vào `REFACTORING_LOG.md`.
- **DoD:** Hệ thống chạy ổn định sau refactor, không còn lỗi Critical/High.
- **Git & Commit:**
  ```powershell
  git checkout -b refactor/chapter-07-be-edge
  git add backend/ edge_core/ docs/quality/REFACTORING_LOG.md
  git commit -m "refactor(chapter-07): refactor backend services and edge modules based on code review findings (P7.2)"
  ```

### `[D5-03]` Chương 7 (`P7.2`) — Review & Refactor Frontend React Components
- **Phụ trách:** `MEMBER_02`
- **File tạo/sửa:**
  - `frontend/src/components/` (tách `StatusBadge.jsx`, `DataTable.jsx`, `Modal.jsx`, `EmptyState.jsx`)
  - Cập nhật phần Frontend trong `docs/quality/CODE_REVIEW.md` & `docs/quality/REFACTORING_LOG.md`
- **Checklist công việc:**
  - [ ] Loại bỏ code lặp ở các trang Admin & Driver bằng component dùng chung.
  - [ ] Chuẩn hóa xử lý loading/error state và kiểm tra responsive breakpoints.
  - [ ] Ghi nhận vào `CODE_REVIEW.md` và `REFACTORING_LOG.md`.
- **DoD:** `npm run build` thành công không warning nghiêm trọng, giao diện gọn và đồng nhất.
- **Git & Commit:**
  ```powershell
  git checkout -b refactor/chapter-07-frontend
  git add frontend/ docs/quality/CODE_REVIEW.md docs/quality/REFACTORING_LOG.md
  git commit -m "refactor(chapter-07): refactor shared React components, hooks and responsive UI styles (P7.2)"
  ```

### `[D5-04]` Chương 8 (`P8.2`) — Automated Unit Tests cho Edge CV & Offline Outbox
- **Phụ trách:** `MEMBER_01`
- **File tạo/sửa:**
  - `chapter-08-ai-for-testing/GUIDELINE.md`
  - `tests/unit/test_edge_metrics.py`, `tests/unit/test_edge_analyzer.py`, `tests/unit/test_offline_outbox.py`
- **Checklist công việc:**
  - [ ] Test EAR, MAR, PERCLOS, `EyeCalibration` 3s, ngưỡng phân loại 4 trạng thái `DrowsinessAnalyzer`.
  - [ ] Test `OfflineOutbox`: enqueue, retry, dead-letter sau max retries, chống trùng `event_id`.
- **DoD:** Chạy `pytest tests/unit/ -v` đạt 100% Pass.
- **Git & Commit:**
  ```powershell
  git checkout -b test/chapter-08-unit
  git add chapter-08-ai-for-testing/ tests/unit/
  git commit -m "test(chapter-08): implement automated unit tests for edge CV metrics, analyzer and offline outbox (P8.2)"
  ```

### `[D5-05]` Chương 8 (`P8.2`) — Automated Integration & Security Tests cho Backend API
- **Phụ trách:** `MEMBER_01`
- **File tạo/sửa:**
  - `tests/integration/conftest.py`, `tests/integration/test_auth_rbac_idor.py`, `tests/integration/test_drivers_schedules.py`, `tests/integration/test_alerts_devices.py`
- **Checklist công việc:**
  - [ ] Test đăng nhập, refresh token, khóa tài khoản thu hồi token ngay `401`, chặn `DRIVER` gọi API `ADMIN` (`403`), chặn IDOR xem ảnh/hồ sơ tài xế khác (`403`).
  - [ ] Test parser QR CCCD hợp lệ & không hợp lệ (`422`), test chống trùng lịch chạy (`409`).
  - [ ] Test gửi Alert idempotent (`event_id` trùng không ghi đúp), vòng đời Alert, Device Heartbeat 3 mức sức khỏe.
- **DoD:** Chạy `pytest tests/integration/ -v` đạt 100% Pass trên DB test thật.
- **Git & Commit:**
  ```powershell
  git checkout -b test/chapter-08-integration
  git add tests/integration/
  git commit -m "test(chapter-08): implement backend API integration, RBAC, IDOR and idempotency tests (P8.2)"
  ```

---

# NGÀY 6 — 12/12 (5 Commits: `MEMBER_01` = 3 | `MEMBER_02` = 2)
> **Mục tiêu Ngày 6:** Chốt **QA & Test Report (Chương 8)**, hoàn thiện toàn bộ **Tài liệu kỹ thuật, Deployment Guide, Báo cáo cuối kỳ & Kịch bản Demo (Chương 9)**, và **Release `v1.0.0`** lên `main`.

### `[D6-01]` Chương 8 (`P8.1`, `P8.3`) — Test Plan, Test Cases, Responsive QA & Test Report
- **Phụ trách:** `MEMBER_02`
- **File tạo/sửa:**
  - `docs/testing/TEST_PLAN.md`, `docs/testing/TEST_CASES.md`, `docs/testing/TEST_REPORT.md`
  - `docs/ai-evidence/09-testing/EVIDENCE_09_TESTING.md`
- **Checklist công việc:**
  - [ ] Lập bảng Test Cases phủ đủ `MVP-01` → `MVP-14` (happy path, invalid data, auth/IDOR, offline outbox, responsive mobile 375px & desktop 1440px).
  - [ ] Thực thi thực tế toàn bộ System Test & Responsive Test, ghi Actual Result & Pass/Fail trung thực vào `TEST_REPORT.md`.
  - [ ] Lưu minh chứng AI kiểm thử (`EVIDENCE_09_TESTING.md`).
- **DoD:** Đủ 3 file trong `docs/testing/` có số liệu chạy test thật, không ghi khống.
- **Git & Commit:**
  ```powershell
  git checkout -b test/chapter-08-qa-report
  git add docs/testing/ docs/ai-evidence/09-testing/
  git commit -m "test(chapter-08): complete test plan, test cases, responsive system testing and test report (P8.1-P8.3)"
  ```

### `[D6-02]` Chương 8 (Bugfix) — Sửa lỗi phát hiện từ QA & Xác minh toàn bộ Test Suite
- **Phụ trách:** `MEMBER_01`
- **File tạo/sửa:**
  - Các file sửa lỗi phát sinh + cập nhật kết quả cuối trong `docs/testing/TEST_REPORT.md`
- **Checklist công việc:**
  - [ ] Sửa dứt điểm các bug ghi nhận từ `D6-01`.
  - [ ] Chạy lại toàn bộ `pytest -v` và `npm run build`, dán log thực tế vào `TEST_REPORT.md`.
- **DoD:** 100% Automated Tests Pass, không còn lỗi chặn demo.
- **Git & Commit:**
  ```powershell
  git checkout -b fix/chapter-08-qa-bugs
  git add backend/ edge_core/ frontend/ docs/testing/TEST_REPORT.md
  git commit -m "fix(chapter-08): resolve issues found in system testing and verify full test suite pass"
  ```

### `[D6-03]` Chương 9 (`P9.1`) — Tài liệu Kỹ thuật, Developer Guide & Deployment Guide
- **Phụ trách:** `MEMBER_01`
- **File tạo/sửa:**
  - `chapter-09-ai-for-technical-documentation/GUIDELINE.md`
  - `README.md`
  - `docs/guides/INSTALLATION_GUIDE.md`, `docs/guides/DEVELOPER_GUIDE.md`, `docs/deployment/DEPLOYMENT_GUIDE.md`, `docs/deployment/KNOWN_ISSUES.md`
- **Checklist công việc:**
  - [ ] Viết hướng dẫn cài đặt từng bước từ máy trống (`docker compose up`, `alembic upgrade head`, `seed.py`, `edge_core/main.py`, `frontend`).
  - [ ] Cập nhật `README.md` tổng làm trang chủ giới thiệu đầy đủ 9 chương, kiến trúc, ảnh/link tài liệu và cách chạy.
  - [ ] Liệt kê trung thực `KNOWN_ISSUES.md` và hướng phát triển tiếp theo.
- **DoD:** Người ngoài đọc `README.md` + `INSTALLATION_GUIDE.md` có thể chạy được hệ thống.
- **Git & Commit:**
  ```powershell
  git checkout -b docs/chapter-09-tech-docs
  git add chapter-09-ai-for-technical-documentation/ README.md docs/guides/INSTALLATION_GUIDE.md docs/guides/DEVELOPER_GUIDE.md docs/deployment/
  git commit -m "docs(chapter-09): complete technical documentation, developer guide and Docker deployment guide (P9.1)"
  ```

### `[D6-04]` Chương 9 (`P9.2`) — User Guide, Final Report, Kịch bản Demo & Minh chứng AI Ch.9
- **Phụ trách:** `MEMBER_02`
- **File tạo/sửa:**
  - `docs/guides/USER_GUIDE.md`
  - `docs/report/FINAL_REPORT.md`, `docs/report/DEMO_SCRIPT.md`, `docs/report/DEFENSE_QA.md`
  - `docs/ai-evidence/10-documentation/EVIDENCE_10_DOCUMENTATION.md`
- **Checklist công việc:**
  - [ ] Viết `USER_GUIDE.md` hướng dẫn sử dụng chi tiết cho Quản lý (`ADMIN`) và Tài xế (`DRIVER`).
  - [ ] Viết `FINAL_REPORT.md` tổng hợp minh chứng **CLO2 (30%), CLO3 (35%), CLO4 (35%)** và bảng đóng góp thực tế 70/30 của `MEMBER_01` & `MEMBER_02`.
  - [ ] Chuẩn bị kịch bản demo 7 phút (tài khoản demo, chuỗi QR CCCD mẫu, kịch bản nhắm mắt 1.5s + ngắt mạng test Outbox) & bộ câu hỏi phản biện bảo vệ (`DEFENSE_QA.md`).
- **DoD:** Đầy đủ hồ sơ nộp và bảo vệ trước hội đồng/giảng viên.
- **Git & Commit:**
  ```powershell
  git checkout -b docs/chapter-09-final-report
  git add docs/guides/USER_GUIDE.md docs/report/ docs/ai-evidence/10-documentation/
  git commit -m "docs(chapter-09): complete user guide, final project report, demo script and AI evidence (P9.2)"
  ```

### `[D6-05]` Chương 9 (Release) — Kiểm tra End-to-End & Release `v1.0.0` lên `main`
- **Phụ trách:** `MEMBER_01` (cùng `MEMBER_02` duyệt)
- **File tạo/sửa:**
  - `docs/PROJECT_STATUS.md`, `docs/team/PROGRESS_TRACKING.md`
- **Checklist công việc:**
  - [ ] Chạy thử trọn vẹn kịch bản demo 7 phút trên máy sạch.
  - [ ] Đánh dấu `DONE` toàn bộ 34 task trong `PROGRESS_TRACKING.md` và cập nhật `PROJECT_STATUS.md`.
  - [ ] Merge `develop` → `main` và gắn tag `v1.0.0`.
- **DoD:** Nhánh `main` sạch, chạy được ngay, lịch sử commit rõ ràng từng chương cho cả 2 thành viên.
- **Git & Commit:**
  ```powershell
  git checkout develop
  git add docs/PROJECT_STATUS.md docs/team/PROGRESS_TRACKING.md
  git commit -m "chore(chapter-09): finalize SleepAlert v1.0.0 release and project status for defense"
  git checkout main && git merge develop && git tag v1.0.0 && git push origin main --tags
  ```

---

## TỔNG HỢP NHANH THEO TỪNG THÀNH VIÊN

### Danh sách của `MEMBER_01` (24 tasks — 70.6%)
- **07/12 (5):** `D1-01` (Audit), `D1-02` (Update Ch.1), `D1-03` (Update Ch.2), `D1-04` (Update Ch.3), `D1-05` (Update Ch.4)
- **08/12 (4):** `D2-01` (Ch.5 Arch/ADR), `D2-02` (Ch.5 ERD/DB), `D2-03` (Ch.5 API/Security), `D2-05` (Ch.6 Init Backend)
- **09/12 (4):** `D3-01` (Ch.6 Auth/RBAC), `D3-02` (Ch.6 Drivers/QR Parser), `D3-03` (Ch.6 Fleet/Schedules), `D3-04` (Ch.6 Alerts/SSE/Heartbeat)
- **10/12 (4):** `D4-01` (Ch.6 Edge CV), `D4-02` (Ch.6 Edge Audio/Fail-safe), `D4-03` (Ch.6 Edge Outbox/Runner), `D4-04` (Ch.6 Admin Live SSE UI)
- **11/12 (4):** `D5-01` (Ch.7 Review BE/Edge), `D5-02` (Ch.7 Refactor BE/Edge), `D5-04` (Ch.8 Unit Tests), `D5-05` (Ch.8 Integration Tests)
- **12/12 (3):** `D6-02` (Ch.8 Fix QA Bugs), `D6-03` (Ch.9 Tech/Deploy Docs), `D6-05` (Ch.9 Release v1.0.0)

### Danh sách của `MEMBER_02` (10 tasks — 29.4%)
- **07/12 (1):** `D1-06` (Ch.4 Sync `docs/design/` & AI Evidence) *(đã có commit gốc Ch.1–4 trên repo)*
- **08/12 (2):** `D2-04` (Ch.5 UML Diagrams), `D2-06` (Ch.6 Init Frontend React)
- **09/12 (2):** `D3-05` (Ch.6 FE Auth/Login), `D3-06` (Ch.6 Driver Portal Mobile-first)
- **10/12 (2):** `D4-05` (Ch.6 Admin Drivers + QR CCCD Scanner), `D4-06` (Ch.6 Admin Vehicles/Schedules/Incidents)
- **11/12 (1):** `D5-03` (Ch.7 Refactor Frontend Components)
- **12/12 (2):** `D6-01` (Ch.8 Test Plan/Cases/Responsive QA/Report), `D6-04` (Ch.9 User Guide/Final Report/Demo Script)
