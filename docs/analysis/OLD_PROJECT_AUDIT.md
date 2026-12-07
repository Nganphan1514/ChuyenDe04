# BÁO CÁO KHẢO SÁT & KIỂM TOÁN DỰ ÁN CŨ (PHASE 0 — OLD PROJECT AUDIT)

> **Dự án cũ tham chiếu:** `D:\PROJECT\DACN1` (SleepAlert / Hệ thống Giám sát Tài xế & Cảnh báo Buồn ngủ V3.0)  
> **Repository tái xây dựng:** `https://github.com/Nganphan1514/ChuyenDe04` (Workspace: `D:\PROJECT\CHUYENDE`)  
> **Phase hiện tại:** PHASE 0 – Khảo sát dự án cũ (Chỉ phân tích, chưa tạo/sửa mã nguồn)  
> **Cơ sở đối chiếu:** Master Prompt (Chuyên đề 4 – AI Product Development: End to End) & Hồ sơ Chương 1–4 hiện có tại `D:\PROJECT\CHUYENDE`.

---

## 1. Khảo sát Workspace & Phân định Hiện trạng

### 1.1. Hai thư mục liên quan
1. **Dự án cũ (`D:\PROJECT\DACN1`):**
   - Là hệ thống đã triển khai hoàn chỉnh đến phiên bản V3.0 gồm 4 thành phần: Camera AI Edge (`main.py`), Web & API Server (`backend/` — Flask), Ứng dụng Di động (`mobile/` — Expo React Native SDK 58), và CSDL + Storage Cloud (Supabase PostgreSQL 29 bảng + Bucket `snapshots`).
   - Có sẵn `.git`, `.env`, `venv/`, `snapshots/`, `dataset/`, `model/` (SVM `.pkl` + LBPH `.yml`), `tests/` (11 file pytest, 38 test cases), `docs/` (7 tài liệu mô tả chi tiết).
   - **Nguyên tắc bảo toàn:** Giữ nguyên 100% ở chế độ chỉ đọc (Read-only), không sửa, không xóa.
2. **Repository làm việc mới (`D:\PROJECT\CHUYENDE` ↔ `ChuyenDe04`):**
   - Nhánh hiện tại: `main` (đồng bộ với `origin/develop`, commit `e2b8357`).
   - Đã có sẵn hồ sơ học phần theo cấu trúc Chương 1–4 (`chapter-01-*` đến `chapter-04-*`), tài liệu tổng quan (`docs/01-overview/`, `docs/02-architecture/`), skills AI (`.antigravity/skills/`), và mã nguồn khung tối thiểu (`backend/app.py` FastAPI 77 dòng, `edge_core/` 3 file khung).
   - **Lưu ý về Đề cương học phần:** File `CNTT2025 - Special Topics in AI Product Development.docx` **chưa có mặt** trong cả `D:\PROJECT\CHUYENDE` lẫn `D:\PROJECT\DACN1`. Hiện báo cáo đang bám sát 9 chương trọng tâm và 3 CLO (CLO2 30%, CLO3 35%, CLO4 35%) được trích dẫn trong Master Prompt.

---

## 2. Phân tích Cấu trúc, Công nghệ & Cách vận hành Dự án cũ (`DACN1`)

