// In-memory ExcelScript mock: values/formulas/tables/names are real; formats, validation and colors are recorded only.
// Column inserts shift cells and every formula reference to the shifted columns (like Excel).
const fs = require("fs");
const vm = require("vm");
const [, , modelIn, scriptJs, modelOut] = process.argv;
const M = JSON.parse(fs.readFileSync(modelIn, "utf8"));
const log = { cf: [], dv: [], fmt: 0, hidden: [], merges: [], inserts: [] };
// Excel Online limits (12/24): one read/write call may not move more than ~5 MB; we fail at 4 MB, and also on any single
// getValues/getFormulas over 500 rows or setValues/setFormulas over 150 rows (the script rules). MOCK_NO_LIMITS=1 turns this off.
const LIMITS = !process.env.MOCK_NO_LIMITS;
const MAX_READ_ROWS = 500, MAX_WRITE_ROWS = 150, MAX_BYTES = 4e6;
const stats = { reads: 0, writes: 0, maxReadRows: 0, maxWriteRows: 0, maxReadBytes: 0, maxPendingBytes: 0 };
let pending = 0;
function onRead(nr, payload) {
  stats.reads++; stats.maxReadRows = Math.max(stats.maxReadRows, nr);
  const b = payload === undefined ? 0 : JSON.stringify(payload).length;
  stats.maxReadBytes = Math.max(stats.maxReadBytes, b);
  if (LIMITS && nr > MAX_READ_ROWS) throw new Error(`LIMIT: one read of ${nr} rows (max ${MAX_READ_ROWS})`);
  if (LIMITS && b > MAX_BYTES) throw new Error(`LIMIT: ResponsePayloadSizeLimitExceeded (${b} bytes in one read)`);
  pending = 0; // a read syncs: the queued writes went out
}
function onWrite(nr, payload) {
  stats.writes++; stats.maxWriteRows = Math.max(stats.maxWriteRows, nr);
  pending += JSON.stringify(payload).length + 40;
  stats.maxPendingBytes = Math.max(stats.maxPendingBytes, pending);
  if (LIMITS && nr > MAX_WRITE_ROWS) throw new Error(`LIMIT: one write of ${nr} rows (max ${MAX_WRITE_ROWS})`);
  if (LIMITS && pending > MAX_BYTES) throw new Error(`LIMIT: RequestPayloadSizeLimitExceeded (${pending} bytes queued since the last read)`);
}

global.ExcelScript = {
  InsertShiftDirection: { down: "Down", right: "Right" },
  RangeCopyType: { all: "All", formulas: "Formulas", values: "Values", formats: "Formats" },
  ClearApplyTo: { all: "All", formats: "Formats", contents: "Contents" },
  ConditionalFormatType: { custom: "Custom", dataBar: "DataBar", colorScale: "ColorScale" },
  HorizontalAlignment: { general: "General", left: "Left", center: "Center" },
  VerticalAlignment: { top: "Top", center: "Center", bottom: "Bottom" },
  DataValidationAlertStyle: { stop: "Stop", warning: "Warning", information: "Information" },
};
const colNum = (s) => { let n = 0; for (const ch of s) n = n * 26 + ch.charCodeAt(0) - 64; return n - 1; };
const colStr = (i) => { let s = ""; let n = i + 1; while (n > 0) { const m = (n - 1) % 26; s = String.fromCharCode(65 + m) + s; n = Math.floor((n - 1) / 26); } return s; };
const parseA1 = (a) => { const m = /^\$?([A-Z]+)\$?(\d+)$/.exec(a); if (!m) throw new Error("bad addr " + a); return [parseInt(m[2]) - 1, colNum(m[1])]; };

const sheets = new Map();
function loadSheets() {
for (const s of M.sheets) {
  const cells = new Map();
  for (const [k, v] of Object.entries(s.cells)) cells.set(k, v);
  const sh = { name: s.name, cells, cfs: [] };
  sheets.set(s.name, sh);
  for (const [a, f, t] of s.cfs || []) { const cf = new CF(sh, a); cf.formula = f; cf.type = (t === "expression" || String(t).startsWith("new:")) ? "Custom" : "ColorScale"; cf.orig = true; sh.cfs.push(cf); }
}
}
const order = M.sheets.map((s) => s.name);
const tables = M.tables.map((t) => {
  const [a, b] = t.ref.split(":"); const [r0, c0] = parseA1(a); const [r1, c1] = parseA1(b);
  return { name: t.name, sheet: t.sheet, r0, c0, nr: r1 - r0 + 1, nc: c1 - c0 + 1 };
});
const names = new Map(Object.entries(M.names));

