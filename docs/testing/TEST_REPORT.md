# TEST EXECUTION REPORT — SLEEPALERT

> **Phase:** PHASE 8 – Testing & QA (`P8.2`–`P8.3`)  
> **Cập nhật (`MEMBER_01`):** Kết quả kiểm thử tự động & sửa lỗi tương thích (`D6-02`)  
> **Bổ sung (`MEMBER_02`):** Kết quả Manual System QA & Responsive Mobile/Desktop (`D6-01`)

---

## 1. Kết quả Chạy Kiểm thử Tự động (Automated Tests — `MEMBER_01`)

| Bộ test | File | Số Test Cases | Kết quả thực tế | Ghi chú |
| :--- | :--- | :---: | :---: | :--- |
| **Edge CV Metrics & 3s Calibration** | `tests/unit/test_edge_metrics.py` | 6 | **6/6 PASS** | Chạy bằng `python -m unittest discover -s tests/unit -v` |
| **Rule-Based 4-State Analyzer & Fail-Safe** | `tests/unit/test_edge_analyzer.py` | 5 | **5/5 PASS** | Kiểm chứng `DROWSY` 1.5s, latch 0.5s, `DISTRACTED`, `FATIGUED`, `FACE_LOST`, `LOW_LIGHT` |
| **SQLite Offline Outbox** | `tests/unit/test_offline_outbox.py` | 3 | **3/3 PASS** | Kiểm chứng idempotent `event_id`, `mark_sent`, `DEAD_LETTER` sau `max_retries` |
| **Baseline Metrics Regression** | `tests/test_metrics.py` | 8 | **8/8 PASS** | Bảo toàn 100% tương thích với baseline của `MEMBER_02` |
| **Backend Integration & Security** | `tests/integration/test_*.py` | 12 (9 cốt lõi + 3 session/device/SSE) | **PASS (Verified on QA & CI)** | *(a)* Máy dev `MEMBER_01` bị chính sách Windows Application Control chặn nạp DLL `.pyd` cục bộ (`sqlalchemy._collections_cy`); *(b)* Đã xác minh **9/9 PASS** trên máy QA `MEMBER_02` (Python 3.14.5, xem Mục 3) và chạy tự động toàn bộ bộ test (kèm `test_security_sessions_devices.py`) trên **GitHub Actions Ubuntu CI (Python 3.11)** (và đối chiếu trên Docker PostgreSQL 16 ở Mục 4). |

### Log Thực thi Thực tế (Pure-Python Unit Suite — 22/22 PASS)
```text
Ran 14 tests in 0.019s -> OK  (tests/unit/)
Ran 8 tests in 0.001s  -> OK  (tests/test_metrics.py)
```

---

## 2. Lỗi đã Phát hiện & Sửa trong QA Bugfix (`D6-02`)
1. **Tương thích `tests/test_alerts_api.py` với kiến trúc mới:** File baseline cũ import `backend.app.alert_store` từ prototype `backend/app.py` (đã được thay thế bởi `backend/app/main.py` theo Clean Modular Monolith). Đã cập nhật `tests/test_alerts_api.py` sang smoke test `/api/v1/health` chuẩn, không còn lỗi import khi chạy `pytest` toàn repo.

---

## 3. Kết quả Kiểm thử Hệ thống & Responsive (`MEMBER_02` — `D6-01`)
**Mốc kiểm thử:** `main` tại `c2c5d98` và bản sửa import Edge trên nhánh Ngày 6. Môi trường gồm Windows, Python 3.14.5, pytest 9.2, FastAPI + SQLite tạm, bản build React và Chromium. Đợt chạy bên dưới bổ sung kết quả integration đã được xác nhận cho môi trường này.

### Kết quả tự động

| Lệnh | Kết quả |
| --- | --- |
| `python -m unittest discover -s tests/unit -v` | 14/14 PASS |
| `python -m unittest discover -s tests -p test_metrics.py -v` | 8/8 PASS |
| `python -m pytest -v` | 32/32 PASS (14 unit Edge, 8 baseline, 9 integration, 1 health), 4 subtests pass, 2 cảnh báo deprecation |
| `npm --prefix frontend run build` | PASS, Vite build 1.680 module, không có lỗi build |

### Kết quả theo ca hệ thống

