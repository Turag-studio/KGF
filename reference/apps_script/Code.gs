/**
 * TURAG LABEL SCANNER — backend
 * Paste this whole file into Extensions > Apps Script (in your Google Sheet).
 * Then Deploy > New deployment > Web app
 *   Execute as: Me
 *   Who has access: Anyone
 * Copy the Web app URL into the scanner HTML's Settings panel.
 */

const SHEET_NAME = 'Scans'; // change if you want a different tab name

function getSheet_() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  let sheet = ss.getSheetByName(SHEET_NAME);
  if (!sheet) {
    sheet = ss.insertSheet(SHEET_NAME);
  }
  if (sheet.getLastRow() === 0) {
    sheet.appendRow(['Timestamp', 'SKU / Barcode', 'Mode', 'Device Note']);
    sheet.setFrozenRows(1);
  }
  return sheet;
}

function doPost(e) {
  try {
    const body = JSON.parse(e.postData.contents);
    const sku = (body.sku || '').toString().trim();
    const mode = (body.mode || '').toString().trim();
    const device = (body.device || '').toString().trim();

    if (!sku) {
      return ContentService
        .createTextOutput(JSON.stringify({ ok: false, error: 'empty sku' }))
        .setMimeType(ContentService.MimeType.JSON);
    }

    const sheet = getSheet_();
    const timestamp = new Date();
    sheet.appendRow([timestamp, sku, mode, device]);

    return ContentService
      .createTextOutput(JSON.stringify({ ok: true, timestamp: timestamp.toISOString() }))
      .setMimeType(ContentService.MimeType.JSON);
  } catch (err) {
    return ContentService
      .createTextOutput(JSON.stringify({ ok: false, error: err.toString() }))
      .setMimeType(ContentService.MimeType.JSON);
  }
}

// Lets you sanity-check the deployment by opening the Web app URL directly in a browser.
function doGet(e) {
  getSheet_(); // ensure sheet + headers exist
  return ContentService
    .createTextOutput(JSON.stringify({ ok: true, status: 'Turag Scanner backend online' }))
    .setMimeType(ContentService.MimeType.JSON);
}