### 2.1. Công nghệ & Thư viện (Tech Stack cũ)
| Tầng hệ thống | Công nghệ trong `DACN1` | Ghi chú thực tế |
| :--- | :--- | :--- |
| **Edge AI / Computer Vision** | Python 3.11, OpenCV 4.13, MediaPipe 0.10.14, `dlib-bin`, `face_recognition_models`, Scikit-learn (SVM), `pygame`, `gTTS`, `pyttsx3`, `geopy` | Chạy qua `main.py` (1.056+ dòng), hỗ trợ Webcam USB / RTSP, có SQLite Offline Outbox (`logs/offline_outbox.db`). |
| **Backend & Web SSR** | Flask 3.1.3, Flask-JWT-Extended, Flask-CORS, Jinja2 Templates, Gunicorn, `bcrypt`, `reportlab` (PDF), `psycopg2-binary` | 13 Blueprint routes, kết hợp vừa Web SSR vừa REST API + SSE (`/api/admin/events`). |
| **Frontend Web** | HTML5 + Jinja2 + Vanilla JS + CSS tùy biến | Không dùng framework component; nhiều file HTML dài 700–905 dòng trộn HTML/CSS/JS. |
| **Mobile App** | React Native + Expo SDK 58 (`mobile/`), React 19, Bottom Tabs, `expo-camera`, `expo-notifications`, `expo-speech` | 11 màn hình phục vụ cả Quản lý (5 tab) và Tài xế (7 tab). |
| **Database & Storage** | Supabase PostgreSQL (29 bảng + 6 file migration `v3_001..v3_006`), Supabase Storage (`snapshots`), SQLite cục bộ (Outbox) | Từng chuyển từ MySQL XAMPP sang PostgreSQL, còn tồn dư tên file `mysql_service.py` và cấu hình `MYSQL_*`. |
| **Triển khai & Test** | `Dockerfile`, `docker-compose.yml`, `eas.json`, `pytest` (11 files, 38 tests) | Có script `.bat` chạy nhanh trên Windows (`run_web.bat`, `run_expo.bat`). |

### 2.2. Cách chạy dự án cũ
1. **Database:** Chạy `database/schema_postgres.sql` + `scripts/run_v3_migrations.py` trên Supabase.
2. **Backend Web & API:** `python -m backend.app` hoặc `docker compose up -d --build` (port `5000`).
3. **Edge Camera AI:** `python main.py` (phím `1` dừng, `2` chạy lại/hiệu chuẩn, `q` thoát).
4. **Mobile App:** `cd mobile && npm install && npx expo start` (Expo Go SDK 58).
5. **Kiểm thử:** `pytest -v`.

### 2.3. Vai trò người dùng & Luồng nghiệp vụ hiện có
- **6 vai trò RBAC (V3):** `admin_he_thong`, `quan_tri_cong_ty`, `quan_ly`, `dieu_phoi_vien`, `giam_sat`, `tai_xe` — phân tách phạm vi dữ liệu theo 3 cấp: `cong_ty` → `chi_nhanh` → `doi_xe`.
- **Các luồng nghiệp vụ chính:**
  1. **Giám sát buồn ngủ tại cabin (`main.py`):** Hiệu chuẩn mắt 3s (`EyeCalibration`) → Xác thực khuôn mặt 128D/LBPH & đối chiếu phân công xe → Phân tích đa chỉ số (EAR, MAR, PERCLOS, Head Pose Pitch/Yaw, SVM 3 lớp) → 4 trạng thái (`TINH TAO`, `MAT TAP TRUNG`, `MET MOI`, `BUON NGU`) → Cảnh báo giọng nói + gợi ý trạm nghỉ + chụp snapshot + đẩy Alert/Heartbeat (fallback SQLite Outbox).
  2. **Quản trị đội xe & Vận hành (Web Admin):** Dashboard live (SSE toast + trạng thái camera 3 mức Health), Vòng đời cảnh báo (`MOI` → `DA_TIEP_NHAN` → `DANG_XU_LY` → `DA_DONG`/`CANH_BAO_SAI`), Quản lý tài xế/xe/lịch chạy (chống trùng ca), Xác minh vi phạm & xử lý khiếu nại, Báo cáo sự cố, Thống kê & xuất PDF.
  3. **Tài xế (Web Driver & Mobile):** Xem lịch chạy/xác nhận lịch, Checklist an toàn trước chuyến, Xem lịch sử vi phạm & gửi khiếu nại, Báo cáo sự cố, Nhận thông báo, AI Cam dự phòng trên điện thoại (`MonitorScreen`).
  4. **Quản lý trên Mobile:** Xem dashboard rút gọn, quét QR CCCD tạo tài khoản tài xế, đăng ký khuôn mặt 128D, nhận Expo Push Notification khi có cảnh báo.

---

## 3. Bảng Đánh giá Toàn diện Dự án cũ

