# 01 — System Architecture

## Tech Stack

| Layer | Choice |
|---|---|
| Frontend | React, Vite, TailwindCSS, TypeScript |
| Icons | Lucide Icons |
| Charts | Recharts |
| Animation | Framer Motion, Lottie, Three.js, React Three Fiber (Owner Dashboard only — see Bundle Split below) |
| Scanner | html5-qrcode |
| Backend | Python, FastAPI |
| Auth | JWT + refresh token, role-based access control |
| Database | SQLite (primary), designed for a clean swap to PostgreSQL later |
| ORM | SQLAlchemy |
| Migrations | Alembic |
| Background jobs | APScheduler |
| Storage | `uploads/`, `invoices/`, `labels/`, `manifest-pdfs/` |
| OCR | PaddleOCR (primary), Tesseract (fallback when PaddleOCR confidence is low) |
| AI | Provider-agnostic interface — see `06_AI_ARCHITECTURE.md` |
| Google integration | Google Apps Script + Google Sheets — reporting/backup/export layer, never primary database |

## Data Flow

```
React (frontend)
  ↓
FastAPI (backend)
  ↓
SQLite (primary — instant queries: inventory, orders, duplicate detection, dashboard)
  ↓
Background Sync (APScheduler)
  ↓
Google Sheets (reporting, backup, export, manual editing)
```

SQLite is the system of record for everything the app reads live. Google Sheets never sits on a request's critical path — it's written to asynchronously, after the fact, for humans who want to open a spreadsheet.

## Database Portability
Use SQLAlchemy's engine abstraction from day one. Do not write raw SQLite-specific SQL in application code. The target is: swapping to PostgreSQL later is a connection-string and Alembic-dialect change, not a rewrite. See `02_DATABASE_SCHEMA.md` for the multi-tenancy column recommendation that also depends on this.

## Concurrency Note
SQLite is single-writer. Packing-floor scans and live dashboard reads happen concurrently once the team is using this daily. Enable WAL mode (`PRAGMA journal_mode=WAL`) at startup before Phase 1 ships — without it, scan latency spikes under concurrent load.

## Bundle Split
The app ships as multiple frontend experiences, not one monolithic bundle:

| Experience | Device | Weight |
|---|---|---|
| Owner Dashboard | Desktop-first | Heavy — Three.js, React Three Fiber, full analytics, neural-brain animation |
| Packing Module | Mobile-first, phones on packing floor | Light — fast QR scanner, minimal animation, no 3D |
| Vendor Portal | Desktop/mobile | Medium — upload flows, OCR status, reports |

Reasoning: packing team scans hundreds of labels a day on phone hardware. Loading Three.js into that bundle for a feature they never see wastes load time and battery. Code-split at the route/app level so each experience only downloads what it needs.

## Performance Targets
- Dashboard queries: under 300ms (achievable because SQLite is the primary read path)
- Scanner scan-to-feedback: under 1.5s end to end (camera decode + API round trip)
- Inventory update: real time, synchronous with scan confirmation
- Google Sheets sync: background, best-effort, never blocks the live app

## Deployment Overview
See `08_DEPLOYMENT.md` for full detail. Summary: Docker containers behind Nginx, Cloudflare in front, hosted on an Ubuntu VPS. PostgreSQL migration and multi-tenant support land in Phase 9 (see `10_DEVELOPMENT_ROADMAP.md`).
