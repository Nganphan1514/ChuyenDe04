# TRẠNG THÁI DỰ ÁN (PROJECT STATUS) — SLEEPALERT (CHUYÊN ĐỀ 4)

> **Cập nhật lần cuối:** 2026-12-12  
> **Phiên bản:** `v1.0.0` (Ready for Defense)  
> **Repository:** `https://github.com/Nganphan1514/ChuyenDe04`  
> **Học phần:** CS2028 – Chuyên đề 4: AI Product Development (End to End) — GVHD: ThS. Lê Thành Công  
> **Nhóm thực hiện:** Phan Thị Thanh Ngân (`23IT179` – `23JIT`, 70%) & Võ Xuân Ngọc (`23IT180` – `23JIT`, 30%)

---

## 1. Phase Hiện tại
- **Trạng thái:** **HOÀN THÀNH TOÀN BỘ 9 PHASE — SẴN SÀNG BẢO VỆ CUỐI KỲ (`v1.0.0`)**

## 2. Tiến độ các Phase
| Phase | Tên giai đoạn | Trạng thái | Đầu ra chính |
| :---: | :--- | :---: | :--- |
| **0** | Khảo sát dự án cũ (`DACN1`) | **DONE** | `docs/analysis/OLD_PROJECT_AUDIT.md`, `docs/team/TEAM_ASSIGNMENT.md` |
| **1** | Product Discovery (Ch.1) | **DONE** | `docs/analysis/PRODUCT_DISCOVERY.md`, `chapter-01-ai-in-software-engineering/docs/project-brief.md`, `AI-EV-01` |
| **2** | Requirement Engineering (Ch.2–3) | **DONE** | `docs/requirements/` (7 tài liệu đầy đủ), `chapter-02..03/docs/`, `AI-EV-02` |
| **3** | UI/UX Design (Ch.4) | **DONE** | `docs/design/` (User Flow, Sitemap, Wireframe, Design System), `chapter-04.../prototype/index.html`, `AI-EV-03` |
| **4** | System Architecture (Ch.5) | **DONE** | `docs/architecture/` (Overview, ADR, UML, DB Design, API Spec, Security), `AI-EV-04`, `AI-EV-05` |
| **5** | Project Initialization (Ch.6) | **DONE** | FastAPI + Alembic + Docker PostgreSQL + React Vite Tailwind + `.env.example` |
| **6** | AI-Assisted Implementation (Ch.6) | **DONE** | `backend/app/` (10 routers, 10 bảng), `edge_core/` (MediaPipe + Analyzer + gTTS/pyttsx3 + Outbox), `frontend/src/` (Admin 8 trang + Driver 5 trang), `AI-EV-06`, `AI-EV-07` |
| **7** | Refactoring & AI Code Review (Ch.7) | **DONE** | `docs/quality/CODE_REVIEW.md`, `REFACTORING_LOG.md`, sửa `CR-01..CR-07` + SSE thread-safety + rate-limit login, `AI-EV-08` |
| **8** | Testing, Benchmark AI & QA (Ch.8) | **DONE** | `tests/unit/`, `tests/integration/`, `frontend` Vitest, `scripts/benchmark_edge_cv.py`, `docs/testing/` (`TEST_PLAN`, `TEST_CASES`, `TEST_REPORT`, `AI_EVALUATION`), `AI-EV-09` |
| **9** | Documentation, Deployment & Demo (Ch.9) | **DONE** | `README.md`, `FINAL_REPORT.md`, `DEMO_SCRIPT.md`, `DEFENSE_QA.md`, `DEPLOYMENT_GUIDE.md`, Docker full-stack, GitHub Actions CI, `.bat` scripts, `AI-EV-10` |

---

## 3. Các Quyết định đã Khóa & Đáp ứng Đầy đủ
1. **Phạm vi MVP 14 hạng mục (`MVP-01` → `MVP-14`):** Triển khai 100% có kết nối API thật, không dữ liệu mock.
2. **Giao diện Tài xế:** Web Responsive Mobile-first (`375px+`, vùng chạm $\ge 44$ px).
3. **Quét QR CCCD Việt Nam:** Đã tích hợp đầy đủ Backend parser + Frontend `html5-qrcode` + chế độ fallback dán chuỗi/nhập tay.
4. **Phân quyền & Bảo mật:** 2 vai trò (`ADMIN`, `DRIVER`), JWT fail-closed (`token_version`), Anti-IDOR, Login Rate-Limit (429), Change Password, Snapshot Guard (5MB + magic bytes).
5. **Kiến trúc Edge → Cloud:** Edge tách hoàn toàn khỏi PostgreSQL, đồng bộ 100% qua REST + `X-Device-Key` + SQLite WAL Offline Outbox + Heartbeat 20s.
6. **Đối chiếu Đề cương CS2028:** Đã đối chiếu trực tiếp với Rubric Mục 10 (`CLO2 30%`, `CLO3 35%`, `CLO4 35%`).
