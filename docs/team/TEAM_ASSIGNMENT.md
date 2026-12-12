# BẢNG PHÂN CÔNG CHI TIẾT & LỊCH COMMIT 6 NGÀY (07/12 – 12/12)

> **Dự án:** SleepAlert — Tái xây dựng từ `DACN1` theo chuẩn **Chuyên đề 4 (CS2028)**  
> **Tỷ lệ phân công:** `MEMBER_01` (**Phan Thị Thanh Ngân** — `23IT179` – `23JIT` — Tech Lead / Backend + Edge + Core Logic): **70%** (**24 commits**) | `MEMBER_02` (**Võ Xuân Ngọc** — `23IT180` – `23JIT` — Frontend + UML + QA + Docs): **30%** (**10 commits**)  
> **KPI Commit:** Tổng **34 commits** trong **6 ngày (07/12 → 12/12)** — đảm bảo **mỗi ngày tối thiểu 5–6 commits**, **mọi chương từ Chương 1 đến Chương 9 cả 2 thành viên đều có đóng góp & commit** *(riêng Chương 1–4 `MEMBER_02` đã có commit nền trên repo nên `MEMBER_01` phụ trách các commit `update chương 1..4`)*.

---

## 1. Tổng hợp Phân bổ Commit theo Ngày & Chương

| Ngày | Trọng tâm Chương | `MEMBER_01` (70%) | `MEMBER_02` (30%) | Tổng Commit/Ngày |
| :--- | :--- | :---: | :---: | :---: |
| **07/12** | Phase 0 + **Update Chương 1, 2, 3, 4** | 5 commits | 1 commit | **6 commits** |
| **08/12** | **Chương 5** (Architecture, UML, DB, API) + Mở đầu **Chương 6** | 4 commits | 2 commits | **6 commits** |
| **09/12** | **Chương 6** (Backend Auth, Fleet, Alerts/SSE + Frontend Core) | 4 commits | 2 commits | **6 commits** |
| **10/12** | **Chương 6** (Edge AI CV, Audio, Outbox + Admin SSE & QR CCCD) | 4 commits | 2 commits | **6 commits** |
| **11/12** | **Chương 7** (Code Review & Refactor) + **Chương 8** (Testing) | 4 commits | 1 commit | **5 commits** |
| **12/12** | **Chương 8** (Fix & Report) + **Chương 9** (Docs, Deploy & Release) | 3 commits | 2 commits | **5 commits** |
| **TỔNG** | **Phase 0 + Chương 1 → Chương 9** | **24 commits (70.6%)** | **10 commits (29.4%)** | **34 commits** |

---

## 2. Lịch Phân công Chi tiết Từng Ngày & Nội dung Commit Chuẩn

### NGÀY 1 — 07/12: Phase 0 + Update Chương 1, 2, 3, 4 (`6 commits`: `MEMBER_01` 5 | `MEMBER_02` 1)
> *Ghi chú: `MEMBER_02` đã có commit khởi tạo Chương 1–4 trên repo; hôm nay `MEMBER_01` thực hiện toàn bộ phần `update chương 1..4` theo phạm vi MVP đã chốt để cả 2 đều có dấu ấn commit ở 4 chương đầu.*

