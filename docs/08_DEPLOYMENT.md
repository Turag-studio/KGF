# 08 — Deployment

## Stack
Docker containers, Nginx reverse proxy, Cloudflare in front (DNS, CDN, DDoS protection, SSL), Ubuntu VPS host.

## Container Layout
- `frontend` — built React/Vite static assets, served via Nginx (or a lightweight Node server if SSR needed later)
- `backend` — FastAPI app
- `worker` — APScheduler background jobs (Google Sheets sync, OCR processing, forecast jobs) — separate process from the request-serving backend so a slow OCR job never blocks API responses
- `nginx` — reverse proxy, TLS termination (or terminate at Cloudflare, proxy plain HTTP internally — decide based on Cloudflare plan)

## Environments
- **Development** — local Docker Compose, SQLite file on disk, mock/sandbox AI provider calls to avoid burning API credits during dev
- **Staging** — mirrors production config, separate SQLite file/DB, used to test migrations before they touch real data
- **Production** — Ubuntu VPS, automated backups (below)

## Backups
- SQLite file: scheduled snapshot (e.g. nightly) copied off-server (S3-compatible storage or similar) — a single-file database makes this simpler than most, don't skip it
- Google Sheets sync doubles as a secondary human-readable backup, but is not a substitute for real DB backups (it lags behind by the sync interval and doesn't capture full relational structure)

## Migrations in Production
Alembic migrations run as a deploy step, before the new backend version starts serving traffic. Never run migrations from a developer's machine against production.

## Monitoring & Logging
- `activity_logs` table captures in-app events (scan actions, sync failures, AI queries)
- Server-level logging (FastAPI request logs, worker job logs) to a log file/service — pick a tool when volume justifies it (not needed at Phase 1 scale)
- Alert on: Sheets sync failing repeatedly, OCR job queue backing up, elevated 5xx rate

## Future: PostgreSQL Migration & Multi-Tenant (Phase 9)
Because `01_SYSTEM_ARCHITECTURE.md` and `02_DATABASE_SCHEMA.md` already build on SQLAlchemy abstraction and a `business_id` column on every table, this migration is:
1. Stand up PostgreSQL
2. Point SQLAlchemy engine at it, run existing Alembic migrations
3. One-time data migration script (SQLite → Postgres) per business
4. Cut over

Not a schema redesign — the multi-tenancy groundwork from Phase 1 is what makes this tractable.
