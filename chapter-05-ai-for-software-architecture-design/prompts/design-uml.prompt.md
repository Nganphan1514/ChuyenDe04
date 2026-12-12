# Prompt P5.2 — Design SleepAlert UML Diagrams (Use Case, Sequence, Activity, Class)

## Role
Act as a Senior Software Systems Analyst & UML Architect specializing in safety-critical IoT/Edge-to-Cloud web systems.

## Context
Read the locked project artifacts before generating diagrams:
- `chapter-02-prompt-engineering/docs/project-context.md`
- `docs/requirements/PRD.md`
- `docs/requirements/USE_CASES.md`
- `docs/architecture/ARCHITECTURE_OVERVIEW.md`

## Task
Produce a complete, consistent set of **Mermaid UML diagrams** for `docs/architecture/UML_DIAGRAMS.md` covering all 4 standard views of the SleepAlert MVP:
1. **Use Case Diagram:** Show exactly 3 actors (`ADMIN`, `DRIVER`, `Edge Camera Unit`) and map every MVP use case (Auth, Drivers & QR CCCD, Vehicles & Conflict-Free Schedules, Live SSE Alert Monitoring & Lifecycle, Camera Health Heartbeat, Driver Portal Incidents & Notifications).
2. **Sequence Diagrams (minimum 3 critical flows):**
   - *Flow A — End-to-End Drowsiness Detection & Offline-First Sync:* `Edge CV` → `OfflineOutbox (SQLite WAL)` → `POST /api/v1/internal/alerts (X-Device-Key, idempotent event_id)` → `PostgreSQL` → `SSEManager` → `Admin Dashboard (GET /api/v1/events/stream)`.
   - *Flow B — Fail-Closed JWT Login, Refresh & Revocation:* `Browser` → `POST /api/v1/auth/login` → `POST /api/v1/auth/refresh` → `POST /api/v1/auth/logout (token_version += 1)` → subsequent request rejected `HTTP 401`.
   - *Flow C — Admin Conflict-Free Schedule Assignment:* `Admin UI` → `POST /api/v1/schedules` → overlap check `[start_time, end_time)` → `HTTP 201` or `HTTP 409 Conflict`.
3. **Activity Diagram:** Edge 3-second `EyeCalibration` (`0.75 * median(EAR_base)`) → 4-state priority classifier (`DROWSY` → `DISTRACTED` → `FATIGUED` → `AWAKE`) + `0.5s` hysteresis latch + `FACE_LOST` / `LOW_LIGHT` fail-safe + non-blocking audio + async outbox enqueue.
4. **Class Diagram:** Core domain entities (`User`, `Driver`, `Vehicle`, `CameraDevice`, `Schedule`, `DrivingSession`, `AlertEvent`, `Incident`, `Notification`, `AuditLog`) with multiplicities and key methods/attributes, aligned 100% with the normalized database schema.

## Constraints
- Only 2 human roles (`ADMIN`, `DRIVER`); do NOT include legacy `DACN1` roles (e.g., `STAFF`, `MANAGER`, `SUPER_ADMIN`).
- Edge device communicates ONLY via Backend REST API with `X-Device-Key` (never directly to PostgreSQL).
- Every diagram must be valid GitHub-flavored Mermaid syntax (quote node labels containing special characters).

## Output Format
Markdown document (`docs/architecture/UML_DIAGRAMS.md`) organized into 4 numbered sections with a brief Vietnamese engineering explanation under each diagram.

## Verification Checklist
- [ ] All endpoint paths match `docs/architecture/API_SPECIFICATION.md`.
- [ ] All table/entity names match `docs/architecture/DATABASE_SCHEMA.md`.
- [ ] Zero legacy `DACN1` entities (no Face 128D embeddings, no Expo push tokens).
- [ ] Mermaid blocks render cleanly without syntax errors.
