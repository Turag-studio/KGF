# 10 — Development Roadmap

## Note on the Existing Prototype
A working scan-to-Google-Sheets prototype already exists (camera/type-mode scanner, Apps Script backend) and is live in daily use for packing. Treat it as a **Phase 0.5 pilot** — it validated the packing workflow and confirmed Google Sheets works fine as a backend at pilot scale, but it is not the SaaS architecture. Phase 1 below rebuilds this properly on SQLite; the prototype keeps running until Phase 1's scanner reaches parity, then retires.

---

## Phase 0 — Architecture
- This `/docs` folder (all 11 files)
- Figma design system (`04_UI_DESIGN_SYSTEM.md` structure)
- Database schema finalized (`02_DATABASE_SCHEMA.md`)
- Repo folder structure set up

## Phase 1 — Foundation
- Authentication (JWT + refresh, roles)
- SQLite + Alembic + WAL mode
- Role-based access scaffolding
- Dashboard shell (basic, not yet cyberpunk-styled)

## Phase 2 — Packing Core
- QR/barcode scanner (mobile-first, replaces prototype)
- Inventory module (view, adjust, auto-decrement on pack)
- Google Sheets background sync (APScheduler)

## Phase 3 — Vendor OCR
- Manifest/label upload
- PaddleOCR + Tesseract fallback pipeline
- Order extraction, needs-review flow
- Vendor Portal UI

## Phase 4 — Revenue
- Revenue, expenses, COGS tracking
- Profit/net margin calculator
- Daily/weekly/monthly views

## Phase 5 — AI Assistant
- `AIService` interface, one live provider
- Natural-language business queries
- AI alerts (low stock, performance anomalies)

## Phase 6 — Owner Dashboard Visuals
- Three.js neural-brain animation
- Full cyberpunk styling pass
- Live analytics, demand forecast card

## Phase 7 — SaaS Launch Prep
- Subscriptions, payment gateway integration
- Business onboarding flow
- Plan enforcement (Single User / Multi Vendor)

## Phase 8 — Mobile
- PWA install polish
- Android APK build
- Play Store release

## Phase 9 — Scale
- PostgreSQL migration
- True multi-tenant SaaS (multiple businesses on shared infrastructure)
- Enterprise features (as demand dictates)

---

## Sequencing Notes
- Phase 2 (scanner) must reach real parity with the Phase 0.5 prototype before the prototype retires — no gap where packing team has no working tool
- Phase 3 (OCR) is the first place PaddleOCR/Tesseract choice gets tested against real data — see `07_OCR_PIPELINE.md`
- Phase 5 (AI) picks its launch provider here — update `06_AI_ARCHITECTURE.md` once decided
- Phase 6's visual work is deliberately late — don't let cyberpunk polish delay core functionality landing first
- Phase 9 is only tractable because `business_id` was added to every table back in Phase 1 — see `02_DATABASE_SCHEMA.md`
