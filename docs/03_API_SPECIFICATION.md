# 03 — API Specification

Base URL: `/api/v1`. All authenticated endpoints require `Authorization: Bearer <access_token>`. All responses are JSON. All list endpoints scope automatically to the caller's `business_id` — never trust a client-supplied business/tenant ID.

---

## Auth

### `POST /auth/login`
```json
Request:  { "email": "owner@turag.com", "password": "..." }
Response: { "access_token": "...", "refresh_token": "...", "user": { "id": "...", "role": "owner" } }
```

### `POST /auth/refresh`
```json
Request:  { "refresh_token": "..." }
Response: { "access_token": "..." }
```

### `POST /auth/logout`
Invalidates the refresh token server-side.

### `GET /auth/me`
Returns current user profile + role.

---

## Scanner / Orders

### `POST /scan-order`
Core packing-floor endpoint. Must respond fast (SQLite path only, no Sheets round trip).
```json
Request:  { "order_id": "OD123456" }

Response (success):
{ "success": true, "status": "Packed", "sku": "SKU-01", "qty": 2 }

Response (duplicate):
{ "success": false, "message": "Already Packed" }

Response (not found):
{ "success": false, "message": "Order not found" }
```
Server-side duplicate check is mandatory — never rely on client state alone.

### `GET /orders?vendor=&status=&search=`
Paginated order list, filterable by vendor and status, for dashboard and vendor portal views.

### `PATCH /orders/{order_id}/status`
```json
Request:  { "status": "dispatched" }
```
Role-gated: Packing Team can only set `packed`/`duplicate` via `/scan-order`; broader status changes need Owner or Inventory Manager.

---

## Inventory

### `GET /inventory`
List current stock per SKU, with low-stock flags.

### `POST /inventory/adjust`
```json
Request: { "sku": "SKU-01", "delta": -5, "reason": "damaged stock" }
```
Every adjustment writes an `activity_logs` entry.

### `POST /inventory/purchase-entry`
Records incoming stock, increments `stock_qty`.

---

## Dashboard

### `GET /dashboard/summary`
Single call returning the Owner Dashboard's core numbers — today's orders, packed count, duplicate count, low stock count, revenue snapshot. Backed entirely by SQLite for the <300ms target.

### `GET /dashboard/charts?range=7d|30d|90d`
Revenue/orders time series for Recharts.

---

## Vendor Portal (Phase 3)

### `POST /vendor/upload`
Multipart upload for manifest/label PDFs. Kicks off async OCR job — see `07_OCR_PIPELINE.md`.

### `GET /vendor/uploads/{id}/status`
Poll for OCR parsing status: `pending`, `processing`, `needs_review`, `completed`, `failed`.

---

## Revenue (Phase 4)

### `GET /revenue/summary?range=daily|weekly|monthly`
Revenue, COGS, shipping, marketplace fees, net profit, net margin.

### `POST /expenses`
Manual expense entry.

---

## AI Assistant (Phase 5)

### `POST /ai/ask`
```json
Request:  { "prompt": "What's my top selling SKU today?" }
Response: { "answer": "...", "data": { ... } }
```
Provider-agnostic — see `06_AI_ARCHITECTURE.md`. This endpoint must never let the model construct or execute arbitrary SQL directly against the database; route through a constrained query layer.

---

## Google Sync (internal, not client-facing)

### `POST /internal/sheets-sync`
Triggered by APScheduler, not the frontend. Pushes pending rows to the Apps Script Web App endpoint. Logs failures to `activity_logs` and retries next interval — never surfaces sync failure to the packing-floor UI.

---

## Error Convention
All errors return:
```json
{ "success": false, "message": "human readable reason", "code": "MACHINE_READABLE_CODE" }
```
HTTP status codes used conventionally (400 validation, 401 unauthenticated, 403 role-forbidden, 404 not found, 409 duplicate/conflict, 500 server error).
