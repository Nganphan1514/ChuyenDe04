# SleepAlert Project Brief

> **Provenance**
> - **Source prompt:** [P1.1 — Clarify project idea](../prompts/clarify-project-idea.prompt.md)
> - **Artifact status:** `Accepted & Updated (MVP Locked — 2026-12-07)`
> - **Human action:** `MEMBER_01` & `MEMBER_02` audited the legacy `DACN1` project, locked 5 MVP scope decisions, and synchronized this brief with [PRODUCT_DISCOVERY.md](../../docs/analysis/PRODUCT_DISCOVERY.md).
> - **Reproduction note:** This brief reflects the locked SleepAlert MVP baseline for Chuyên đề 4 (2-student team, Clean Modular Monolith + Edge-First architecture).

## Problem Statement

Long-haul truck and bus drivers face severe fatigue, microsleep, and distraction risks during extended night shifts (22:00–05:00) and post-lunch hours (13:00–15:00). Existing market solutions and legacy prototypes (`DACN1`) suffer from three core bottlenecks:
1. **High-latency or connectivity-dependent monitoring:** Cloud video streaming consumes 4G bandwidth, breaches driver privacy, and fails in cellular dead zones (mountain passes, tunnels).
2. **False alarms from single-metric thresholds:** Fixed EAR thresholds trigger frequent false alerts for drivers with narrower eyes or normal blinking, causing drivers to disable the device.
3. **Disconnected fleet operations:** Fleet managers lack real-time visibility into drowsiness alerts, camera device health (Online/Degraded/Offline), conflict-free shift scheduling, and fast error-free driver onboarding.

## Product Vision & Core Job

**SleepAlert** is an **Edge-First Active Safety & Fleet Monitoring System** combining a decoupled Python Edge Vision Unit, a centralized **FastAPI + PostgreSQL** backend, and a **React + Tailwind CSS Web Responsive** application (Desktop-first for `ADMIN`, Mobile-first for `DRIVER`).

The core job of SleepAlert is to:
1. **Monitor driver biometrics locally in real time ($\ge 25$ FPS):** Run 3-second dynamic eye calibration (`EyeCalibration`) and rule-based multi-metric analysis (`EAR`, `MAR`, `PERCLOS 300 frames`, `Head Pose Pitch/Yaw`) 100% locally without wearables.
2. **Trigger immediate non-blocking in-cabin alerts ($< 500$ms):** Escalate graduated Vietnamese voice reminders and critical siren alarms via an asynchronous audio queue, plus location-aware rest-stop suggestions when fatigue repeats.
3. **Guarantee offline resilience & fleet sync:** Capture single-frame violation snapshots, persist events in a local **SQLite Offline Outbox** (with idempotent `event_id` UUID), and sync via REST API (`X-Device-Key`) alongside periodic **Device Heartbeats** — Edge never connects directly to the central database.
4. **Empower fleet managers (`ADMIN`):** Deliver real-time alerts via **Server-Sent Events (SSE)** with snapshots, full alert lifecycle (`NEW → ACKNOWLEDGED → RESOLVED / FALSE_ALARM`), 3-tier camera health monitoring, conflict-free vehicle/driver scheduling, incident handling, and **browser-based Vietnamese QR CCCD scanning** for rapid driver onboarding.
5. **Serve drivers (`DRIVER`) via Mobile-first Web Responsive:** Allow drivers to view assigned schedules, alert history, manager notifications, submit incident reports, and update their profile directly in their mobile browser with strict IDOR protection.

## Locked MVP Scope & Architectural Boundaries

- **Roles (RBAC):** Exactly 2 roles (`ADMIN`, `DRIVER`) within a single organization, authenticated via fail-closed JWT Access + Refresh Tokens (`bcrypt`, `token_version` revocation).
- **Tech Stack:** FastAPI + SQLAlchemy 2.0 + Alembic + PostgreSQL (Docker), React 18 + Vite + Tailwind CSS (Web Responsive), Edge Python (OpenCV, MediaPipe Face Mesh, SQLite Outbox).
- **Retained High-Value Feature from `DACN1`:** **Vietnamese QR CCCD Scanner** on the Web Admin portal (with manual entry fallback) to auto-fill driver onboarding forms.

## Exclusions & Non-Goals

The MVP release deliberately excludes:
- **No Face Recognition 128D (`dlib`)** or unauthorized-driver/wrong-vehicle biometric login.
- **No standalone Mobile App** (React Native / Expo) — replaced by Mobile-first Web Responsive for `DRIVER`.
- **No ML/SVM model training or deployment** — uses transparent, verifiable rule-based multi-metric thresholds.
- **No multi-company / multi-branch / 6-role enterprise RBAC.**
- **No violation appeals, pre-trip safety checklists, or PDF report exports.**
- **No physical vehicle takeover** (AEB, steering, CAN bus) and **no continuous 24/7 raw video streaming** to the cloud (Zero-SaaS-Leakage privacy guarantee).

## Success Signals & End-to-End Journey

Success is verified by an end-to-end safety and operations loop:
- **Driver Onboarding & Scheduling:** Admin scans a Vietnamese CCCD QR code on Web Admin → auto-populates driver profile → assigns vehicle and conflict-free schedule.
- **Startup & Calibration:** Edge camera unit boots → completes 3-second dynamic eye calibration ($EAR_{thresh} = 0.75 \times EAR_{base}$) → runs at $\ge 25$ FPS.
- **Pre-warning & Critical Alarm:** Fatigue (PERCLOS $\ge 0.15$ or yawning) triggers a Vietnamese voice reminder; microsleep (eyes closed $\ge 1.5$s or PERCLOS $\ge 0.25$) or head-down distraction (Pitch $< -20^{\circ}$ for $\ge 2.0$s) triggers immediate non-blocking alarm within $\le 500$ms.
- **Offline Outbox & Realtime SSE:** Violation snapshot and telemetry are saved to SQLite Outbox and synced idempotently via REST API; Web Admin receives an SSE toast with snapshot in $< 2$s and updates alert lifecycle; Driver views history on mobile browser.

## Open Assumptions

- Local/LAN deployment uses `localhost` or local HTTPS so browser `getUserMedia` camera access works for QR CCCD scanning (manual paste/input fallback is always available).
- Hardware camera specs (720p webcam / IR illuminator) are tested with standard USB/laptop cameras during academic defense.
