# BÁO CÁO ĐỒ ÁN CUỐI KỲ — SLEEPALERT

## Hệ thống Giám sát An toàn Chủ động & Cảnh báo Buồn ngủ Thời gian Thực cho Đội xe Vận tải (Edge-First Active Safety & Fleet Monitoring System)

---

### THÔNG TIN HỌC PHẦN & NHÓM THỰC HIỆN

| Hạng mục | Thông tin chi tiết |
| :--- | :--- |
| **Trường** | Trường Đại học Công nghệ Thông tin và Truyền thông Việt – Hàn (VKU), Đại học Đà Nẵng |
| **Học phần** | **CS2028 – Chuyên đề 4: AI Product Development: End to End** (02 TC) |
| **Giảng viên hướng dẫn** | **ThS. Lê Thành Công** |
| **Tên dự án** | **SleepAlert** (`https://github.com/Nganphan1514/ChuyenDe04`) |
| **Thành viên 1 (`MEMBER_01` — 70%)** | **Phan Thị Thanh Ngân** — MSSV: `23IT179` — Lớp: `23JIT` *(Tech Lead: Backend FastAPI, Edge Vision AI, Security, Integration Tests, Docker/CI)* |
| **Thành viên 2 (`MEMBER_02` — 30%)** | **Võ Xuân Ngọc** — MSSV: `23IT180` — Lớp: `23JIT` *(Frontend React/Tailwind, UML, Responsive QA, User Guide & Evidence)* |
| **Phiên bản bàn giao** | `v1.0.0` (Tháng 12/2026) |

---

## CHƯƠNG 1. TỔNG QUAN BÀI TOÁN & PHẠM VI SẢN PHẨM

### 1.1. Bối cảnh và Bài toán thực tế
Tai nạn giao thông do tài xế xe tải/xe khách đường dài rơi vào **vi giấc ngủ (microsleep — nhắm mắt 1.5–3 giây)**, mệt mỏi tích lũy hoặc mất tập trung là nguyên nhân hàng đầu gây thiệt hại nghiêm trọng về người và tài sản. Các giải pháp giám sát thuần đám mây gặp 3 điểm nghẽn lớn: (1) độ trễ mạng cao khi xe chạy qua vùng mất sóng 4G/đèo dốc, (2) nguy cơ rò rỉ dữ liệu hình ảnh riêng tư nếu truyền video liên tục lên máy chủ, và (3) chi phí băng thông lớn.

### 1.2. Kiểm toán dự án cũ (`DACN1`) và Khóa phạm vi MVP
Trước khi xây dựng **SleepAlert**, nhóm đã sử dụng AI để kiểm toán dự án cũ `DACN1` ([OLD_PROJECT_AUDIT.md](../analysis/OLD_PROJECT_AUDIT.md)) và phát hiện các lỗi kiến trúc nghiêm trọng (Edge kết nối trực tiếp MySQL, file `mysql_service.py` dài 2.566 dòng, lỗi bảo mật fail-open, 29 bảng quá cồng kềnh). Qua phản biện nhóm (Gate Phase 0–1), nhóm chốt phạm vi **MVP tinh gọn gồm 14 hạng mục In-Scope (`MVP-01` → `MVP-14`)** và chủ động loại bỏ 6 hạng mục Out-of-Scope (Face 128D `dlib`, Mobile App Expo riêng, mô hình SVM rời rạc, Xuất PDF, Khiếu nại, Đa công ty) để tập trung 100% vào chất lượng kiến trúc, bảo mật và độ ổn định vận hành:
- **Edge-First In-Cabin Unit:** Hoạt động độc lập 100% không cần Internet, cảnh báo âm thanh tại chỗ $\le 500$ ms, lưu hàng đợi **SQLite Offline Outbox** khi mất mạng.
- **Central Fleet Backend:** FastAPI 3 lớp, PostgreSQL 16 (10 bảng chuẩn 3NF), JWT fail-closed + `token_version`, 2 vai trò (`ADMIN`, `DRIVER`), chống IDOR, Parser **QR CCCD Việt Nam**, SSE Realtime.
- **Web Responsive Application:** Admin Fleet Portal (Desktop-first `1440px`) tích hợp quét QR CCCD trình duyệt và Driver Portal (Mobile-first `375px+`).

---

## CHƯƠNG 2. QUY TRÌNH ỨNG DỤNG GENERATIVE AI & PROMPT ENGINEERING (CLO2)

