# 02 — Database Schema

## Multi-Tenancy Decision (read first)
This starts as a single-business system but the stated goal is a ₹300/month SaaS serving many businesses (Phase 9). Retrofitting multi-tenancy onto an already-populated schema is expensive and risky — every table needs a tenant column added, every query needs a `WHERE tenant_id = ?` audit, and existing data needs backfilling.

**Recommendation:** add a `business_id` (UUID, foreign key to a `businesses` table) column to every core table now, even though Phase 1–8 only ever has one business row. Cost today: near zero. Cost saved in Phase 9: a full-schema migration. All example schemas below include it.

---

## Core Tables

### businesses
| Column | Type | Notes |
|---|---|---|
| id | UUID, PK | |
| name | text | |
| plan | enum(single_user, multi_vendor) | see `09_SAAS_PLAN.md` |
| created_at | datetime | |

### users
| Column | Type | Notes |
|---|---|---|
| id | UUID, PK | |
| business_id | UUID, FK → businesses | |
| email | text, unique | |
| password_hash | text | |
| role | enum(owner, vendor, packing_team, inventory_manager, supplier, customer) | see `05_USER_ROLES.md` |
| name | text | |
| is_active | boolean | |
| created_at | datetime | |

### vendors
| Column | Type | Notes |
|---|---|---|
| id | UUID, PK | |
| business_id | UUID, FK | |
| name | text | e.g. Turag-Meesho, Kuldevi |
| marketplace | enum(meesho, amazon, flipkart, direct) | |
| contact_info | text | |
| created_at | datetime | |

### products
| Column | Type | Notes |
|---|---|---|
| id | UUID, PK | |
| business_id | UUID, FK | |
| sku | text, unique per business | |
| name | text | |
| category | text | |
| cost_price | decimal | for COGS calc |
| selling_price | decimal | |
| created_at | datetime | |

### inventory
| Column | Type | Notes |
|---|---|---|
| id | UUID, PK | |
| business_id | UUID, FK | |
| product_id | UUID, FK → products | |
| stock_qty | integer | |
| low_stock_threshold | integer | per-SKU configurable |
| packed_today | integer | resets daily via scheduled job |
| updated_at | datetime | |

### orders
| Column | Type | Notes |
|---|---|---|
| id | UUID, PK | |
| business_id | UUID, FK | |
| order_id | text | marketplace order ID, indexed |
| vendor_id | UUID, FK → vendors | |
| product_id | UUID, FK → products | |
| sku | text | denormalized for fast scan lookup |
| qty | integer | |
| amount | decimal | |
| courier | text | |
| status | enum(pending, packed, duplicate, dispatched, delivered, rto, cancelled, return) | |
| state | text | delivery state/region |
| awb | text | tracking number |
| order_date | datetime | |
| scan_time | datetime, nullable | set on pack |
| last_updated | datetime | |

**Index:** `(business_id, order_id)` unique — this is the lookup used on every scan, must be fast.

### packing_logs
| Column | Type | Notes |
|---|---|---|
| id | UUID, PK | |
| business_id | UUID, FK | |
| order_id | UUID, FK → orders | |
| packed_by | UUID, FK → users | |
| scan_time | datetime | |
| result | enum(success, duplicate) | |

### scan_history
| Column | Type | Notes |
|---|---|---|
| id | UUID, PK | |
| business_id | UUID, FK | |
| raw_value | text | whatever the scanner read, before parsing |
| matched_order_id | text, nullable | |
| device_note | text, nullable | |
| mode | enum(scan, type) | |
| timestamp | datetime | |

### payments
| Column | Type | Notes |
|---|---|---|
| id | UUID, PK | |
| business_id | UUID, FK | |
| order_id | UUID, FK → orders, nullable | |
| amount | decimal | |
| type | enum(marketplace_payout, expense_payment) | |
| date | datetime | |

### expenses
| Column | Type | Notes |
|---|---|---|
| id | UUID, PK | |
| business_id | UUID, FK | |
| category | enum(shipping, marketplace_fee, packaging, other) | |
| amount | decimal | |
| date | datetime | |
| note | text | |

### revenue
| Column | Type | Notes |
|---|---|---|
| id | UUID, PK | |
| business_id | UUID, FK | |
| date | date | |
| gross_revenue | decimal | |
| cogs | decimal | |
| shipping_cost | decimal | |
| marketplace_fees | decimal | |
| net_profit | decimal | computed, stored for fast dashboard reads |

### notifications
| Column | Type | Notes |
|---|---|---|
| id | UUID, PK | |
| business_id | UUID, FK | |
| user_id | UUID, FK, nullable | null = broadcast to business |
| message | text | |
| type | enum(low_stock, ai_alert, system) | |
| read | boolean | |
| created_at | datetime | |

### activity_logs
| Column | Type | Notes |
|---|---|---|
| id | UUID, PK | |
| business_id | UUID, FK | |
| user_id | UUID, FK, nullable | |
| action | text | e.g. "scan_order", "sheets_sync_failed" |
| detail | text/json | |
| created_at | datetime | |

### settings
| Column | Type | Notes |
|---|---|---|
| id | UUID, PK | |
| business_id | UUID, FK | |
| key | text | |
| value | text/json | |

### subscriptions
| Column | Type | Notes |
|---|---|---|
| id | UUID, PK | |
| business_id | UUID, FK | |
| plan | enum(single_user, multi_vendor) | |
| status | enum(active, past_due, cancelled) | |
| current_period_end | datetime | |
| payment_provider_ref | text | Phase 7 |

---

## Migration Discipline
All schema changes go through Alembic. Never hand-edit the SQLite file in production. Every migration should be reversible (`downgrade()` implemented, not left as `pass`).
