# Chapter 5 — AI for Software Architecture & Design (GUIDELINE)

> **Project:** SleepAlert (Chuyên đề 4)  
> **Owner:** `MEMBER_01` (`P5.1`, `P5.3`, `P5.4`) & `MEMBER_02` (`P5.2` UML Diagrams)

## Objectives
1. Translate locked MVP requirements (`MVP-01` → `MVP-14`) into a clean, non-overengineered **Edge-First + Clean Modular Monolith** architecture.
2. Eliminate all legacy `DACN1` architectural defects (Edge-to-DB direct coupling, God files, fail-open auth, BYTEA image storage, 29 bloated tables).
3. Lock the architectural contract before coding begins in Chapter 6:
   - `P5.1`: [ARCHITECTURE_OVERVIEW.md](../docs/architecture/ARCHITECTURE_OVERVIEW.md) & [ADR.md](../docs/architecture/ADR.md)
   - `P5.2`: `docs/architecture/UML_DIAGRAMS.md` (`MEMBER_02`)
   - `P5.3`: [DATABASE_DESIGN.md](../docs/architecture/DATABASE_DESIGN.md)
   - `P5.4`: [API_SPECIFICATION.md](../docs/architecture/API_SPECIFICATION.md) & [SECURITY_DESIGN.md](../docs/architecture/SECURITY_DESIGN.md)

## Review Gate
Before entering Chapter 6:
- Edge has **zero** direct PostgreSQL imports or connections.
- All 10 normalized PostgreSQL tables map 1-to-1 to the REST API and 14 MVPs.
- Security design enforces fail-closed JWT revocation, 2-role RBAC (`ADMIN`, `DRIVER`), IDOR guards, and `X-Device-Key` authentication.