| Thành phần | Hiện trạng (`DACN1`) | Vấn đề / Hạn chế phát hiện | Đề xuất cho phiên bản tái xây dựng |
| :--- | :--- | :--- | :--- |
| **Frontend (Web & Mobile)** | Web dùng Flask Jinja2 SSR (file `vehicles.html` 905 dòng, `drivers.html` 759 dòng trộn HTML/JS/CSS); Mobile dùng Expo SDK 58 (11 màn hình). | Bảo trì Web rất khó do không tách component/state; trùng lặp nghiệp vụ giữa Web Tài xế và Mobile App; giao diện cũ chưa đồng bộ Design System mới ở Chương 4 (`True Black` cabin HUD). | Tách riêng Frontend SPA hiện đại (React + Vite + Tailwind) kết nối API chuẩn hóa; cân nhắc thu gọn phạm vi Mobile trong MVP để phù hợp 2 sinh viên. |
| **Backend** | Flask 3.1 + 13 Blueprints + `psycopg2` raw SQL. | Không có tầng Schema Validation tự động (dùng `request.get_json()` thủ công), không có OpenAPI/Swagger tự sinh; trộn lẫn route trả HTML và route trả JSON API; `FLASK_DEBUG` mặc định `true`. | Tái xây dựng bằng **FastAPI + Pydantic v2 + SQLAlchemy 2.0 + Alembic**, tách rõ 3 lớp `Router → Service → Repository`, tự sinh Swagger UI `/docs`. |
| **Database** | PostgreSQL (Supabase) **29 bảng** (16 gốc + 13 V3) + `mysql_service.py` dài **2.566 dòng** viết raw SQL. | **God-file nghiêm trọng** (`mysql_service.py` thực chất gọi PostgreSQL!); tên bảng/cột tiếng Việt không dấu trộn tiếng Anh; bảng `anh_khuon_mat` lưu ảnh nhị phân `BYTEA` trực tiếp trong DB gây phình dung lượng; 29 bảng quá cồng kềnh cho phạm vi học phần 2 sinh viên. | Chuẩn hóa tên bảng/cột tiếng Anh nhất quán, dùng ORM + Migration (Alembic), lưu ảnh hoàn toàn trên Object Storage/Local disk (chỉ lưu URL/path trong DB), tinh gọn schema theo đúng phạm vi MVP đã chốt. |
| **Authentication** | Kết hợp JWT Bearer (12h) + Flask Session Cookie + `bcrypt` + `token_version`. | **Lỗi bảo mật Fail-open** tại `auth_guard.py:47` (`except Exception: return True` khi kiểm tra `token_version`); fallback hardcode `SECRET_KEY`, `JWT_SECRET_KEY`, `INTERNAL_API_KEY`; không có cơ chế Refresh Token; Session cookie thiếu CSRF protection. | Chuẩn hóa 1 cơ chế duy nhất: **JWT Access + Refresh Token** (stateless + revocation list/version fail-closed), bắt buộc đọc secret từ `.env` (crash ngay khi thiếu trên production), khóa CORS theo whitelist. |
| **Authorization** | RBAC 6 vai trò + Data Scope 3 cấp (`cong_ty` → `chi_nhanh` → `doi_xe`) + chống IDOR. | Nghiệp vụ RBAC 6 vai trò và đa công ty/chi nhánh làm phình to độ phức tạp test và UI trong khi 2 sinh viên khó demo hết giá trị. | Giữ nguyên tư duy chống IDOR & phân quyền chặt, nhưng **tinh gọn còn 2–3 vai trò cốt lõi** (`ADMIN` / `DISPATCHER` / `DRIVER`) trừ khi nhóm xác nhận cần giữ đa chi nhánh. |
| **Business Logic & Edge AI** | `main.py` (**1.056 dòng**) + `DrowsinessAnalyzer` + `EyeCalibration` + Face 128D + `OfflineOutbox` + `ops_rules.py`. | **Lỗi kiến trúc nghiêm trọng:** `main.py` (Edge) **kết nối thẳng tới PostgreSQL Cloud** (`from database.mysql_service import ...`), làm lộ DB credentials trên thiết bị biên và trói chặt Edge vào schema DB. `main.py` là God-script làm quá nhiều việc. | Tách hoàn toàn **Edge Core** khỏi Database: Edge chỉ giao tiếp với Backend qua **REST API + Device API Key** (và lưu đệm cục bộ bằng SQLite Outbox khi mất mạng). Tách `main.py` thành các module nhỏ (`capture`, `detector`, `analyzer`, `alert_engine`, `sync_client`). |
| **API** | ~40+ endpoint Flask trộn lẫn `/api/admin/*`, `/api/driver/*`, `/api/internal/*`, `/admin/*`. | Thiếu version (`/api/v1/`), cấu trúc response không hoàn toàn đồng nhất, thiếu pagination chuẩn, chưa có tài liệu OpenAPI tự động. | Thiết kế RESTful API chuẩn `/api/v1/*`, response envelope thống nhất, validation Pydantic, mã lỗi HTTP chuẩn (`400/401/403/404/409/422`), tài liệu OpenAPI tự động. |
| **UI/UX** | Đã có bản thiết kế Chương 4 (`True Black` HUD, Fleet Portal, Mobile) nhưng code cũ chưa áp dụng. | Web cũ mang tính hành chính dày đặc, chưa đạt chuẩn "1-Second Glanceability" cho cabin ban đêm. | Áp dụng trực tiếp Design System & Wireframes đã duyệt ở Chương 4 (sau khi rà soát lại ở Phase 3). |
| **Testing** | 11 file pytest (38 tests) trong `DACN1/tests/`. | Chủ yếu test unit rời rạc và mock; thiếu Integration Test cho luồng API ↔ DB thật và thiếu E2E Test cho Frontend. | Xây dựng bộ test phân tầng đầy đủ (Unit + Integration FastAPI `TestClient` + Edge CV unit test) gắn trực tiếp với Acceptance Criteria ở Phase 2. |
| **Documentation** | `DACN1/docs/` có 7 file mô tả; `CHUYENDE/` có Chương 1–4. | Tài liệu `DACN1` và `CHUYENDE` đang **lệch phạm vi** nhau (`DACN1` có 29 bảng, Face 128D, Mobile Expo, Khiếu nại, Checklist; trong khi `CHUYENDE` Chương 1–3 tập trung vào Edge CV + Cảnh báo + Trạm nghỉ + Fleet cơ bản). | Thống nhất 1 nguồn sự thật duy nhất (Single Source of Truth) bắt đầu từ Phase 1–2, có bảng truy vết Requirement ↔ Design ↔ Code ↔ Test và thư mục `docs/ai-evidence/`. |

