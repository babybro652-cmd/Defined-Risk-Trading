# PIT Tracker: Power Automate walkthrough (v5, 12/18/2026)

For PIT_TRACKER_v5.xlsx. Same setup as v4: one scheduled flow, every 15 minutes, one script (StampAndNotify), one Teams step. A training day is 8 hours (shift 6:00 AM to 2:30 PM, 30-minute lunch). The forklift is the reach truck at this site: FORKLIFT (REACH TRUCK), one machine.

## What changed from v4
- Road tests are scored PER MACHINE. Each Corrections Log row (one machine on one road test) has its own RESULT. 3 corrections are allowed per machine, and corrections on different machines never add together. A fail on one machine does not fail the others.
- New PIT TRACKER columns: RT1 SCHEDULED, RT2 SCHEDULED (you type them), RT1 BY MACHINE, RT2 BY MACHINE, RETEST OK FROM, ROAD TEST OVERALL (formulas). ROAD TEST / ROAD TEST 2 now read Pass, Pass w/ Corrections, or "Fail: " plus the failed machines.
- New Corrections Log columns: RESULT, RETEST, TEST DATE (formulas) and FAIL POSTED (the flow fills it).
- Freezer road test lists: FZ_Pallet_Jack and FZ_Forklift. The flow uses them for FZ teams.
- COMP STATUS JOB CHANGED (works like TERMINATED). CROSSTRAIN moved from TEAM to HIRE TYPE.
- Three Teams messages instead of one: road test scheduled, road test fail, and a shorter sign-off message.

## What the flow does each run
1. MOVED TO PIT: stamps HIRE DATE + 1 day when HIRE DATE is filled and MOVED TO PIT is blank, once that day has arrived (or sooner if PIT PHASE already shows a PIT or FZ phase). It never changes a MOVED TO PIT you typed.
2. PIT STATUS: ON SCHEDULE turns IN PROGRESS when HOURS BEHIND (HOURS MISSED minus HOURS MADE UP) reaches 8, and back to ON SCHEDULE once made up. It never touches NOT STARTED, ON HOLD, ON LEAVE, COMPLETED or NOT APPLICABLE.
3. STATUS DATE: stamps date and time when COMP STATUS turns COMPLETED, TERMINATED or JOB CHANGED. That stops WEEK, DAYS PIT and PIT HOURS and drives the COMPLETED / TERMINATED / JOB CHANGED tabs.
4. CORRECTIONS LOG rows:
   - Road test 1: trainee is ACTIVE, MOVED TO PIT is filled and the badge has no ROAD TEST 1 rows yet: one row per required machine (ReqTable on LIST, using TRAINING FOR when filled, else TEAM; HIRE TYPE CROSSTRAIN always uses TRAINING FOR). When TEAM or TRAINING FOR starts with FZ, END RIDER becomes FZ_Pallet_Jack and FORKLIFT (REACH TRUCK) becomes FZ_Forklift.
   - Road test 2: once RT2 SCHEDULED or RT2 DATE is filled, one ROAD TEST 2 row for each machine that FAILED road test 1 and has no road test 2 row yet. Passed machines get no retest row.
   - It never deletes a row.
5. INCIDENTS: fills DATE, LOCATION and EQUIPMENT if blank. Incidents do not post to Teams.
6. Teams messages (each one once):
   - ROAD TEST SCHEDULED: when RT1 SCHEDULED or RT2 SCHEDULED is filled. The script remembers the posted date in the hidden RT1 SCHED POSTED / RT2 SCHED POSTED columns. If you change the date later it posts once more as ROAD TEST RESCHEDULED.
   - ROAD TEST FAIL: when a machine's log row turns Auto Fail or Fail - 4+ Corrections and that road test's date (RT1 DATE or RT2 DATE) is filled. It waits while the row has a START TIME but no END TIME (test still running). FAIL POSTED on the log row stops a repeat. Machines that fail in the same run for the same trainee and road test share one message.
   - PIT SIGN-OFF COMPLETE: when STATUS DATE is stamped for a COMPLETED trainee.

### The three messages (exact text)
Lines are joined with BR (`<br>`); each message is one Teams post.

Scheduled:
```
ROAD TEST SCHEDULED (RT1)
Badge: 12345
Name: Jane Doe
Team: FULL CASE FL
SCH: A
Hire type: New Hire
Week: 3
Test date: 12/22/2026
```
(RT2 for the retest. A changed date posts "ROAD TEST RESCHEDULED (RT1)" with the same lines.)

Fail:
```
ROAD TEST FAIL (RT1)
Badge: 12345
Name: Jane Doe
Team: FULL CASE FL
SCH: A
Hire type: New Hire
Week: 3
Test date: 12/22/2026
Failed machine: FORKLIFT (REACH TRUCK)
Reason: 4 corrections (3 allowed)
```
An auto fail reads, for example, "Reason: Auto fail: Running a stop sign" or "Reason: Auto fail: Over the time limit (27 of 25 min)". When two machines fail together, the "Failed machine" and "Reason" lines repeat for each.

Completed:
```
PIT SIGN-OFF COMPLETE
Trainee: Jane Doe (Badge 12345)
Team: FULL CASE FL
Hire date: 12/1/2026  |  Signed off: 12/22/2026
Trainers: A (start), B (middle), C (end)
PIT hours (est.): 104
```
(Team shows "(training for X)" after the team when TRAINING FOR is filled. The middle trainer part only shows when MIDDLE TRAINER is filled.)

