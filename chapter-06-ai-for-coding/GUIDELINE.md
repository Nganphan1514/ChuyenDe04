# Chapter 6 — AI-Assisted Implementation (GUIDELINE)

> **Project:** SleepAlert (Chuyên đề 4)  
> **Architecture:** Clean Modular Monolith (FastAPI 3-layer + PostgreSQL) + Decoupled Edge Python + React Vite Tailwind Web Responsive

## Implementation Rules
1. **Strict Layer Separation (Backend):**
   - `backend/app/api/v1/`: Routers & HTTP schemas only (no raw SQL or heavy business rules).
   - `backend/app/services/`: Business logic (JWT fail-closed auth, QR CCCD parser, conflict-free schedule validation, idempotent alerts, SSE broadcast).
   - `backend/app/models/`: SQLAlchemy 2.0 ORM models synced with Alembic migrations.
   - `backend/app/core/`: Config (`.env`), DB engine/session, structured logging, global exception handlers, security utilities.
2. **Strict Edge Decoupling (`edge_core/`):**
   - Never import `sqlalchemy` or connect to PostgreSQL.
   - Communicate exclusively via REST API (`X-Device-Key`) and persist locally in SQLite Offline Outbox.
3. **Security First:**
   - Never commit `.env` or hardcoded secrets.
   - Every protected endpoint enforces fail-closed JWT verification (`token_version` + `is_active`), 2-role RBAC (`ADMIN`, `DRIVER`), and server-derived `driver_id` anti-IDOR.
