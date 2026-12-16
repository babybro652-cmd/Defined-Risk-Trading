# PIT Tracker: Power Automate walkthrough (v4, updated 12/16/2026)

For PIT_TRACKER_v4.xlsx. A training day is 8 hours (shift 6:00 AM to 2:30 PM, 30-minute lunch); every hours number uses 8 per day. The forklift is the reach truck at this site, so v4 has one machine for both: FORKLIFT (REACH TRUCK), forklift form, 25 minutes. Same setup as v3 (one scheduled flow, every 15 minutes, one script), with v4 changes. Each run:
1. MOVED TO PIT: stamps HIRE DATE + 1 day (date only) when HIRE DATE is filled and MOVED TO PIT is blank, once that day has arrived (or sooner, if PIT PHASE already shows a PIT or FZ phase). It never changes a MOVED TO PIT you typed.
2. PIT STATUS (new): ON SCHEDULE turns IN PROGRESS when HOURS BEHIND (HOURS MISSED minus HOURS MADE UP) reaches 8 or more, and turns back to ON SCHEDULE once the missed hours are made up (under 8 behind). It never touches NOT STARTED, ON HOLD, ON LEAVE, COMPLETED or NOT APPLICABLE, and it leaves an IN PROGRESS alone when no hours were ever missed.
3. STATUS DATE: stamps date and time when COMP STATUS turns COMPLETED or TERMINATED (drives the Completed / Terminated tabs and stops WEEK, DAYS PIT and PIT HOURS).
4. CORRECTIONS LOG (new, one row per road test per machine):
   - Trainee is ACTIVE, MOVED TO PIT is filled, and the badge has no ROAD TEST 1 rows yet: adds one ROAD TEST 1 row per required machine, PIT TYPE filled in. Required machines come from ReqTable (LIST tab), using TRAINING FOR when it is filled, else TEAM.
   - RT2 DATE is filled and the badge has no ROAD TEST 2 rows yet: adds ROAD TEST 2 rows for the same machines as road test 1.
   - It never adds a second set and never deletes a row. You type CATEGORY, START / END TIME and the ISSUES.
5. INCIDENTS: fills DATE (today), LOCATION (Campus South or Main) and EQUIPMENT from the trainee's PIT PHASE if you left them blank. Incidents do NOT post to Teams. CHARGED TO is a formula: CHARGED TO OVERRIDE if filled, else Campus South = beginning trainer, Main = middle trainer (ending trainer if no middle).
6. Builds a ready-to-post Teams message for every newly completed trainee (once, when STATUS DATE is stamped). Trainers line: "Trainers: X (start), Y (middle), Z (end)" (the middle part only shows when MIDDLE TRAINER is filled).

It only fills empty cells, plus the ON SCHEDULE / IN PROGRESS switch. It never moves or deletes anything.

## Moving from v3 (one time, before you turn the v4 flow on)
Order matters: import first, flow second. If the flow runs first, it creates new per-machine log rows and the import then skips those badges' old corrections.
1. Upload PIT_TRACKER_v4.xlsx to the same SharePoint site or OneDrive folder as v3 and open it in Excel (browser).
2. In v3: PIT TRACKER tab, click the corner box above row 1 (select all), Ctrl+C. In v4: V3 TRACKER tab, click A1, Ctrl+Shift+V (paste values). Do the same for v3 CORRECTIONS LOG into V3 LOG, and v3 INCIDENTS into V3 INCIDENTS.
3. v4: Automate tab > New Script, paste the ImportFromV3 script (Part 1b below), save, Run once. It returns a short summary (how many trainees, road tests and incidents it copied). Running it again does not duplicate anything.
4. Check PIT TRACKER, CORRECTIONS LOG and INCIDENTS. Then clear the three V3 tabs (select all, Delete); nothing reads them after the import.
5. Fill TRAINING FOR for any SUPERVISOR, MANAGER or CROSSTRAIN trainees (MISSING shows "Pick TRAINING FOR" until you do), MIDDLE TRAINER where one helped, and HOURS MISSED for anyone behind.
6. Turn off the v3 flow, then build the v4 flow (Part 2) pointing at PIT_TRACKER_v4.xlsx. Do not run both flows at once.

