# Prompt P5.1 — Design SleepAlert Software Architecture & ADRs

## Context
Read `chapter-02-prompt-engineering/docs/project-context.md`, `docs/analysis/OLD_PROJECT_AUDIT.md`, and `docs/requirements/PRD.md`.

## Task
Design a Clean Modular Monolith + Decoupled Edge architecture for **SleepAlert** tailored to a 2-student team:
1. System component diagram (Edge Python, FastAPI 3-layer backend, PostgreSQL, React Responsive Web).
2. Explicit architectural boundaries resolving every `DACN1` audit issue.
3. At least 5 Architecture Decision Records (ADRs):
   - ADR-01: FastAPI replacing Flask
   - ADR-02: Decoupled Edge REST-only (`X-Device-Key`) replacing direct DB access
   - ADR-03: SQLite Offline Outbox with idempotent `event_id` (UUID v4)
   - ADR-04: Fail-closed JWT (`token_version`) replacing dual Session/JWT & fail-open guard
   - ADR-05: Pure Rule-Based Multi-Metric Detection replacing SVM for MVP

## Constraints
- No microservices, no Kafka/RabbitMQ, no Kubernetes, no Face 128D, no native Mobile App.
- Every design pattern chosen must solve a concrete problem in the MVP.
