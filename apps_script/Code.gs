/**
 * Google Apps Script web app: a tiny, free "Sheets + Gmail" API for automations.
 * Deploy: Extensions > Apps Script > paste this > Project Settings > Script properties:
 *   TOKEN = any long random string (same value as SHEETS_WEBHOOK_TOKEN in .env)
 * Then Deploy > New deployment > Web app > Execute as: Me, Who has access: Anyone > copy the URL.
 *
 * Actions (POST JSON):
 *   {"token":"..","action":"append","sheet":"Candidates","headers":[..],"row":[..],"sortByHeader":"Score"}
 *   {"token":"..","action":"email","to":"a@b.com","subject":"..","text":"..","html":"..","name":"Sender name"}
 */
function doPost(e) {
  try {
    var body = JSON.parse(e.postData.contents);
    var token = PropertiesService.getScriptProperties().getProperty('TOKEN');
    if (!token || body.token !== token) return json_({ ok: false, error: 'unauthorized' });

    if (body.action === 'append') return json_(append_(body));
    if (body.action === 'email') return json_(email_(body));
    return json_({ ok: false, error: 'unknown action' });
  } catch (err) {
    return json_({ ok: false, error: String(err) });
  }
}

function append_(body) {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sheet = ss.getSheetByName(body.sheet) || ss.insertSheet(body.sheet);
  if (sheet.getLastRow() === 0) {
    sheet.appendRow(body.headers);
    sheet.getRange(1, 1, 1, body.headers.length).setFontWeight('bold').setBackground('#e8eefc');
    sheet.setFrozenRows(1);
  }
  sheet.appendRow(body.row);
  // Keep the sheet ranked: sort data rows by the given column, highest first.
  if (body.sortByHeader) {
    var col = body.headers.indexOf(body.sortByHeader) + 1;
    var rows = sheet.getLastRow() - 1;
    if (col > 0 && rows > 1) {
      sheet.getRange(2, 1, rows, sheet.getLastColumn()).sort({ column: col, ascending: false });
    }
  }
  return { ok: true, rows: sheet.getLastRow() - 1, url: ss.getUrl() };
}

function email_(body) {
  var opts = { name: body.name || 'Hiring Team' };
  if (body.html) opts.htmlBody = body.html;
  if (body.replyTo) opts.replyTo = body.replyTo;
  GmailApp.sendEmail(body.to, body.subject, body.text || '', opts);
  return { ok: true, sentTo: body.to };
}

function json_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}
