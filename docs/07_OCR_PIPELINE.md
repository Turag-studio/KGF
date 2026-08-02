# 07 — OCR Pipeline

## Engines
- **PaddleOCR** — primary
- **Tesseract** — fallback only, used when PaddleOCR confidence score falls below threshold (define threshold during Phase 3 testing against real samples)

Do not run both engines on every document in production — pick primary result, fall back only on low confidence, to keep processing cost and latency sane.

## Test Data
Real Meesho/Amazon/Flipkart label and manifest PDFs already exist (see project's KGF Drive folder from earlier scanner work) — use these as the first real accuracy benchmark before locking the confidence threshold, not synthetic samples.

## Pipeline

```
Vendor uploads PDF (manifest or label)
  → POST /vendor/upload
  → File saved to storage (labels/ or manifest-pdfs/)
  → Async job queued (APScheduler or task queue)
  → PaddleOCR extracts text
  → If confidence low → Tesseract fallback pass
  → Parser extracts structured fields:
      Order ID, SKU, Qty, Courier, Amount
  → Validation:
      - Order ID format check
      - SKU exists in products table?
      - Amount is numeric and plausible?
  → If all fields confident → auto-save to orders table
  → If any field uncertain → status = needs_review, surfaced in Vendor Portal
  → Vendor/Owner reviews and confirms → status = completed
```

## Status States
`pending` → `processing` → `needs_review` | `completed` | `failed`

Poll via `GET /vendor/uploads/{id}/status` (see `03_API_SPECIFICATION.md`).

## Field Extraction Notes
- Order ID and AWB/tracking numbers are typically the barcode-encoded value on the label — cross-check OCR text extraction against barcode decode where both are present, prefer barcode value when they disagree (barcodes are far more reliable than OCR for these).
- SKU naming varies per vendor/marketplace — maintain a per-vendor SKU alias mapping if marketplace SKU codes don't match internal `products.sku` directly.
- Manifest PDFs typically contain multiple orders per file — parser must split per-order, not treat the whole PDF as one record.

## Failure Handling
Failed parses land in `needs_review` with the raw OCR text attached, not silently dropped. Owner/Vendor can manually correct and re-submit rather than re-uploading.

## Out of Scope for Phase 3
Real-time OCR (e.g. scanning a label via camera and parsing on the spot) — this pipeline is upload-and-process, not live. Live camera scanning is the barcode scanner (`03_API_SPECIFICATION.md` scan-order), a separate and simpler flow.
