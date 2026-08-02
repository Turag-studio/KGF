# 05 — User Roles & Permissions

## Roles
- **Owner** — full access, every module
- **Vendor** — own orders, upload manifests/labels, own performance reports
- **Packing Team** — scanner only, own packing history
- **Inventory Manager** — inventory, stock adjustment, purchase entry
- **Supplier** — future, not implemented before Phase 9
- **Customer** — future, not implemented before Phase 9

## Permission Matrix

| Capability | Owner | Vendor | Packing Team | Inventory Manager |
|---|:---:|:---:|:---:|:---:|
| View Owner Dashboard | ✅ | ❌ | ❌ | ❌ |
| Scan / pack orders | ✅ | ❌ | ✅ | ❌ |
| View own packing history | ✅ | ❌ | ✅ | ❌ |
| View all orders | ✅ | own only | own scans only | ✅ |
| Change order status (beyond pack/duplicate) | ✅ | ❌ | ❌ | ✅ |
| View inventory | ✅ | ❌ | ❌ | ✅ |
| Adjust stock | ✅ | ❌ | ❌ | ✅ |
| Upload manifest/label PDFs | ✅ | ✅ | ❌ | ❌ |
| View revenue/expenses | ✅ | ❌ | ❌ | ❌ |
| Use AI Assistant | ✅ | ❌ | ❌ | ❌ |
| Manage users/roles | ✅ | ❌ | ❌ | ❌ |
| Manage subscription/billing | ✅ | ❌ | ❌ | ❌ |

## Enforcement
- All role checks happen server-side (FastAPI dependency/guard), never trust frontend route guarding alone
- JWT payload carries `role` and `business_id`; every query filters by both
- Attempting an out-of-role action returns `403` with the standard error shape from `03_API_SPECIFICATION.md`

## Future Roles (Phase 9, multi-tenant)
Supplier and Customer roles get scoped once multi-tenant SaaS onboarding exists. Don't build UI for them before then — the permission matrix above is deliberately incomplete for those two rows.
