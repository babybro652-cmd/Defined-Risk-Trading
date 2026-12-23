/**
 * DRT One Tracker: receives the DRT One ES indicator's trade-log alerts
 * (pine/drt-one-es.pine, "9. Trade Log (webhook)") and records one row per
 * trade in the "DRT One Tracker" Google Sheet.
 *
 * Make a new Google Sheet named "DRT One Tracker", open Extensions > Apps
 * Script inside it, paste this file, Save, run setup once (approve
 * permissions), then Deploy > New deployment > Web app, Execute as Me, Who has
 * access Anyone. Put the /exec URL in ONE TradingView alert on "DRT One ES"
 * with condition "Any alert() function call". Full steps in README.md.
 *
 * Payloads (JSON, on bar close; all carry source "drt-one", version, symbol,
 * tf, event, id, setup, side, time in ET "yyyy-MM-dd HH:mm"):
 *   ENTRY  entry, sl, tp, tp_1r, risk_pts, target_pts, contracts, trade_no,
 *          day_pnl_before, also, signal_price, signal_time, ref_high, ref_low,
 *          rsi, plus the Volume Map / VMap / Volume Bubbles tags and the profile
 *          levels (profile high/low, shelf and thin zones in/above/below,
 *          shelves_all / thin_all as "lo-hi;lo-hi"), and the previous-week /
 *          2-weeks-ago high and low with entry-minus-level distances; see FIELDS
 *   TP     level "1R" (tracking only, trade stays open) or "TARGET" (closes)
 *   STOP   closes at the stop
 *   EXIT   reason "EOD" (flat at 16:00 or a session gap)
 *   Closing events carry exit, reason, pnl_pts, r, pnl_usd, mfe_pts, mae_pts,
 *   hit_1r, bars_held, day_trades, day_pnl_usd, day_stopped.
 *
 * Duplicates are ignored (only noted in Log): an ENTRY whose id is already in
 * the sheet, a second 1R, or a close for a trade that is already closed.
 * Posts whose source isn't "drt-one" go to Log only.
 *
 * Tabs it makes (never touches any other tab):
 *   DRT One Trades   one row per trade
 *   DRT One Summary  totals plus breakdowns by setup and by each tag
 *   Log              every post
 */

// Optional shared secret. Leave "" or set it to the indicator's "Webhook Key".
var SECRET = "";

var SOURCE = "drt-one";
var TRADES = "DRT One Trades";
var SUMMARY = "DRT One Summary";
var LOG = "Log";

