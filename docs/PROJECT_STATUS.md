# TRẠNG THÁI DỰ ÁN (PROJECT STATUS) — SLEEPALERT (CHUYÊN ĐỀ 4)

> **Cập nhật lần cuối:** 2026-12-07  
> **Repository:** `https://github.com/Nganphan1514/ChuyenDe04`  
> **Dự án cũ tham chiếu (Read-only):** `D:\PROJECT\DACN1`

---

## 1. Phase Hiện tại
- **Đang thực hiện:** **PHASE 1 – PRODUCT DISCOVERY** (Chờ 2 thành viên rà soát & xác nhận Gate Phase 1 → Phase 2)

## 2. Tiến độ các Phase
| Phase | Tên giai đoạn | Trạng thái | Đầu ra chính |
| :---: | :--- | :---: | :--- |
| **0** | Khảo sát dự án cũ | **DONE** | `docs/analysis/OLD_PROJECT_AUDIT.md` |
| **1** | Product Discovery | **REVIEW** | `docs/analysis/PRODUCT_DISCOVERY.md`, `docs/ai-evidence/01-product-discovery/` |
| **2** | Requirement Engineering | **TODO** | `docs/requirements/` (7 tài liệu bắt buộc) |
| **3** | UI/UX Design | **TODO** | `docs/design/` (User Flow, Sitemap, Wireframe, Design System) |
| **4** | System Architecture | **TODO** | `docs/architecture/` (ADR, UML, ERD, DB Schema, API Spec, Security) |
| **5** | Project Initialization | **TODO** | Khởi tạo khung Backend, Edge, Frontend, `.env.example`, Git |
| **6** | AI-Assisted Implementation | **TODO** | Triển khai từng Feature theo quy trình 10 bước |
| **7** | Refactoring & AI Code Review | **TODO** | `docs/quality/CODE_REVIEW.md`, `REFACTORING_LOG.md` |
| **8** | Testing & QA | **TODO** | `docs/testing/` (`TEST_PLAN`, `TEST_CASES`, `TEST_REPORT`) |
| **9** | Documentation, Deployment & Demo | **TODO** | Tài liệu kỹ thuật, Deployment Guide, Slide & Demo |

---

## 3. Các Quyết định đã Thống nhất (Locked Decisions)
1. **Phạm vi Face Auth 128D (`dlib`):** **Ngoài MVP** — không đưa vào phiên bản tái xây dựng để tập trung vào lõi phát hiện buồn ngủ & quản lý đội xe.
2. **Giao diện Tài xế:** **Web Responsive (Mobile-first)** truy cập qua trình duyệt điện thoại (không xây dựng Mobile App React Native/Expo riêng).
3. **Tính năng mở rộng giữ lại từ DACN1:** **Quét QR CCCD tạo tài khoản tài xế** (trên Web Admin qua camera trình duyệt).
4. **Tính năng loại bỏ khỏi MVP:** Mô hình SVM (dùng Rule-based đa chỉ số EAR/MAR/PERCLOS/Head Pose), Xuất PDF, Khiếu nại vi phạm, Checklist an toàn trước chuyến, Đa công ty/chi nhánh/đội xe.
5. **Phân quyền (RBAC):** **2 vai trò (`ADMIN`, `DRIVER`)**, một tổ chức duy nhất, bảo vệ chống IDOR.
6. **Tech Stack:** **FastAPI + PostgreSQL (Docker/Supabase) + React (Vite + Tailwind CSS) + Edge Python (OpenCV, MediaPipe, SQLite Outbox)**.
7. **Kiến trúc Edge → Cloud:** Edge tuyệt đối không kết nối trực tiếp DB; giao tiếp 100% qua Backend REST API + `X-Device-Key` + SQLite Offline Outbox.

---

## 4. Vấn đề đang chờ xử lý
- File đề cương `CNTT2025 - Special Topics in AI Product Development.docx` chưa có trong workspace (hiện bám sát 9 chương & 3 CLO từ Master Prompt).
- Cần `MEMBER_01` và `MEMBER_02` kiểm duyệt `docs/analysis/PRODUCT_DISCOVERY.md` và xác nhận chuyển sang **PHASE 2 – Requirement Engineering**.

---

## 5. Nhiệm vụ Tiếp theo & Người phụ trách
- **Nhiệm vụ:** Kiểm duyệt Gate Phase 1 → Khởi động **PHASE 2 – Requirement Engineering** (soạn bộ 7 tài liệu trong `docs/requirements/`).
- **Phụ trách:** `MEMBER_01` & `MEMBER_02` cùng thực hiện.