| Mã | Phụ trách | Chương | Chi tiết công việc & File đầu ra | Nhánh Git | Nội dung Commit Message chuẩn |
| :-: | :---: | :--- | :--- | :--- | :--- |
| **D1-01** | `MEMBER_01` | Phase 0 | Kiểm toán `DACN1` (`OLD_PROJECT_AUDIT.md`), thiết lập `PROJECT_STATUS.md`, `docs/team/*` (phân công 70/30 & workflow). | `docs/phase-00-audit` | `docs(phase-00): audit old DACN1 project and setup team assignment plan` |
| **D1-02** | `MEMBER_01` | **Chương 1** (`P1.1`) | Cập nhật `chapter-01-ai-in-software-engineering/docs/project-brief.md`, `docs/analysis/PRODUCT_DISCOVERY.md` & `docs/ai-evidence/01-product-discovery/` theo phạm vi MVP mới (bỏ Face 128D, Web Responsive, giữ QR CCCD, 2 vai trò). | `docs/chapter-01-update` | `docs(chapter-01): update chương 1 project-brief and product discovery for SleepAlert MVP (P1.1)` |
| **D1-03** | `MEMBER_01` | **Chương 2** (`P2.1`) | Cập nhật `chapter-02-prompt-engineering/docs/project-context.md` khóa ranh giới kiến trúc (FastAPI + PostgreSQL + React + Edge REST-only, Rule-based EAR/MAR/PERCLOS/HeadPose, QR CCCD). | `docs/chapter-02-update` | `docs(chapter-02): update chương 2 project-context with locked MVP decisions and constraints (P2.1)` |
| **D1-04** | `MEMBER_01` | **Chương 3** (`P3.1`–`P3.3`) | Cập nhật `chapter-03-ai-for-requirements-product-analysis/docs/product-requirements.md`, `feature-specification.md` & tạo bộ `docs/requirements/` (`PRD.md`, `USER_STORIES.md`, `ACCEPTANCE_CRITERIA.md`, `BUSINESS_RULES.md`, `USE_CASES.md`, `NON_FUNCTIONAL_REQUIREMENTS.md`) + `docs/ai-evidence/02-requirement-analysis/`. | `docs/chapter-03-update` | `docs(chapter-03): update chương 3 PRD, user stories, acceptance criteria and feature spec (P3.1-P3.3)` |
| **D1-05** | `MEMBER_01` | **Chương 4** (`P4.1`–`P4.4`) | Cập nhật `chapter-04-ai-for-product-design/` (`user-flows.md`, `wireframes.md`, `product-design.md`, `design-review.md`, `prototype/index.html`) bỏ luồng Face 128D/Mobile App riêng, bổ sung luồng **Quét QR CCCD** & **Web Driver Responsive**. | `feat/chapter-04-update` | `feat(chapter-04): update chương 4 user flows, wireframes and prototype for Web Responsive & QR CCCD (P4.1-P4.4)` |
| **D1-06** | `MEMBER_02` | **Chương 4** *(Review)* | Đồng bộ `docs/design/` (`SITEMAP.md`, `DESIGN_SYSTEM.md`, `WIREFRAME.md`, `USER_FLOW.md`) + hoàn thiện minh chứng `docs/ai-evidence/03-ui-ux-design/` và rà soát đối chiếu Gate Chương 4. | `docs/chapter-04-sync` | `docs(chapter-04): update chương 4 sitemap, design system tokens and UI/UX AI evidence` |

---

### NGÀY 2 — 08/12: Hoàn thiện Chương 5 (Kiến trúc, UML, DB, API) & Khởi tạo Chương 6 (`6 commits`: `MEMBER_01` 4 | `MEMBER_02` 2)

| Mã | Phụ trách | Chương | Chi tiết công việc & File đầu ra | Nhánh Git | Nội dung Commit Message chuẩn |
| :-: | :---: | :--- | :--- | :--- | :--- |
| **D2-01** | `MEMBER_01` | **Chương 5** (`P5.1`) | Tạo `chapter-05-ai-for-software-architecture-design/GUIDELINE.md`, prompts `P5.1`–`P5.4`, viết `docs/architecture/ARCHITECTURE_OVERVIEW.md` & `ADR.md` (Modular Monolith, Edge REST-only, SQLite Outbox, JWT Fail-closed) + `docs/ai-evidence/04-architecture/`. | `docs/chapter-05-arch` | `docs(chapter-05): create software architecture overview, ADRs and design patterns (P5.1)` |
| **D2-02** | `MEMBER_01` | **Chương 5** (`P5.3`) | Thiết kế **ERD & Database Schema** chuẩn hóa (~10 bảng tiếng Anh: `users`, `drivers`, `vehicles`, `schedules`, `driving_sessions`, `alert_events`, `camera_devices`, `incidents`, `notifications`, `audit_logs`) tại `docs/architecture/DATABASE_DESIGN.md`. | `docs/chapter-05-db` | `docs(chapter-05): design normalized ERD and PostgreSQL database schema (P5.3)` |
| **D2-03** | `MEMBER_01` | **Chương 5** (`P5.4`) | Đặc tả **REST API Specification** (`/api/v1/*`) & **Security Design** (JWT Access/Refresh, RBAC 2 vai trò, IDOR guard, `X-Device-Key`) tại `docs/architecture/API_SPECIFICATION.md`, `SECURITY_DESIGN.md` + `docs/ai-evidence/05-database-api/`. | `docs/chapter-05-api` | `docs(chapter-05): define REST API specification, JWT auth and security design (P5.4)` |
| **D2-04** | `MEMBER_02` | **Chương 5** (`P5.2`) | Vẽ đầy đủ **UML Diagrams** (Use Case, Sequence luồng Edge→Outbox→API→SSE, Sequence QR CCCD, Activity, Class Diagram) tại `docs/architecture/UML_DIAGRAMS.md`. | `docs/chapter-05-uml` | `docs(chapter-05): add UML use case, sequence, activity and class diagrams (P5.2)` |
| **D2-05** | `MEMBER_01` | **Chương 6** (`P6.1`) | Khởi tạo Backend mới (`backend/` FastAPI + SQLAlchemy 2.0 + Alembic + `docker-compose.yml` PostgreSQL + `.env.example` + logging/error handling) và `chapter-06-ai-for-coding/GUIDELINE.md`. | `feature/chapter-06-init-be` | `feat(chapter-06): initialize FastAPI backend, SQLAlchemy models, Alembic and Docker PostgreSQL` |
| **D2-06** | `MEMBER_02` | **Chương 6** (`P6.1`) | Khởi tạo Frontend SPA (`frontend/` React 18 + Vite + Tailwind CSS), cấu hình Design Tokens Night-mode (`#090D16`), router và layout khung Admin/Driver Responsive. | `feature/chapter-06-init-fe` | `feat(chapter-06): initialize React Vite Tailwind frontend with responsive Admin and Driver layouts` |

