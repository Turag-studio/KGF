# AI Commander SaaS — Architecture
Version 1.0

## Project Type
AI-powered multi-vendor inventory and logistics SaaS.

## Target Platforms
- Responsive web app
- PWA
- Android APK (future)
- iOS app (future)

## Design
- Design tool: Figma (primary), Adobe XD (optional, assets only)
- React implementation must match Figma exactly
- Theme: cyberpunk, dark UI, glassmorphism, purple + cyan neon, JARVIS-style, animated neural brain

---

## Tech Stack

| Layer | Choice |
|---|---|
| Frontend | React, Vite, TailwindCSS, TypeScript |
| Icons | Lucide Icons |
| Charts | Recharts |
| Animation | Framer Motion, Lottie, Three.js, React Three Fiber |
| Scanner | html5-qrcode |
| Backend | Python, FastAPI |
| Auth | JWT, refresh token, role-based access |
| Database | SQLite (primary) |
| ORM | SQLAlchemy |
| Migrations | Alembic |
| Background jobs | APScheduler |
| Storage | `uploads/`, `invoices/`, `labels/`, `manifest-pdfs/` |
| OCR | PaddleOCR (primary), Tesseract (fallback only — do not run both live) |
| AI | Provider-agnostic interface. Launch with one provider; Gemini/Claude/OpenAI-compatible/Ollama pluggable later without rework |
| Google integration | Google Apps Script + Google Sheets — reporting/backup/export/manual-edit layer only, never primary database |

---

## Database Architecture

```
React
  ↓
FastAPI
  ↓
SQLite (primary — instant queries, inventory, orders, duplicate detection, dashboard)
  ↓
Background Sync (APScheduler)
  ↓
Google Sheets (reporting, backup, export, manual editing)
```

**Note:** SQLite is single-writer. Enable WAL mode once packing-team scan volume and live-dashboard reads run concurrently, or writes will queue and scan latency will spike. Plan Postgres migration path before multi-vendor plan scales past single-VPS load.

---

## Role-Based Access
- Owner
- Vendor
- Packing Team
- Inventory Manager
- Supplier
- Customer (future)

---

## Database Tables
`users` · `vendors` · `products` · `inventory` · `orders` · `packing_logs` · `scan_history` · `payments` · `expenses` · `revenue` · `notifications` · `activity_logs` · `settings` · `subscriptions`

---

## Feature Modules

### Owner Dashboard
Real-time dashboard, AI business brain, today's revenue, net profit, orders (pending/delivered), inventory (low stock/dead stock), marketplace sales, vendor performance, courier performance, profit margin, revenue chart, demand forecast, AI alerts, recent activity, AI assistant.

### Packing Module
Camera scanner (QR + barcode), duplicate detection, sound feedback, offline queue, flash toggle, manual entry, inventory auto-update, packing history.

### Vendor Module
PDF upload (manifest + label), OCR auto-parsing, order extraction, auto-save, vendor dashboard.

### Inventory Module
Running SKU, dead stock, out-of-stock, fast-moving, slow-moving, stock adjustment, purchase entry.

### Revenue Module
Revenue, expenses, COGS, shipping, marketplace fees, profit, net margin — daily/weekly/monthly views.

### AI Assistant
Natural-language queries. Examples: top-selling SKU today, profit today, low stock, vendor performance, shipment delay, business suggestions.

---

## SaaS Pricing

| Plan | Price | Includes |
|---|---|---|
| Single User | ₹299/month | Owner dashboard, inventory, packing, revenue, AI assistant |
| Multi Vendor | ₹999/month | Unlimited vendors, unlimited users, role-based access, supplier module, vendor portal, packing team |

---

## Performance Targets
- Dashboard: under 300ms (achievable — SQLite is primary read path, not Sheets)
- Scanner: feels instant (target under 1.5s end-to-end including camera decode + API round trip)
- Inventory update: real time
- Google Sheets: background sync, not on critical path

---

## Deployment
Docker, Nginx, Cloudflare, Ubuntu VPS. Postgres migration planned for future scale.

---

## Phases

**Phase 1** — Authentication, SQLite, Dashboard, Scanner, Inventory, Google Sync
**Phase 2** — OCR, Vendor Portal
**Phase 3** — Revenue Calculator, AI Assistant
**Phase 4** — Owner Neural Brain, Three.js Animation (ship on Owner Dashboard bundle only — do not load Three.js/React Three Fiber in the Packing Module bundle; packing team runs this on phones and needs a light, fast scanner, not GPU-heavy animation competing for battery)
**Phase 5** — Subscription, Payments, APK, Play Store

---

## Open Decisions Logged
1. OCR: PaddleOCR primary, Tesseract fallback only — confirm after testing against real Meesho/Amazon/Flipkart label samples in Phase 2.
2. AI provider: pick one for launch, abstract behind interface.
3. SQLite WAL mode: enable before Phase 1 scanner goes live with concurrent dashboard reads.
4. Bundle split: Owner Dashboard (3D/animation-heavy) vs Packing Module (mobile-light) must be separate builds, not one bundle.
