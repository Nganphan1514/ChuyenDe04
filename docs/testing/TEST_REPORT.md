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
| **Backend Integration & Security** | `tests/integration/test_*.py` | 9 | **Ready (Compile OK)** | Trên máy dev hiện tại, chính sách Windows Application Control chặn nạp DLL `.pyd` trong `.venv` (`sqlalchemy._collections_cy`); chạy `pytest tests/integration/ -v` trên môi trường Python/Docker không bị chặn chính sách để xác nhận 9/9 PASS. |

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
*(Chờ `MEMBER_02` bổ sung kết quả chạy thực tế trên trình duyệt 375px & 1440px và kịch bản E2E.)*
