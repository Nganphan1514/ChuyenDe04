# SleepAlert Feature Specification (Chapter 3 Baseline)

> **Provenance**
> - **Source prompt:** [P3.3 — Create feature specification](../prompts/create-feature-specification.prompt.md)
> - **Artifact status:** `Accepted & Updated (MVP Locked — 2026-12-07)`
> - **Synchronized with:** [docs/requirements/FEATURE_SPECIFICATION.md](../../docs/requirements/FEATURE_SPECIFICATION.md)

## 1. Edge AI Calibration, Multi-Metric Detection & Fail-Safe (`MVP-01`, `MVP-02`, `MVP-05`)
- **Camera Input:** 720p @ 30 FPS via OpenCV + MediaPipe Face Mesh (468 landmarks).
- **Dynamic Calibration (3.0s):** On startup (or keypress `2`), collects valid EAR samples for 3.0s while driver faces forward; sets $EAR_{base} = \text{median}(\text{EAR})$, $EAR_{thresh} = 0.75 \times EAR_{base}$.
- **Rule-Based 4-State Classification (No SVM):**
  - `AWAKE`: Normal operation.
  - `DISTRACTED`: `pitch < -20°` for $\ge 2.0$s OR `|yaw| > 25°` for $\ge 2.5$s.
  - `FATIGUED`: `0.15 <= PERCLOS < 0.25` (over 300-frame window, active once $\ge 120$ frames collected) OR `MAR > 0.60` for $\ge 20$ consecutive frames (yawn).
  - `DROWSY`: `EAR < EAR_thresh` continuously for $\ge 1.5$s OR `PERCLOS >= 0.25`.
- **Fail-Safe:** `FACE_LOST` chime if no face detected for $> 3.0$s; low-light indicator if mean HSV V-channel $V_{mean} < 30$.

## 2. Non-Blocking Audio & Async Rest-Stop Service (`MVP-03`, `MVP-04`)
- `AsyncAudioEngine` uses `queue.Queue` + dedicated worker thread (`pygame` siren + `pyttsx3`/cached Vietnamese audio) so capture loop stays $\ge 25$ FPS and alert latency stays $\le 500$ms.
- `RestStopService` runs asynchronously when $\ge 2$ fatigue/drowsy warnings occur within 15 minutes, caching coordinates for 10 minutes with an offline static Vietnamese highway rest-stop fallback.

## 3. SQLite Offline Outbox, REST Sync & Heartbeat (`MVP-06`, `MVP-11`)
- Edge **never** connects to PostgreSQL. Every `DROWSY` / `FATIGUED` / `DISTRACTED` event generates a UUID `event_id`, captures an un-annotated JPEG snapshot, and writes a `PENDING` row to local SQLite Outbox.
- Background sync worker posts multipart `POST /api/v1/internal/alerts` with `X-Device-Key` every 15s (max retries → `DEAD_LETTER`).
- Heartbeat worker sends `POST /api/v1/internal/heartbeat` every 20s (FPS, camera status, outbox pending count). Backend classifies device health: `ONLINE_HEALTHY` ($\le 60$s, FPS $\ge 20$, pending $< 10$), `ONLINE_DEGRADED` ($\le 60$s, low FPS or backlog), `OFFLINE` ($> 60$s).

## 4. Auth, RBAC, IDOR Guard & Vietnamese QR CCCD (`MVP-07`, `MVP-08`)
- JWT Access (30m) + Refresh (7d), `bcrypt`, fail-closed `token_version` + `is_active` check on every protected request.
- `POST /api/v1/drivers/parse-cccd-qr` parses `SoCCCD|SoCMND|HoTen|NgaySinh(DDMMYYYY)|GioiTinh|DiaChi|NgayCap`, formats date to `YYYY-MM-DD`, and suggests a normalized ASCII username.
- Driver creation creates `users` + `drivers` atomically in 1 DB transaction; duplicate username/CCCD returns `409 Conflict`.

## 5. Fleet Scheduling, Alert Lifecycle & Web Portals (`MVP-09`, `MVP-10`, `MVP-12`, `MVP-13`, `MVP-14`)
- Schedule creation/update rejects overlapping `[start_time, end_time)` for the same `driver_id` or `vehicle_id` with `409 Conflict`.
- Alert lifecycle: `NEW → ACKNOWLEDGED → RESOLVED` or `NEW → ACKNOWLEDGED → FALSE_ALARM` (or direct `NEW → RESOLVED / FALSE_ALARM` with mandatory note), recorded in `audit_logs`.
- Real-time SSE (`GET /api/v1/events/stream`) notifies `ADMIN` UI immediately with toast + snapshot preview; `GET /api/v1/snapshots/{filename}` enforces ownership (`ADMIN` or owning `DRIVER`).
- `DRIVER` uses Mobile-first Web Responsive (`375px+`) with Bottom Navigation and $\ge 44$px touch targets.
