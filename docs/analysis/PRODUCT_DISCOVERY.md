# PRODUCT DISCOVERY — SLEEPALERT (PHIÊN BẢN TÁI XÂY DỰNG)

> **Phase:** PHASE 1 – Product Discovery  
> **Phụ trách:** `MEMBER_01` & `MEMBER_02` (Cùng thực hiện)  
> **Đầu vào:** [OLD_PROJECT_AUDIT.md](OLD_PROJECT_AUDIT.md) + 5 Quyết định phạm vi đã chốt tại Gate Phase 0  
> **Trạng thái:** Đã cập nhật & đồng bộ với `chapter-01/docs/project-brief.md` (`MEMBER_01` đã duyệt kỹ thuật)

---

## 1. Vấn đề sản phẩm giải quyết (Problem Statement)
Tai nạn giao thông nghiêm trọng liên quan đến xe tải, xe khách đường dài có nguyên nhân hàng đầu từ **tình trạng buồn ngủ (microsleep)**, **mệt mỏi tích lũy** và **mất tập trung** của tài xế khi chạy đêm hoặc chạy liên tục nhiều giờ.

Các giải pháp hiện tại gặp 3 điểm nghẽn lớn:
1. **Phản ứng muộn hoặc phụ thuộc mạng:** Giải pháp giám sát đẩy video lên Cloud có độ trễ cao, tốn băng thông 4G, mất tác dụng khi xe đi qua đèo/hầm/vùng mất sóng và vi phạm quyền riêng tư tài xế.
2. **Báo động giả gây khó chịu:** Các bộ phát hiện đơn chỉ số (chỉ nhìn ngưỡng EAR cố định) dễ báo sai cho tài xế mắt nhỏ/híp hoặc khi chớp mắt bình thường, khiến tài xế tắt thiết bị.
3. **Thiếu liên kết vận hành đội xe:** Quản lý đội xe không biết kịp thời xe nào đang có tài xế buồn ngủ, thiết bị camera trên xe có đang hoạt động hay đã mất kết nối, cũng như khó nhập liệu hồ sơ tài xế nhanh và chính xác.

---

## 2. Đối tượng người dùng (Target User Personas)

### Persona 1: Tài xế xe đường dài (`DRIVER`)
- **Bối cảnh:** Lái xe tải/xe khách tuyến dài, thường xuyên chạy ca đêm (0h–5h) hoặc đầu giờ chiều (13h–15h), thao tác chủ yếu bằng điện thoại cá nhân trước/sau ca lái.
- **Nhu cầu cốt lõi:**
  - Được đánh thức **tức thì** (< 500ms) bằng âm thanh/giọng nói rõ ràng khi chớm mệt hoặc ngủ gật mà không cần nhìn màn hình.
  - Không bị báo động giả liên tục làm phân tâm.
  - Được gợi ý trạm dừng nghỉ gần nhất khi mệt mỏi kéo dài.
  - Dễ dàng xem lịch chạy, lịch sử cảnh báo và gửi báo cáo sự cố ngay trên trình duyệt điện thoại.
- **Khó khăn hiện tại:** Màn hình chói vào ban đêm gây mỏi mắt; ứng dụng cũ quá nhiều tab rườm rà; ngại bị quay video trực tiếp liên tục về công ty.

### Persona 2: Quản lý vận hành đội xe (`ADMIN`)
- **Bối cảnh:** Điều phối và giám sát an toàn cho toàn bộ tài xế và phương tiện từ trung tâm điều hành (máy tính bàn / laptop).
- **Nhu cầu cốt lõi:**
  - Nhận cảnh báo buồn ngủ/mất tập trung **thời gian thực** kèm ảnh bằng chứng (snapshot) để gọi điện nhắc nhở kịp thời.
  - Theo dõi trạng thái thiết bị camera trên từng xe (Online / Degraded / Offline).
  - Quản lý danh sách tài xế, phương tiện, lập lịch chạy (không bị trùng ca xe/tài xế) và xử lý vòng đời cảnh báo rõ ràng.
  - Tạo nhanh tài khoản tài xế bằng cách **quét mã QR CCCD** giảm sai sót nhập tay.
- **Khó khăn hiện tại:** Giao diện cũ rời rạc, nhiều chức năng thừa (6 vai trò, đa chi nhánh) nhưng thiếu lọc cảnh báo theo trạng thái rõ ràng; hệ thống cũ từng có nguy cơ mất sự kiện khi mất mạng hoặc lỗi bảo mật token.

---

