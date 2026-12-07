# Chapter 8 — AI for Software Testing (GUIDELINE)

> **Project:** SleepAlert (Chuyên đề 4)  
> **Owners:** `MEMBER_01` (Automated Unit & Integration Tests) & `MEMBER_02` (Test Plan, Test Cases, Responsive QA & Test Report)

## Test Strategy
1. **Unit Tests (`tests/unit/`):**
   - `test_edge_metrics.py`: EAR, MAR, PERCLOS formulas, boundary/zero-division safety, `EyeCalibration` 3.0s dynamic threshold.
   - `test_edge_analyzer.py`: 4-state `DrowsinessAnalyzer` (`AWAKE`, `DISTRACTED`, `FATIGUED`, `DROWSY`), siren latch & 0.5s reopen reset, `FACE_LOST` (>3s), `LOW_LIGHT` ($V_{mean} < 30$).
   - `test_offline_outbox.py`: SQLite Outbox enqueue, idempotent duplicate `event_id`, retry counter, `DEAD_LETTER` after `max_retries`, `mark_sent`.
2. **Integration & Security Tests (`tests/integration/`):**
   - `test_auth_rbac_idor.py`: Login, refresh, fail-closed revocation on logout/deactivation (`401`), 2-role RBAC (`403`), snapshot IDOR guard (`403`) & path traversal guard (`400`).
   - `test_drivers_schedules.py`: Vietnamese QR CCCD parser (valid `200`, invalid `422`), driver creation + CCCD masking + duplicate `409`, conflict-free schedule `[start_time, end_time)` overlap rejection (`409`).
   - `test_alerts_devices.py`: Idempotent `POST /internal/alerts` (`201` then `200`), lifecycle transitions + invalid transition `400`, 3-tier device health (`ONLINE_HEALTHY`, `ONLINE_DEGRADED`, `OFFLINE`).

## Execution Command
```powershell
pytest tests/unit/ tests/integration/ -v
```
