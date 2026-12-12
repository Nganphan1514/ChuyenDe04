# BẢNG THEO DÕI TIẾN ĐỘ (PROGRESS TRACKING) — SLEEPALERT (07/12 – 12/12)

> **Cập nhật lần cuối:** 2026-12-13 (`v1.0.1` Defense Remediation)  
> **Thành viên:** `MEMBER_01` = **Phan Thị Thanh Ngân** (`23IT179` – `23JIT`, 70%) | `MEMBER_02` = **Võ Xuân Ngọc** (`23IT180` – `23JIT`, 30%)
>
> > [!NOTE]
> > **Minh bạch tiến độ thực hiện so với lịch kế hoạch:** Nhóm tách rõ 2 cột `Ngày theo kế hoạch` (6-day Sprint Plan trong `TEAM_ASSIGNMENT.md`) và `Ngày commit thực tế` (đối chiếu trực tiếp `git log`). Nhóm đã đẩy trước phần lõi Backend/Edge/Docs theo kế hoạch sprint vào chiều **07/12**, hoàn thiện phần Frontend nghiệp vụ vào **11/12**, và chốt Refactor Frontend, QA System Testing, CI & Release `v1.0.0` vào **12/12** (tiếp tục khắc phục hậu kiểm `v1.0.1` ngày **13/12**).