## 3. Giải pháp đề xuất (Proposed Solution)
Xây dựng lại **SleepAlert** từ đầu theo kiến trúc **Edge-First + Clean Modular Monolith**:
1. **Thiết bị biên tại cabin (Edge Vision Unit — Python):**
   - Xử lý hình ảnh **100% cục bộ** (MediaPipe Face Mesh) với **Hiệu chuẩn mắt cá nhân 3 giây** và phân tích đa chỉ số **Rule-based** (`EAR`, `MAR`, `PERCLOS 300 frames`, `Head Pose Pitch/Yaw`).
   - Kích hoạt **cảnh báo âm thanh bất đồng bộ** (Non-blocking Queue) trong `< 500ms`, kèm gợi ý trạm dừng nghỉ gần nhất khi mệt mỏi lặp lại.
   - Chụp ảnh bằng chứng (single-frame snapshot) khi có cảnh báo nghiêm trọng, lưu bền vững vào **SQLite Offline Outbox** khi mất mạng và tự đồng bộ idempotent (`event_id` UUID) qua REST API khi có mạng.
   - Gửi **Device Heartbeat** định kỳ để trung tâm biết thiết bị còn hoạt động.
2. **Backend API tập trung (FastAPI + PostgreSQL):**
   - Tách hoàn toàn Edge khỏi Database (Edge chỉ gọi REST API có `X-Device-Key`).
   - Cung cấp REST API chuẩn hóa (OpenAPI/Swagger), xác thực **JWT Access + Refresh Token** (fail-closed), phân quyền **2 vai trò (`ADMIN`, `DRIVER`)** chống IDOR.
   - Đẩy cảnh báo trực tiếp lên Web Admin qua **Server-Sent Events (SSE)**.
3. **Ứng dụng Web Responsive (React + Vite + Tailwind CSS):**
   - **Cổng Quản trị (`ADMIN` — Desktop-first):** Dashboard realtime (SSE toast + ảnh snapshot), Quản lý vòng đời cảnh báo, Trạng thái thiết bị Camera, Quản lý Tài xế (**tích hợp Quét QR CCCD**), Quản lý Xe, Lập lịch chạy (chống trùng ca), Xử lý báo cáo sự cố.
   - **Cổng Tài xế (`DRIVER` — Mobile-first Responsive):** Xem lịch chạy, xem lịch sử cảnh báo/phiên lái, nhận thông báo từ quản lý, gửi báo cáo sự cố, cập nhật thông tin cá nhân trực tiếp trên trình duyệt điện thoại.

---

## 4. Giá trị sản phẩm (Value Proposition)
- **An toàn tức thời (Edge Autonomy):** Không phụ thuộc 4G/5G cho tính năng cứu sinh tại buồng lái (`< 500ms`).
- **Tôn trọng quyền riêng tư (Zero Raw Video Streaming):** Không stream video liên tục lên máy chủ; chỉ gửi siêu dữ liệu và ảnh chụp tại thời điểm vi phạm.
- **Vận hành tinh gọn & đáng tin cậy:** Phù hợp năng lực nhóm 2 sinh viên, kiến trúc sạch, có kiểm thử tự động, dễ triển khai và demo thực tế.

---

## 5. Phạm vi MVP (In-Scope)

### Nhóm A — Edge AI & Cảnh báo tại buồng lái
- `MVP-01`: Hiệu chuẩn mắt cá nhân 3 giây (`EyeCalibration`) khi bắt đầu ca lái.
- `MVP-02`: Trích xuất & đánh giá đa chỉ số sinh học thời gian thực (`EAR`, `MAR`, `PERCLOS 300 frames`, `Head Pose Pitch/Yaw`) phân loại 4 trạng thái (`AWAKE`, `DISTRACTED`, `FATIGUED`, `DROWSY`).
- `MVP-03`: Cảnh báo âm thanh đa cấp bất đồng bộ (Non-blocking Queue: nhắc nhở nhẹ vs còi báo động khẩn cấp + giọng nói tiếng Việt).
- `MVP-04`: Gợi ý trạm dừng nghỉ gần nhất (bất đồng bộ, có cache tọa độ) khi phát hiện mệt mỏi lặp lại.
- `MVP-05`: Fail-safe tại biên (cảnh báo mất khuôn mặt > 3s, thiếu sáng $V_{mean} < 30$).
- `MVP-06`: Chụp snapshot vi phạm + **SQLite Offline Outbox** (retry, dead-letter, idempotent `event_id`) + **Device Heartbeat** gửi về Backend qua REST API.

### Nhóm B — Backend & Xác thực / Phân quyền
- `MVP-07`: Đăng nhập / Đăng xuất / Refresh Token bằng JWT (bcrypt, fail-closed revocation), phân quyền **2 vai trò (`ADMIN`, `DRIVER`)**, chống IDOR.
- `MVP-08`: Quản lý Tài xế (CRUD + **Quét QR CCCD tự điền thông tin tạo tài khoản**).
- `MVP-09`: Quản lý Phương tiện (CRUD + gán tài xế mặc định) & Lịch chạy (CRUD + **chống trùng lịch tài xế và xe**).
- `MVP-10`: Tiếp nhận & quản lý **Vòng đời Cảnh báo** (`NEW → ACKNOWLEDGED → RESOLVED / FALSE_ALARM`) + đẩy **SSE Realtime** lên Web Admin.
- `MVP-11`: Giám sát sức khỏe thiết bị Camera (`ONLINE_HEALTHY` / `ONLINE_DEGRADED` / `OFFLINE`).
- `MVP-12`: Báo cáo sự cố từ Tài xế & phản hồi của Quản lý; thông báo từ Quản lý tới Tài xế.