---

## 4. Phân loại Chức năng (KEEP / IMPROVE / REMOVE / ADD / UNKNOWN)

### 4.1. KEEP (Giữ lại nghiệp vụ cốt lõi đã chứng minh giá trị)
1. **Giám sát buồn ngủ đa chỉ số tại biên (Edge AI):** EAR, MAR, PERCLOS (cửa sổ 300 frames), Head Pose (Pitch/Yaw) + phân loại trạng thái đa cấp (`Tỉnh táo`, `Mất tập trung`, `Mệt mỏi`, `Buồn ngủ`).
2. **Hiệu chuẩn mắt cá nhân 3 giây (`EyeCalibration`):** Giảm báo sai theo đặc điểm mắt từng tài xế.
3. **Cảnh báo âm thanh bất đồng bộ (Non-blocking Audio Queue):** Giọng nói tiếng Việt + còi báo động khẩn cấp không làm tụt FPS camera.
4. **Gợi ý trạm dừng nghỉ gần nhất (Async Location Service):** Tra cứu nền có cache, phát giọng nói khi tài xế mệt mỏi.
5. **Chụp ảnh bằng chứng vi phạm (Violation Snapshot) & Offline-First Outbox (SQLite):** Đảm bảo Edge Autonomy `< 500ms`, không mất sự kiện khi mất mạng, đồng bộ idempotent bằng `event_id` (UUID).
6. **Vòng đời xử lý cảnh báo (Alert Lifecycle):** `NEW → ACKNOWLEDGED → RESOLVED / FALSE_ALARM` kèm audit log.
7. **Quản lý Tài xế, Phương tiện & Lịch chạy cơ bản (có chống trùng lịch):** Nghiệp vụ cốt lõi của cổng quản trị đội xe.
8. **Giám sát sức khỏe thiết bị Camera (Device Heartbeat):** Phát hiện thiết bị Online / Degraded / Offline.
9. **Cảnh báo thời gian thực lên Web Quản trị (SSE hoặc WebSocket):** Đẩy toast + ảnh vi phạm tức thì không cần F5.