---

### NGÀY 3 — 09/12: Chương 6 — Core Backend APIs & Frontend Auth/Driver Portal (`6 commits`: `MEMBER_01` 4 | `MEMBER_02` 2)

| Mã | Phụ trách | Chương | Chi tiết công việc & File đầu ra | Nhánh Git | Nội dung Commit Message chuẩn |
| :-: | :---: | :--- | :--- | :--- | :--- |
| **D3-01** | `MEMBER_01` | **Chương 6** (`P6.2`) | Triển khai `MVP-07`: Auth service (`bcrypt`, JWT Access/Refresh, fail-closed `token_version`), RBAC 2 vai trò (`ADMIN`, `DRIVER`), chống IDOR, `X-Device-Key` middleware + seed tài khoản mẫu. | `feature/chapter-06-auth` | `feat(chapter-06): implement JWT auth, fail-closed token revocation, 2-role RBAC and IDOR guard` |
| **D3-02** | `MEMBER_01` | **Chương 6** (`P6.3`) | Triển khai `MVP-08`: API CRUD Tài xế (có parser dữ liệu chuỗi QR CCCD Việt Nam `CCCD|CMND|HoTen|NgaySinh|GioiTinh|DiaChi|NgayCap` & che CCCD khi hiển thị) + tạo tài khoản tự động. | `feature/chapter-06-drivers` | `feat(chapter-06): implement drivers CRUD API with Vietnamese QR CCCD parser and data masking` |
| **D3-03** | `MEMBER_01` | **Chương 6** (`P6.3`) | Triển khai `MVP-09`, `MVP-12`: API CRUD Phương tiện, Lịch chạy (**chống trùng ca xe & tài xế** trong transaction), Báo cáo sự cố & Thông báo quản lý → tài xế. | `feature/chapter-06-fleet` | `feat(chapter-06): implement vehicles, conflict-free schedules, incidents and notifications APIs` |
| **D3-04** | `MEMBER_01` | **Chương 6** (`P6.4`) | Triển khai `MVP-10`, `MVP-11`: API tiếp nhận cảnh báo idempotent (`event_id`), lưu & phục vụ ảnh snapshot có kiểm tra quyền, Vòng đời cảnh báo (`NEW→ACKNOWLEDGED→RESOLVED/FALSE_ALARM`) + **SSE Realtime** + **Device Heartbeat** (3 mức sức khỏe). | `feature/chapter-06-alerts` | `feat(chapter-06): implement idempotent alerts, lifecycle, snapshot guard, heartbeat and SSE stream` |
| **D3-05** | `MEMBER_02` | **Chương 6** (`P6.6`) | Xây dựng Frontend Auth Context (lưu JWT + auto refresh), trang Đăng nhập, Protected Routes theo vai trò (`ADMIN` / `DRIVER`) và Axios API client. | `feature/chapter-06-fe-auth` | `feat(chapter-06): implement frontend login, JWT auth context and role-based protected routes` |
| **D3-06** | `MEMBER_02` | **Chương 6** (`P6.7`) | Xây dựng **Driver Portal Mobile-first** (`MVP-14`): xem lịch chạy, lịch sử cảnh báo kèm ảnh snapshot, thông báo, gửi báo cáo sự cố và hồ sơ cá nhân. | `feature/chapter-06-driver-ui` | `feat(chapter-06): build mobile-first Driver Portal pages and integrate driver APIs` |

---

### NGÀY 4 — 10/12: Chương 6 — Edge AI Vision Pipeline & Admin Fleet Portal + QR CCCD (`6 commits`: `MEMBER_01` 4 | `MEMBER_02` 2)

