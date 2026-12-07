# SleepAlert Product Requirements (PRD — Chapter 3 Baseline)

> **Provenance**
> - **Source prompts:** [P3.1 — Create product requirements](../prompts/create-product-requirements.prompt.md) and [P3.2 — Review product requirements](../prompts/review-product-requirements.prompt.md)
> - **Artifact status:** `Accepted & Updated (MVP Locked — 2026-12-07)`
> - **Human action:** `MEMBER_01` aligned all 14 MVP requirements (`MVP-01` → `MVP-14`) with the locked Phase 0/1 decisions, synchronized with [docs/requirements/PRD.md](../../docs/requirements/PRD.md), and resolved conflicts at Review Gate `P3.2`.

## 1. Product Goal

Deliver an **Edge-First Active Safety & Fleet Monitoring System** (`SleepAlert`) that detects commercial driver drowsiness and distraction locally in $< 500$ms without cloud dependency, guarantees zero event loss via an offline SQLite Outbox, and provides a 2-role (`ADMIN`, `DRIVER`) FastAPI + PostgreSQL + React Web Responsive fleet platform including **Vietnamese QR CCCD** driver onboarding.

## 2. Prioritized Functional Requirements (MoSCoW — `MVP-01` → `MVP-14`)

### Must Have (Core MVP)
- **`MVP-01` (Dynamic 3s Eye Calibration):** Sample eye landmarks for 3.0s at session start to compute median $EAR_{base}$ and personal threshold $EAR_{thresh} = 0.75 \times EAR_{base}$.
- **`MVP-02` (Rule-Based Multi-Metric Biometric Analysis):** Compute `EAR`, `MAR`, `PERCLOS` (300-frame sliding window), and `Head Pose` (Pitch/Yaw via `solvePnP`) at $\ge 25$ FPS and classify into 4 states: `AWAKE`, `DISTRACTED`, `FATIGUED`, `DROWSY`.
- **`MVP-03` (Non-Blocking Multi-Stage Acoustic Alerts):** Asynchronous audio queue (`pygame` + Vietnamese TTS) triggering Level 1 fatigue reminders and Level 2 critical siren within $\le 500$ms without dropping camera FPS.
- **`MVP-05` (Edge Fail-Safe):** Trigger `FACE_LOST` alert if face landmarks vanish $> 3.0$s and low-light warning when frame brightness $V_{mean} < 30$.
- **`MVP-06` (Snapshot, SQLite Offline Outbox & Heartbeat):** Capture single-frame violation JPEG, enqueue in local SQLite Outbox with UUID `event_id` (retry + `DEAD_LETTER`), sync idempotently to Backend via `X-Device-Key`, and send device heartbeats every 20s.
- **`MVP-07` (JWT Auth, Fail-Closed Revocation, 2-Role RBAC & IDOR Guard):** Login, refresh, logout with `bcrypt`, Access (30m) + Refresh (7d) JWT, fail-closed `token_version` & `is_active` validation, strict `ADMIN`/`DRIVER` guards, and server-derived `driver_id` anti-IDOR.
- **`MVP-08` (Driver Management & Vietnamese QR CCCD Scanner):** Admin CRUD for drivers with atomic `user + driver` transaction, CCCD/license masking in list views, and `POST /api/v1/drivers/parse-cccd-qr` parsing Vietnamese CCCD QR strings (with manual fallback).
- **`MVP-09` (Vehicles & Conflict-Free Schedules):** Admin CRUD for vehicles (unique license plate, default driver) and schedules with strict interval overlap prevention `[start_time, end_time)` on both `driver_id` and `vehicle_id` (HTTP `409 Conflict`).
- **`MVP-10` (Alert Lifecycle, Snapshot Guard & SSE Realtime):** Idempotent `POST /api/v1/internal/alerts`, lifecycle transitions `NEW → ACKNOWLEDGED → RESOLVED / FALSE_ALARM` with `audit_logs`, ownership-checked `GET /api/v1/snapshots/{filename}`, and real-time `GET /api/v1/events/stream` SSE push.
- **`MVP-11` (Camera Device Health Monitoring):** Receive heartbeats (`POST /api/v1/internal/heartbeat`) and classify devices into `ONLINE_HEALTHY`, `ONLINE_DEGRADED`, and `OFFLINE`.
- **`MVP-13` (Web Admin Fleet Portal — Desktop-first):** Live SSE dashboard, alert lifecycle actions, device health monitor, drivers + browser QR CCCD scanner, vehicles, schedules, and incident handling.
- **`MVP-14` (Web Driver Portal — Mobile-first Responsive):** Mobile browser portal (`375px+`) for schedules, alert history with authorized snapshots, notifications, incident submission, and self-profile updates.

### Should Have (High-Value MVP)
- **`MVP-04` (Async Location-Aware Rest-Stop Recommendation):** When repeated fatigue occurs within 15 minutes, query cached/Nominatim nearest rest stop asynchronously and announce via Vietnamese voice (with offline fallback list).
- **`MVP-12` (Incidents & Manager Notifications):** Drivers submit incidents and admins respond/close them; admins send notifications to drivers with read-receipt tracking.

### Could Have (Post-MVP Candidates)
- Basic CSV export of monthly alert summaries for fleet safety meetings.
- Configurable per-vehicle sensitivity presets on Admin UI.

### Won't Have (Explicit Exclusions)
- Face Recognition 128D (`dlib`) / wrong-driver detection.
- Standalone Mobile App (React Native / Expo).
- SVM / custom ML model training.
- Multi-company / multi-branch / 6-role RBAC.
- Violation appeals, pre-trip safety checklists, PDF report export, vehicle CAN-bus/AEB control, or 24/7 cloud video streaming.

## 3. Acceptance Signals

End-to-end verification: Admin scans QR CCCD → creates driver → assigns vehicle & non-overlapping schedule → Edge calibrates 3s → driver closes eyes $\ge 1.5$s → local siren fires in $\le 500$ms → snapshot persisted to SQLite Outbox & synced idempotently → Admin receives SSE toast in $< 2$s and resolves alert → Driver views alert & snapshot on mobile browser while blocked (`403`) from viewing other drivers' data.