### 4.2. IMPROVE (Giữ nghiệp vụ nhưng thiết kế lại hoàn toàn)
1. **Kiến trúc Edge → Cloud:** Bỏ kết nối DB trực tiếp từ Edge; chuyển sang 100% giao tiếp qua FastAPI REST API + `X-Device-Key` + SQLite Outbox.
2. **Backend API & Data Access:** Chuyển từ Flask + 2.566 dòng raw SQL (`mysql_service.py`) sang **FastAPI + Pydantic v2 + SQLAlchemy 2.0 + Alembic**.
3. **Xác thực & Phân quyền:** Bỏ dual Session/JWT, sửa lỗi fail-open ở `token_version`, chuyển sang JWT chuẩn (Access + Refresh) + RBAC gọn gàng, bảo vệ chặt chống IDOR.
4. **Frontend Web Dashboard & In-Cabin HUD:** Bỏ Jinja2 monolithic HTML; thiết kế lại bằng React (Vite + Tailwind) bám sát Design Tokens (Night-mode HUD + Fleet Portal).
5. **Lưu trữ ảnh Snapshot:** Không lưu `BYTEA` trong PostgreSQL; lưu file/Object Storage và chỉ lưu metadata + path/URL có kiểm soát quyền truy cập.
6. **Quy ước đặt tên & Cấu trúc dự án:** Chuẩn hóa tiếng Anh đồng nhất cho code, DB schema, API endpoints; tách module rõ ràng, không còn God-file.

### 4.3. REMOVE (Loại bỏ khỏi phiên bản tái xây dựng để tránh overengineering)
1. **Code & cấu hình Legacy MySQL XAMPP:** Bỏ `mysql-connector-python`, `schema.sql` (MySQL), script migrate MySQL.
2. **Lưu ảnh nhị phân `BYTEA` trong DB (`anh_khuon_mat`)** và lưu log CSV trùng lặp không cần thiết trên Edge khi đã có SQLite Outbox.
3. **Thư viện dư thừa / xung đột môi trường:** Bỏ `PyQt5`, `playsound` (lỗi trên Windows mới), `jax`/`jaxlib` không cần thiết trong `requirements.txt`.
4. **Kiến trúc đa công ty / đa chi nhánh phức tạp (`cong_ty`, `chi_nhanh`, `doi_xe`, `lich_su_chuyen_doi_xe`) và 6 vai trò RBAC:** Quá tải cho nhóm 2 sinh viên trong 1 học phần; trừ khi nhóm xác nhận bắt buộc phải có.

### 4.4. ADD (Bổ sung để đáp ứng chuẩn học phần Chuyên đề 4 & chất lượng sản phẩm)
1. **Tài liệu chuẩn End-to-End 10 Phase** (`docs/analysis/`, `docs/requirements/`, `docs/design/`, `docs/architecture/`, `docs/quality/`, `docs/testing/`, `docs/team/`, `docs/PROJECT_STATUS.md`).
2. **Hệ thống Minh chứng AI đầy đủ (`docs/ai-evidence/01..10`)** cho CLO2 & CLO3 (Prompt gốc → Kết quả AI → Phản biện/Lỗi → Prompt cải tiến → Kết quả cuối).
3. **OpenAPI / Swagger Documentation tự động** + Healthcheck & Structured Logging chuẩn.
4. **Bộ Integration Test API ↔ DB & Test Case Traceability Matrix** (đáp ứng CLO3 & CLO4).
5. **Cơ chế Fail-Safe rõ ràng trên Edge:** Phát hiện che camera / mất mặt > 3s / thiếu sáng ($V_{mean} < 30$) theo đúng tài liệu kiến trúc `CHUYENDE`.