| Mã | Phụ trách | Chương | Chi tiết công việc & File đầu ra | Nhánh Git | Nội dung Commit Message chuẩn |
| :-: | :---: | :--- | :--- | :--- | :--- |
| **D4-01** | `MEMBER_01` | **Chương 6** (`P6.5`) | Triển khai `MVP-01`, `MVP-02`: Module `edge_core/detection/` — MediaPipe Face Mesh, `EyeCalibration` 3s, tính `EAR`, `MAR`, `PERCLOS` (300 frames), `Head Pose` (Pitch/Yaw) và bộ đánh giá 4 trạng thái Rule-based (`AWAKE/DISTRACTED/FATIGUED/DROWSY`). | `feature/chapter-06-edge-cv` | `feat(chapter-06): implement Edge CV detector, 3s eye calibration and multi-metric drowsiness analyzer` |
| **D4-02** | `MEMBER_01` | **Chương 6** (`P6.5`) | Triển khai `MVP-03`, `MVP-04`, `MVP-05`: Non-blocking Audio Queue (`pygame`/`pyttsx3` còi + giọng Việt `< 500ms`), Async Rest Stop Recommender (cache tọa độ), Fail-safe mất mặt > 3s & thiếu sáng ($V_{mean} < 30$). | `feature/chapter-06-edge-alert` | `feat(chapter-06): implement non-blocking audio engine, async rest-stop cache and edge fail-safe` |
| **D4-03** | `MEMBER_01` | **Chương 6** (`P6.5`) | Triển khai `MVP-06`: `edge_core/sync/` — Snapshot capture, **SQLite Offline Outbox** (retry, dead-letter, idempotent `event_id`), REST Sync Client + Device Heartbeat 20s + `edge_core/main.py` sạch gọn (tách hoàn toàn khỏi DB) + lưu `docs/ai-evidence/06-code-generation/`. | `feature/chapter-06-edge-sync` | `feat(chapter-06): implement SQLite offline outbox, REST sync client, heartbeat and decoupled edge runner` |
| **D4-04** | `MEMBER_01` | **Chương 6** (`P6.6`) | Tích hợp **Admin Dashboard Live SSE** & **Quản lý Vòng đời Cảnh báo + Trạng thái Thiết bị Camera** trên Frontend (`frontend/src/pages/admin/DashboardPage.jsx`, `AlertsPage.jsx`, `DevicesPage.jsx`). | `feature/chapter-06-admin-live` | `feat(chapter-06): build Admin live SSE dashboard, alert lifecycle actions and camera health monitor` |
| **D4-05** | `MEMBER_02` | **Chương 6** (`P6.6`) | Xây dựng trang **Quản lý Tài xế + Quét QR CCCD trên trình duyệt** (`html5-qrcode` / camera browser + fallback nhập tay) tự điền form tạo tài khoản tài xế (`DriversPage.jsx`). | `feature/chapter-06-qr-cccd` | `feat(chapter-06): build Admin Drivers page with browser QR CCCD scanner and manual fallback` |
| **D4-06** | `MEMBER_02` | **Chương 6** (`P6.6`) | Xây dựng trang **Quản lý Xe, Lập Lịch chạy (hiển thị báo lỗi trùng ca), Xử lý Báo cáo sự cố** (`VehiclesPage.jsx`, `SchedulesPage.jsx`, `IncidentsPage.jsx`) + lưu minh chứng debug `docs/ai-evidence/07-debugging/`. | `feature/chapter-06-admin-ops` | `feat(chapter-06): build Admin Vehicles, Schedules and Incidents management pages` |

---

### NGÀY 5 — 11/12: Chương 7 (Code Review & Refactoring) + Chương 8 (Testing & QA) (`5 commits`: `MEMBER_01` 4 | `MEMBER_02` 1)