// [header, payload key] for the ENTRY part of the row, in column order.
// Keys starting with "=" are filled by this script, not the payload.
var FIELDS = [
  ["Trade ID", "id"], ["Date", "=date"], ["Entry Time (ET)", "=time"], ["Session", "=session"],
  ["Setup", "setup"], ["Side", "side"], ["Chart TF", "tf"], ["Trade # (day)", "trade_no"],
  ["Entry", "entry"], ["SL", "sl"], ["Target", "tp"], ["1R Level", "tp_1r"], ["Risk (pts)", "risk_pts"],
  ["Target (pts)", "target_pts"], ["Contracts", "contracts"], ["Day P&L Before $", "day_pnl_before"],
  ["Also Signal", "also"], ["Signal Price", "signal_price"], ["Signal Time (ET)", "signal_time"],
  ["Ref High", "ref_high"], ["Ref Low", "ref_low"], ["RSI", "rsi"],
  ["Map Active", "map_active"], ["Map Session", "map_session"], ["POC", "poc"], ["POC Dist (pts)", "poc_dist_pts"],
  ["At POC", "at_poc"], ["POC Side", "poc_side"], ["POC Ahead (pts)", "poc_ahead_pts"], ["Entry Zone", "entry_zone"],
  ["Zone Status", "zone_status"], ["Shelf Pos", "shelf_pos"], ["In Thin", "in_thin"], ["Signal Zone", "signal_zone"],
  ["Asia POC", "asia_poc"], ["Asia POC Dist (pts)", "asia_poc_dist_pts"],
  ["Asia High", "asia_high"], ["Asia Low", "asia_low"],
  ["Profile High", "prof_high"], ["Profile Low", "prof_low"], ["Profile Start (ET)", "prof_start"],
  ["Shelf In Low", "shelf_in_low"], ["Shelf In High", "shelf_in_high"],
  ["Shelf Above Low", "shelf_above_low"], ["Shelf Above High", "shelf_above_high"],
  ["Shelf Below Low", "shelf_below_low"], ["Shelf Below High", "shelf_below_high"],
  ["Thin In Low", "thin_in_low"], ["Thin In High", "thin_in_high"],
  ["Thin Above Low", "thin_above_low"], ["Thin Above High", "thin_above_high"],
  ["Thin Below Low", "thin_below_low"], ["Thin Below High", "thin_below_high"],
  ["All Shelves (lo-hi)", "shelves_all"], ["All Thin (lo-hi)", "thin_all"],
  ["PW High", "pw_high"], ["PW Low", "pw_low"], ["2W High", "w2_high"], ["2W Low", "w2_low"],
  ["PW High Dist (pts)", "pw_high_dist"], ["PW Low Dist (pts)", "pw_low_dist"],
  ["2W High Dist (pts)", "w2_high_dist"], ["2W Low Dist (pts)", "w2_low_dist"],
  ["VMap Long (bar)", "vmap_long"], ["VMap Long Setup", "vmap_long_setup"], ["VMap Long Bars Ago", "vmap_long_bars_ago"],
  ["VMap Long Recent", "=vmap_recent"],
  ["VB Pivot Vol", "vb_pivot_vol"], ["VB Pivot z", "vb_pivot_z"], ["VB Pivot Held", "vb_pivot_held"],
  ["VB Vol Hold Bars Ago", "vb_hold_bars_ago"], ["VB Vol Hold Recent", "=hold_recent"],
  ["VB Bubble Bars Ago", "vb_bubble_bars_ago"], ["FVG", "fvg"], ["IFVG", "ifvg"]
];
// Filled by TP 1R and the closing event.
var CLOSE_HEADERS = ["1R Hit", "1R Time (ET)", "Exit Time (ET)", "Exit", "Exit Reason", "P&L (pts)", "R",
  "P&L $", "MFE (pts)", "MAE (pts)", "Bars Held", "Result", "Day Trades After", "Day P&L After $",
  "Day Stopped", "Version", "Entry JSON"];

var HEADERS = FIELDS.map(function (f) { return f[0]; }).concat(CLOSE_HEADERS);
var LOG_HEADERS = ["Received (ET)", "Status", "Trade ID", "Payload"];

function col(name) {
  var i = HEADERS.indexOf(name);
  if (i < 0) throw new Error("no column " + name);
  return i + 1;
}

function letter(n) {
  var s = "";
  while (n > 0) { var m = (n - 1) % 26; s = String.fromCharCode(65 + m) + s; n = Math.floor((n - 1) / 26); }
  return s;
}

function doGet() {
  return ContentService.createTextOutput("DRT One tracker is live.");
}