| Mã | Ngày theo kế hoạch | Ngày commit thực tế | Chương | Hạng mục công việc | Phụ trách | Trạng thái | Commit / PR đối chiếu |
| :---: | :---: | :---: | :---: | :--- | :---: | :---: | :--- |
| **D1-01** | 07/12 | 07/12 | Phase 0 | Audit `DACN1` & Setup kế hoạch nhóm | `MEMBER_01` | **DONE** | `f899540` |
| **D1-02** | 07/12 | 07/12 | Ch.1 | Update Chương 1 Project Brief & Product Discovery | `MEMBER_01` | **DONE** | `39f14a3` |
| **D1-03** | 07/12 | 07/12 | Ch.2 | Update Chương 2 Project Context & Locked Decisions | `MEMBER_01` | **DONE** | `96f44c0` |
| **D1-04** | 07/12 | 07/12 | Ch.3 | Update Chương 3 PRD, User Stories, Acceptance Criteria | `MEMBER_01` | **DONE** | `f26bb48` |
| **D1-05** | 07/12 | 07/12 | Ch.4 | Update Chương 4 User Flows, Wireframes & Prototype | `MEMBER_01` | **DONE** | `4055447` |
| **D1-06** | 07/12 | 07/12 | Ch.4 | Sync Design Docs (`docs/design/`) | `MEMBER_02` | **DONE** | `68d223a` (PR #15) |
| **D2-01** | 08/12 | 07/12 | Ch.5 | Architecture Overview, ADRs & Design Patterns | `MEMBER_01` | **DONE** | `9275211` |
| **D2-02** | 08/12 | 07/12 | Ch.5 | Normalized ERD & PostgreSQL Database Schema | `MEMBER_01` | **DONE** | `212e552` |
| **D2-03** | 08/12 | 07/12 | Ch.5 | REST API Specification, JWT Auth & Security Design | `MEMBER_01` | **DONE** | `fcc1a57` |
| **D2-04** | 08/12 | 07/12 | Ch.5 | UML Diagrams (Use Case, Sequence, Activity, Class) | `MEMBER_02` | **DONE** | `82a9fee` (PR #26) |
| **D2-05** | 08/12 | 07/12 | Ch.6 | Init FastAPI Backend + SQLAlchemy + Alembic + Docker | `MEMBER_01` | **DONE** | `63ad9f6` |
| **D2-06** | 08/12 | 07/12 | Ch.6 | Init React Vite Tailwind Frontend + Layouts | `MEMBER_02` | **DONE** | `d0e84e2` (PR #25) |
| **D3-01** | 09/12 | 07/12 | Ch.6 | JWT Auth, Fail-closed Revocation, RBAC & IDOR | `MEMBER_01` | **DONE** | `70343e7` (PR #11) |
| **D3-02** | 09/12 | 07/12 | Ch.6 | Drivers CRUD API + Vietnamese QR CCCD Parser | `MEMBER_01` | **DONE** | `a73e90f` (PR #12) |
| **D3-03** | 09/12 | 07/12 | Ch.6 | Vehicles, Conflict-free Schedules, Incidents, Notifications | `MEMBER_01` | **DONE** | `5ab811b` (PR #13) |
| **D3-04** | 09/12 | 07/12 | Ch.6 | Alerts Lifecycle, Snapshot Guard, Heartbeat & SSE | `MEMBER_01` | **DONE** | `13776a5` (PR #14) |
| **D3-05** | 09/12 | 11/12 | Ch.6 | Frontend Login, AuthContext & Protected Routes | `MEMBER_02` | **DONE** | `b068e09` (PR #28) |
| **D3-06** | 09/12 | 11/12 | Ch.6 | Driver Portal Mobile-first Responsive | `MEMBER_02` | **DONE** | `49fc222` (PR #28) |
| **D4-01** | 10/12 | 07/12 | Ch.6 | Edge CV Detector, 3s Calibration & 4-State Analyzer | `MEMBER_01` | **DONE** | `6dc7523` |
| **D4-02** | 10/12 | 07/12 | Ch.6 | Edge Non-blocking Audio, Rest Stop & Fail-safe | `MEMBER_01` | **DONE** | `b18ec93` |
| **D4-03** | 10/12 | 07/12 | Ch.6 | Edge SQLite Outbox, REST Sync & Decoupled Runner | `MEMBER_01` | **DONE** | `e5fb8a1` |
| **D4-04** | 10/12 | 07/12 | Ch.6 | Admin Live SSE Dashboard, Alerts & Devices UI | `MEMBER_01` | **DONE** | `c29f143` |
| **D4-05** | 10/12 | 11/12 | Ch.6 | Admin Drivers Page + Browser QR CCCD Scanner | `MEMBER_02` | **DONE** | `dd26fd4` (PR #30) |
| **D4-06** | 10/12 | 11/12 | Ch.6 | Admin Vehicles, Schedules & Incidents Pages | `MEMBER_02` | **DONE** | `bf9e927` (PR #30) |
| **D5-01** | 11/12 | 07/12 | Ch.7 | AI Code Review Backend & Edge (`CR-01..CR-07`) | `MEMBER_01` | **DONE** | `95cf361` (PR #20) |
| **D5-02** | 11/12 | 07/12 | Ch.7 | Refactor Backend & Edge + Refactoring Log | `MEMBER_01` | **DONE** | `506732f` |
| **D5-03** | 11/12 | 12/12 | Ch.7 | Refactor Shared React Components & Hooks | `MEMBER_02` | **DONE** | `0211302` (PR #31) |
| **D5-04** | 11/12 | 07/12 | Ch.8 | Unit Tests Edge CV & Offline Outbox | `MEMBER_01` | **DONE** | `e2eabee` (PR #21) |
| **D5-05** | 11/12 | 07/12 | Ch.8 | Integration, RBAC, IDOR & Idempotency Tests | `MEMBER_01` | **DONE** | `8cc7711` (PR #22) |
| **D6-01** | 12/12 | 12/12 | Ch.8 | Test Plan, Test Cases, Responsive QA & Report | `MEMBER_02` | **DONE** | `d7eadb0` (PR #32) |
| **D6-02** | 12/12 | 07/12 | Ch.8 | Fix QA Bugs & Full Pytest Verification | `MEMBER_01` | **DONE** | `cc0f097` (PR #23) |
| **D6-03** | 12/12 | 07/12 | Ch.9 | README, Developer & Docker Deployment Guide | `MEMBER_01` | **DONE** | `7cbce9a` (PR #24) |
| **D6-04** | 12/12 | 12/12 | Ch.9 | User Guide, Final Report, Demo Script & AI Evidence | `MEMBER_02` | **DONE** | `52ae1c1` (PR #32) |
| **D6-05** | 12/12 | 12/12 | Ch.9 | Defense Polish (SSE fix, Rate-Limit, gTTS, Devices/Notifications UI, Sessions API, AI Benchmark, Vitest, Docker Full-stack, CI, Final Report `v1.0.0`) | `MEMBER_01` & `MEMBER_02` | **DONE** | `cda5afc`, `63c437d`, `618d48e` |
