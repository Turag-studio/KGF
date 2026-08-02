# 04 — UI Design System

Figma is the source of truth. This doc describes intent and structure so implementation stays aligned; exact values (hex codes, spacing scale) live in Figma and get pulled into Tailwind config, not redefined here by hand.

## Figma File Organization

```
AI COMMANDER.fig

Design System
├── Colors
├── Typography
├── Icons
├── Buttons
├── Cards
├── Charts
├── Inputs
├── Navigation

Pages
├── Login
├── Owner Dashboard
├── Vendor Dashboard
├── Packing Scanner
├── Inventory
├── Revenue
├── Reports
├── Settings
├── AI Assistant
├── Subscription
└── Mobile Screens
```

Do not design screens ad hoc outside this structure — every new screen slots into an existing page group or gets a new one added deliberately, not improvised mid-build.

## Theme
Cyberpunk, dark UI, glassmorphism, purple + cyan neon accents, JARVIS-inspired. Applies primarily to **Owner Dashboard**. Packing Module and core forms stay functional-first — same color language, far less animation and visual weight.

## Two Visual Modes, One System

| Mode | Where | Character |
|---|---|---|
| Rich | Owner Dashboard, AI Assistant, Reports | Glassmorphism cards, neon glow, Three.js neural brain, chart-heavy, Framer Motion transitions |
| Light | Packing Scanner, mobile forms | Same palette, flat cards, no 3D, minimal transition, large tap targets |

Both modes share one Tailwind config and one component library — the difference is which components/animations each route imports, not a second design system.

## Core Components (build once, reuse everywhere)
- Status badge (color-coded: Pending, Packed, Duplicate, Dispatched, Delivered, RTO, Cancelled, Return)
- Stat card (used across Owner Dashboard, Inventory, Revenue)
- Data table with search/filter (Orders, Inventory, Vendor uploads)
- Scanner viewfinder + result card (green success / red duplicate, per `03_API_SPECIFICATION.md` scan-order response)
- Upload dropzone with OCR status (Vendor Portal)
- Chart wrapper (Recharts, consistent axis/legend styling)

## Icons
Lucide Icons throughout — no mixing icon sets.

## Responsive Rules
- Packing Module: mobile-first, test on real Android Chrome, large touch targets (minimum 44px), camera viewfinder fills available width
- Owner Dashboard: desktop-first, but must degrade gracefully to tablet — not required to be great on phone, since owner-on-phone is a secondary use case
- Vendor Portal: both, upload flow especially needs to work on mobile (vendors uploading from their phone)

## Animation Budget
Three.js / React Three Fiber / heavy Framer Motion sequences are **Owner Dashboard only**. If a component might ship in the Packing Module bundle, it does not use these libraries — see `01_SYSTEM_ARCHITECTURE.md` bundle-split section for why.