function doPost(e) {
  var lock = LockService.getScriptLock();
  lock.waitLock(30000);
  try {
    var ss = SpreadsheetApp.getActiveSpreadsheet();
    ensureTabs(ss);
    var raw = (e && e.postData && e.postData.contents) || "";
    var body;
    try {
      body = JSON.parse(raw);
    } catch (err) {
      logRow(ss, "NOT JSON (use 'Any alert() function call')", "", raw);
      return reply({ ok: false, error: "not json" });
    }
    if (!body || typeof body !== "object") {
      logRow(ss, "NOT JSON", "", raw);
      return reply({ ok: false, error: "not json" });
    }
    if (SECRET && body.key !== SECRET) {
      logRow(ss, "BAD KEY", body.id || "", raw);
      return reply({ ok: false, error: "unauthorized" });
    }
    if (body.source !== SOURCE) {
      logRow(ss, "OTHER SOURCE " + String(body.source || "(none)"), body.id || "", raw);
      return reply({ ok: false, error: "wrong source" });
    }
    var status;
    if (body.event === "ENTRY") status = recordEntry(ss, body, raw);
    else if (body.event === "TP" && body.level === "1R") status = record1R(ss, body);
    else if (body.event === "TP" || body.event === "STOP" || body.event === "EXIT") status = recordClose(ss, body);
    else status = "unknown event";
    logRow(ss, (body.event || "?") + (body.level ? " " + body.level : "") + (status === "ok" ? "" : " (" + status + ")"), body.id || "", raw);
    return reply({ ok: true, status: status });
  } catch (err) {
    try {
      logRow(SpreadsheetApp.getActiveSpreadsheet(), "ERROR " + String(err), "", (e && e.postData && e.postData.contents) || "");
    } catch (ignore) {}
    return reply({ ok: false, error: String(err) });
  } finally {
    lock.releaseLock();
  }
}

function recordEntry(ss, b, raw) {
  var sh = ss.getSheetByName(TRADES);
  if (findTradeRow(sh, b.id)) return "duplicate";
  var parts = String(b.time || "").split(" ");
  var row = FIELDS.map(function (f) {
    var k = f[1];
    if (k === "=date") return parts[0] || "";
    if (k === "=time") return parts[1] || "";
    if (k === "=session") return sessionFor(parts[1]);
    if (k === "=vmap_recent") return isNum(b.vmap_long_bars_ago) ? "yes" : "no";
    if (k === "=hold_recent") return isNum(b.vb_hold_bars_ago) ? "yes" : "no";
    return val(b[k]);
  });
  var rest = CLOSE_HEADERS.map(function () { return ""; });
  rest[0] = false;                                 // 1R Hit
  rest[CLOSE_HEADERS.indexOf("Result")] = "OPEN";
  rest[CLOSE_HEADERS.indexOf("Version")] = b.version || "";
  rest[CLOSE_HEADERS.indexOf("Entry JSON")] = String(raw).slice(0, 4000);
  sh.appendRow(row.concat(rest));
  return "ok";
}

function record1R(ss, b) {
  var sh = ss.getSheetByName(TRADES);
  var r = findTradeRow(sh, b.id);
  if (!r) return "no matching entry";
  if (sh.getRange(r, col("1R Hit")).getValue() === true) return "duplicate";
  var parts = String(b.time || "").split(" ");
  sh.getRange(r, col("1R Hit"), 1, 2).setValues([[true, parts[1] || ""]]);
  return "ok";
}

function recordClose(ss, b) {
  var sh = ss.getSheetByName(TRADES);
  var r = findTradeRow(sh, b.id);
  if (!r) return "no matching entry";
  if (sh.getRange(r, col("Exit")).getValue() !== "") return "duplicate";
  var parts = String(b.time || "").split(" ");
  var pnl = Number(b.pnl_pts);
  var result = pnl > 0 ? "Win" : pnl < 0 ? "Loss" : "Breakeven";
  if (b.hit_1r === true && sh.getRange(r, col("1R Hit")).getValue() !== true) {
    sh.getRange(r, col("1R Hit")).setValue(true);
  }
  sh.getRange(r, col("Exit Time (ET)"), 1, 13).setValues([[
    parts[1] || "", val(b.exit), b.reason || b.event || "", val(b.pnl_pts), val(b.r), val(b.pnl_usd),
    val(b.mfe_pts), val(b.mae_pts), val(b.bars_held), result, val(b.day_trades), val(b.day_pnl_usd),
    val(b.day_stopped)
  ]]);
  return "ok";
}

