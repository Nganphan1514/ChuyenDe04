# Chapter 7 — AI-Assisted Code Review & Refactoring (GUIDELINE)

> **Project:** SleepAlert (Chuyên đề 4)  
> **Owners:** `MEMBER_01` (Backend & Edge Core Review/Refactor) & `MEMBER_02` (Frontend React Review/Refactor)

## Review Checklist
1. **Security:** JWT fail-closed validation, IDOR protection, upload size/content validation, path traversal guard, production secret fail-fast.
2. **Performance & Database:** Eliminate SQL N+1 queries via `joinedload`, proper indexing, non-blocking audio/network on Edge.
3. **Reliability & Crash Safety:** SQLite WAL mode on Edge Outbox, timezone-safe schedule conflict comparison, siren queue priority.
4. **Maintainability:** PEP 8, type hints, zero unused imports, single-responsibility modules (no God-files), shared UI components.

## Artifacts
- [docs/quality/CODE_REVIEW.md](../docs/quality/CODE_REVIEW.md)
- [docs/quality/REFACTORING_LOG.md](../docs/quality/REFACTORING_LOG.md)
- [docs/ai-evidence/08-code-review/EVIDENCE_08_CODE_REVIEW.md](../docs/ai-evidence/08-code-review/EVIDENCE_08_CODE_REVIEW.md)