### 4.5. UNKNOWN (Cần hai thành viên xác nhận trước khi sang Phase 1)
1. **Xác thực khuôn mặt 128D (`dlib`) & Chống lái sai xe/người lạ:** `DACN1` có tính năng này, nhưng `CHUYENDE` Chương 1–3 chưa đưa vào PRD. Nhóm có muốn **giữ lại** trong phiên bản tái xây dựng hay **tạm gác ngoài MVP**? (Lưu ý: `dlib` nặng khi cài đặt và tăng phạm vi test).
2. **Ứng dụng Di động (`mobile/` Expo React Native):** Nhóm có muốn **code lại Mobile App** hay chỉ xây dựng **Web Responsive (PWA/Mobile Web)** cho Tài xế để tập trung chất lượng cho Edge AI + Backend + Web?
3. **Các nghiệp vụ mở rộng V3 của `DACN1`:**
   - Khiếu nại vi phạm (`khieu_nai_vi_pham`)?
   - Checklist an toàn trước chuyến (`checklist_truoc_chuyen`)?
   - Quét QR CCCD tạo tài khoản?
   - Xuất báo cáo PDF tiếng Việt?
   - Mô hình SVM (`drowsy_model.pkl`) kết hợp Rule-based hay chỉ dùng Rule-based đa chỉ số (EAR/MAR/PERCLOS/Head Pose)?
4. **Hệ quản trị CSDL cho phiên bản mới:** Tiếp tục dùng **PostgreSQL (Supabase hoặc Docker local)** hay dùng **SQLite** cho đơn giản khi chấm bài/demo offline?

---

## 5. Đề xuất Kiến trúc mới & Tech Stack (Chống Overengineering)

### 5.1. Kiến trúc đề xuất: Clean Modular Monolith (Backend) + Decoupled Edge Client
```text
[ Edge Vision Unit (Python) ]  ──(HTTPS REST + X-Device-Key / SQLite Outbox)──>  [ FastAPI Backend ]
  - capture/ (OpenCV)                                                              - api/v1/ (Routers)
  - detection/ (MediaPipe, EAR/MAR/PERCLOS/HeadPose)                               - services/ (Business Logic)
  - alerts/ (Non-blocking Audio + Snapshot)                                        - repositories/ (SQLAlchemy)
  - sync/ (Offline Outbox + Heartbeat)                                             - core/ (Auth JWT, Config)
                                                                                         │
                                                                                         ▼
                                                                               [ PostgreSQL / SQLite ]
                                                                                         ▲
[ Web App (React + Vite + Tailwind) ] <──(REST API + SSE Live Alerts)────────────────────┘
  - Admin Fleet Portal
  - Driver Portal (Responsive Mobile-first)
```
**Lý do chọn kiến trúc này:**
- **Không overengineering:** 1 Backend FastAPI duy nhất (không Microservices, không Kafka/RabbitMQ), dễ chạy bằng 1 lệnh hoặc `docker compose up`.
- **Sửa triệt để lỗi kiến trúc cũ:** Edge không bao giờ chạm trực tiếp vào Database; mọi logic nghiệp vụ và bảo mật tập trung tại Backend.
- **Khớp hoàn toàn** với định hướng đã ghi trong `ChuyenDe04` (`README.md`, `ARCHITECTURE.md`).

### 5.2. Tech Stack đề xuất
- **Edge AI Core:** Python 3.11, OpenCV, MediaPipe Face Mesh, NumPy, SciPy, Pygame/pyttsx3, SQLite3 (Outbox), `httpx`/`requests`.
- **Backend API:** Python 3.11, **FastAPI**, Pydantic v2, SQLAlchemy 2.0, Alembic, `passlib[bcrypt]`, `python-jose` (JWT), `pytest` + `httpx` (`TestClient`).
- **Database:** **PostgreSQL** (chạy Docker local hoặc Supabase, có thể dùng SQLite in-memory cho Unit/Integration Test siêu nhanh).
- **Frontend Web:** **React 18 + Vite + Tailwind CSS** (hỗ trợ Responsive cho cả Desktop Admin lẫn màn hình điện thoại của Tài xế).

---

## 6. Đề xuất Tổ chức Dự án mới, Git Workflow & Phân công 2 Thành viên

