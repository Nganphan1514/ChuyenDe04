# Prompt P5.4 — Design SleepAlert REST API Specification, Fail-Closed Auth & Security Architecture

## Role
Act as an Application Security Architect & API Designer specializing in FastAPI, JWT security, RBAC/IDOR prevention, and Edge-to-Cloud device authentication.

## Context
Read:
- `docs/analysis/OLD_PROJECT_AUDIT.md` (legacy fail-open auth, IDOR gaps, Edge direct-DB vulnerability, CORS wildcard)
- `docs/architecture/ARCHITECTURE_OVERVIEW.md`
- `docs/architecture/DATABASE_SCHEMA.md`

## Task
Produce two tightly aligned documents:
1. **`docs/architecture/API_SPECIFICATION.md`:** Complete REST contract under `/api/v1/*` covering:
   - Auth (`/auth/login`, `/auth/refresh`, `/auth/logout`, `/auth/me`, `/auth/change-password`)
   - Drivers (`/drivers`, `/drivers/me`, `/drivers/parse-cccd-qr`, lock/unlock)
   - Vehicles & Conflict-Free Schedules (`/vehicles`, `/schedules`, `/schedules/me` with `409 Conflict` overlap rules)
   - Alerts, Idempotent Edge Ingest (`POST /internal/alerts` returning `201` on create / `200` on duplicate `event_id`), Alert Lifecycle (`PATCH /alerts/{id}/status`), Realtime SSE (`GET /events/stream`), and Ownership-Guarded Snapshots (`GET /snapshots/{filename}`)
   - Camera Devices & Heartbeat (`/internal/heartbeat`, `/devices`)
   - Driving Sessions (`/sessions/start`, `/sessions/{id}/end`, `/sessions`), Incidents (`/incidents`), and Notifications (`/notifications`, `/notifications/me`)
2. **`docs/architecture/SECURITY_DESIGN.md`:** Threat model & concrete mitigations for:
   - Fail-closed JWT validation (`is_active` + `token_version` checked on every request; DB errors MUST raise `401`)
   - Login brute-force protection (`HTTP 429` after 10 failed attempts / 60s window)
   - 2-role RBAC (`ADMIN`, `DRIVER`) & Anti-IDOR (server derives `driver_id` solely from JWT)
   - Zero JWT-in-URL policy: both `GET /api/v1/events/stream` (SSE via `fetch()` streaming) and `GET /api/v1/snapshots/{filename}` (Axios blob) require `Authorization: Bearer` header — never `?token=`
   - Snapshot upload guard (`<= 5 MB`, JPEG/PNG magic bytes, regex filename validation preventing `../` path traversal)
   - Edge `X-Device-Key` authentication using SHA-256 hash + constant-time `hmac.compare_digest`
   - PII masking (`079******345` for CCCD), explicit CORS whitelist, and `audit_logs`.

## Constraints
- Every endpoint must explicitly specify HTTP method, path, auth mechanism, allowed roles, key status codes (`200`, `201`, `400`, `401`, `403`, `409`, `413`, `422`, `429`), and response contract.
- No wildcard CORS (`allow_origins=["*"]` with credentials).
- No secrets hardcoded in source code; fail-fast startup validation in production mode.

## Output Format
Two structured Markdown files (`API_SPECIFICATION.md` and `SECURITY_DESIGN.md`) ready for direct implementation in `backend/app/api/v1/` and automated security testing in `tests/integration/`.

## Verification Checklist
- [ ] Every endpoint enforces either `require_role(...)`, `get_current_user`, `get_current_driver`, or `verify_edge_device` (except `/health`, `/auth/login`, `/auth/refresh`).
- [ ] No endpoint accepts JWT credentials via URL query parameters.
- [ ] Idempotency contract (`201` vs `200`) and schedule overlap contract (`409`) are explicitly testable.
- [ ] All legacy `DACN1` security flaws are mapped to verified mitigations.
