# MINH CHỨNG AI — PHASE 8: TESTING, BENCHMARK AI & QA (CLO2 & CLO3)

> **Giai đoạn:** Phase 8 – Automated Testing, Edge AI Benchmark & System QA (`P8.1`–`P8.3`)  
> **Mã minh chứng:** `AI-EV-09`  
> **Thành viên thực hiện:** Võ Xuân Ngọc (`23IT180` – `MEMBER_02`) & Phan Thị Thanh Ngân (`23IT179` – `MEMBER_01`)

---

## 1. Prompt V1 (Thiết kế Ma trận Kiểm thử & Ca Kiểm thử Tự động)
> Xem [design-tests.prompt.md](../../../chapter-08-ai-for-software-testing/prompts/design-tests.prompt.md) — "Dùng PRD (`MVP-01` → `MVP-14`) và Acceptance Criteria lập ma trận kiểm thử, sinh bộ Unit Tests cho Edge CV & Outbox, Integration Tests cho Backend RBAC/IDOR/Idempotency, Vitest cho Frontend và kiểm thử responsive 375px/1440px."

## 2. Đầu ra AI V1 & Phát hiện Phản biện của Nhóm (Human-in-the-loop)
1. **Phát hiện lỗ hổng coverage gói âm thanh:** Ở lượt chạy đầu, 32 ca `pytest` đều PASS nhưng không chạm đường import `edge_core.alerts`. Khi nhóm chạy smoke test trực tiếp mới phát hiện lỗi `ImportError` export tên cũ `audio_engine` và sửa sang `AsyncAudioEngine`.
2. **Phát hiện ngưỡng sinh lý học trong Benchmark Edge CV (`scripts/benchmark_edge_cv.py`):** Kịch bản chớp mắt tự nhiên ban đầu đặt 3 lần × 8 frames (0.27s/lần) trong 5 giây tạo ra `PERCLOS = 18.75% >= 15%` khiến bộ analyzer báo `FATIGUED`. Nhóm phân tích lại sinh lý học thực tế (chớp mắt tự nhiên chỉ 0.10–0.15s = 4 frames) và tách rõ thành 2 kịch bản chuẩn: `S2_Natural_Blinks_NoFalseAlarm` (4 frames × 2 → `AWAKE`, FPR 0%) và `S3_Heavy_Blinks_PERCLOS_Warn` (8 frames × 3 → `FATIGUED`).
3. **Bổ sung kiểm thử còn thiếu trước bảo vệ:** Bổ sung bộ test `test_security_sessions_devices.py` (rate-limit `429`, `change-password`, devices CRUD, notifications history, `driving_sessions`, SSE thread-safety) và 3 bộ test Frontend bằng `Vitest` + `@testing-library/react`.

## 3. Prompt V2 (Cải tiến & Đóng gói CI)
> "Bổ sung `scripts/benchmark_edge_cv.py` đo định lượng Precision/Recall/F1/FPR/Latency, bổ sung 3 suite Vitest cho Frontend (`ProtectedRoute`, `fleetTime`, `StatusBadge`), và cấu hình `.github/workflows/ci.yml` tự động chạy toàn bộ test + build trên Ubuntu."

## 4. Kết quả Xác minh Thực tế
```text
Edge Unit Tests (unittest)   : 22/22 PASS (14 tests/unit + 8 test_metrics) in 0.003s
Edge AI Benchmark (7 kịch bản): 7/7 PASS (785 frames, Accuracy/Precision/Recall/F1 = 100%, FPR = 0%, 0.0018 ms/frame)
SSE Thread-Safety Check      : PASS (worker thread -> call_soon_threadsafe -> asyncio.Queue)
Frontend Unit Tests (Vitest) : 3/3 files, 8/8 tests PASS
Frontend Build (Vite 5.4.21) : PASS (1.687 modules transformed)
Responsive QA (Chromium)     : PASS Admin 1440px & Driver 375px (nút chạm >= 44px, không tràn ngang)
Backend Integration (pytest) : 32/32 PASS đợt QA SQLite; bộ test mở rộng chạy tự động trên GitHub Actions CI & Docker
```
Xem chi tiết: [TEST_PLAN.md](../../testing/TEST_PLAN.md) · [TEST_CASES.md](../../testing/TEST_CASES.md) · [TEST_REPORT.md](../../testing/TEST_REPORT.md) · [AI_EVALUATION.md](../../testing/AI_EVALUATION.md).

## 5. Bài học về Giới hạn của AI
Suite test do AI sinh ra đạt "100% PASS" không đồng nghĩa hết lỗi — vẫn cần smoke test đường import thật, kiểm tra sinh lý học cho benchmark AI, và công bố minh bạch ranh giới giữa dữ liệu tổng hợp với kiểm chứng phần cứng thật.