// Sessions by entry time, ET. DRT One only enters 10:00-15:30.
function sessionFor(hhmm) {
  var m = String(hhmm || "").match(/(\d{1,2}):(\d{2})/);
  if (!m) return "";
  var t = Number(m[1]) * 100 + Number(m[2]);
  if (t < 1000) return "Before 10";
  if (t < 1200) return "NY 10-12";
  if (t < 1400) return "NY 12-2";
  if (t < 1600) return "NY 2-4";
  return "After 4";
}

function findTradeRow(sh, id) {
  if (!id) return 0;
  var last = sh.getLastRow();
  if (last < 2) return 0;
  var ids = sh.getRange(2, 1, last - 1, 1).getValues();
  for (var i = ids.length - 1; i >= 0; i--) {
    if (ids[i][0] === id) return i + 2;
  }
  return 0;
}

function isNum(v) {
  return v !== null && v !== undefined && v !== "" && !isNaN(Number(v));
}

// Numbers stay numbers, true/false stay booleans, null = blank.
function val(v) {
  if (v === null || v === undefined) return "";
  if (v === true || v === false) return v;
  if (typeof v === "number") return v;
  return String(v);
}

function logRow(ss, status, id, raw) {
  var lg = ss.getSheetByName(LOG) || ss.insertSheet(LOG);
  lg.appendRow([Utilities.formatDate(new Date(), "America/New_York", "yyyy-MM-dd HH:mm:ss"), status, id, String(raw).slice(0, 5000)]);
}

function reply(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}

/** Run once from the editor. Makes the tabs and the summary; safe to run again. */
function setup() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  ensureTabs(ss);
  buildSummary(ss.getSheetByName(SUMMARY));
}

function ensureTabs(ss) {
  var sh = ss.getSheetByName(TRADES);
  if (!sh) {
    var first = ss.getSheets()[0];
    if (ss.getSheets().length === 1 && first.getLastRow() === 0 && /^(Sheet1|Sheet 1|Hoja 1)$/.test(first.getName())) {
      sh = first.setName(TRADES);
    } else {
      sh = ss.insertSheet(TRADES);
    }
  }
  if (sh.getLastRow() === 0) {
    sh.getRange(1, 1, 1, HEADERS.length).setValues([HEADERS]).setFontWeight("bold");
    sh.setFrozenRows(1);
    sh.setFrozenColumns(1);
    // Dates and times stay as text (already ET), so Sheets doesn't shift them
    var textCols = ["Date", "Entry Time (ET)", "Signal Time (ET)", "Profile Start (ET)", "All Shelves (lo-hi)", "All Thin (lo-hi)", "1R Time (ET)", "Exit Time (ET)"];
    textCols.forEach(function (h) { sh.getRange(1, col(h), sh.getMaxRows(), 1).setNumberFormat("@"); });
    sh.setColumnWidth(col("Entry JSON"), 300);
  }
  var lg = ss.getSheetByName(LOG);
  if (!lg) lg = ss.insertSheet(LOG);
  if (lg.getLastRow() === 0) {
    lg.getRange(1, 1, 1, LOG_HEADERS.length).setValues([LOG_HEADERS]).setFontWeight("bold");
    lg.setFrozenRows(1);
  }
  if (!ss.getSheetByName(SUMMARY)) buildSummary(ss.insertSheet(SUMMARY));
}

function rng(h) {
  var L = letter(col(h));
  return "'" + TRADES + "'!$" + L + "$2:$" + L;
}

