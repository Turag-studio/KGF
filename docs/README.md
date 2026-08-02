# AI Commander SaaS — Documentation

Master architecture reference. Read this before writing code, and keep it updated as decisions change — this is the single source of truth that keeps development (including AI-assisted development) from drifting as the codebase grows.

## Index

| Doc | Covers |
|---|---|
| [00_PROJECT_VISION.md](./00_PROJECT_VISION.md) | What this is, why it exists, who it's for |
| [01_SYSTEM_ARCHITECTURE.md](./01_SYSTEM_ARCHITECTURE.md) | Tech stack, data flow, bundle split, performance targets |
| [02_DATABASE_SCHEMA.md](./02_DATABASE_SCHEMA.md) | Every table, columns, multi-tenancy design |
| [03_API_SPECIFICATION.md](./03_API_SPECIFICATION.md) | All endpoints, request/response shapes |
| [04_UI_DESIGN_SYSTEM.md](./04_UI_DESIGN_SYSTEM.md) | Figma structure, theme, components, responsive rules |
| [05_USER_ROLES.md](./05_USER_ROLES.md) | Roles and permission matrix |
| [06_AI_ARCHITECTURE.md](./06_AI_ARCHITECTURE.md) | AI provider abstraction, guardrails, scope |
| [07_OCR_PIPELINE.md](./07_OCR_PIPELINE.md) | Label/manifest parsing flow |
| [08_DEPLOYMENT.md](./08_DEPLOYMENT.md) | Docker/Nginx/Cloudflare/VPS, backups, Postgres migration path |
| [09_SAAS_PLAN.md](./09_SAAS_PLAN.md) | Pricing, billing, onboarding |
| [10_DEVELOPMENT_ROADMAP.md](./10_DEVELOPMENT_ROADMAP.md) | Phase 0 through Phase 9 |

## How to Use This With Claude Code
Point Claude Code at this whole `/docs` folder for context before starting any phase. When starting Phase 1 specifically, also hand it `PHASE_1_TASK.md` (repo root, outside `/docs` — it's an execution task derived from these architecture docs, not architecture itself).

If a decision here changes mid-build, update the doc — don't let the running code and the docs drift apart. That drift is exactly what this structure exists to prevent.

## Key Standing Decisions
- SQLite primary, Postgres later — every table carries `business_id` from day one (`02_DATABASE_SCHEMA.md`)
- OCR: PaddleOCR primary, Tesseract fallback only (`07_OCR_PIPELINE.md`)
- AI: single interface, one provider live at launch (`06_AI_ARCHITECTURE.md`)
- Owner Dashboard and Packing Module are separate bundles — no 3D/heavy animation on packing-floor phones (`01_SYSTEM_ARCHITECTURE.md`, `04_UI_DESIGN_SYSTEM.md`)
- Google Sheets is reporting/backup only, never the database (`01_SYSTEM_ARCHITECTURE.md`)