## Moving from v4 (one time, before the v5 flow runs)
Order matters: import first, flow second. If the v5 flow runs first, it makes new road test 1 rows and the import then skips those badges' old rows for the same machine.
1. Turn off the v4 flow.
2. Upload PIT_TRACKER_v5.xlsx next to v4 and open it in Excel (browser).
3. For each v4 tab: click the corner box above row 1 (select all), Ctrl+C. In v5, click A1 of the matching grey tab, Ctrl+Shift+V (values only):
   - PIT TRACKER > V4 TRACKER
   - CORRECTIONS LOG > V4 LOG
   - INCIDENTS > V4 INCIDENTS
   - TRAINER AUDIT > V4 AUDIT
   - LIST > V4 LIST
   - Road Test Corrections List > V4 RT LIST
4. v5: Automate tab > New Script, paste ImportFromV4 (Part 1b), name it ImportFromV4, Save, Run. It returns a short summary. Running it again does not duplicate anything.
5. Check the summary. Badges listed under CROSSTRAIN had TEAM = CROSSTRAIN in v4: they now have HIRE TYPE = CROSSTRAIN and a blank TEAM, with the old hire type in NOTES. Pick their real TEAM.
6. Check PIT TRACKER, CORRECTIONS LOG, INCIDENTS, TRAINER AUDIT and LIST. Then clear the six V4 tabs (select all, Delete).
7. Point the flow at v5 (Part 2) and turn it on.