Nhóm áp dụng quy trình phát triển phần mềm có AI hỗ trợ xuyên suốt **9 chương học phần CS2028**, lưu trữ đầy đủ bộ prompt chuẩn hóa (`chapter-01..09/prompts/`), 2 skill tái sử dụng ngữ cảnh (`.antigravity/skills/`), và **10 hồ sơ minh chứng AI** (`docs/ai-evidence/01..10`):

| Giai đoạn | Chương | Minh chứng AI | Kỹ thuật Prompting & Cải tiến nổi bật |
| :--- | :---: | :--- | :--- |
| Product Discovery | Ch.1 | [AI-EV-01](../ai-evidence/01-product-discovery/EVIDENCE_01_PRODUCT_DISCOVERY.md) | Phân loại `KEEP/IMPROVE/REMOVE/UNKNOWN`; nhóm tự phản biện giữ lại QR CCCD, bỏ Face 128D & SVM. |
| Context & Requirements | Ch.2–3 | [AI-EV-02](../ai-evidence/02-requirement-analysis/EVIDENCE_02_REQUIREMENTS.md) | Context Engineering khóa quyết định A1–A5, sinh PRD, User Stories, Acceptance Criteria & Business Rules. |
| UI/UX Design | Ch.4 | [AI-EV-03](../ai-evidence/03-ui-ux-design/EVIDENCE_03_UI_UX_DESIGN.md) | Chuyển đổi từ Mobile App sang Web Responsive Mobile-first (`375px`, vùng chạm $\ge 44$ px) + Prototype HTML. |
| Architecture & UML | Ch.5 | [AI-EV-04](../ai-evidence/04-architecture/EVIDENCE_04_ARCHITECTURE.md) | Đề xuất 7 ADR, sơ đồ Use Case/Sequence/Activity/Class UML, tách hoàn toàn Edge khỏi Central DB. |
| Database & API | Ch.5 | [AI-EV-05](../ai-evidence/05-database-api/EVIDENCE_05_DATABASE_API.md) | Thiết kế 10 bảng 3NF PostgreSQL + Alembic, đặc tả REST `/api/v1/*` và Security Design fail-closed. |
| Code Generation | Ch.6 | [AI-EV-06](../ai-evidence/06-code-generation/EVIDENCE_06_CODE_GENERATION.md) | Sinh code 3 lớp sạch; nhóm phát hiện & xóa xung đột `backend/app.py`, sửa `.gitignore`, thêm `now` injectable cho unit test. |
| Debugging | Ch.6–8 | [AI-EV-07](../ai-evidence/07-debugging/EVIDENCE_07_DEBUGGING.md) | Sửa lỗi import `edge_core.alerts`, lỗi SSE thread-safety (`call_soon_threadsafe`), lỗi cross-thread `pyttsx3` Windows. |
| Code Review & Refactor | Ch.7 | [AI-EV-08](../ai-evidence/08-code-review/EVIDENCE_08_CODE_REVIEW.md) | Review bảo mật & hiệu năng (`CR-01` → `CR-07`): giới hạn 5MB + magic bytes ảnh, sửa N+1 query, bật SQLite WAL, JWT secret fail-fast. |
| Testing & QA | Ch.8 | [AI-EV-09](../ai-evidence/09-testing/EVIDENCE_09_TESTING.md) | Sinh unit/integration tests, Vitest frontend, benchmark định lượng Edge CV (`benchmark_edge_cv.py`), kiểm thử 375px/1440px. |
| Documentation & Handoff | Ch.9 | [AI-EV-10](../ai-evidence/10-documentation/EVIDENCE_10_DOCUMENTATION.md) | Sinh hướng dẫn cài đặt, Docker full-stack, Developer/User Guide, kịch bản Demo 7 phút và câu hỏi bảo vệ. |

---

## CHƯƠNG 3. KIẾN TRÚC HỆ THỐNG & THIẾT KẾ KỸ THUẬT (CLO3)

### 3.1. Sơ đồ Kiến trúc Tổng thể (Edge-First + Clean Modular Monolith)