### 6.1. Chiến lược Git & Bảo toàn dữ liệu cũ
- `D:\PROJECT\DACN1` giữ nguyên hoàn toàn làm thư mục tham chiếu (không đụng chạm).
- Trên repo `ChuyenDe04` (`D:\PROJECT\CHUYENDE`):
  - Giữ nguyên thư mục `chapter-01-*` đến `chapter-04-*` (tài liệu học phần đã nộp/làm trước đó).
  - Tạo nhánh `develop` từ `main`; mọi công việc mới thực hiện trên `feature/<ten-chuc-nang>` và `docs/<phase-x>` rồi tạo Pull Request merge vào `develop` trước khi release lên `main`.
  - Mã nguồn tái xây dựng mới sẽ tổ chức gọn gàng trong `src/` (hoặc `backend/`, `edge/`, `frontend/`) sau khi hoàn tất Phase 4 & được duyệt ở Phase 5.

### 6.2. Phân công công việc cho 2 Thành viên (Xuyên suốt 10 Phase)
| Vai trò | Phạm vi phụ trách chính | Trách nhiệm trong Phase 0 → Phase 4 | Trách nhiệm trong Phase 5 → Phase 9 |
| :--- | :--- | :--- | :--- |
| **MEMBER_01** *(Technical Lead / Backend & Edge)* | Kiến trúc, Database, Backend API, Auth/RBAC, Edge AI Core, Backend Testing, Code Review | Thiết kế Architecture, ERD, API Spec, Security Design; đồng biên soạn PRD & Feature Spec | Khởi tạo Backend/Edge, lập trình FastAPI + DB + Edge CV pipeline, viết Unit/Integration Test Backend & Edge, review code |
| **MEMBER_02** *(Frontend Lead / QA & Docs)* | UI/UX, User Flow, Wireframe, Frontend Web, Responsive, System/E2E Testing, Docs & Demo | Thiết kế User Flow, Sitemap, Wireframe, Design System; đồng biên soạn Product Discovery & User Stories | Khởi tạo Frontend React, tích hợp API & SSE realtime, xây dựng Test Plan/Test Cases/Test Report, chuẩn bị Tài liệu, Slide & Demo |

---

## 7. Kế hoạch Tái xây dựng 10 Phase (Lộ trình tổng thể)

| Phase | Tên giai đoạn | Đầu ra chính | Gate chuyển Phase |
| :---: | :--- | :--- | :--- |
| **0** | Khảo sát dự án cũ *(Hiện tại)* | `docs/analysis/OLD_PROJECT_AUDIT.md` | 2 thành viên xác nhận phạm vi giữ/bỏ & mục UNKNOWN |
| **1** | Product Discovery | `docs/analysis/PRODUCT_DISCOVERY.md` + `docs/ai-evidence/01-*` | Chốt bài toán, Personas, phạm vi MVP & Non-goals |
| **2** | Requirement Engineering | Bộ 7 file trong `docs/requirements/` + `docs/ai-evidence/02-*` | Kiểm tra nhất quán PRD ↔ User Stories ↔ AC |
| **3** | UI/UX Design | `docs/design/` (User Flow, Sitemap, Wireframe, Design System) | Duyệt trải nghiệm theo từng vai trò |
| **4** | System Architecture | `docs/architecture/` (ADR, UML, ERD, DB Schema, API Spec, Security) | Khóa kiến trúc, DB Schema & API Contract |
| **5** | Project Initialization | Khởi tạo khung Backend, Edge, Frontend, `.env.example`, Git & Team docs | Chạy được Hello World / Healthcheck cả 3 tầng |
| **6** | AI-Assisted Implementation | Triển khai từng Feature theo quy trình 10 bước + `docs/ai-evidence/06-*` | Hoàn thiện toàn bộ tính năng Must Have (MVP) |
| **7** | Refactoring & AI Code Review | `docs/quality/CODE_REVIEW.md`, `REFACTORING_LOG.md` | Xử lý hết lỗi Critical/High & Code Smells |
| **8** | Testing & QA | `docs/testing/` (`TEST_PLAN`, `TEST_CASES`, `TEST_REPORT`) | Chạy test thực tế đạt tỷ lệ Pass yêu cầu |
| **9** | Documentation, Deployment & Demo | Bộ tài liệu kỹ thuật, Deployment Guide, Kịch bản Demo, Báo cáo cuối kỳ | Sản phẩm chạy ổn định, sẵn sàng bảo vệ |