| Mã | Phụ trách | Chương | Chi tiết công việc & File đầu ra | Nhánh Git | Nội dung Commit Message chuẩn |
| :-: | :---: | :--- | :--- | :--- | :--- |
| **D5-01** | `MEMBER_01` | **Chương 7** (`P7.1`) | Tạo `chapter-07-refactoring-and-code-review/GUIDELINE.md`, thực hiện **AI Code Review** toàn bộ Backend & Edge Core (bảo mật, SQL queries, độ phức tạp, PEP 8/type hints). Xuất `docs/quality/CODE_REVIEW.md` + `docs/ai-evidence/08-code-review/`. | `docs/chapter-07-review` | `docs(chapter-07): complete AI-assisted code review for backend and edge core (P7.1)` |
| **D5-02** | `MEMBER_01` | **Chương 7** (`P7.2`) | Thực hiện **Refactoring Backend & Edge Core** theo các lỗi Critical/High từ Code Review, ghi nhận trước/sau vào `docs/quality/REFACTORING_LOG.md`. | `refactor/chapter-07-be-edge` | `refactor(chapter-07): refactor backend services and edge modules based on code review findings (P7.2)` |
| **D5-03** | `MEMBER_02` | **Chương 7** (`P7.2`) | Review & **Refactor Frontend React** (tách component dùng chung, gom hook SSE/API, chuẩn hóa responsive & accessibility), cập nhật phần Frontend vào `docs/quality/CODE_REVIEW.md` & `REFACTORING_LOG.md`. | `refactor/chapter-07-frontend` | `refactor(chapter-07): refactor shared React components, hooks and responsive UI styles (P7.2)` |
| **D5-04** | `MEMBER_01` | **Chương 8** (`P8.2`) | Tạo `chapter-08-ai-for-testing/GUIDELINE.md`, viết & chạy **Unit Tests** cho Edge Core (EAR, MAR, PERCLOS, EyeCalibration, DrowsinessAnalyzer, SQLite OfflineOutbox) tại `tests/unit/`. | `test/chapter-08-unit` | `test(chapter-08): implement automated unit tests for edge CV metrics, analyzer and offline outbox (P8.2)` |
| **D5-05** | `MEMBER_01` | **Chương 8** (`P8.2`) | Viết & chạy **Integration & Security Tests** (FastAPI `TestClient` + DB): Auth/JWT revocation, RBAC/IDOR, QR CCCD parser, chống trùng lịch, Alert Lifecycle + idempotency `event_id` tại `tests/integration/`. | `test/chapter-08-integration` | `test(chapter-08): implement backend API integration, RBAC, IDOR and idempotency tests (P8.2)` |

---

### NGÀY 6 — 12/12: Hoàn tất Chương 8 + Chương 9 (Tài liệu Kỹ thuật, Triển khai & Release) (`5 commits`: `MEMBER_01` 3 | `MEMBER_02` 2)

| Mã | Phụ trách | Chương | Chi tiết công việc & File đầu ra | Nhánh Git | Nội dung Commit Message chuẩn |
| :-: | :---: | :--- | :--- | :--- | :--- |
| **D6-01** | `MEMBER_02` | **Chương 8** (`P8.1`, `P8.3`) | Hoàn thiện `docs/testing/TEST_PLAN.md`, `TEST_CASES.md`, chạy **System Testing & Responsive Testing** (Desktop + Mobile viewport), xuất `docs/testing/TEST_REPORT.md` + `docs/ai-evidence/09-testing/`. | `test/chapter-08-qa-report` | `test(chapter-08): complete test plan, test cases, responsive system testing and test report (P8.1-P8.3)` |
| **D6-02** | `MEMBER_01` | **Chương 8** *(Fix)* | Sửa toàn bộ bug phát hiện từ System Testing, chạy lại toàn bộ `pytest -v` đảm bảo 100% Pass và cập nhật kết quả thực tế. | `fix/chapter-08-qa-bugs` | `fix(chapter-08): resolve issues found in system testing and verify full test suite pass` |
| **D6-03** | `MEMBER_01` | **Chương 9** (`P9.1`) | Tạo `chapter-09-ai-for-technical-documentation/GUIDELINE.md`, hoàn thiện `README.md`, **Installation/Configuration/Developer/Deployment Guide (Docker)** và **Known Issues**. | `docs/chapter-09-tech-docs` | `docs(chapter-09): complete technical documentation, developer guide and Docker deployment guide (P9.1)` |
| **D6-04** | `MEMBER_02` | **Chương 9** (`P9.2`) | Hoàn thiện **User Guide** (Admin + Driver), **Final Project Report** (đối chiếu CLO2/CLO3/CLO4 & bảng đóng góp 70/30), **Kịch bản Demo**, tài khoản demo & `docs/ai-evidence/10-documentation/`. | `docs/chapter-09-final-report` | `docs(chapter-09): complete user guide, final project report, demo script and AI evidence (P9.2)` |
| **D6-05** | `MEMBER_01` | **Chương 9** *(Release)* | Kiểm tra chạy End-to-End trên môi trường sạch, cập nhật `docs/PROJECT_STATUS.md` & `docs/team/PROGRESS_TRACKING.md`, merge `develop` → `main` và chốt release `v1.0.0`. | `develop` → `main` | `chore(chapter-09): finalize SleepAlert v1.0.0 release and project status for defense` |
