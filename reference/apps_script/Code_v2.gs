/**
 * TURAG SYSTEM — backend (v2)
 * Replaces Code.gs entirely. Paste this whole file over the old one in
 * Extensions > Apps Script, then Deploy > Manage deployments > edit (pencil)
 * > Version: New version > Deploy.
 * Same Web app URL keeps working — scanner app (phase 1) needs no changes.
 */

const SCAN_SHEET_NAME = 'Scans';
const VENDORS = ['Turag-Meesho', 'Kuldevi', 'Gvika-Meesho', 'ReeLook'];
const ORDER_HEADERS = ['Order ID', 'SKU', 'Product', 'Qty', 'Amount', 'State', 'Status', 'AWB / Tracking', 'Order Date', 'Last Updated'];
const VALID_STATUSES = ['Ordered', 'Shipped', 'Delivered', 'RTO', 'Cancelled', 'Return'];

function jsonOut_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}

// ---------- Phase 1: scan log sheet ----------
function getScanSheet_() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  let sheet = ss.getSheetByName(SCAN_SHEET_NAME);
  if (!sheet) sheet = ss.insertSheet(SCAN_SHEET_NAME);
  if (sheet.getLastRow() === 0) {
    sheet.appendRow(['Timestamp', 'SKU / Barcode', 'Mode', 'Device Note']);
    sheet.setFrozenRows(1);
  }
  return sheet;
}

// ---------- Phase 2: vendor order sheets ----------
function getVendorSheet_(vendor) {
  if (VENDORS.indexOf(vendor) === -1) {
    throw new Error('Unknown vendor: ' + vendor);
  }
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  let sheet = ss.getSheetByName(vendor);
  if (!sheet) sheet = ss.insertSheet(vendor);
  if (sheet.getLastRow() === 0) {
    sheet.appendRow(ORDER_HEADERS);
    sheet.setFrozenRows(1);
  }
  return sheet;
}

function listOrders_(vendor) {
  const sheet = getVendorSheet_(vendor);
  const lastRow = sheet.getLastRow();
  if (lastRow < 2) return [];
  const values = sheet.getRange(2, 1, lastRow - 1, ORDER_HEADERS.length).getValues();
  return values
    .filter(row => row[0] !== '') // skip blank rows
    .map(row => ({
      orderId: row[0],
      sku: row[1],
      product: row[2],
      qty: row[3],
      amount: row[4],
      state: row[5],
      status: row[6],
      awb: row[7],
      orderDate: row[8] instanceof Date ? row[8].toISOString() : row[8],
      lastUpdated: row[9] instanceof Date ? row[9].toISOString() : row[9]
    }));
}

function addOrder_(vendor, order) {
  const sheet = getVendorSheet_(vendor);
  const now = new Date();
  const status = VALID_STATUSES.indexOf(order.status) !== -1 ? order.status : 'Ordered';
  sheet.appendRow([
    order.orderId || '',
    order.sku || '',
    order.product || '',
    order.qty || '',
    order.amount || '',
    order.state || '',
    status,
    order.awb || '',
    order.orderDate || now,
    now
  ]);
  return { ok: true };
}

function updateOrderStatus_(vendor, orderId, newStatus) {
  if (VALID_STATUSES.indexOf(newStatus) === -1) {
    return { ok: false, error: 'invalid status' };
  }
  const sheet = getVendorSheet_(vendor);
  const lastRow = sheet.getLastRow();
  if (lastRow < 2) return { ok: false, error: 'order not found' };
  const ids = sheet.getRange(2, 1, lastRow - 1, 1).getValues();
  for (let i = 0; i < ids.length; i++) {
    if (String(ids[i][0]).trim() === String(orderId).trim()) {
      const rowIndex = i + 2;
      sheet.getRange(rowIndex, 7).setValue(newStatus);   // Status column
      sheet.getRange(rowIndex, 10).setValue(new Date());  // Last Updated column
      return { ok: true };
    }
  }
  return { ok: false, error: 'order not found' };
}

// ---------- Routing ----------
function doGet(e) {
  const action = (e.parameter && e.parameter.action) || 'ping';

  if (action === 'ping') {
    getScanSheet_();
    return jsonOut_({ ok: true, status: 'Turag backend online' });
  }

  if (action === 'list') {
    const vendor = e.parameter.vendor;
    try {
      const orders = listOrders_(vendor);
      return jsonOut_({ ok: true, vendor: vendor, orders: orders });
    } catch (err) {
      return jsonOut_({ ok: false, error: err.toString() });
    }
  }

  if (action === 'vendors') {
    return jsonOut_({ ok: true, vendors: VENDORS, statuses: VALID_STATUSES });
  }

  return jsonOut_({ ok: false, error: 'unknown action' });
}

function doPost(e) {
  try {
    const body = JSON.parse(e.postData.contents);

    // No action field = legacy scanner call (phase 1) — unchanged behavior.
    if (!body.action) {
      const sku = (body.sku || '').toString().trim();
      const mode = (body.mode || '').toString().trim();
      const device = (body.device || '').toString().trim();
      if (!sku) return jsonOut_({ ok: false, error: 'empty sku' });
      const sheet = getScanSheet_();
      const timestamp = new Date();
      sheet.appendRow([timestamp, sku, mode, device]);
      return jsonOut_({ ok: true, timestamp: timestamp.toISOString() });
    }

    if (body.action === 'add_order') {
      const result = addOrder_(body.vendor, body.order || {});
      return jsonOut_(result);
    }

    if (body.action === 'update_status') {
      const result = updateOrderStatus_(body.vendor, body.orderId, body.status);
      return jsonOut_(result);
    }

    return jsonOut_({ ok: false, error: 'unknown action' });
  } catch (err) {
    return jsonOut_({ ok: false, error: err.toString() });
  }
}