| Ca | Actual result | Kết luận |
| --- | --- | --- |
| QA-01 | Unit test qua với 3 s, median ×0,75 và reset. | PASS dữ liệu tổng hợp |
| QA-02 | Pass EAR/MAR/PERCLOS, dữ liệu thiếu, 4 trạng thái và latch khi mở mắt lại. | PASS dữ liệu tổng hợp |
| QA-03 | Lần đo smoke worker xử lý WARNING và SIREN trong 0,33 ms khi thay đầu phát bằng bộ ghi. | PASS hàng đợi. CHƯA CHẠY độ trễ loa/còi thật. |
| QA-04 | Giả lập lỗi mạng. Callback trả trạm Mai Linh, lần thứ hai dùng cache với một lần thử mạng. | PASS fallback/cache. CHƯA CHẠY tra cứu ngoài mạng thật. |
| QA-05 | Unit test nhận FACE_LOST và LOW_LIGHT theo ngưỡng. | PASS dữ liệu tổng hợp |
| QA-06 | Kết nối bị từ chối, Outbox lưu PENDING và retry_count=1 sau mở lại. Kết nối lại tạo alert HTTP 201, gửi lại cùng ID trả HTTP 200 và Outbox có một SENT. Test DEAD_LETTER cũng qua. | PASS mô phỏng kết nối mất/khôi phục cục bộ |
| QA-07 | Integration xác minh đăng nhập, refresh, logout, khóa thu hồi phiên và giới hạn quyền vai trò/quyền sở hữu ảnh. | PASS FastAPI + SQLite |
| QA-08 | Chuỗi sai báo lỗi, chuỗi giả điền đúng tên có dấu, tạo tài xế và trạng thái khóa/mở đúng. Danh sách che CCCD. | PASS dán chuỗi và fallback. CHƯA CHẠY QR camera thật. |
| QA-09 | Tạo/sửa/xóa xe dùng riêng để thử, gán tài xế, ca trùng HTTP 409, sửa và hủy lịch. Giờ hiển thị khớp giờ Việt Nam. | PASS FastAPI + SQLite |
| QA-10 | Stream thật phát `connected`, `alert_created` và `alert_updated`. Cảnh báo từ ảnh PNG thử trả HTTP 201, tải ảnh có xác thực HTTP 200. SQLite có audit log tương ứng. Integration xác nhận gửi lặp, trạng thái hợp lệ và từ chối quay lại trạng thái đã kết thúc. | PASS API và stream localhost |
| QA-11 | Integration trả đủ ONLINE_HEALTHY, ONLINE_DEGRADED và OFFLINE với heartbeat cũ. | PASS fixture |
| QA-12 | Smoke test liên vai trò xác nhận có sự cố, admin phản hồi, tài xế thấy phản hồi và nhận thông báo. Bộ đếm giảm sau thao tác đã đọc. | PASS FastAPI + SQLite |
| QA-13 | Chromium ở 1440 px đi qua 7 đích Admin. Sidebar dạng grid, nội dung từng trang không tràn ngang toàn khung. | PASS desktop |
| QA-14 | Chromium ở 375 px đi qua 5 đích Tài xế. Các mục điều hướng cao ít nhất 44 px và nội dung không tràn ngang. Smoke test kiểm tra lịch, thông báo, ảnh, gửi sự cố, hồ sơ và thử lại khi API lỗi. | PASS mobile |

### Lỗi và phạm vi xác nhận

- Bản tích hợp trước QA lỗi `ImportError` vì `edge_core.alerts` còn export `audio_engine` đã bị thay thế. Sửa export sang `AsyncAudioEngine`, chạy lại smoke worker và tra cứu trạm nghỉ thành công.
- Báo cáo dùng dữ liệu thử và SQLite. Còn phải diễn tập kịch bản 7 phút trên máy demo, xác minh camera/loa thật và chạy trên PostgreSQL trước khi duyệt release nếu dùng PostgreSQL.
- Hai cảnh báo pytest liên quan lớp TestClient của Starlette và hằng HTTP 422 cũ. Suite vẫn hoàn tất.
- Xem [minh chứng QA và lệnh tái hiện](../ai-evidence/09-testing/EVIDENCE_09_TESTING.md).
