# SleepAlert Project Context

> **Provenance**
> - **Source prompt:** [P2.1 — Build reusable project context](../prompts/build-project-context.prompt.md)
> - **Artifact status:** `Accepted & Updated (MVP Locked — 2026-12-07)`
> - **Human action:** `MEMBER_01` updated the reusable project context to reflect all 5 locked MVP decisions from Phase 0 Audit and Phase 1 Product Discovery.
> - **Reproduction note:** Any fresh AI session reading only this document must stay strictly inside the approved boundary below and never invent excluded features.

## Product Boundary

**SleepAlert** is an **Edge-First Active Safety & Fleet Monitoring System** for commercial transportation (freight trucks and long-distance buses), rebuilt from scratch as a Clean Modular Monolith + Decoupled Edge architecture:
1. **Edge Vision Unit (Python — OpenCV, MediaPipe Face Mesh, SQLite Outbox):** Runs 100% locally in-cabin on an RGB/IR driver-facing camera. Performs 3-second dynamic eye calibration, rule-based multi-metric drowsiness/distraction analysis, non-blocking acoustic/voice alerts ($< 500$ms), violation snapshot capture, offline queueing, and periodic heartbeats.
2. **Central Backend API (FastAPI + SQLAlchemy 2.0 + Alembic + PostgreSQL via Docker):** Exposes versioned REST APIs (`/api/v1/*`), fail-closed JWT authentication, 2-role RBAC (`ADMIN`, `DRIVER`), conflict-free fleet scheduling, Vietnamese QR CCCD parsing, idempotent alert ingestion, snapshot access guard, and real-time **Server-Sent Events (SSE)**.
3. **Web Responsive Application (React 18 + Vite + Tailwind CSS):**
   - **Admin Fleet Portal (`ADMIN` — Desktop-first):** Live SSE alert dashboard, alert lifecycle management, 3-tier camera health monitor, driver onboarding with **browser-based Vietnamese QR CCCD scanner** (plus manual fallback), vehicle/schedule management, and incident response.
   - **Driver Portal (`DRIVER` — Mobile-first Responsive):** Accessed via mobile browser for assigned schedules, alert history, notifications, incident reporting, and self-profile updates.

## Approved Decisions & Constraints

- **Stack Lock:** FastAPI + PostgreSQL (Docker) + React (Vite + Tailwind CSS) + Edge Python (OpenCV, MediaPipe, SQLite). No Flask, no MySQL, no React Native/Expo.
- **RBAC & Security (Fail-Closed):**
  - Exactly **2 roles** (`ADMIN`, `DRIVER`) in a single organization.
  - Authentication uses JWT Access Token (30 min) + Refresh Token (7 days) with `bcrypt` password hashing and `token_version` revocation checked **fail-closed** (any DB error or mismatch returns `401 Unauthorized`).
  - Strict **IDOR protection:** Driver endpoints derive `driver_id` solely from the verified JWT token; violation snapshots are served through an authenticated ownership-checked endpoint (`/api/v1/snapshots/{filename}`).
  - Sensitive PII (CCCD / license numbers) is masked in list responses (e.g., `079******345`).
- **Strict Edge-to-Cloud Decoupling:**
  - The Edge unit is **strictly forbidden** from connecting directly to PostgreSQL or importing backend database models.
  - All Edge-to-Backend communication happens over REST API authenticated via `X-Device-Key` header (`POST /api/v1/internal/alerts`, `POST /api/v1/internal/heartbeat`).
  - Offline resiliency is guaranteed via a local **SQLite Offline Outbox** with UUID `event_id` for idempotent deduplication, exponential retry, and `DEAD_LETTER` state.
- **Edge Autonomy & Non-Blocking Performance:**
  - All facial detection, biometric calculation, and alarm triggering run 100% locally ($\ge 25$ FPS, alarm latency $\le 500$ms).
  - Audio playback (`pygame` / Vietnamese TTS) and disk/network I/O run asynchronously on background threads/queues and must never block the video capture loop.
- **Rule-Based Biometric Vocabulary (No SVM/ML):**
  - `EyeCalibration`: 3.0s startup sampling $\rightarrow$ median $EAR_{base}$, threshold $EAR_{thresh} = 0.75 \times EAR_{base}$.
  - `EAR (Eye Aspect Ratio)`: Vertical-to-horizontal eye landmark ratio.
  - `MAR (Mouth Aspect Ratio)`: Vertical-to-horizontal mouth ratio; yawn if $MAR > 0.60$ for $\ge 20$ consecutive frames.
  - `PERCLOS`: Eye-closure ratio over a sliding window of 300 frames ($\sim 10$s at 30 FPS).
  - `Head Pose (Pitch/Yaw)`: 3D head orientation via `cv2.solvePnP`.
  - **4 Driver States:** `AWAKE`, `DISTRACTED` (Pitch $< -20^{\circ}$ for $\ge 2.0$s or $|\text{Yaw}| > 25^{\circ}$ for $\ge 2.5$s), `FATIGUED` ($0.15 \le \text{PERCLOS} < 0.25$ or repeated yawning), `DROWSY` (eyes closed $\ge 1.5$s or $\text{PERCLOS} \ge 0.25$).
  - **Fail-Safe:** `FACE_LOST` alert if face disappears $> 3.0$s; low-light warning if frame $V_{mean} < 30$.
- **Retained High-Value Feature — Vietnamese QR CCCD Scanner:**
  - Admin web portal scans Vietnamese citizen ID QR codes (`SoCCCD|SoCMND|HoTen|NgaySinh(DDMMYYYY)|GioiTinh|DiaChi|NgayCap`), parses them via `POST /api/v1/drivers/parse-cccd-qr`, and auto-fills driver creation forms (with manual input fallback).
- **Privacy (Zero Raw Video Streaming):** Continuous video streaming to the cloud is forbidden. Only discrete violation telemetry and single-frame JPEG snapshots (stored on filesystem, never as DB `BYTEA`) are transmitted.

## Explicit Exclusions (Out-of-Scope for MVP)

Do **not** design, code, or suggest any of the following in this MVP:
1. **No Face Recognition 128D (`dlib`)** or unauthorized-driver / wrong-vehicle biometric matching.
2. **No SVM or custom ML model training/inference** (use rule-based multi-metric thresholds only).
3. **No standalone Mobile App** (React Native / Expo / Flutter) — `DRIVER` uses Mobile-first Web Responsive.
4. **No multi-company, multi-branch, multi-fleet, or 6-role RBAC hierarchy.**
5. **No violation appeals workflow, pre-trip safety checklists, or PDF report generation.**
6. **No vehicle hardware control** (AEB, steering, CAN bus) and **no cloud video streaming.**

## Source Precedence

1. Human-approved locked decisions and this `project-context.md`.
2. Approved [project-brief.md](../../chapter-01-ai-in-software-engineering/docs/project-brief.md) and [PRODUCT_DISCOVERY.md](../../docs/analysis/PRODUCT_DISCOVERY.md).
3. Approved Chapter 3 requirements (`chapter-03-*/docs/` and `docs/requirements/`).
4. Chapter 5 architecture, ERD, API specification, and security design (`docs/architecture/`).
5. Codebase, tests, and configuration.

When sources conflict, escalate the conflict immediately. Never re-introduce excluded legacy `DACN1` features.
