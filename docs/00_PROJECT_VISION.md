# 00 — Project Vision

## What This Is
AI Commander is a multi-vendor inventory and logistics SaaS built for small-to-mid e-commerce sellers operating across marketplaces (Meesho, Amazon, Flipkart, and direct). It replaces the current manual, spreadsheet-and-WhatsApp-driven workflow with a single system that packing teams, inventory managers, vendors, and the owner all work from.

## The Problem
Sellers running multiple marketplace storefronts currently juggle:
- Manual barcode/SKU cross-checks during packing, prone to duplicate or missed scans
- Order and label data scattered across marketplace PDFs, manually re-typed into spreadsheets
- No single live view of stock, revenue, or vendor performance
- No role separation — everyone works off the same shared sheet, no audit trail

## The Solution
A phased SaaS platform:
1. Fast, reliable packing-floor scanning with duplicate protection and offline resilience
2. Structured inventory and order data in a real database, not spreadsheets
3. OCR-driven label/manifest ingestion to remove manual data entry
4. A live owner dashboard with AI-assisted business insight
5. Google Sheets kept as a reporting/export/backup layer for people who still want to open a spreadsheet — never the system of record

## Target Platforms
- Responsive web app (primary)
- PWA (installable, packing team runs this on phones)
- Android APK (future — Phase 5)
- iOS app (future)

## Design Direction
Cyberpunk / dark UI / glassmorphism, purple + cyan neon accents, JARVIS-inspired owner dashboard with an animated neural-brain motif. This styling applies to the **Owner Dashboard** primarily — the Packing Module stays visually lighter and functional-first, since it runs on packing-floor phones where speed matters more than animation (see `01_SYSTEM_ARCHITECTURE.md` bundle-split note).

Figma is the source of truth for visual design; React implementation must match Figma exactly.

## Primary Users
- **Owner** — full visibility, business intelligence, revenue, all modules
- **Packing Team** — scanner-only workflow, phone-based, high scan volume
- **Inventory Manager** — stock levels, adjustments, purchase entries
- **Vendor** — uploads manifests/labels, views own orders (Phase 2+)
- **Supplier** — future
- **Customer** — future

## Non-Goals (for now)
- Not building a customer-facing storefront
- Not replacing marketplace seller panels (Meesho/Amazon/Flipkart) — this ingests from them, doesn't replace them
- Not a general-purpose ERP — scope stays inventory, packing, orders, revenue, vendor coordination

## Related Docs
See `10_DEVELOPMENT_ROADMAP.md` for phase sequencing and `README.md` for the full doc index.