```mermaid
flowchart LR
    subgraph Cabin["Buồng lái (Edge Vision Unit — Python)"]
        CAM["Webcam / RTSP Camera"] --> MP["MediaPipe FaceMesh (468 Landmarks)"]
        MP --> MET["EAR / MAR / PERCLOS + solvePnP Head Pose"]
        MET --> CAL["EyeCalibration 3s & DrowsinessAnalyzer"]
        CAL --> AUD["AsyncAudioEngine (gTTS MP3 + pygame / pyttsx3)"]
        CAL --> OUT["SQLite Offline Outbox (WAL Mode, UUID event_id)"]
    end

    subgraph Cloud["Central Backend (FastAPI Clean Modular Monolith)"]
        API["REST API /api/v1/* (X-Device-Key / JWT RBAC)"]
        SVC["Service Layer (Auth, Drivers+QR, Fleet, Alerts, Sessions)"]
        SSE["Thread-Safe SSEManager (call_soon_threadsafe)"]
        DB[("PostgreSQL 16 — 10 bảng 3NF + Alembic")]
        FS[("Snapshot Storage (Magic-byte & IDOR Guard)")]
        API --> SVC
        SVC --> DB
        SVC --> FS
        SVC --> SSE
    end

    subgraph Web["Web Responsive Application (React + Vite + Tailwind)"]
        ADM["Admin Fleet Portal (Desktop 1440px + Live SSE + QR CCCD)"]
        DRV["Driver Portal (Mobile-first 375px+)"]
    end

    OUT -- "HTTPS/REST + Retry + Heartbeat 20s" --> API
    SSE -- "fetch() SSE + Bearer /api/v1/events/stream" --> ADM
    ADM -- "JWT Bearer + Auto Refresh" --> API
    DRV -- "JWT Bearer + Auto Refresh" --> API
```

### 3.2. Thiết kế Cơ sở Dữ liệu & Bảo mật
- **10 bảng chuẩn 3NF** (`backend/alembic/versions/0001_initial_schema.py`): `users`, `drivers`, `vehicles`, `camera_devices`, `schedules`, `driving_sessions`, `alert_events`, `incidents`, `notifications`, `audit_logs`.
- **Cơ chế bảo mật nhiều lớp:**
  - Mật khẩu băm bằng `bcrypt` (12 rounds); JWT Access (30 phút) + Refresh (7 ngày) kiểm tra `is_active` và `token_version` trong DB theo cơ chế **fail-closed** (mọi lỗi DB đều từ chối truy cập).
  - Chống Brute-force đăng nhập bằng **Sliding-Window Rate Limiter** (`HTTP 429` sau 10 lần sai/60s) và hỗ trợ `POST /api/v1/auth/change-password` tự động thu hồi mọi phiên cũ.
  - **Anti-IDOR:** Mọi endpoint tài xế (`/drivers/me`, `/schedules/me`, `/alerts/me`, `/snapshots/{filename}`) đều lấy `driver_id` trực tiếp từ JWT đã xác thực, kiểm tra quyền sở hữu bản ghi trước khi trả dữ liệu.
  - **Snapshot Guard:** Chặn path traversal bằng regex tên file + `Path.resolve()`, kiểm tra dung lượng $\le 5$ MB và magic bytes JPEG/PNG.
  - **Che giấu dữ liệu nhạy cảm:** Số CCCD trả về danh sách Admin được che dạng `079******345`; `device_key` chỉ hiển thị 1 lần duy nhất khi đăng ký camera.

---

## CHƯƠNG 4. TRIỂN KHAI PHÂN HỆ EDGE AI, BACKEND & FRONTEND

1. **Edge Vision Core (`edge_core/`):**
   - Hỗ trợ cả webcam cục bộ lẫn camera IP RTSP (`EDGE_CAMERA_SOURCE`), tự nạp `.env` qua `load_dotenv()`.
   - Tách hoàn toàn worker đồng bộ Outbox (`OutboxFlushWorker`), Heartbeat 20s (`HeartbeatWorker`) và âm thanh (`SleepAlertAudioWorker`) khỏi vòng lặp camera.
   - Nâng cấp cảnh báo giọng nói tiếng Việt dùng `gTTS` cache MP3 (`assets/audio/`) phát offline qua `pygame`, fallback `pyttsx3` khởi tạo trong worker thread (tránh lỗi COM SAPI5 trên Windows); gửi đủ 4 loại cảnh báo kể cả `FACE_LOST` về Backend.