What the import does:
- Trainees: every typed column plus MOVED TO PIT and STATUS DATE, matched by column name. Badges already in v5 are skipped.
- Corrections Log: every v4 row (v4 already had one row per machine), same columns. Rows that had already failed in v4 (any auto fail, or 4 corrections) get FAIL POSTED = "Imported from v4", so old fails do not post to Teams. A v4 row is skipped if v5 already has a row with the same badge, road test number and PIT TYPE.
- Incidents and Trainer Audit: copied only into empty v5 tabs.
- LIST: trainer names (only while v5 still shows TRAINER 1..13 / BACKUP), PIT phases, teams and TRAINING FOR entries you added (CROSSTRAIN is dropped), and the ReqTable X marks for every team or machine row.
- Road Test Corrections List: any line you added under a machine in v4 is added under the same machine in v5 (empty cells up to row 80).
- Old completed trainees already have a STATUS DATE, so no sign-off messages repeat. Nobody has a scheduled date yet, so no scheduled messages post.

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
  type FailGroup = { trow: Row; n: number; date: number; lines: string[] };
  const ENDED: string[] = ["COMPLETED", "TERMINATED", "JOB CHANGED"]; // clock stops, no more road test rows

  const upper = (x: Cell): string => String(x).trim().toUpperCase();
  const num = (x: Cell): number => typeof x === "number" ? x : (parseFloat(String(x)) || 0);
  const fmtDate = (x: Cell): string => {
    if (typeof x !== "number" || x === 0) { return String(x); }
    const d: Date = new Date(Math.round((Math.floor(x) - 25569) * 86400000));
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
  // Freezer (TEAM or TRAINING FOR starts with FZ): the freezer road test forms
  const FZ_TYPE: Map<string, string> = new Map<string, string>([
    ["END RIDER", "FZ_Pallet_Jack"], ["FORKLIFT (REACH TRUCK)", "FZ_Forklift"]]);

  // ---- PIT TRACKER ----
  const t: ExcelScript.Table = workbook.getTable("PITTrackerTable");
  if (!t) { throw new Error("Table PITTrackerTable not found"); }
  const heads: string[] = t.getHeaderRowRange().getValues()[0].map((h: Cell) => upper(h));
  const c = (n: string): number => heads.indexOf(n);
  ["BADGE", "NAME", "TEAM", "TRAINING FOR", "SCH", "HIRE TYPE", "WEEK", "HIRE DATE", "PIT PHASE", "PIT STATUS",
    "COMP STATUS", "MOVED TO PIT", "STATUS DATE", "RT1 SCHEDULED", "RT2 SCHEDULED", "RT1 SCHED POSTED",
    "RT2 SCHED POSTED", "RT1 DATE", "RT2 DATE", "HOURS MISSED", "HOURS MADE UP", "TRAINED HOURS"].forEach((n: string) => {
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
  // Badge, Name, Team, SCH, Hire type, Week, Test date: the scheduled and fail messages start the same way
  const card = (row: Row, title: string, date: Cell): string[] => [
    title,
    "Badge: " + txt(row, "BADGE"),
    "Name: " + txt(row, "NAME"),
    "Team: " + txt(row, "TEAM"),
    "SCH: " + txt(row, "SCH"),
    "Hire type: " + txt(row, "HIRE TYPE"),
    "Week: " + txt(row, "WEEK"),
    "Test date: " + fmtDate(date)];
  const byBadge: Map<string, number> = new Map<string, number>();

  v.forEach((row: Row, r: number) => {
    const badge: string = txt(row, "BADGE");
    if (badge === "") { return; }
    if (!byBadge.has(badge)) { byBadge.set(badge, r); }
    const comp: string = upper(row[c("COMP STATUS")]);
    const ended: boolean = ENDED.indexOf(comp) >= 0;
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
    if (!ended) {
      const missed: number = num(row[c("HOURS MISSED")]);
      const behind: number = Math.max(0, missed - num(row[c("HOURS MADE UP")]));
      const ps: string = upper(row[c("PIT STATUS")]);
      let next: string = "";
      if (ps === "ON SCHEDULE" && behind >= BEHIND_LIMIT) { next = "IN PROGRESS"; }
      if (ps === "IN PROGRESS" && missed > 0 && behind < BEHIND_LIMIT) { next = "ON SCHEDULE"; }
      if (next !== "") { body.getCell(r, c("PIT STATUS")).setValue(next); row[c("PIT STATUS")] = next; }
    }
    // ROAD TEST SCHEDULED (RT1 / RT2): once per date; a changed date posts RESCHEDULED once
    if (!ended) {
      [1, 2].forEach((n: number) => {
        const sc: Cell = row[c("RT" + n + " SCHEDULED")];
        if (typeof sc !== "number" || sc <= 0) { return; }
        const day: number = Math.floor(sc);
        const posted: Cell = row[c("RT" + n + " SCHED POSTED")];
        if (typeof posted === "number" && Math.floor(posted) === day) { return; }
        const again: boolean = String(posted).trim() !== "";
        messages.push(card(row, "ROAD TEST " + (again ? "RESCHEDULED" : "SCHEDULED") + " (RT" + n + ")", day).join(BR));
        const cell: ExcelScript.Range = body.getCell(r, c("RT" + n + " SCHED POSTED"));
        cell.setValue(day); cell.setNumberFormat("m/d/yyyy");
        row[c("RT" + n + " SCHED POSTED")] = day;
      });
    }
    // STATUS DATE on COMPLETED / TERMINATED / JOB CHANGED; sign-off message for COMPLETED only
    if (ended && row[c("STATUS DATE")] === "") {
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
          "PIT hours (est.): " + txt(row, "TRAINED HOURS")
        ].join(BR));
      }
    }
  });

  // ---- CORRECTIONS LOG: one row per road test per machine, each machine has its own RESULT ----
  const cl: ExcelScript.Table = workbook.getTable("CorrectionsLog");
  const req: ExcelScript.Table = workbook.getTable("ReqTable");
  if (cl && req) {
    const lh: string[] = cl.getHeaderRowRange().getValues()[0].map((h: Cell) => upper(h));
    const lc = (n: string): number => lh.indexOf(n);
    ["BADGE", "ROAD TEST #", "PIT TYPE", "RESULT", "FAIL POSTED", "MACHINE", "CORRECTIONS", "AUTO FAIL", "OVER TIME",
      "MINUTES", "TIME LIMIT", "START TIME", "END TIME", "ISSUE 1", "ISSUE 2", "ISSUE 3", "ISSUE 4"].forEach((n: string) => {
      if (lc(n) < 0) { throw new Error("Missing column on CORRECTIONS LOG: " + n); }
    });
    const clBody: ExcelScript.Range = cl.getRangeBetweenHeaderAndTotal();
    const clVals: Row[] = clBody.getValues();
    const isFail = (x: Cell): boolean => upper(x) === "AUTO FAIL" || upper(x) === "FAIL - 4+ CORRECTIONS";

    // ROAD TEST FAIL messages: one per trainee and road test, listing each newly failed machine
    const groups: Map<string, FailGroup> = new Map<string, FailGroup>();
    clVals.forEach((row: Row, r: number) => {
      const b: string = String(row[lc("BADGE")]).trim();
      if (b === "" || !isFail(row[lc("RESULT")]) || String(row[lc("FAIL POSTED")]).trim() !== "") { return; }
      if (String(row[lc("START TIME")]).trim() !== "" && String(row[lc("END TIME")]).trim() === "") { return; }
      const ti: number | undefined = byBadge.get(b);
      if (ti === undefined) { return; }
      const n: number = num(row[lc("ROAD TEST #")]);
      const date: Cell = v[ti][c("RT" + (n === 2 ? 2 : 1) + " DATE")];
      if (typeof date !== "number" || date <= 0) { return; }
      let reason: string = num(row[lc("CORRECTIONS")]) + " corrections (3 allowed)";
      if (num(row[lc("AUTO FAIL")]) > 0) {
        const items: string[] = [];
        [1, 2, 3, 4].forEach((k: number) => {
          const s: string = String(row[lc("ISSUE " + k)]).trim();
          if (s.toUpperCase().indexOf("AUTO FAIL") >= 0) { items.push(s.replace(/^.*Auto Fail\s*-\s*/i, "")); }
        });
        if (upper(row[lc("OVER TIME")]) === "OVER") {
          items.push("Over the time limit (" + String(row[lc("MINUTES")]) + " of " + String(row[lc("TIME LIMIT")]) + " min)");
        }
        reason = "Auto fail: " + items.join("; ");
      }
      const key: string = b + "|" + n;
      if (!groups.has(key)) { groups.set(key, { trow: v[ti], n: n === 2 ? 2 : 1, date: date, lines: [] }); }
      const grp: FailGroup = groups.get(key) as FailGroup;
      grp.lines.push("Failed machine: " + String(row[lc("MACHINE")]).trim());
      grp.lines.push("Reason: " + reason);
      const cell: ExcelScript.Range = clBody.getCell(r, lc("FAIL POSTED"));
      cell.setValue(now); cell.setNumberFormat("m/d/yyyy h:mm AM/PM");
    });
    groups.forEach((grp: FailGroup) => {
      messages.push(card(grp.trow, "ROAD TEST FAIL (RT" + grp.n + ")", grp.date).concat(grp.lines).join(BR));
    });

    // Which rows exist, and which machines failed road test 1
    const have: Map<string, string[]> = new Map<string, string[]>(); // "badge|test" -> machines
    const failed1: Map<string, string[]> = new Map<string, string[]>(); // badge -> PIT TYPEs that failed RT1
    const free: number[] = [];
    clVals.forEach((row: Row, r: number) => {
      const b: string = String(row[lc("BADGE")]).trim();
      if (b === "") {
        if (String(row[lc("ROAD TEST #")]).trim() === "" && String(row[lc("PIT TYPE")]).trim() === "") { free.push(r); }
        return;
      }
      const test: string = String(row[lc("ROAD TEST #")]).trim();
      const p: string = String(row[lc("PIT TYPE")]).trim();
      const key: string = b + "|" + test;
      const list: string[] = have.has(key) ? have.get(key) as string[] : [];
      if (p !== "" && list.indexOf(p) < 0) { list.push(p); }
      have.set(key, list);
      if (test === "1" && p !== "" && isFail(row[lc("RESULT")])) {
        const f: string[] = failed1.has(b) ? failed1.get(b) as string[] : [];
        if (f.indexOf(p) < 0) { f.push(p); }
        failed1.set(b, f);
      }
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
    const machinesFor = (key: string, fz: boolean): string[] => {
      const out: string[] = [];
      if (key === "") { return out; }
      const row: Row | undefined = rv.find((x: Row) => upper(x[rh.indexOf("TEAM")]) === key);
      if (row === undefined) { return out; }
      rh.forEach((h: string, j: number) => {
        const p: string | undefined = fz && FZ_TYPE.has(h) ? FZ_TYPE.get(h) : PIT_TYPE.get(h);
        if (p !== undefined && upper(row[j]) === "X") { out.push(p); }
      });
      return out;
    };
    v.forEach((row: Row) => {
      const badge: string = txt(row, "BADGE");
      if (badge === "" || row[c("MOVED TO PIT")] === "") { return; }
      if (ENDED.indexOf(upper(row[c("COMP STATUS")])) >= 0) { return; }
      const team: string = upper(row[c("TEAM")]);
      const tf: string = upper(row[c("TRAINING FOR")]);
      const key: string = tf !== "" ? tf : (upper(row[c("HIRE TYPE")]) === "CROSSTRAIN" ? "" : team);
      const fz: boolean = key.startsWith("FZ") || team.startsWith("FZ");
      // Road test 1: every required machine, once
      const k1: string = badge + "|1";
      if (!have.has(k1)) {
        const m: string[] = machinesFor(key, fz);
        m.forEach((p: string) => addLogRow(row[c("BADGE")], 1, p));
        if (m.length > 0) { have.set(k1, m); }
      }
      // Road test 2: only the machines that failed road test 1, once RT2 is scheduled or dated
      if (row[c("RT2 SCHEDULED")] !== "" || row[c("RT2 DATE")] !== "") {
        const k2: string = badge + "|2";
        const done: string[] = have.has(k2) ? have.get(k2) as string[] : [];
        const f: string[] = failed1.has(badge) ? failed1.get(badge) as string[] : [];
        f.forEach((p: string) => {
          if (done.indexOf(p) < 0) { addLogRow(row[c("BADGE")], 2, p); done.push(p); }
        });
        if (done.length > 0) { have.set(k2, done); }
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

### Part 1b. ImportFromV4 (run once by hand when moving from v4; not part of the flow)
Same steps as above (New Script, paste, name it ImportFromV4, Save), then Run. Paste the six v4 tabs into the V4 tabs first (values only, at A1, headers included).

```ts
function main(workbook: ExcelScript.Workbook): string[] {
  type Cell = string | number | boolean;
  type Row = Cell[];
  const out: string[] = [];
  const upper = (x: Cell): string => String(x).trim().toUpperCase();
  const blank = (x: Cell): boolean => String(x).trim() === "";
  const num = (x: Cell): number => typeof x === "number" ? x : (parseFloat(String(x)) || 0);

  // Reads a V4 tab pasted at A1. Returns the header row first (found in the first 10 rows), or [] if nothing was pasted.
  const readSheet = (name: string, firstHead: string): Row[] => {
    const ws: ExcelScript.Worksheet = workbook.getWorksheet(name);
    if (!ws) { return []; }
    const used: ExcelScript.Range = ws.getUsedRange(true);
    if (!used) { return []; }
    const last: ExcelScript.Range = used.getLastCell();
    const vals: Row[] = ws.getRangeByIndexes(0, 0, last.getRowIndex() + 1, last.getColumnIndex() + 1).getValues();
    for (let i = 0; i < Math.min(10, vals.length); i++) {
      if (upper(vals[i][0]) === firstHead) { return vals.length > i + 1 ? vals.slice(i) : []; }
    }
    return [];
  };
  const tableHeads = (tb: ExcelScript.Table): string[] => tb.getHeaderRowRange().getValues()[0].map((h: Cell) => upper(h));

  // Writes records (header name -> value) into the first empty rows of a table (after the last row with keyHead filled).
  const writeRows = (tableName: string, keyHead: string, records: Map<string, Cell>[]): number => {
    if (records.length === 0) { return 0; }
    const tb: ExcelScript.Table = workbook.getTable(tableName);
    const th: string[] = tableHeads(tb);
    const body: ExcelScript.Range = tb.getRangeBetweenHeaderAndTotal();
    const vals: Row[] = body.getValues();
    const k: number = th.indexOf(keyHead);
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

  // ---- PIT TRACKER (typed columns, plus the two the flow fills) ----
  const TRACKER_INPUTS: string[] = ["BADGE", "NAME", "TEAM", "TRAINING FOR", "SCH", "HIRE TYPE", "PIT PHASE", "PIT STATUS",
    "HIRE DATE", "BEGINNING TRAINER", "MIDDLE TRAINER", "COMP STATUS", "RT1 SCHEDULED", "RT1 DATE", "RT2 SCHEDULED",
    "RT2 DATE", "SIGN OFF DATE", "ENDING TRAINER", "MOVED TO PIT", "STATUS DATE", "HOURS MISSED", "HOURS MADE UP",
    "SO END RIDER", "SO CENTER RIDER", "SO FORKLIFT (REACH TRUCK)", "SO DOCK TRUCK", "SO CHERRY PICKER", "SO SIT DOWN LIFT",
    "NOTES"];
  const t: ExcelScript.Table = workbook.getTable("PITTrackerTable");
  const tHeads: string[] = tableHeads(t);
  const have: Set<string> = new Set<string>(t.getRangeBetweenHeaderAndTotal().getValues()
    .map((x: Row) => String(x[tHeads.indexOf("BADGE")]).trim()).filter((s: string) => s !== ""));
  const v4t: Row[] = readSheet("V4 TRACKER", "BADGE");
  const tRecs: Map<string, Cell>[] = [];
  const cross: string[] = [];
  if (v4t.length > 0) {
    const h4: string[] = v4t[0].map((h: Cell) => upper(h));
    v4t.slice(1).forEach((row: Row) => {
      const b: string = String(row[0]).trim();
      if (b === "" || have.has(b)) { return; }
      const rec: Map<string, Cell> = new Map<string, Cell>();
      TRACKER_INPUTS.forEach((h: string) => { const i: number = h4.indexOf(h); if (i >= 0) { rec.set(h, row[i]); } });
      // v5: CROSSTRAIN is a HIRE TYPE, not a TEAM
      if (upper(rec.has("TEAM") ? rec.get("TEAM") as Cell : "") === "CROSSTRAIN") {
        const oldHire: string = String(rec.has("HIRE TYPE") ? rec.get("HIRE TYPE") : "").trim();
        const notes: string = String(rec.has("NOTES") ? rec.get("NOTES") : "").trim();
        rec.set("HIRE TYPE", "CROSSTRAIN");
        rec.set("TEAM", "");
        rec.set("NOTES", (notes !== "" ? notes + " | " : "") + "v4 TEAM was CROSSTRAIN" +
          (oldHire !== "" ? ", HIRE TYPE was " + oldHire : "") + ". Pick the real TEAM.");
        cross.push(b);
      }
      tRecs.push(rec);
      have.add(b);
    });
  }
  out.push("PIT TRACKER: " + writeRows("PITTrackerTable", "BADGE", tRecs) + " trainees copied");
  if (cross.length > 0) {
    out.push("CROSSTRAIN moved to HIRE TYPE for badges " + cross.join(", ") + ". Pick their TEAM.");
  }

  // ---- CORRECTIONS LOG (v4 already had one row per machine) ----
  const LOG_INPUTS: string[] = ["BADGE", "ROAD TEST #", "PIT TYPE", "CATEGORY", "START TIME", "END TIME", "IDLE MIN",
    "COAST CERTIFIED", "ISSUE 1", "ISSUE 2", "ISSUE 3", "ISSUE 4", "NOTES"];
  const cl: ExcelScript.Table = workbook.getTable("CorrectionsLog");
  const lh: string[] = tableHeads(cl);
  const logKey = (b: Cell, n: Cell, p: Cell): string => String(b).trim() + "|" + String(n).trim() + "|" + upper(p);
  const logHave: Set<string> = new Set<string>(cl.getRangeBetweenHeaderAndTotal().getValues()
    .filter((x: Row) => !blank(x[lh.indexOf("BADGE")]))
    .map((x: Row) => logKey(x[lh.indexOf("BADGE")], x[lh.indexOf("ROAD TEST #")], x[lh.indexOf("PIT TYPE")])));
  const v4l: Row[] = readSheet("V4 LOG", "BADGE");
  const lRecs: Map<string, Cell>[] = [];
  let skipped: number = 0;
  let stamped: number = 0;
  if (v4l.length > 0) {
    const h4: string[] = v4l[0].map((h: Cell) => upper(h));
    const g = (row: Row, h: string): Cell => { const i: number = h4.indexOf(h); return i < 0 ? "" : row[i]; };
    v4l.slice(1).forEach((row: Row) => {
      if (blank(g(row, "BADGE"))) { return; }
      if (logHave.has(logKey(g(row, "BADGE"), g(row, "ROAD TEST #"), g(row, "PIT TYPE")))) { skipped++; return; }
      const rec: Map<string, Cell> = new Map<string, Cell>();
      LOG_INPUTS.forEach((h: string) => { if (h4.indexOf(h) >= 0) { rec.set(h, g(row, h)); } });
      // already failed in v4: mark it so the v5 flow does not post an old fail to Teams
      if (num(g(row, "AUTO FAIL")) > 0 || num(g(row, "CORRECTIONS")) >= 4) {
        rec.set("FAIL POSTED", "Imported from v4"); stamped++;
      }
      lRecs.push(rec);
    });
  }
  out.push("CORRECTIONS LOG: " + writeRows("CorrectionsLog", "BADGE", lRecs) + " rows copied (" + stamped +
    " old fails marked, " + skipped + " skipped as already in v5)");

  // ---- INCIDENTS (only into an empty INCIDENTS tab) ----
  const INC_INPUTS: string[] = ["DATE", "BADGE", "TYPE", "LOCATION", "EQUIPMENT", "CHARGED TO OVERRIDE", "PAPERWORK DONE",
    "TRAINEE STATEMENT", "TRAINER STATEMENT", "TRAINEE: TAUGHT CHECKLIST CORRECTLY?", "TRAINER: TAUGHT CHECKLIST CORRECTLY?",
    "ACTION TAKEN", "NOTES"];
  const inc: ExcelScript.Table = workbook.getTable("IncidentsLog");
  const ih: string[] = tableHeads(inc);
  const incUsed: boolean = inc.getRangeBetweenHeaderAndTotal().getValues().some((x: Row) => !blank(x[ih.indexOf("BADGE")]));
  const v4i: Row[] = readSheet("V4 INCIDENTS", "INC ID");
  const iRecs: Map<string, Cell>[] = [];
  if (v4i.length > 0 && incUsed) {
    out.push("INCIDENTS: skipped (the v5 INCIDENTS tab already has rows)");
  } else if (v4i.length > 0) {
    const h4: string[] = v4i[0].map((h: Cell) => upper(h));
    v4i.slice(1).forEach((row: Row) => {
      if (blank(row[h4.indexOf("BADGE")])) { return; }
      const rec: Map<string, Cell> = new Map<string, Cell>();
      INC_INPUTS.forEach((h: string) => { const i: number = h4.indexOf(h); if (i >= 0) { rec.set(h, row[i]); } });
      iRecs.push(rec);
    });
  }
  out.push("INCIDENTS: " + writeRows("IncidentsLog", "BADGE", iRecs) + " incidents copied");

  // ---- TRAINER AUDIT (only into an empty TRAINER AUDIT tab; averages are formulas) ----
  const au: ExcelScript.Table = workbook.getTable("TrainerAudit");
  const ah: string[] = tableHeads(au);
  const audUsed: boolean = au.getRangeBetweenHeaderAndTotal().getValues().some((x: Row) => !blank(x[ah.indexOf("TRAINER")]));
  const v4a: Row[] = readSheet("V4 AUDIT", "AUDIT #");
  const aRecs: Map<string, Cell>[] = [];
  if (v4a.length > 0 && audUsed) {
    out.push("TRAINER AUDIT: skipped (the v5 TRAINER AUDIT tab already has rows)");
  } else if (v4a.length > 0) {
    const h4: string[] = v4a[0].map((h: Cell) => upper(h));
    const keep: string[] = ah.filter((h: string) => h !== "AUDIT #" && !h.endsWith(" AVG") && h4.indexOf(h) >= 0);
    v4a.slice(1).forEach((row: Row) => {
      if (blank(row[h4.indexOf("TRAINER")])) { return; }
      const rec: Map<string, Cell> = new Map<string, Cell>();
      keep.forEach((h: string) => rec.set(h, row[h4.indexOf(h)]));
      aRecs.push(rec);
    });
  }
  out.push("TRAINER AUDIT: " + writeRows("TrainerAudit", "TRAINER", aRecs) + " audits copied");

  // ---- LIST: trainer names, added phases / teams / TRAINING FOR, ReqTable X marks ----
  const v4list: Row[] = readSheet("V4 LIST", "PIT PHASE");
  const L: ExcelScript.Worksheet = workbook.getWorksheet("LIST");
  if (v4list.length > 0 && L) {
    const col4 = (j: number, n: number): string[] => v4list.slice(1, n + 1)
      .map((x: Row) => j < x.length ? String(x[j]).trim() : "");
    // trainers (B2:B30), only while v5 still has the template names
    const tr5: Row[] = L.getRange("B2:B30").getValues();
    const isTemplate: boolean = tr5.every((x: Row) => blank(x[0]) || /^(TRAINER \d+|BACKUP)$/.test(upper(x[0])));
    const tr4: string[] = col4(1, 29);
    if (isTemplate && tr4.some((s: string) => s !== "")) {
      const block: Row[] = [];
      for (let i = 0; i < 29; i++) { block.push([i < tr4.length ? tr4[i] : ""]); }
      L.getRange("B2:B30").setValues(block);
      out.push("LIST: trainer names copied");
    }
    // added PIT PHASE (A), TEAM (C) and TRAINING FOR (AH) entries; CROSSTRAIN is a HIRE TYPE now
    const appendMissing = (addr: string, j: number, label: string): void => {
      const rg: ExcelScript.Range = L.getRange(addr);
      const cur: Row[] = rg.getValues();
      const now5: string[] = cur.map((x: Row) => upper(x[0]));
      let added: number = 0;
      col4(j, cur.length).forEach((s: string) => {
        if (s === "" || upper(s) === "CROSSTRAIN" || now5.indexOf(upper(s)) >= 0) { return; }
        const e: number = now5.indexOf("");
        if (e < 0) { out.push("LIST " + label + ": no room for " + s); return; }
        rg.getCell(e, 0).setValue(s); now5[e] = upper(s); added++;
      });
      if (added > 0) { out.push("LIST " + label + ": " + added + " added"); }
    };
    appendMissing("A2:A40", 0, "PIT PHASE");
    appendMissing("C2:C41", 2, "TEAM");
    appendMissing("AH2:AH41", 33, "TRAINING FOR");
    // ReqTable (v4 LIST Q:W): copy each row's X marks, add rows for teams v5 does not have
    const req: ExcelScript.Table = workbook.getTable("ReqTable");
    const rh: string[] = tableHeads(req);
    const rb: ExcelScript.Range = req.getRangeBetweenHeaderAndTotal();
    const rv: Row[] = rb.getValues();
    const h4: string[] = v4list[0].map((x: Cell) => upper(x));
    const q4: number = 16; // column Q
    let marks: number = 0;
    v4list.slice(1).forEach((row: Row) => {
      const team: string = q4 < row.length ? upper(row[q4]) : "";
      if (team === "" || team === "CROSSTRAIN") { return; }
      let r: number = rv.findIndex((x: Row) => upper(x[0]) === team);
      if (r < 0) { r = rv.findIndex((x: Row) => blank(x[0])); }
      if (r < 0) { out.push("ReqTable: no room for " + team); return; }
      const next: Row = rh.map((h: string, j: number) => {
        if (j === 0) { return String(row[q4]).trim(); }
        const k: number = h4.indexOf(h, q4 + 1);
        return k >= 0 && k <= q4 + rh.length ? (upper(row[k]) === "X" ? "X" : "") : rv[r][j];
      });
      rb.getRow(r).setValues([next]);
      rv[r] = next;
      marks++;
    });
    out.push("ReqTable: " + marks + " rows copied from v4");
  }

  // ---- Road Test Corrections List: lines added in v4 go under the same machine in v5 ----
  const v4rt: Row[] = readSheet("V4 RT LIST", "CATEGORY");
  const R: ExcelScript.Worksheet = workbook.getWorksheet("Road Test Corrections List");
  if (v4rt.length > 0 && R) {
    const area: ExcelScript.Range = R.getRange("A1:K80");
    const cur: Row[] = area.getValues();
    const h5: string[] = cur[0].map((x: Cell) => upper(x));
    const h4: string[] = v4rt[0].map((x: Cell) => upper(x));
    let added: number = 0;
    h4.forEach((h: string, j: number) => {
      const k: number = h5.indexOf(h);
      if (j < 3 || k < 3 || h === "") { return; }
      const have5: string[] = cur.slice(1).map((x: Row) => String(x[k]).trim());
      v4rt.slice(1, 80).forEach((row: Row) => {
        const s: string = j < row.length ? String(row[j]).trim() : "";
        if (s === "" || have5.indexOf(s) >= 0) { return; }
        const e: number = have5.indexOf("");
        if (e < 0) { out.push("Road Test Corrections List " + h + ": full, not added: " + s); return; }
        area.getCell(e + 1, k).setValue(s); have5[e] = s; added++;
      });
    });
    out.push("Road Test Corrections List: " + added + " of your own lines added");
  }
  return out;
}
```

## Part 2. The flow
Shortest way: open the v4 flow and change the File in the Run script step to PIT_TRACKER_v5.xlsx. The steps stay the same, because the script returns every message (scheduled, fail, sign-off) and Apply to each posts each one.

New flow instead (3 steps):
1. Go to make.powerautomate.com (sign in with your work account).
2. Create > Scheduled cloud flow.
   - Name: PIT Tracker v5 - Stamp and Notify
   - Starting: today. Repeat every: 15 Minute. Create.
3. New step: Excel Online (Business) > Run script.
   - Location: the SharePoint site where you uploaded it (or OneDrive for Business)
   - Document Library: Documents (SharePoint) or OneDrive
   - File: browse to PIT_TRACKER_v5.xlsx
   - Script: StampAndNotify
4. New step: Control > Apply to each.
   - Select an output: dynamic content > result (from Run script).
5. Inside Apply to each: Add an action > Microsoft Teams > Post message in a chat or channel.
   - Post as: Flow bot
   - Post in: Channel (training team channel) or Group chat (pick the chat)
   - Message: dynamic content > Current item. Nothing else; the script writes the whole message.
6. Save. Then Test > Manually > Test. When nothing is new, Apply to each runs zero times.

Optional, different chats per message type: inside Apply to each, add Control > Condition: Current item "starts with" ROAD TEST. Yes branch: post to the road test chat. No branch: post to the sign-off chat.

Only one flow may run against the tracker. Turn the v4 flow off (or repoint it as above).

## Part 3. Test it end to end
1. PIT TRACKER test row: badge 99999, name TEST, TEAM FULL CASE FL, SCH A, HIRE TYPE New Hire, PIT PHASE "Campus South PIT - Center Rider", PIT STATUS ON SCHEDULE, HIRE DATE = yesterday, BEGINNING, MIDDLE and ENDING TRAINER filled, COMP STATUS ACTIVE.
2. Run the flow (Test). MOVED TO PIT = today. CORRECTIONS LOG gets two ROAD TEST # 1 rows for 99999: Center_Rider_Pallet_Jack and Forklift_Reach_Truck. Run again: no new rows.
3. Scheduled message: type RT1 SCHEDULED = tomorrow and run. Teams gets "ROAD TEST SCHEDULED (RT1)" with Badge, Name, Team, SCH, Hire type, Week and Test date. Run again: no second post. Change RT1 SCHEDULED to another day and run: one "ROAD TEST RESCHEDULED (RT1)" post.
4. Per machine: type RT1 DATE = today. Center rider row: CATEGORY Coaching, START / END TIME 20 minutes apart, 2 issues. Forklift row: CATEGORY Coaching, times, 3 issues. Both rows show RESULT Pass w/ Corrections. PIT TRACKER: ROAD TEST = Pass w/ Corrections (5 in total, still a pass), RT1 BY MACHINE = "CENTER RIDER: Pass (2) | FORKLIFT (REACH TRUCK): Pass (3)", ROAD TEST OVERALL = All passed. No fail message.
5. Fail message: add a 4th issue on the forklift row and run. That row turns Fail - 4+ Corrections; ROAD TEST = "Fail: FORKLIFT (REACH TRUCK)"; ROAD TEST OVERALL = "Retest: FORKLIFT (REACH TRUCK)"; RETEST OK FROM fills (2nd workday after today). Teams gets "ROAD TEST FAIL (RT1)" with "Failed machine: FORKLIFT (REACH TRUCK)" and "Reason: 4 corrections (3 allowed)". Run again: no repeat (FAIL POSTED is filled on the log row).
6. Auto fail message: on the center rider row replace an issue with a "Safety Absolute: Auto Fail - ..." line and run: one more "ROAD TEST FAIL (RT1)" post for the CENTER RIDER with "Reason: Auto fail: ...".
7. Retest: type RT2 SCHEDULED = RETEST OK FROM and run. Teams gets "ROAD TEST SCHEDULED (RT2)", and ROAD TEST # 2 rows appear only for the failed machines. Type RT2 SCHEDULED one day earlier than RETEST OK FROM: the cell turns red (10-hour rule).
8. HOURS MISSED = 8, run: PIT STATUS = IN PROGRESS. HOURS MADE UP = 8, run: back to ON SCHEDULE. Set PIT STATUS = ON HOLD: the whole row turns gold. Set it back.
9. INCIDENTS: BADGE 99999, TYPE Near Miss, run: DATE, LOCATION and EQUIPMENT fill. No Teams message.
10. Completed message: PIT STATUS and COMP STATUS = COMPLETED, SIGN OFF DATE = today, run. STATUS DATE fills, the row turns grey, the COMPLETED tab shows it, and Teams gets the short "PIT SIGN-OFF COMPLETE" message ending with "PIT hours (est.): ...". No road test, equipment, pace or incident lines.
11. Job changed: on a second test row (badge 99998, any team, ACTIVE) set COMP STATUS = JOB CHANGED and run. STATUS DATE fills, the row turns purple, WEEK stops counting, the JOB CHANGED tab and the dashboard count it. No Teams message. TERMINATED does the same with a red italic row.
12. Crosstrain: a row with TEAM DRY LOADER, HIRE TYPE CROSSTRAIN and no TRAINING FOR shows "Pick TRAINING FOR" in MISSING. Pick FORKLIFT (REACH TRUCK): REQUIRED = 1 and the flow makes one Forklift_Reach_Truck row. With an FZ team it makes FZ_Forklift instead.
13. Clean up: clear the test rows' typed cells (select, press Delete), MOVED TO PIT and STATUS DATE, the log rows (BADGE, ROAD TEST #, PIT TYPE, CATEGORY, times, issues, FAIL POSTED) and the incident. For the hidden RT1 SCHED POSTED / RT2 SCHED POSTED columns: select the columns around them, right-click > Unhide, clear the test row's cells, hide them again. Do not delete table rows.

## Good to know
- Only one flow should run against the tracker. Turn off the v4 flow when you switch, or both will post messages.
- Daylight time: change OFFSET_HOURS to -4 in March and back to -5 in November (one number at the top of the script).
- Always add trainees, log rows and incidents inside the tables (the next empty row). Capacity: 1,000 trainees, 4,000 Corrections Log rows, 2,000 incidents, 500 trainer audits. When the Corrections Log fills, the flow adds rows itself.
- Team changed after the road test 1 rows were made: the flow will not add or remove rows. Add a row by hand (BADGE, ROAD TEST #, PIT TYPE) or clear the extra one's cells.
- SUPERVISOR, MANAGER and HIRE TYPE CROSSTRAIN need TRAINING FOR before the flow can make their log rows.
- A fail message needs that road test's date (RT1 DATE or RT2 DATE) on PIT TRACKER. Type the date on test day.
- A wrong issue picked by mistake that caused a fail message: fix the issue; the message cannot be unsent. FAIL POSTED stays filled so it will not post again for that row.
- The hours-behind limit is BEHIND_LIMIT = 8 at the top of the script.
- 5-year reset (once a year): on INCIDENTS, filter RETENTION = "Past 5 yrs - OK to clear", copy those rows to an archive file if you want them, then clear their typed cells. Nothing is deleted automatically.
- Power Automate allows about 1,600 script runs a day per user. Every 15 minutes is 96 a day.
- If the flow fails, open it > Run history > the failed run shows the step and the error. Screenshot it to me.