function buildSummary(s) {
  var res = rng("Result"), rr = rng("R"), usd = rng("P&L $"), pts = rng("P&L (pts)"), why = rng("Exit Reason");
  var hit1 = rng("1R Hit"), dates = rng("Date");
  var closed = "COUNTIF(" + res + ",\"Win\")+COUNTIF(" + res + ",\"Loss\")+COUNTIF(" + res + ",\"Breakeven\")";
  var rows = [
    ["DRT One v1, forward test (1 ES unless Contracts says otherwise)"],
    [""],
    ["Closed trades", "=" + closed],
    ["Open trades", "=COUNTIF(" + res + ",\"OPEN\")"],
    ["Wins", "=COUNTIF(" + res + ",\"Win\")"],
    ["Losses", "=COUNTIF(" + res + ",\"Loss\")"],
    ["Win rate", "=IFERROR(B5/B3,0)"],
    ["Total points", "=SUM(" + pts + ")"],
    ["Total R", "=SUM(" + rr + ")"],
    ["Average R per trade", "=IFERROR(B9/B3,0)"],
    ["Total $ (net of costs)", "=SUM(" + usd + ")"],
    ["Days with a trade", "=IFERROR(COUNTUNIQUE(FILTER(" + dates + "," + dates + "<>\"\")),0)"],
    ["Reached 1R", "=IFERROR(COUNTIFS(" + hit1 + ",TRUE," + why + ",\"<>\")/B3,0)"],
    ["Exit: TARGET", "=COUNTIF(" + why + ",\"TARGET\")"],
    ["Exit: STOP", "=COUNTIF(" + why + ",\"STOP\")"],
    ["Exit: EOD", "=COUNTIF(" + why + ",\"EOD\")"],
    [""]
  ];
  s.clear();
  for (var i = 0; i < rows.length; i++) s.getRange(i + 1, 1, 1, rows[i].length).setValues([rows[i]]);
  s.getRange("A1").setFontWeight("bold").setFontSize(12);
  s.getRange("B7").setNumberFormat("0%");
  s.getRange("B10").setNumberFormat("0.00");
  s.getRange("B11").setNumberFormat("$#,##0");
  s.getRange("B13").setNumberFormat("0%");
  var row = rows.length + 1;
  row = breakdown(s, row, "By setup", "Setup", ["CRT_LONG", "DIV_BULL", "DIV_BEAR"]);
  row = breakdown(s, row, "By session (entry time)", "Session", ["NY 10-12", "NY 12-2", "NY 2-4"]);
  row = breakdown(s, row, "By trade # of the day", "Trade # (day)", [1, 2, 3, 4, 5]);
  s.getRange(row, 1).setValue("Volume Map tags (logged only; not used by the entries in v1)").setFontStyle("italic");
  row += 2;
  row = breakdown(s, row, "At POC", "At POC", [true, false]);
  row = breakdown(s, row, "POC side", "POC Side", ["above", "below", "at", "none"]);
  row = breakdown(s, row, "Entry zone", "Entry Zone", ["poc", "shelf", "thin", "none"]);
  row = breakdown(s, row, "Shelf position", "Shelf Pos", ["top_edge", "bottom_edge", "middle", "inside", "none"]);
  row = breakdown(s, row, "In thin zone", "In Thin", [true, false]);
  row = breakdown(s, row, "Signal zone (CRT: sweep wick; Div: pivot)", "Signal Zone", ["poc", "shelf", "thin", "none"]);
  row = breakdown(s, row, "VMap long within the recent window", "VMap Long Recent", ["yes", "no"]);
  row = breakdown(s, row, "Volume Bubbles pivot volume", "VB Pivot Vol", ["strong", "weak", "none"]);
  row = breakdown(s, row, "Volume Bubbles Vol hold recent", "VB Vol Hold Recent", ["yes", "no"]);
  row = breakdown(s, row, "FVG at entry", "FVG", [true, false]);
  breakdown(s, row, "IFVG at entry", "IFVG", [true, false]);
}