2. **Backend API (`backend/app/`):**
   - 10 nhóm router REST chuẩn hóa (`/auth`, `/drivers`, `/vehicles`, `/schedules`, `/sessions`, `/incidents`, `/notifications`, `/alerts`, `/devices`, `/snapshots`).
   - Chống trùng lịch chạy trên cùng tài xế hoặc xe (`HTTP 409 Conflict`), cảnh báo idempotent theo `event_id` (`201 Created` lần đầu, `200 OK` khi gửi lặp), vòng đời cảnh báo (`NEW → ACKNOWLEDGED → RESOLVED / FALSE_ALARM`) ghi nhận vào `audit_logs`.
3. **Web Responsive Frontend (`frontend/src/`):**
   - **Admin Portal (8 màn hình):** Dashboard Live SSE Toast (`fetch()` streaming kèm `Authorization: Bearer`), Quản lý Cảnh báo, Quản lý Thiết bị Camera (kèm đăng ký camera mới & copy key 1 lần, gán xe, xóa), Quản lý Tài xế + **Quét QR CCCD trình duyệt** (`html5-qrcode` + fallback dán chuỗi), Phương tiện, Lịch chạy, Sự cố, Thông báo & Lịch sử gửi.
   - **Driver Portal (5 màn hình mobile-first `375px+`):** Trang chủ + Thông báo, Lịch chạy, Lịch sử cảnh báo + xem ảnh xác thực, Gửi & theo dõi Sự cố, Hồ sơ + Đổi mật khẩu.

### 4.4. Minh chứng Giao diện & CI Thực thi

Các ảnh chụp dưới đây được ghi nhận trực tiếp từ hệ thống Full-Stack đang chạy trên **Docker Compose (`PostgreSQL 16` + `FastAPI` + `Nginx/React`)** tại `http://localhost:8080` và tab **GitHub Actions CI**:

1. **Admin Dashboard — Kết nối SSE Realtime (`Authorization: Bearer`) & Bảng Cảnh báo Thực tế (`1440px`):**
   ![Admin Dashboard SSE Realtime Connected](screenshots/01-admin-dashboard-sse.png)

2. **Admin Quản lý Tài xế — Che số CCCD (`079******345`) & Modal Quét/Dán QR CCCD Việt Nam:**
   ![Admin Drivers QR CCCD Modal](screenshots/02-admin-qr-cccd.png)

3. **Admin Lập lịch Chạy — Kiểm soát Chống Trùng Ca (`HTTP 409 Conflict`):**
   ![Admin Schedule Conflict HTTP 409](screenshots/03-admin-schedule-conflict.png)

4. **Driver Portal Mobile-First (`375×812px`) — Bottom Nav 5 Mục, Không Tràn Ngang:**
   ![Driver Portal Mobile 375px](screenshots/04-driver-mobile-375px.png)

5. **GitHub Actions CI — Xanh 100% cả 2 job `backend-and-edge` & `frontend`:**
   ![GitHub Actions CI Green](screenshots/05-github-actions-ci-green.png)

---

## CHƯƠNG 5. KIỂM THỬ, ĐÁNH GIÁ ĐỊNH LƯỢNG AI & PHẢN BIỆN KẾT QUẢ AI (CLO3)

### 5.1. Đánh giá Định lượng Edge AI (`docs/testing/AI_EVALUATION.md`)
Trên `2404036`, chạy lại [benchmark](../testing/AI_EVALUATION.md) được **7/7 kịch bản đúng trạng thái** với 785 mẫu tín hiệu sinh tổng hợp. Accuracy/Precision/Recall/F1 nhị phân của bảy kịch bản đều 100%, FPR 0% trên hai tình huống âm tính. Vòng lặp benchmark đo trung bình **0,0093 ms/mẫu** trong lượt này. Chỉ số này áp dụng cho phân tích tín hiệu trong benchmark. Độ trễ camera → MediaPipe → cảnh báo và độ chính xác trên video gán nhãn **CHƯA XÁC MINH**.

### 5.2. Kết quả Kiểm thử Tự động và Phạm vi Cơ sở dữ liệu