// ---- reference shifting ----
function shiftFormula(f, fSheet, tSheet, col0, n) {
  const parts = f.split(/("(?:[^"]|"")*")/);
  const re = /((?:'(?:[^']|'')+'|[A-Za-z_][A-Za-z0-9_.]*)!)?(\$?)([A-Z]{1,3})(\$?)(\d+)(?::(\$?)([A-Z]{1,3})(\$?)(\d+))?/g;
  for (let i = 0; i < parts.length; i += 2) {
    parts[i] = parts[i].replace(re, (all, sh, d1, c1, d2, r1, d3, c2, d4, r2, off, str) => {
      const prev = off > 0 ? str[off - 1] : "";
      if (/[A-Za-z0-9_.$]/.test(prev)) return all;
      const nextCh = str[off + all.length] || "";
      if (/[A-Za-z0-9_(]/.test(nextCh)) return all;
      let sheet = fSheet;
      if (sh) { sheet = sh.slice(0, -1); if (sheet.startsWith("'")) sheet = sheet.slice(1, -1).replace(/''/g, "'"); }
      if (sheet !== tSheet) return all;
      const sc = (c) => { const k = colNum(c); return k >= col0 ? colStr(k + n) : c; };
      let o = (sh || "") + d1 + sc(c1) + d2 + r1;
      if (c2 !== undefined) o += ":" + d3 + sc(c2) + d4 + r2;
      return o;
    });
  }
  return parts.join("");
}
function insertColumns(sheetName, col0, n, rowFrom, rowTo) {
  log.inserts.push([sheetName, colStr(col0), n]);
  const sh = sheets.get(sheetName);
  const moved = new Map();
  for (const [k, v] of sh.cells) {
    const [r, c] = k.split(",").map(Number);
    if (c >= col0 && r >= rowFrom && r <= rowTo) moved.set(`${r},${c + n}`, v); else moved.set(k, v);
  }
  sh.cells = moved;
  for (const s of sheets.values()) for (const v of s.cells.values()) if (v.f) v.f = shiftFormula(v.f, s.name, sheetName, col0, n);
  for (const [k, v] of names) names.set(k, shiftFormula(v, "", sheetName, col0, n));
  for (const t of tables) if (t.sheet === sheetName && t.c0 >= col0) t.c0 += n;
}

// ---- objects ----
const stub = () => new Proxy(function () {}, { get: (t, p) => (p === "then" ? undefined : (...a) => { log.fmt++; return stub(); }) });
class CF {
  constructor(sheet, addr) { this.sheet = sheet; this.addr = addr; this.formula = ""; this.fill = ""; this.font = ""; }
  getType() { return this.type || "Custom"; }
  getCustom() {
    const me = this;
    return { getRule: () => ({ getFormula: () => me.formula, setFormula: (f) => { me.formula = f; } }),
      getFormat: () => ({ getFill: () => ({ setColor: (c) => { me.fill = c; } }),
        getFont: () => ({ setColor: (c) => { me.font = c; }, setBold: () => {} }) }) };
  }
  getPriority() { return this.sheet.cfs.indexOf(this); }
  setPriority(p) {
    const a = this.sheet.cfs; a.splice(a.indexOf(this), 1);
    if (p < 0 || p > a.length) a.push(this); else a.splice(p, 0, this);
  }
}
class Range {
  constructor(sheet, r0, c0, nr, nc) { Object.assign(this, { sheet, r0, c0, nr, nc }); }
  get sh() { return sheets.get(this.sheet); }
  cell(r, c) { return this.sh.cells.get(`${this.r0 + r},${this.c0 + c}`); }
  put(r, c, d) { const k = `${this.r0 + r},${this.c0 + c}`; if (d === null) this.sh.cells.delete(k); else this.sh.cells.set(k, d); }
  getValues() { const o = this._getValues(); onRead(this.nr === 1048576 ? 1 : this.nr, o); return o; }
  _getValues() { const o = []; for (let r = 0; r < this.nr; r++) { const row = []; for (let c = 0; c < this.nc; c++) { const d = this.cell(r, c); row.push(d && d.v !== undefined && d.v !== null ? d.v : ""); } o.push(row); } return o; }
  getFormulas() { const o = this._getFormulas(); onRead(this.nr, o); return o; }
  _getFormulas() { const o = []; for (let r = 0; r < this.nr; r++) { const row = []; for (let c = 0; c < this.nc; c++) { const d = this.cell(r, c); row.push(d ? (d.f !== undefined ? d.f : (d.v === undefined || d.v === null ? "" : d.v)) : ""); } o.push(row); } return o; }
  _set(r, c, x) {
    // like typing: a leading apostrophe keeps text; a number-looking text becomes a number
    if (typeof x === "string" && x.startsWith("'")) { this.put(r, c, { v: x.slice(1), t: "s" }); return; }
    if (typeof x === "string" && /^-?\d+(\.\d+)?$/.test(x.trim())) { this.put(r, c, { v: parseFloat(x) }); return; }
    if (typeof x === "string" && x.startsWith("=")) this.put(r, c, { f: x, v: "" });
    else if (x === "" || x === null || x === undefined) this.put(r, c, null);
    else this.put(r, c, { v: x });
  }
  setValues(v) { onWrite(v.length, v); if (v.length !== this.nr || v[0].length !== this.nc) throw new Error(`setValues size ${v.length}x${v[0].length} vs ${this.nr}x${this.nc} at ${this.getAddress()}`); v.forEach((row, r) => row.forEach((x, c) => this._set(r, c, x))); }
  setValue(x) { onWrite(1, [[x]]); for (let r = 0; r < this.nr; r++) for (let c = 0; c < this.nc; c++) this._set(r, c, x); }
  setFormulas(v) { onWrite(v.length, v); if (v.length !== this.nr || v[0].length !== this.nc) throw new Error(`setFormulas size ${v.length}x${v[0].length} vs ${this.nr}x${this.nc} at ${this.getAddress()}`); v.forEach((row, r) => row.forEach((x, c) => this._set(r, c, x))); }
  setFormula(x) { this.setValue(x); }
  setNumberFormat() { log.fmt++; }
  getFormat() { return stub(); }
  getCell(r, c) { return new Range(this.sheet, this.r0 + r, this.c0 + c, 1, 1); }
  getColumn(c) { return new Range(this.sheet, this.r0, this.c0 + c, this.nr, 1); }
  getResizedRange(dr, dc) { return new Range(this.sheet, this.r0, this.c0, this.nr + dr, this.nc + dc); }
  getEntireColumn() { return new Range(this.sheet, 0, this.c0, 1048576, this.nc); }
  getRowIndex() { onRead(1); return this.r0; } getColumnIndex() { onRead(1); return this.c0; }
  getRowCount() { onRead(1); return this.nr; } getColumnCount() { onRead(1); return this.nc; }
  getWorksheet() { return new Worksheet(this.sheet); }
  getAddress() { onRead(1); return this._addr(); }
  _addr() { return `'${this.sheet}'!${colStr(this.c0)}${this.r0 + 1}:${colStr(this.c0 + this.nc - 1)}${this.r0 + this.nr}`; }
  insert(dir) { if (dir !== "Right" || this.nr !== 1048576) throw new Error("mock: only entire-column insert right"); insertColumns(this.sheet, this.c0, this.nc, 0, 1048576); return this; }
  clear(t) { if (t === "Formats") return; for (let r = 0; r < this.nr; r++) for (let c = 0; c < this.nc; c++) this.put(r, c, null); }
  merge() { log.merges.push(this._addr()); } unmerge() {}
  copyFrom(src, type) { if (type !== "Formats") throw new Error("mock: copyFrom only formats"); }
  setColumnHidden(h) { log.hidden.push([this.sheet, colStr(this.c0), h]); }
  getDataValidation() { const a = this._addr(); return { clear: () => {}, setRule: (r) => log.dv.push([a, r.list.source]), setErrorAlert: () => {} }; }
  addConditionalFormat() { const cf = new CF(this.sh, this._addr()); this.sh.cfs.unshift(cf); log.cf.push(cf); return cf; }
  getConditionalFormats() { return this.sh.cfs.slice(); }
}
class Worksheet {
  constructor(name) { this.name = name; }
  getName() { return this.name; }
  getRange(a) {
    if (a === undefined) return new Range(this.name, 0, 0, 1048576, 16384);
    const [x, y] = a.split(":"); const [r0, c0] = parseA1(x); const [r1, c1] = y ? parseA1(y) : [r0, c0];
    return new Range(this.name, r0, c0, r1 - r0 + 1, c1 - c0 + 1);
  }
  getRangeByIndexes(r, c, nr, nc) { return new Range(this.name, r, c, nr, nc); }
  getUsedRange() {
    onRead(1);
    let r0 = Infinity, c0 = Infinity, r1 = -1, c1 = -1;
    for (const [k, d] of sheets.get(this.name).cells) {
      if (d.f === undefined && (d.v === "" || d.v === null || d.v === undefined)) continue;
      const [r, c] = k.split(",").map(Number);
      r0 = Math.min(r0, r); c0 = Math.min(c0, c); r1 = Math.max(r1, r); c1 = Math.max(c1, c);
    }
    return r1 < 0 ? new Range(this.name, 0, 0, 1, 1) : new Range(this.name, r0, c0, r1 - r0 + 1, c1 - c0 + 1);
  }
  getPosition() { return order.indexOf(this.name); }
  setPosition(p) { order.splice(order.indexOf(this.name), 1); order.splice(p, 0, this.name); }
  setTabColor() {} getFreezePanes() { return { freezeAt: () => {} }; }
}
class Table {
  constructor(t) { this.t = t; }
  getName() { return this.t.name; } setName(n) { this.t.name = n; }
  getWorksheet() { return new Worksheet(this.t.sheet); }
  getRange() { const t = this.t; return new Range(t.sheet, t.r0, t.c0, t.nr, t.nc); }
  getHeaderRowRange() { const t = this.t; return new Range(t.sheet, t.r0, t.c0, 1, t.nc); }
  getRangeBetweenHeaderAndTotal() { const t = this.t; return new Range(t.sheet, t.r0 + 1, t.c0, t.nr - 1, t.nc); }
  addColumn(index, values, name) {
    const t = this.t;
    const at = index === undefined || index === null || index < 0 ? t.nc : index;
    if (at < t.nc) insertColumns(t.sheet, t.c0 + at, 1, t.r0, t.r0 + t.nr - 1);
    else for (let r = 0; r < t.nr; r++) if (sheets.get(t.sheet).cells.has(`${t.r0 + r},${t.c0 + t.nc}`)) throw new Error("mock: addColumn at end over data");
    t.nc += 1;
    new Range(t.sheet, t.r0, t.c0 + at, 1, 1).setValue(name);
    return { getName: () => name };
  }
  addRow() { this.t.nr += 1; }
  setPredefinedTableStyle() {}
}
loadSheets();
const workbook = {
  getTable: (n) => { const t = tables.find((x) => x.name === n); return t ? new Table(t) : undefined; },
  getWorksheet: (n) => (sheets.has(n) ? new Worksheet(n) : undefined),
  addWorksheet: (n) => { if (sheets.has(n)) throw new Error("exists " + n); sheets.set(n, { name: n, cells: new Map(), cfs: [] }); order.push(n); return new Worksheet(n); },
  getNamedItem: (n) => (names.has(n) ? { getName: () => n } : undefined),
  addNamedItem: (n, ref) => { if (names.has(n)) throw new Error("name exists " + n); names.set(n, ref); return { getName: () => n }; },
  addTable: (rg, h) => { const t = { name: "Table" + (tables.length + 1), sheet: rg.sheet, r0: rg.r0, c0: rg.c0, nr: rg.nr, nc: rg.nc }; tables.push(t); return new Table(t); },
};

const code = fs.readFileSync(scriptJs, "utf8");
vm.runInThisContext(code + "\n;globalThis.__main = main;");
const res = globalThis.__main(workbook);
console.log(JSON.stringify(res, null, 1));
console.error(JSON.stringify({ inserts: log.inserts, cfs: log.cf.length, dvs: log.dv.length, hidden: log.hidden }, null, 0));
console.error("STATS " + JSON.stringify(stats));
// prior CF list per sheet (so priority checks can be inspected)
const outM = { sheets: order.map((n) => ({ name: n, cells: Object.fromEntries(sheets.get(n).cells),
  cfs: sheets.get(n).cfs.map((c) => [c.addr, c.formula, c.orig ? "expression" : "new:" + c.fill]) })),
  tables: tables.map((t) => ({ name: t.name, sheet: t.sheet, ref: `${colStr(t.c0)}${t.r0 + 1}:${colStr(t.c0 + t.nc - 1)}${t.r0 + t.nr}` })),
  names: Object.fromEntries(names) };
fs.writeFileSync(modelOut, JSON.stringify(outM));