// Trades / Wins / Win rate / Avg R / Total R / Total $ for each value of one column.
function breakdown(s, row, title, header, names) {
  var c = rng(header), res = rng("Result"), rr = rng("R"), usd = rng("P&L $");
  s.getRange(row, 1, 1, 7).setValues([[title, "Trades", "Wins", "Win rate", "Avg R", "Total R", "Total $"]]).setFontWeight("bold");
  for (var i = 0; i < names.length; i++) {
    var r = row + 1 + i, key = c + ",A" + r;
    s.getRange(r, 1, 1, 7).setValues([[
      names[i],
      "=COUNTIFS(" + key + "," + res + ",\"<>OPEN\"," + res + ",\"<>\")",
      "=COUNTIFS(" + key + "," + res + ",\"Win\")",
      "=IFERROR(C" + r + "/B" + r + ",0)",
      "=IFERROR(F" + r + "/B" + r + ",0)",
      "=SUMIFS(" + rr + "," + key + ")",
      "=SUMIFS(" + usd + "," + key + ")"
    ]]);
  }
  s.getRange(row + 1, 4, names.length, 1).setNumberFormat("0%");
  s.getRange(row + 1, 5, names.length, 1).setNumberFormat("0.00");
  s.getRange(row + 1, 7, names.length, 1).setNumberFormat("$#,##0");
  return row + names.length + 2;
}

/** Adds one sample trade (ID TEST-1) so you can see the layout. Delete its row after. */
function addTestTrade() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  ensureTabs(ss);
  var base = { source: SOURCE, version: "drt-one-v1", symbol: "TEST", tf: "1", id: "TEST-1", setup: "DIV_BULL", side: "LONG" };
  var entry = Object.assign({}, base, {
    event: "ENTRY", time: "2026-12-28 10:42", entry: 7000, sl: 6996, tp: 7008, tp_1r: 7004, risk_pts: 4,
    target_pts: 8, contracts: 1, trade_no: 1, day_pnl_before: 0, also: "", signal_price: 6997.5,
    signal_time: "2026-12-28 10:37", ref_high: null, ref_low: null, rsi: 41.2, map_active: true,
    map_session: "Developing (Asia+)", poc: 7003.5, poc_dist_pts: -3.5, at_poc: false, poc_side: "below",
    poc_ahead_pts: 3.5, entry_zone: "shelf", zone_status: "Shelf bottom edge", shelf_pos: "bottom_edge",
    in_thin: false, signal_zone: "thin", asia_poc: 6990.5, asia_poc_dist_pts: 9.5, vmap_long: false,
    vmap_long_setup: "", vmap_long_bars_ago: 12, vb_pivot_vol: "strong", vb_pivot_z: 3.1, vb_pivot_held: true,
    vb_hold_bars_ago: null, vb_bubble_bars_ago: 4, fvg: true, ifvg: false,
    asia_high: 6996, asia_low: 6978, prof_high: 7031, prof_low: 6975, prof_start: "2026-12-27 19:00",
    shelf_in_low: 6999, shelf_in_high: 7006, shelf_above_low: 7015, shelf_above_high: 7019,
    shelf_below_low: 6988, shelf_below_high: 6992, thin_in_low: null, thin_in_high: null,
    thin_above_low: 7008, thin_above_high: 7012, thin_below_low: 6993, thin_below_high: 6997,
    shelves_all: "6988-6992;6999-7006;7015-7019", thin_all: "6975-6980;6993-6997;7008-7012",
    pw_high: 7050.5, pw_low: 6890.25, w2_high: 7012, w2_low: 6850.75,
    pw_high_dist: -50.5, pw_low_dist: 109.75, w2_high_dist: -12, w2_low_dist: 149.25
  });
  recordEntry(ss, entry, JSON.stringify(entry));
  record1R(ss, Object.assign({}, base, { event: "TP", level: "1R", time: "2026-12-28 10:47", price: 7004 }));
  recordClose(ss, Object.assign({}, base, {
    event: "TP", level: "TARGET", time: "2026-12-28 10:58", price: 7008, exit: 7008, reason: "TARGET",
    pnl_pts: 8, r: 2, pnl_usd: 395, mfe_pts: 8, mae_pts: 1.25, hit_1r: true, bars_held: 16, day_trades: 1,
    day_pnl_usd: 395, day_stopped: false
  }));
}