- **Lượt chạy lại Windows** trên `2404036` có **36 test và 4 subtest Python qua**, với 2 cảnh báo deprecation. Bộ integration đổi dependency DB sang **SQLite in-memory** qua [fixture](../../tests/integration/conftest.py). Vite build bản production thành công, 1.687 module.
- **Bằng chứng PostgreSQL 16** trong [TEST_REPORT.md, mục 4](../testing/TEST_REPORT.md) ghi migration Alembic, seed và script ingest trên backend chạy với PostgreSQL. Script nhận HTTP 201 rồi 200 cho cùng mã sự kiện. Suite chạy trong container vẫn áp dụng fixture SQLite cho các ca integration.
- **CI tại mốc `2404036`** xác nhận cả hai job, gồm Vitest và build. [GitHub Actions](https://github.com/Nganphan1514/ChuyenDe04/actions/runs/49007212122)
- [Kết quả tổng duyệt Web và phương án camera](DEMO_SCRIPT.md#kết-quả-tổng-duyệt-trên-2404036) ghi rõ môi trường và trạng thái từng bước.

### 5.3. Phản biện và Sửa lỗi Thực tế từ Đầu ra AI (Human-in-the-Loop)
1. **Phát hiện lỗi concurrency SSE:** Mã AI sinh ban đầu gọi `asyncio.Queue.put_nowait()` trực tiếp từ sync route `patch_alert_status` (worker thread). Nhóm đã sửa sang lưu `(queue, loop)` và dùng `loop.call_soon_threadsafe(...)`.
2. **Phát hiện lỗi Cross-Thread `pyttsx3` Windows:** Mã ban đầu khởi tạo `pyttsx3.init()` ở Main Thread nhưng phát ở Worker Thread gây im lặng trên Windows COM SAPI5. Nhóm chuyển sang cache MP3 `gTTS` + khởi tạo `pyttsx3` cục bộ trong worker thread.
3. **Phát hiện & xử lý 8 lỗi Code Review (`CR-01..CR-08`):** Upload ảnh không giới hạn dung lượng, truy vấn N+1 ở Alerts & Incidents, thiếu SQLite WAL mode, thiếu fail-fast `JWT_SECRET_KEY` ở production, kích hoạt bảng `driving_sessions`, và **loại bỏ truyền JWT qua URL query `?token=` ở SSE (`CR-08`, commit `50d01c9`)** bằng `fetch()` streaming kèm `Authorization: Bearer`.

---

## CHƯƠNG 6. ĐỐI CHIẾU CHUẨN ĐẦU RA (CLOs) & PHÂN CÔNG NHÓM (CLO4)

### 6.1. Bảng Đối chiếu Chuẩn đầu ra Học phần CS2028

| Chuẩn đầu ra | Trọng số | Minh chứng cụ thể trong Repository | Mức độ đáp ứng |
| :--- | :---: | :--- | :---: |
| **CLO2** — Prompt Engineering, GenAI & Minh chứng AI | **30%** | Bộ prompt 9 chương (`chapter-01..09/prompts/`), 2 skills (`.antigravity/skills/`), 10 hồ sơ minh chứng (`docs/ai-evidence/01..10`) có cấu trúc V1 → Phản biện → V2. | Đầy đủ |
| **CLO3** — Phân tích, Thiết kế, Kiểm chứng & Cải tiến AI | **35%** | `docs/requirements/`, `docs/architecture/` (ADR, UML, ERD, API, Security), `CODE_REVIEW.md`, `REFACTORING_LOG.md`, `AI_EVALUATION.md`, bộ test Backend/Edge/Frontend. | Đầy đủ |
| **CLO4** — Sản phẩm vận hành, Báo cáo, Bảo vệ & Nhóm | **35%** | Hệ thống full-stack chạy được qua Docker/local, `FINAL_REPORT.md`, `DEMO_SCRIPT.md`, `DEFENSE_QA.md`, `USER_GUIDE.md`, 32+ PRs với lịch sử commit của cả 2 thành viên. | Có sản phẩm, hồ sơ và kết quả kiểm thử. Chờ demo phần cứng và bảo vệ trực tiếp. |

### 6.2. Phân công & Đóng góp Nhóm (70% / 30%)

| Thành viên | MSSV / Lớp | Tỷ trọng | Phạm vi phụ trách & Minh chứng Commit/PR chính |
| :--- | :---: | :---: | :--- |
| **Phan Thị Thanh Ngân** (`MEMBER_01` — Tech Lead) | `23IT179` / `23JIT` | **70%** | Kiểm toán `DACN1`, cập nhật Ch.1–4, Kiến trúc/DB/API/Security Ch.5, toàn bộ Backend FastAPI (`auth`, `drivers` + QR CCCD, `fleet`, `alerts` + SSE, `sessions`), toàn bộ Edge Vision AI (`mediapipe_tracker`, `analyzer`, `voice_engine`, `offline_outbox`), Admin Dashboard SSE, Code Review `CR-01..CR-07`, Unit/Integration Tests, Benchmark AI, Docker & CI (`63ad9f6`, `70343e7`, `a73e90f`, `5ab811b`, `13776a5`, `6dc7523`, `b18ec93`, `e5fb8a1`, `c29f143`, `506732f`, `e2eabee`, `8cc7711`). |
| **Võ Xuân Ngọc** (`MEMBER_02`) | `23IT180` / `23JIT` | **30%** | Khởi tạo tài liệu nền Ch.1–4, Sơ đồ UML Ch.5 (`82a9fee`), khởi tạo Frontend React/Vite/Tailwind (`d0e84e2`), Frontend Auth & Protected Routes (`b068e09`), Driver Portal Mobile-first (`49fc222`), Admin QR CCCD & Ops Pages (`dd26fd4`, `bf9e927`), Refactor Shared React Components (`0211302`), Test Plan/Cases/Responsive QA 375px–1440px (`d7eadb0`), User Guide, Demo Script & Evidence (`52ae1c1`). |


### 6.3. Minh chứng cá nhân của Ngọc

Các mốc mở và merge dưới đây do GitHub ghi, quy đổi theo UTC+7.

| PR | Mở → merge | Đầu ra của Ngọc | Diff và kiểm chứng |
| --- | --- | --- | --- |
| #28 | 11/12/2026 21:28 → 21:32 | Xác thực frontend, Protected Routes và cổng Tài xế mobile-first | [Files changed](https://github.com/Nganphan1514/ChuyenDe04/pull/28/files) · [ProtectedRoute test](../../frontend/src/components/__tests__/ProtectedRoute.test.jsx) |
| #30 | 11/12/2026 22:16 → 23:45 | Admin QR CCCD, tạo/khóa tài xế, xe, lịch chạy và sự cố | [Files changed](https://github.com/Nganphan1514/ChuyenDe04/pull/30/files) · [QA-08/09/12](../testing/TEST_REPORT.md) |
| #31 | 12/12/2026 12:13 → 12:28 | Refactor component/hook dùng chung, điều chỉnh bộ lọc và cách tải ảnh cảnh báo | [Files changed](https://github.com/Nganphan1514/ChuyenDe04/pull/31/files) · [Nhật ký refactor](../quality/REFACTORING_LOG.md) |
| #32 | 12/12/2026 12:25 → 12:26 | QA cho 14 MVP, tài liệu sử dụng, báo cáo, kịch bản demo và sửa lỗi import Edge phát sinh khi tổng duyệt | [Files changed](https://github.com/Nganphan1514/ChuyenDe04/pull/32/files) · [Minh chứng QA](../ai-evidence/09-testing/EVIDENCE_09_TESTING.md) |

Bốn PR xác nhận hoạt động GitHub trong tuần **07–13/12/2026**. Với các tuần còn lại, **CHƯA ĐỦ BẰNG CHỨNG** xác minh push đều hằng tuần từ những PR và sự kiện hiện truy xuất được. % đóng góp lấy theo bảng phân công. Ngày author/committer trong Git không cho biết ngày GitHub nhận push. [Theo dõi tiến độ](../team/PROGRESS_TRACKING.md) · [GitHub Events](https://api.github.com/repos/Nganphan1514/ChuyenDe04/events)

---

## CHƯƠNG 7. GIỚI HẠN HIỆN TẠI & HƯỚNG PHÁT TRIỂN

Chi tiết đầy đủ xem tại [KNOWN_ISSUES.md](../deployment/KNOWN_ISSUES.md):
1. **Camera RGB ban đêm / kính râm tối:** Cần nâng cấp camera hồng ngoại IR 850nm và đánh giá thêm trên tập video lái xe đêm thực tế.
2. **Scale ngang nhiều worker SSE:** Hiện `SSEManager` dùng in-process pub-sub (phù hợp 1 worker MVP); mở rộng production cần chuyển sang Redis Pub/Sub.
3. **HTTPS cho Camera QR CCCD qua mạng LAN:** Trình duyệt yêu cầu HTTPS khi dùng `getUserMedia` ngoài `localhost`; hệ thống đã tích hợp sẵn chế độ fallback dán chuỗi QR/nhập tay.
4. **GPS thực tế:** Hiện dùng tọa độ mặc định khu vực Đà Nẵng (QL1A) kết hợp cache trạm nghỉ offline; phiên bản sau tích hợp module GPS USB (NMEA) trên Raspberry Pi / Jetson Nano.