How old log rows convert: v3 had one row per badge for all machines. Each v3 road test becomes one v4 row (ROAD TEST # 1 or 2, the old PIT TYPE, CATEGORY, ISSUE 1 to 4, NOTES "Imported from v3"). Results stay the same because v4 totals corrections across all rows of the same badge and road test. Old Forklift and Reach_Truck rows become FORKLIFT (REACH TRUCK); when v3 has both SO FORKLIFT and SO REACH TRUCK dates, the later one is kept. Trainees with no corrections yet in v3 get no imported rows, so the flow adds their per-machine rows.

## Part 1. Save the scripts in the workbook
1. Open the file in Excel (browser).
2. Automate tab > New Script.
3. Delete the sample code, paste the script below.
4. Rename it StampAndNotify (click the name at the top), then Save.
5. Click Run once to test. It should finish with no error.

### Part 1a. StampAndNotify (runs every 15 minutes from the flow)

```ts
function main(workbook: ExcelScript.Workbook): string[] {
  const OFFSET_HOURS: number = -5; // Eastern Standard Time. Change to -4 from mid-March to early November.
  const BR: string = "<br>"; // line break in Teams. If Teams shows "<br>" as text, change to "\n".
  const BEHIND_LIMIT: number = 8; // hours behind that turn ON SCHEDULE into IN PROGRESS
  const now: number = (Date.now() + OFFSET_HOURS * 3600000) / 86400000 + 25569;
  const today: number = Math.floor(now);
  const messages: string[] = [];
  type Cell = string | number | boolean;
  type Row = Cell[];

  const upper = (x: Cell): string => String(x).trim().toUpperCase();
  const num = (x: Cell): number => typeof x === "number" ? x : (parseFloat(String(x)) || 0);
  const fmtDate = (x: Cell): string => {
    if (typeof x !== "number" || x === 0) { return String(x); }
    const d: Date = new Date(Math.round((x - 25569) * 86400000));
    return (d.getUTCMonth() + 1) + "/" + d.getUTCDate() + "/" + d.getUTCFullYear();
  };
  const equipFromPhase = (p: string): string => {
    const map: string[][] = [["END RIDER", "END RIDER"], ["CENTER RIDER", "CENTER RIDER"],
      ["FORKLIFT", "FORKLIFT (REACH TRUCK)"], ["REACH", "FORKLIFT (REACH TRUCK)"], ["DOCK TRUCK", "DOCK TRUCK"],
      ["CHERRY", "CHERRY PICKER"], ["SIT DOWN", "SIT DOWN LIFT"], ["SELECTION", "END RIDER"]];
    for (const m of map) { if (p.indexOf(m[0]) >= 0) { return m[1]; } }
    return "";
  };
  // ReqTable equipment header -> CORRECTIONS LOG PIT TYPE (the forklift is the reach truck at this site)
  const PIT_TYPE: Map<string, string> = new Map<string, string>([
    ["END RIDER", "End_Rider_Pallet_Jack"], ["CENTER RIDER", "Center_Rider_Pallet_Jack"],
    ["FORKLIFT (REACH TRUCK)", "Forklift_Reach_Truck"], ["DOCK TRUCK", "Dock_Truck"], ["CHERRY PICKER", "Cherry_Picker"],
    ["SIT DOWN LIFT", "Sit_Down_Lift"]]);

  // ---- PIT TRACKER ----
  const t: ExcelScript.Table = workbook.getTable("PITTrackerTable");
  if (!t) { throw new Error("Table PITTrackerTable not found"); }
  const heads: string[] = t.getHeaderRowRange().getValues()[0].map((h: Cell) => upper(h));
  const c = (n: string): number => heads.indexOf(n);
  ["BADGE", "TEAM", "TRAINING FOR", "HIRE DATE", "PIT PHASE", "PIT STATUS", "COMP STATUS", "MOVED TO PIT", "STATUS DATE",
    "RT2 DATE", "HOURS MISSED", "HOURS MADE UP"].forEach((n: string) => {
    if (c(n) < 0) { throw new Error("Missing column on PIT TRACKER: " + n); }
  });
  const body: ExcelScript.Range = t.getRangeBetweenHeaderAndTotal();
  const v: Row[] = body.getValues();
  const txt = (row: Row, n: string): string => {
    const i: number = c(n); return i < 0 ? "" : String(row[i]).trim();
  };
  const dt = (row: Row, n: string): string => {
    const i: number = c(n); return i < 0 ? "" : fmtDate(row[i]);
  };
  const byBadge: Map<string, number> = new Map<string, number>();

  v.forEach((row: Row, r: number) => {
    const badge: string = txt(row, "BADGE");
    if (badge === "") { return; }
    if (!byBadge.has(badge)) { byBadge.set(badge, r); }
    const comp: string = upper(row[c("COMP STATUS")]);
    // MOVED TO PIT = HIRE DATE + 1 day (date only)
    const hire: Cell = row[c("HIRE DATE")];
    if (typeof hire === "number" && hire > 0 && row[c("MOVED TO PIT")] === "") {
      const moveDay: number = Math.floor(hire) + 1;
      const phase: string = upper(row[c("PIT PHASE")]);
      if (today >= moveDay || (phase !== "" && !phase.startsWith("CAMPUS"))) {
        const cell: ExcelScript.Range = body.getCell(r, c("MOVED TO PIT"));
        cell.setValue(moveDay); cell.setNumberFormat("m/d/yyyy");
        row[c("MOVED TO PIT")] = moveDay;
      }
    }
    // PIT STATUS: only ON SCHEDULE <-> IN PROGRESS, from hours behind
    if (comp !== "COMPLETED" && comp !== "TERMINATED") {
      const missed: number = num(row[c("HOURS MISSED")]);
      const behind: number = Math.max(0, missed - num(row[c("HOURS MADE UP")]));
      const ps: string = upper(row[c("PIT STATUS")]);
      let next: string = "";
      if (ps === "ON SCHEDULE" && behind >= BEHIND_LIMIT) { next = "IN PROGRESS"; }
      if (ps === "IN PROGRESS" && missed > 0 && behind < BEHIND_LIMIT) { next = "ON SCHEDULE"; }
      if (next !== "") { body.getCell(r, c("PIT STATUS")).setValue(next); row[c("PIT STATUS")] = next; }
    }
    if ((comp === "COMPLETED" || comp === "TERMINATED") && row[c("STATUS DATE")] === "") {
      const cell: ExcelScript.Range = body.getCell(r, c("STATUS DATE"));
      cell.setValue(now); cell.setNumberFormat("m/d/yyyy h:mm AM/PM");
      if (comp === "COMPLETED") {
        const mid: string = txt(row, "MIDDLE TRAINER");
        messages.push([
          "PIT SIGN-OFF COMPLETE",
          "Trainee: " + txt(row, "NAME") + " (Badge " + badge + ")",
          "Team: " + txt(row, "TEAM") + (txt(row, "TRAINING FOR") !== "" ? " (training for " + txt(row, "TRAINING FOR") + ")" : ""),
          "Hire date: " + dt(row, "HIRE DATE") + "  |  Signed off: " + dt(row, "SIGN OFF DATE"),
          "Trainers: " + txt(row, "BEGINNING TRAINER") + " (start), " + (mid !== "" ? mid + " (middle), " : "") +
            txt(row, "ENDING TRAINER") + " (end)",
          "Road test 1: " + txt(row, "ROAD TEST") + "  |  Road test 2: " + txt(row, "ROAD TEST 2"),
          "Equipment signed off: " + txt(row, "EQUIP PROGRESS"),
          "PIT hours (est.): " + txt(row, "TRAINED HOURS") + "  |  Pace: " + txt(row, "PACE"),
          "Incidents: " + txt(row, "INCIDENTS") + "  |  Impacts: " + txt(row, "IMPACTS") +
            "  |  Near misses: " + txt(row, "NEAR MISSES") + "  |  Checklist fails: " + txt(row, "CHECKLIST FAILS")
        ].join(BR));
      }
    }
  });

  // ---- CORRECTIONS LOG: one row per road test per machine ----
  const cl: ExcelScript.Table = workbook.getTable("CorrectionsLog");
  const req: ExcelScript.Table = workbook.getTable("ReqTable");
  if (cl && req) {
    const lh: string[] = cl.getHeaderRowRange().getValues()[0].map((h: Cell) => upper(h));
    const lc = (n: string): number => lh.indexOf(n);
    ["BADGE", "ROAD TEST #", "PIT TYPE"].forEach((n: string) => {
      if (lc(n) < 0) { throw new Error("Missing column on CORRECTIONS LOG: " + n); }
    });
    const clBody: ExcelScript.Range = cl.getRangeBetweenHeaderAndTotal();
    const clVals: Row[] = clBody.getValues();
    const have: Map<string, string[]> = new Map<string, string[]>(); // "badge|test" -> machines
    const free: number[] = [];
    clVals.forEach((row: Row, r: number) => {
      const b: string = String(row[lc("BADGE")]).trim();
      if (b === "") {
        if (String(row[lc("ROAD TEST #")]).trim() === "" && String(row[lc("PIT TYPE")]).trim() === "") { free.push(r); }
        return;
      }
      const key: string = b + "|" + String(row[lc("ROAD TEST #")]).trim();
      const list: string[] = have.has(key) ? have.get(key) as string[] : [];
      const p: string = String(row[lc("PIT TYPE")]).trim();
      if (p !== "" && list.indexOf(p) < 0) { list.push(p); }
      have.set(key, list);
    });
    let fi: number = 0;
    const addLogRow = (badge: Cell, test: number, pit: string): void => {
      let target: ExcelScript.Range = clBody;
      let r: number = 0;
      if (fi < free.length) { r = free[fi]; fi++; } else {
        cl.addRow();
        target = cl.getRangeBetweenHeaderAndTotal();
        r = target.getRowCount() - 1;
      }
      target.getCell(r, lc("BADGE")).setValue(badge);
      target.getCell(r, lc("ROAD TEST #")).setValue(test);
      target.getCell(r, lc("PIT TYPE")).setValue(pit);
    };
    const rh: string[] = req.getHeaderRowRange().getValues()[0].map((h: Cell) => upper(h));
    const rv: Row[] = req.getRangeBetweenHeaderAndTotal().getValues();
    const machinesFor = (key: string): string[] => {
      const out: string[] = [];
      if (key === "") { return out; }
      const row: Row | undefined = rv.find((x: Row) => upper(x[rh.indexOf("TEAM")]) === key);
      if (row === undefined) { return out; }
      rh.forEach((h: string, j: number) => {
        const p: string | undefined = PIT_TYPE.get(h);
        if (p !== undefined && upper(row[j]) === "X") { out.push(p); }
      });
      return out;
    };
    v.forEach((row: Row) => {
      const badge: string = txt(row, "BADGE");
      if (badge === "" || row[c("MOVED TO PIT")] === "") { return; }
      const comp: string = upper(row[c("COMP STATUS")]);
      if (comp === "COMPLETED" || comp === "TERMINATED") { return; }
      const key: string = txt(row, "TRAINING FOR") !== "" ? upper(row[c("TRAINING FOR")]) : upper(row[c("TEAM")]);
      const k1: string = badge + "|1";
      if (!have.has(k1)) {
        const m: string[] = machinesFor(key);
        m.forEach((p: string) => addLogRow(row[c("BADGE")], 1, p));
        if (m.length > 0) { have.set(k1, m); }
      }
      const k2: string = badge + "|2";
      if (row[c("RT2 DATE")] !== "" && !have.has(k2)) {
        let m: string[] = have.has(k1) ? have.get(k1) as string[] : [];
        if (m.length === 0) { m = machinesFor(key); }
        m.forEach((p: string) => addLogRow(row[c("BADGE")], 2, p));
        if (m.length > 0) { have.set(k2, m); }
      }
    });
  }

  // ---- INCIDENTS ----
  const inc: ExcelScript.Table = workbook.getTable("IncidentsLog");
  if (inc) {
    const ih: string[] = inc.getHeaderRowRange().getValues()[0].map((h: Cell) => upper(h));
    const ic = (n: string): number => ih.indexOf(n);
    ["BADGE", "DATE", "LOCATION", "EQUIPMENT"].forEach((n: string) => {
      if (ic(n) < 0) { throw new Error("Missing column on INCIDENTS: " + n); }
    });
    const ib: ExcelScript.Range = inc.getRangeBetweenHeaderAndTotal();
    const iv: Row[] = ib.getValues();
    iv.forEach((row: Row, r: number) => {
      const badge: string = String(row[ic("BADGE")]).trim();
      if (badge === "") { return; }
      const tr: number | undefined = byBadge.get(badge);
      const trow: Row | undefined = tr === undefined ? undefined : v[tr];
      const phase: string = trow === undefined ? "" : upper(trow[c("PIT PHASE")]);
      if (row[ic("DATE")] === "") {
        const cell: ExcelScript.Range = ib.getCell(r, ic("DATE"));
        cell.setValue(today); cell.setNumberFormat("m/d/yyyy");
      }
      const loc0: string = String(row[ic("LOCATION")]).trim();
      if (loc0 === "" && phase !== "") {
        ib.getCell(r, ic("LOCATION")).setValue(phase.startsWith("CAMPUS") ? "Campus South" : "Main");
      }
      const equip0: string = String(row[ic("EQUIPMENT")]).trim();
      if (equip0 === "" && phase !== "") {
        const equip: string = equipFromPhase(phase);
        if (equip !== "") { ib.getCell(r, ic("EQUIPMENT")).setValue(equip); }
      }
    });
  }
  return messages;
}
```

### Part 1b. ImportFromV3 (run once by hand when moving from v3; not part of the flow)
Same steps as above (New Script, paste, name it ImportFromV3, Save), then Run. Paste the v3 tabs into V3 TRACKER, V3 LOG and V3 INCIDENTS first (values only, at A1, headers included).

```ts
function main(workbook: ExcelScript.Workbook): string[] {
  type Cell = string | number | boolean;
  type Row = Cell[];
  const out: string[] = [];
  const upper = (x: Cell): string => String(x).trim().toUpperCase();
  const blank = (x: Cell): boolean => String(x).trim() === "";

  // Reads a V3 tab pasted at A1 (header row first). Empty list if nothing was pasted.
  const readSheet = (name: string, firstHead: string): Row[] => {
    const ws: ExcelScript.Worksheet = workbook.getWorksheet(name);
    if (!ws) { return []; }
    const used: ExcelScript.Range = ws.getUsedRange(true);
    if (!used) { return []; }
    const vals: Row[] = used.getValues();
    return vals.length > 1 && upper(vals[0][0]) === firstHead ? vals : [];
  };

  // Writes records (header name -> value) into the first empty rows of a table, one column block at a time.
  const writeRows = (tableName: string, records: Map<string, Cell>[]): number => {
    if (records.length === 0) { return 0; }
    const tb: ExcelScript.Table = workbook.getTable(tableName);
    const th: string[] = tb.getHeaderRowRange().getValues()[0].map((h: Cell) => upper(h));
    const body: ExcelScript.Range = tb.getRangeBetweenHeaderAndTotal();
    const vals: Row[] = body.getValues();
    const k: number = th.indexOf("BADGE");
    let start: number = 0;
    vals.forEach((row: Row, r: number) => { if (!blank(row[k])) { start = r + 1; } });
    if (start + records.length > vals.length) {
      throw new Error(tableName + " needs " + (start + records.length - vals.length) +
        " more rows. Drag the table's corner down to add rows, then run again.");
    }
    const cols: string[] = [];
    records.forEach((rec: Map<string, Cell>) => rec.forEach((x: Cell, h: string) => {
      if (cols.indexOf(h) < 0 && th.indexOf(h) >= 0) { cols.push(h); }
    }));
    cols.forEach((h: string) => {
      const block: Row[] = records.map((rec: Map<string, Cell>) => [rec.has(h) ? rec.get(h) as Cell : ""]);
      body.getCell(start, th.indexOf(h)).getResizedRange(records.length - 1, 0).setValues(block);
    });
    return records.length;
  };

  // ---- PIT TRACKER ----
  const TRACKER_INPUTS: string[] = ["BADGE", "NAME", "TEAM", "TRAINING FOR", "SCH", "HIRE TYPE", "PIT PHASE", "PIT STATUS",
    "HIRE DATE", "BEGINNING TRAINER", "MIDDLE TRAINER", "COMP STATUS", "RT1 DATE", "RT2 DATE", "SIGN OFF DATE",
    "ENDING TRAINER", "MOVED TO PIT", "STATUS DATE", "HOURS MISSED", "HOURS MADE UP", "SO END RIDER", "SO CENTER RIDER",
    "SO DOCK TRUCK", "SO CHERRY PICKER", "SO SIT DOWN LIFT", "NOTES"];
  // v3 had separate FORKLIFT and REACH TRUCK; v4 has one machine (the forklift is the reach truck here).
  const SO_MERGED: string = "SO FORKLIFT (REACH TRUCK)";
  const mergeSO = (a: Cell, b: Cell): Cell => {
    if (typeof a === "number" && typeof b === "number") { return Math.max(a, b); }
    return blank(a) ? b : a;
  };
  const machine = (x: Cell): Cell => {
    const u: string = upper(x).replace(/ /g, "_");
    return u === "FORKLIFT" || u === "REACH_TRUCK" ? "Forklift_Reach_Truck" : x;
  };
  const t: ExcelScript.Table = workbook.getTable("PITTrackerTable");
  const tHeads: string[] = t.getHeaderRowRange().getValues()[0].map((h: Cell) => upper(h));
  const have: Set<string> = new Set<string>(t.getRangeBetweenHeaderAndTotal().getValues()
    .map((x: Row) => String(x[tHeads.indexOf("BADGE")]).trim()).filter((s: string) => s !== ""));
  const v3t: Row[] = readSheet("V3 TRACKER", "BADGE");
  const tRecs: Map<string, Cell>[] = [];
  if (v3t.length > 0) {
    const h3: string[] = v3t[0].map((h: Cell) => upper(h));
    v3t.slice(1).forEach((row: Row) => {
      const b: string = String(row[0]).trim();
      if (b === "" || have.has(b)) { return; }
      const rec: Map<string, Cell> = new Map<string, Cell>();
      TRACKER_INPUTS.forEach((h: string) => { const i: number = h3.indexOf(h); if (i >= 0) { rec.set(h, row[i]); } });
      const fl: number = h3.indexOf("SO FORKLIFT");
      const rt: number = h3.indexOf("SO REACH TRUCK");
      const so: Cell = mergeSO(fl >= 0 ? row[fl] : "", rt >= 0 ? row[rt] : "");
      if (!blank(so)) { rec.set(SO_MERGED, so); }
      tRecs.push(rec);
      have.add(b);
    });
  }
  out.push("PIT TRACKER: " + writeRows("PITTrackerTable", tRecs) + " trainees copied");

  // ---- CORRECTIONS LOG: each v3 road test becomes one v4 row ----
  const cl: ExcelScript.Table = workbook.getTable("CorrectionsLog");
  const lh: string[] = cl.getHeaderRowRange().getValues()[0].map((h: Cell) => upper(h));
  const logHave: Set<string> = new Set<string>(cl.getRangeBetweenHeaderAndTotal().getValues()
    .filter((x: Row) => !blank(x[lh.indexOf("BADGE")]))
    .map((x: Row) => String(x[lh.indexOf("BADGE")]).trim() + "|" + String(x[lh.indexOf("ROAD TEST #")]).trim()));
  const v3l: Row[] = readSheet("V3 LOG", "BADGE");
  const lRecs: Map<string, Cell>[] = [];
  if (v3l.length > 0) {
    const h3: string[] = v3l[0].map((h: Cell) => upper(h));
    v3l.slice(1).forEach((row: Row) => {
      const b: string = String(row[0]).trim();
      if (b === "") { return; }
      [1, 2].forEach((n: number) => {
        const get = (h: string): Cell => { const i: number = h3.indexOf("RT" + n + " " + h); return i < 0 ? "" : row[i]; };
        const parts: Cell[] = [get("CATEGORY"), get("PIT TYPE"), get("ISSUE 1"), get("ISSUE 2"), get("ISSUE 3"), get("ISSUE 4")];
        if (parts.every((x: Cell) => blank(x)) || logHave.has(b + "|" + n)) { return; }
        const rec: Map<string, Cell> = new Map<string, Cell>();
        rec.set("BADGE", row[0]); rec.set("ROAD TEST #", n); rec.set("PIT TYPE", machine(parts[1])); rec.set("CATEGORY", parts[0]);
        rec.set("ISSUE 1", parts[2]); rec.set("ISSUE 2", parts[3]); rec.set("ISSUE 3", parts[4]); rec.set("ISSUE 4", parts[5]);
        rec.set("NOTES", "Imported from v3 (one row for all machines)");
        lRecs.push(rec);
        logHave.add(b + "|" + n);
      });
    });
  }
  out.push("CORRECTIONS LOG: " + writeRows("CorrectionsLog", lRecs) + " road tests copied");

  // ---- INCIDENTS (only into an empty INCIDENTS tab) ----
  const INC_INPUTS: string[] = ["DATE", "BADGE", "TYPE", "LOCATION", "EQUIPMENT", "PAPERWORK DONE", "TRAINEE STATEMENT",
    "TRAINER STATEMENT", "TRAINEE: TAUGHT CHECKLIST CORRECTLY?", "TRAINER: TAUGHT CHECKLIST CORRECTLY?", "ACTION TAKEN", "NOTES"];
  const inc: ExcelScript.Table = workbook.getTable("IncidentsLog");
  const ih: string[] = inc.getHeaderRowRange().getValues()[0].map((h: Cell) => upper(h));
  const incUsed: boolean = inc.getRangeBetweenHeaderAndTotal().getValues().some((x: Row) => !blank(x[ih.indexOf("BADGE")]));
  const v3i: Row[] = readSheet("V3 INCIDENTS", "INC ID");
  const iRecs: Map<string, Cell>[] = [];
  if (v3i.length > 0 && incUsed) {
    out.push("INCIDENTS: skipped (the v4 INCIDENTS tab already has rows)");
  } else if (v3i.length > 0) {
    const h3: string[] = v3i[0].map((h: Cell) => upper(h));
    v3i.slice(1).forEach((row: Row) => {
      if (blank(row[h3.indexOf("BADGE")])) { return; }
      const rec: Map<string, Cell> = new Map<string, Cell>();
      INC_INPUTS.forEach((h: string) => { const i: number = h3.indexOf(h); if (i >= 0) { rec.set(h, row[i]); } });
      if (rec.has("EQUIPMENT")) {
        const e: string = upper(rec.get("EQUIPMENT") as Cell);
        if (e === "FORKLIFT" || e === "REACH TRUCK") { rec.set("EQUIPMENT", "FORKLIFT (REACH TRUCK)"); }
      }
      iRecs.push(rec);
    });
  }
  out.push("INCIDENTS: " + writeRows("IncidentsLog", iRecs) + " incidents copied");
  return out;
}
```

## Part 2. Build the flow (3 steps)
1. Go to make.powerautomate.com (sign in with your work account).
2. Create > Scheduled cloud flow.
   - Name: PIT Tracker v4 - Stamp and Notify
   - Starting: today. Repeat every: 15 Minute. Create.
3. New step: Excel Online (Business) > Run script.
   - Location: the SharePoint site where you uploaded it (or OneDrive for Business if you kept it there)
   - Document Library: Documents (SharePoint) or OneDrive
   - File: browse to PIT_TRACKER_v4.xlsx
   - Script: StampAndNotify
4. New step: Control > Apply to each.
   - Select an output: dynamic content > result (from Run script).
5. Inside Apply to each: Add an action > Microsoft Teams > Post message in a chat or channel.
   - Post as: Flow bot
   - Post in: Channel (training team channel) or Group chat (pick the chat)
   - Message: dynamic content > Current item (under Apply to each). Nothing else; the script writes the whole sign-off message.
6. Save. Then Test > Manually > Test, to watch one run. When nothing is new, Apply to each runs zero times.

Shortcut: instead of a new flow, open the v3 flow and change the File in the Run script step to PIT_TRACKER_v4.xlsx (the v4 file has its own StampAndNotify script from Part 1a). The other steps stay the same.

## Part 3. Test it end to end
1. PIT TRACKER: add a test row: badge 99999, name TEST, TEAM DRY LOADER, PIT PHASE "Campus South PIT - End Rider", PIT STATUS ON SCHEDULE, HIRE DATE = yesterday, BEGINNING, MIDDLE and ENDING TRAINER filled, COMP STATUS ACTIVE.
2. Run the flow (Test). MOVED TO PIT fills with today's date (hire date + 1). CORRECTIONS LOG gets two new rows for 99999: ROAD TEST # 1 with PIT TYPE End_Rider_Pallet_Jack, and ROAD TEST # 1 with PIT TYPE Dock_Truck. NAME and the three trainer columns fill by themselves.
3. Run the flow again: no new log rows (no duplicates).
4. Type HOURS MISSED = 8, run the flow: PIT STATUS turns IN PROGRESS. Type HOURS MADE UP = 8, run again: back to ON SCHEDULE.
5. Type RT1 DATE = today. On the two log rows type CATEGORY, START TIME and END TIME, and pick issues. ROAD TEST and ROADTEST SUMMARY update on the tracker. Make one machine take 30 minutes: OVER TIME shows OVER and ROAD TEST shows Auto Fail.
6. Type RT2 DATE = today, run the flow: two ROAD TEST # 2 rows appear (same machines).
7. INCIDENTS: in the first empty row pick BADGE 99999 and TYPE Near Miss. Leave DATE, LOCATION, EQUIPMENT blank. Run the flow: DATE = today, LOCATION = Campus South (the test row is still in a Campus South phase), EQUIPMENT = END RIDER (no Teams message). CHARGED TO shows the beginning trainer. Change LOCATION to Main: CHARGED TO shows the middle trainer. Pick a name in CHARGED TO OVERRIDE: CHARGED TO shows that name.
8. PIT TRACKER: set PIT STATUS and COMP STATUS to COMPLETED, add a sign-off date, run again. STATUS DATE fills, the row shows on the COMPLETED tab, and the sign-off message posts with "Trainers: X (start), Y (middle), Z (end)".
9. Clean up: clear the test row's typed cells (select, press Delete). Do not delete table rows; the formula columns must stay. PIT TRACKER: the dark green (typed) columns, MOVED TO PIT, STATUS DATE. CORRECTIONS LOG: BADGE, ROAD TEST #, PIT TYPE, CATEGORY, times, issues. INCIDENTS: DATE, BADGE, TYPE, LOCATION, EQUIPMENT.

## Good to know
- Only one flow should run against v4. Turn off the v3 flow when you switch, or both will post sign-off messages.
- Daylight time: change OFFSET_HOURS to -4 in March and back to -5 in November (one number at the top of the script).
- Always add trainees, log rows and incidents inside the tables (the next empty row). Capacity: 1,000 trainees, 4,000 Corrections Log rows, 2,000 incidents, 500 trainer audits. When the Corrections Log fills, the flow adds rows itself.
- Team changed after the road test 1 rows were made: the flow will not add or remove rows. Add a row by hand (BADGE, ROAD TEST #, PIT TYPE) or clear the extra one's cells.
- SUPERVISOR, MANAGER and CROSSTRAIN need TRAINING FOR before the flow can make their log rows.
- The hours-behind limit is BEHIND_LIMIT = 8 at the top of the script.
- 5-year reset (once a year): on INCIDENTS, filter RETENTION = "Past 5 yrs - OK to clear", copy those rows to an archive file if you want them, then clear their typed cells. Nothing is deleted automatically.
- Power Automate allows about 1,600 script runs a day per user. Every 15 minutes is 96 a day.
- If the flow fails, open it > Run history > the failed run shows the step and the error. Screenshot it to me.