### Nhóm C — Giao diện Web Responsive
- `MVP-13`: Web Admin Portal (Dashboard Live SSE, Alerts, Devices, Drivers + QR CCCD Scanner, Vehicles, Schedules, Incidents).
- `MVP-14`: Web Driver Portal (Responsive Mobile-first: Lịch chạy, Lịch sử cảnh báo, Thông báo, Báo cáo sự cố, Hồ sơ).

---

## 6. Ngoài phạm vi MVP (Out-of-Scope / Non-Goals)
Để tránh overengineering và đảm bảo hoàn thành chất lượng cao trong phạm vi học phần:
1. **Không** triển khai Xác thực khuôn mặt 128D (`dlib`) / phát hiện người lạ & sai xe trong MVP.
2. **Không** xây dựng Mobile App riêng (React Native / Expo) — thay bằng Web Responsive cho Tài xế.
3. **Không** huấn luyện/triển khai mô hình ML (SVM) trong MVP — dùng thuật toán Rule-based đa chỉ số minh bạch, dễ kiểm chứng và hiệu chỉnh.
4. **Không** triển khai đa công ty / đa chi nhánh / đa đội xe và 6 vai trò RBAC.
5. **Không** triển khai Khiếu nại vi phạm, Checklist an toàn trước chuyến, Xuất báo cáo PDF.
6. **Không** can thiệp phần cứng xe (phanh tự động AEB, vô-lăng, CAN bus) và **không** stream video thô lên Cloud.

---

## 7. Rủi ro nghiệp vụ & Kỹ thuật (Risks & Mitigations)
| STT | Rủi ro | Mức độ | Biện pháp giảm thiểu |
| :-: | :--- | :---: | :--- |
| 1 | Ánh sáng yếu / tài xế đeo kính làm sai lệch EAR | Cao | Áp dụng Hiệu chuẩn mắt 3s đầu + cảnh báo thiếu sáng ($V_{mean} < 30$) + yêu cầu khoảng thời gian duy trì liên tục (`≥ 1.5s`) mới báo động đỏ. |
| 2 | Mất kết nối Internet trên đường cao tốc / hầm | Cao | Edge hoạt động độc lập 100%; ghi sự kiện vào SQLite Offline Outbox và tự đồng bộ lại (idempotent theo `event_id`). |
| 3 | Trình duyệt chặn Camera khi quét QR CCCD do không có HTTPS | Trung bình | Test trên `localhost` (trình duyệt cho phép camera) hoặc cấu hình HTTPS local khi demo qua LAN; có fallback nhập tay nếu không có camera. |
| 4 | Quy mô công việc vượt quá thời gian của 2 sinh viên | Trung bình | Khóa chặt phạm vi MVP (bỏ Mobile App, Face 128D, đa chi nhánh), ưu tiên hoàn thiện Core Flow trước khi tinh chỉnh UI. |
| 5 | Lỗi bảo mật IDOR hoặc lộ ảnh vi phạm | Cao | Mọi API của `DRIVER` lấy `driver_id` từ JWT token phía server; ảnh snapshot phục vụ qua endpoint có kiểm tra quyền sở hữu. |

---

## 8. Tiêu chí Thành công (Success Metrics)
1. **Hiệu năng Edge AI:** Tốc độ xử lý `≥ 25 FPS` (camera 720p), độ trễ từ lúc đạt ngưỡng ngủ gật (`≥ 1.5s`) đến lúc phát âm thanh cục bộ `≤ 500ms`.
2. **Độ tin cậy Offline:** Khi ngắt mạng Backend, Edge vẫn cảnh báo bình thường, lưu đủ sự kiện vào SQLite Outbox, và tự đồng bộ **không trùng lặp** khi có mạng lại.
3. **Chức năng End-to-End:** Demo trơn tru luồng: *Quét QR CCCD tạo tài xế → Phân công xe & lịch chạy → Chạy Edge Camera (hiệu chuẩn 3s → giả lập ngủ gật 1.5s → phát còi & chụp snapshot) → Web Admin nhận SSE realtime tức thì & xử lý cảnh báo → Tài xế xem lịch sử trên trình duyệt điện thoại*.
4. **Chất lượng phần mềm & Học phần:** Đạt đầy đủ bộ tài liệu 10 Phase, minh chứng AI (`docs/ai-evidence/`), và toàn bộ Unit + Integration Tests chạy Pass thực tế.
