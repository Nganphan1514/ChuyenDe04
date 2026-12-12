# Prompt P5.3 — Design SleepAlert Normalized ERD & PostgreSQL 16 Database Schema

## Role
Act as a Principal Database Architect designing a clean, 3NF-normalized PostgreSQL 16 schema for a fleet safety monitoring platform.

## Context
Read:
- `docs/analysis/OLD_PROJECT_AUDIT.md` (specifically the audit findings on `DACN1`'s bloated 29-table schema, missing foreign keys, and duplicate event logging)
- `docs/requirements/PRD.md`
- `docs/architecture/ARCHITECTURE_OVERVIEW.md`

## Task
Design the **10-table normalized PostgreSQL 16 schema** and Mermaid `erDiagram` for `docs/architecture/DATABASE_SCHEMA.md`:
1. `users` — authentication credentials (`password_hash`), role (`ADMIN`/`DRIVER`), `is_active`, `token_version` (fail-closed JWT revocation).
2. `drivers` — 1:1 with `users`, Vietnamese CCCD (`cccd_number` UNIQUE), license class, status, QR metadata.
3. `vehicles` — `license_plate` UNIQUE, vehicle type, status.
4. `camera_devices` — `device_code` UNIQUE, `device_key_hash` (SHA-256), `vehicle_id`, heartbeat telemetry (`last_heartbeat_at`, `last_fps`, `outbox_pending`, `camera_ok`).
5. `schedules` — `driver_id`, `vehicle_id`, `start_time`, `end_time`, `route_name`, `status` (indexed for `[start_time, end_time)` overlap detection).
6. `driving_sessions` — active/completed driving shifts with `calibrated_ear_base`.
7. `alert_events` — `event_id` (UUID v4, `UNIQUE` for idempotent Edge retry), `alert_type`, `severity`, biometric values (`ear_value`, `mar_value`, `perclos_value`, `head_pitch`, `head_yaw`), `snapshot_path`, lifecycle `status`, `resolution_note`.
8. `incidents` — driver-submitted vehicle/route issues with Admin response & resolution status.
9. `notifications` — Admin-to-Driver notifications with `is_read` flag.
10. `audit_logs` — immutable trail of sensitive Admin actions (`actor_user_id`, `action`, `entity_type`, `entity_id`, `detail`, `created_at`).

## Constraints
- Strict 3NF; keep exactly 10 core tables (no over-engineering into 29+ tables).
- Store all timestamps in UTC (`TIMESTAMPTZ` in PostgreSQL, converted to `Asia/Ho_Chi_Minh` at presentation layer).
- Define explicit `FOREIGN KEY` constraints, `UNIQUE` indexes (`event_id`, `cccd_number`, `license_plate`, `device_code`), and composite indexes for high-frequency queries (`schedules(driver_id, start_time, end_time)`, `alert_events(status, occurred_at)`).
- Never store plaintext passwords or plaintext `device_key` in the database.

## Output Format
1. Mermaid `erDiagram` showing all 10 tables and cardinalities.
2. Column-level specification tables (Column, Type, Constraints, Notes) for all 10 tables.
3. Indexing & Idempotency rationale section compatible with SQLAlchemy 2.0 + Alembic migrations.

## Verification Checklist
- [ ] `alert_events.event_id` has a `UNIQUE` constraint supporting Edge offline retry idempotency.
- [ ] `users.token_version` supports instant fail-closed logout and account lock revocation.
- [ ] `camera_devices` stores only `device_key_hash` (SHA-256), never raw keys.
- [ ] Schema maps 1:1 to `backend/app/models/*.py` and Alembic initial migration.
