# P8.1 & P8.2 — Thiết kế Kế hoạch Kiểm thử, Test Tự động & Benchmark AI cho SleepAlert

## Phạm vi & Mục tiêu
Dựa trên `docs/requirements/PRD.md` (`MVP-01` → `MVP-14`) và `docs/requirements/ACCEPTANCE_CRITERIA.md`, thiết kế và triển khai đầy đủ 4 tầng kiểm thử:

1. **Unit Tests Edge CV & Outbox (`tests/unit/`, `tests/test_metrics.py`):**
   - Kiểm tra công thức `EAR`, `MAR`, `PERCLOS`, ngoại lệ thiếu landmark/mẫu số bằng 0.
   - Kiểm tra `EyeCalibration` 3s (`median × 0.75`), `DrowsinessAnalyzer` (microsleep 1.5s, latch 0.5s, distraction, yawning, `FACE_LOST` 3s, `LOW_LIGHT`), và SQLite Outbox (`PENDING → SENT / DEAD_LETTER`, idempotent `event_id`).
2. **Integration & Security Tests Backend (`tests/integration/`):**
   - Kiểm tra JWT login/refresh/logout/change-password, brute-force rate-limit `429`, 2-role RBAC, Anti-IDOR, QR CCCD parser, chống trùng lịch `409`, idempotent alert `201/200`, devices CRUD, notifications history, `driving_sessions`, và SSE thread-safety.
3. **Frontend Unit Tests & Responsive QA (`frontend/src/**/__tests__/`, Chromium `375px`/`1440px`):**
   - Vitest cho `ProtectedRoute`, `fleetTime`, `StatusBadge` + kiểm thử trình duyệt thực tế không tràn ngang, nút chạm mobile $\ge 44$ px.
4. **Đánh giá Định lượng Edge AI (`scripts/benchmark_edge_cv.py`):**
   - Đo Accuracy, Precision, Recall, F1, FPR và Latency/FPS trên 7 kịch bản chuẩn hóa 30 FPS; ghi rõ ranh giới giữa dữ liệu tổng hợp và phần cần xác minh trên phần cứng thật.
