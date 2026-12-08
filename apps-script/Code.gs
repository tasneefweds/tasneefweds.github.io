/**
 * RSVP receiver for the Tasneef & Radhia invitation site.
 * Paste into the "Tasneef & Radhia RSVP" sheet: Extensions > Apps Script.
 * 1) Run setup() once (Run button), approve the permissions.
 * 2) Deploy > New deployment > Web app: Execute as "Me", Who has access "Anyone".
 * 3) Copy the Web app URL (ends in /exec) and send it to Claude.
 */
var SHEET = 'RSVPs';
var MAX_GUESTS = 12;

function setup() {
  var ss = SpreadsheetApp.getActive();
  ss.setSpreadsheetTimeZone('Asia/Dhaka');
  var sh = ss.getSheetByName(SHEET);
  sh.getRange('A:A').setNumberFormat('dd mmm yyyy, h:mm am/pm');
  var s = ss.getSheetByName('Summary');
  s.getRange('B2:B7').setFormulas([
    ['=COUNTA(RSVPs!B2:B)'],
    ['=COUNTIF(RSVPs!D2:D,"Yes")'],
    ['=COUNTIF(RSVPs!D2:D,"No")'],
    ['=SUMIF(RSVPs!D2:D,"Yes",RSVPs!E2:E)'],
    ['=SUMIF(RSVPs!D2:D,"Yes",RSVPs!F2:F)'],
    ['=IFERROR(ROWS(FILTER(RSVPs!B2:B,RSVPs!B2:B<>"",COUNTIF(RSVPs!B2:B,RSVPs!B2:B)>1)),0)']
  ]);
}

function clean_(v, max) {
  v = String(v || '').replace(/[\r\n]+/g, ' ').trim().slice(0, max || 300);
  return /^[=+\-@]/.test(v) ? "'" + v : v;   // stop formula injection
}
function num_(v) {
  var n = parseInt(v, 10);
  return isNaN(n) || n < 0 ? 0 : Math.min(n, MAX_GUESTS);
}

function doPost(e) {
  var p = (e && e.parameter) || {};
  if (p.website) return out_({ ok: true });            // honeypot: bots fill this
  if (!clean_(p.name)) return out_({ ok: false, error: 'name' });
  var full = p.version === 'wedding+reception';
  var yes = p.attending === 'Yes';
  var lock = LockService.getScriptLock();
  lock.waitLock(15000);
  try {
    SpreadsheetApp.getActive().getSheetByName(SHEET).appendRow([
      new Date(),
      clean_(p.name, 120),
      clean_(p.phone, 30),
      yes ? 'Yes' : 'No',
      yes ? num_(p.wedding) : 0,
      yes && full ? num_(p.reception) : 0,               // reception only counts from the private link
      clean_(p.message, 500),
      full ? 'wedding+reception' : 'wedding-only'
    ]);
  } finally {
    lock.releaseLock();
  }
  return out_({ ok: true });
}

function doGet() { return out_({ ok: true, service: 'rsvp' }); }

function out_(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}
