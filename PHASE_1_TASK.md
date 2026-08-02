# PHASE 1 — Foundation: Auth, SQLite, Dashboard, Scanner, Inventory, Google Sync

## Goal
Build the foundation of AI Commander SaaS: authentication, primary SQLite database, Owner Dashboard (basic version), Packing Scanner module, Inventory module, and background sync to Google Sheets.

---

## Tech Stack (this phase)

**Frontend:** React, Vite, TailwindCSS, TypeScript, html5-qrcode, Lucide Icons, Recharts
**Backend:** Python, FastAPI, SQLAlchemy, Alembic, APScheduler
**Auth:** JWT + refresh token, role-based access
**Database:** SQLite (primary)
**Google Integration:** Google Apps Script (Sheets as background-synced reporting layer, not primary DB)

Do not add Three.js, React Three Fiber, Framer Motion neural-brain animation, OCR, or AI assistant in this phase — those are Phase 2–4.

---

## Roles (this phase)
- Owner
- Packing Team
- Inventory Manager

(Vendor, Supplier, Customer roles scaffold in DB schema but no UI needed yet.)

---

## Database Tables (this phase)
`users`, `vendors` (schema only), `products`, `inventory`, `orders`, `packing_logs`, `scan_history`, `activity_logs`, `settings`

Use SQLAlchemy models + Alembic migrations. Enable SQLite WAL mode (`PRAGMA journal_mode=WAL`) at startup — packing scans and dashboard reads happen concurrently.

---

## Auth Requirements
- JWT access token (short-lived) + refresh token (long-lived, httpOnly cookie or secure storage)
- Role-based route guards: Owner sees everything, Packing Team sees scanner + own packing history, Inventory Manager sees inventory + stock adjustment
- Standard endpoints: `POST /auth/login`, `POST /auth/refresh`, `POST /auth/logout`, `GET /auth/me`

---

## Packing Scanner Workflow

```
Packing Team opens Scanner
  → Camera opens (html5-qrcode)
  → Scan QR/Barcode
  → Extract Order ID
  → POST /scan-order { order_id }
  → FastAPI checks orders table
  → If already Packed → red screen, "Duplicate Scan", error sound
  → If found + not packed → update status = Packed, save scan time,
    decrement inventory, green screen, success sound
  → Dashboard updates live (poll or websocket)
```

### API Endpoint

```
POST /scan-order
Request:  { "order_id": "OD123456" }

Response (success):
{ "success": true, "status": "Packed", "sku": "SKU-01", "qty": 2 }

Response (duplicate):
{ "success": false, "message": "Already Packed" }
```

### Scanner UI
- Top: "Packing Scanner" header
- Center: camera viewfinder
- Bottom: large status card — green "✓ Packed Successfully" or red "Duplicate Scan"
- Below: SKU, quantity, courier, vendor (once matched)
- Buttons: flash toggle, switch camera, manual entry fallback

### Requirements
- Mobile responsive, Android Chrome tested
- Installable as PWA
- Camera permission handling with clear fallback message if denied
- Target under 1.5s scan-to-feedback (SQLite is primary read path — do not round-trip through Google Sheets on this path)
- Offline queue: failed scans store locally, auto-sync when connection returns
- Duplicate prevention enforced server-side, not just client-side

---

## Inventory Module (this phase)
- View running SKU list with current stock
- Manual stock adjustment (Inventory Manager role)
- Auto-decrement on successful pack (from scanner workflow above)
- Low stock flag (threshold configurable per SKU)

---

## Owner Dashboard (basic version this phase)
- Today's orders, packed orders, duplicate-scan count
- Low stock list
- Recent activity feed
- Pull from SQLite directly — no Sheets dependency on this read path

Full AI Business Brain, forecasting, vendor/courier performance charts are Phase 3+. This phase ships the data plumbing and a plain (non-cyberpunk-styled, functional) dashboard shell.

---

## Google Sync (background)
- APScheduler job runs on interval (e.g. every 2–5 min)
- Pushes new/updated rows from `orders`, `inventory`, `packing_logs` to corresponding Google Sheets tabs via Apps Script Web App endpoint
- Sync failures log to `activity_logs`, retry next interval — never block the live app on sync success

---

## Out of Scope for Phase 1
OCR, vendor PDF upload, AI assistant, revenue calculator, neural brain animation, subscriptions/payments, APK build. These are Phase 2 onward — see `ARCHITECTURE.md`.
