# 09 — SaaS Plan

## Pricing

| Plan | Price | Includes |
|---|---|---|
| Single User | ₹299/month | Owner dashboard, inventory, packing, revenue, AI assistant — one business, one owner login |
| Multi Vendor | ₹999/month | Unlimited vendors, unlimited users, role-based access, supplier module, vendor portal, packing team |

## Billing (Phase 7)
- `subscriptions` table (see `02_DATABASE_SCHEMA.md`) tracks plan, status, current period end, payment provider reference
- Payment gateway integration — choose a provider that supports Indian payment methods (UPI, cards, netbanking) well before building this; not yet decided
- Failed payment handling: grace period before feature-locking, not instant cutoff — avoid locking an active packing floor out mid-shift over a billing hiccup

## Onboarding Flow (Phase 7+)
1. Business signs up → `businesses` row created, owner user created
2. Plan selection → `subscriptions` row created
3. Guided setup: add first vendor, add first products/SKUs, invite packing team members
4. Empty-state guidance on Dashboard/Inventory until real data exists

## Plan Enforcement
- Single User plan: enforce single-owner-login at the application layer (block inviting Packing Team / Inventory Manager users)
- Multi Vendor plan: no user-count cap unless a future tier needs one
- Enforcement lives server-side (role/plan check on relevant endpoints), never trust frontend to hide upgrade-gated features as the only protection

## Multi-Tenant Readiness
This plan only works at scale because `02_DATABASE_SCHEMA.md` already designs every table with `business_id` from Phase 1 onward. Phase 9 (Postgres + multi-tenant) is an infrastructure migration, not a data-model rewrite — see `08_DEPLOYMENT.md`.
