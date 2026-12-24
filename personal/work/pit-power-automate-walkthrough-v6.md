# PIT Tracker: Power Automate walkthrough (v6, 12/24/2026)

For PIT_TRACKER v6. Same setup as v5: one scheduled flow, every 15 minutes, one script (StampAndNotify), one Teams step. A training day is 8 hours (shift 6:00 AM to 2:30 PM).

**Moving from v5 (12/24): do NOT run UpgradeToV6 anymore.** Excel Online kept stopping it. Instead you start from the clean PIT_TRACKER_v6.xlsx and pull your v5 data into it with the ImportFromV5 script, the same way we moved v3 to v5 (Part 0). Your live v5 file is not changed at all: it stays as your backup.

## What changed in v6
- TIME LIMIT is reference only. Going over is no longer an auto fail and never adds a correction; pass or fail on time is the trainer's call. The "Exceeded the time limit" auto fail is gone from the correction lists. On the Corrections Log, OVER TIME now reads "OVER 2 min", "UNDER 3 min", "AT LIMIT" or "NO LIMIT". RT1 / RT2 BY MACHINE and ROADTEST SUMMARY show "Time: 27 min (limit 25, over 2 min)", and the Teams fail message adds the same Time line. The LIST time-limit table stays as a reference.
- ATTENDANCE tab: one row only for a day a trainee is not on time (TARDY, ABSENT, OFF, ON LEAVE). The rows fill NAME, TEAM, the current TRAINER, COUNTED AS, HOURS MISSED, HOURS PAUSED and FLAG themselves.
  - TARDY: arrived 6:01 to 8:00. Hours missed = arrival minus 6:00 (7:15 = 1.25).
  - ABSENT: arrived 8:01 or later, or did not come in = 8 hours. TARDY typed with a time after 8:00 counts as ABSENT (8) and FLAG says so.
  - OFF (scheduled day off) and ON LEAVE: 0 hours missed. The day is paused: a weekday OFF / ON LEAVE row takes 8 hours off PIT HOURS, so it does not count as a training day (Tim confirmed 12/23). LIST setting "Leave counts as missed hours?" = NO. Change it to YES and an ON LEAVE weekday counts as 8 hours missed instead of a pause.
  - Once a trainee is signed off (SIGN OFF DATE) or COMPLETED / TERMINATED / JOB CHANGED, attendance after that date is not counted (Tim 12/24). You can stop adding rows for them.
- PIT TRACKER: HOURS MISSED is now automatic (ATTENDANCE by badge, plus the hours carried from v5 in the hidden HOURS MISSED BEFORE V6 column). HOURS MADE UP is gone (hours are not made up). HOURS BEHIND = HOURS MISSED. TRAINED HOURS = PIT HOURS minus HOURS BEHIND. New LAST ATTENDANCE (latest status and date), SO TRIPLE JACK and TTT CHECKLIST columns.
- TRIPLE JACK: new machine, crosstrain only (no team needs it in ReqTable). Pick it in TRAINING FOR with HIRE TYPE CROSSTRAIN. Road test list Triple_Jack = the dry end rider pallet jack form (same corrections, auto fails, 25 min reference, retest rules). Freezer teams also get the dry Triple_Jack form (there is no freezer triple jack form).
- TEAM TRAINER (teal): works like SUPERVISOR, picks a job in TRAINING FOR.
- HIRE TYPE TRAIN THE TRAINER (orange): works like CROSSTRAIN (TEAM stays their real team, TRAINING FOR = what they will train on). TTT CHECKLIST tab with the 18 ADUSA steps; step 13 (safety cage and harness) is forklift only. COMPLETE shows when every needed step has a date; you still set COMP STATUS / PIT STATUS to COMPLETED yourself. Everyone takes a road test (Tim 12/23): the flow makes road test rows for TRAIN THE TRAINER too, from TRAINING FOR (TTT_ROAD_TEST_ROWS = true).
- DASHBOARD: tardies, absences, hours missed (30 days and all time), attendance rows to check, Train the Trainer active and checklists complete (H3). TRAINER and TRIPLE JACK rows in the team, equipment and machine tables.

## Does the flow break when columns are added?
No. The flow has two steps: Run script, then post each message the script returns. It never names a column. StampAndNotify finds every column by its header name. Keep the header names: renaming one the script uses (BADGE, HOURS MISSED, OVER TIME, RESULT, FAIL POSTED, ...) makes it stop with "Missing column ...".

## Part 0. Move your data from v5 to v6 (one time, about 15 minutes, on a computer)
Do this on a computer in Excel (browser). The copying is too fiddly on a phone; checking the result afterwards is fine on a phone.

1. **Turn the flow off.** make.powerautomate.com > My flows > PIT flow > Turn off. (Nothing should change in v5 while you copy.)
2. **Upload the new file.** Put PIT_TRACKER_v6.xlsx (the 12/24 one) in the same OneDrive / SharePoint folder as v5 and open it in Excel (browser). It has 8 grey tabs at the end: V5 PIT TRACKER, V5 CORRECTIONS LOG, V5 INCIDENTS, V5 TRAINER AUDIT, V5 LIST, V5 RT LIST, V5 ATTENDANCE, V5 TTT CHECKLIST.
3. **Copy each v5 tab as values.** Open v5 in a second browser tab. For each pair below: in v5 clear any filter first (Data > Clear, or the filter button > Clear filter), click the corner box above row 1 (selects everything), Ctrl+C. In v6 click cell A1 of the matching grey tab, then Ctrl+Shift+V (paste values only).
   - PIT TRACKER > V5 PIT TRACKER
   - CORRECTIONS LOG > V5 CORRECTIONS LOG
   - INCIDENTS > V5 INCIDENTS
   - TRAINER AUDIT > V5 TRAINER AUDIT
   - LIST > V5 LIST
   - Road Test Corrections List > V5 RT LIST
   - ATTENDANCE > V5 ATTENDANCE (only if your v5 has an ATTENDANCE tab with rows: the old upgrade script made it)
   - TTT CHECKLIST > V5 TTT CHECKLIST (same: only if it is there and has rows)

   Skip the other v5 tabs (DAILY SUMMARY, DASHBOARD, TRAINER ANALYTICS, COMPLETED, TERMINATED, JOB CHANGED, ON LEAVE, SETUP, HOW TO USE, V3 tabs): they are formulas or text. Hidden columns come along by themselves; you do not need to unhide anything.
4. **Run ImportFromV5.** In v6: Automate tab > New Script. Delete the sample code. Paste the ImportFromV5 script (Part 1b, or the grey cells on the SETUP tab, or the ImportFromV5.txt file). Click the name at the top, rename it ImportFromV5, Save, Run. It takes about a minute and shows a list of what it did. Screenshot it.
5. **Check the summary.** Lines that start with CHECK need a look (for example a road test where someone picked "Exceeded the time limit" by hand: it is still an Auto Fail until you clear that issue). Then spot-check PIT TRACKER (same trainees, same rows), CORRECTIONS LOG, INCIDENTS, ATTENDANCE and LIST (your trainer names, teams and ReqTable X marks).
6. **Delete the 8 grey V5 tabs** (right-click each tab > Delete). Ran it twice by mistake? That is fine: it writes the same data again, nothing doubles.
7. **Update StampAndNotify.** Automate tab > All scripts > StampAndNotify > select all the code > paste the v6 StampAndNotify (Part 1a, or the SETUP tab, or StampAndNotify_v6.txt) > Save. Scripts live in your OneDrive, not in the file, so this is the same script the flow already uses.
8. **Point the flow at v6.** Power Automate > PIT flow > Edit > Run script step > File: PIT_TRACKER_v6.xlsx (the new file), Script: StampAndNotify. Save. Test > Manually > Test once: it should finish green. Then Turn on.
9. Keep the v5 file as it is (your backup). Do not run UpgradeToV6 on anything anymore.

If ImportFromV5 stops with an error, nothing was written (it checks everything first). Do what the message says and run it again. The common ones: "has formulas" = that V5 tab was pasted with Ctrl+V: select all on it, Delete, paste again with Ctrl+Shift+V. "already has other data" = something was typed in v6 before the import: clear those rows (or start again from a fresh copy of PIT_TRACKER_v6.xlsx).

What the import does:
- Every row stays in its place: row 12 in v5 is row 12 in v6, so INC and AUD numbers stay the same. Only typed and flow-filled columns are copied (by header name); every formula column stays a v6 formula. v5 columns that v6 does not have are listed, not copied.
- HOURS MISSED: the old typed totals (minus HOURS MADE UP) go into the hidden HOURS MISSED BEFORE V6 column, so nobody's HOURS BEHIND changes. If the old upgrade script already moved them (your v5 has HOURS MISSED BEFORE V6), that column is used instead, so nothing is counted twice. New missed time goes on ATTENDANCE.
- Road tests: time is reference only now, so v5 fails that were ONLY for time turn into passes (Tim 12/23); the summary lists them. "Exceeded the time limit" picked by hand stays an Auto Fail (CHECK line). FAIL POSTED, MOVED TO PIT, STATUS DATE and the hidden RT1 / RT2 SCHED POSTED dates come along, so no old Teams messages repeat.
- LIST: your trainer names, the phases / teams / TRAINING FOR / hire types you added, your ReqTable X marks, your time limits (reference) and the leave setting if v5 had it. v6 additions (TRAINER, TRIPLE JACK, TRAIN THE TRAINER, Triple_Jack) stay.
- Road Test Corrections List: your v5 lines that v6 does not have are added under the same machine (End_Rider lines also go under Triple_Jack). The "Exceeded the time limit" line is left out.
- ATTENDANCE and TTT CHECKLIST rows, if you pasted them.

## What the flow does each run
1. MOVED TO PIT: stamps HIRE DATE + 1 day when HIRE DATE is filled and MOVED TO PIT is blank (same as v5).
2. PIT STATUS: ON SCHEDULE turns IN PROGRESS when HOURS BEHIND (= HOURS MISSED from ATTENDANCE) reaches 8, and back to ON SCHEDULE if an attendance row is fixed and it drops under 8. It never touches NOT STARTED, ON HOLD, ON LEAVE, COMPLETED or NOT APPLICABLE.
3. STATUS DATE: stamps date and time when COMP STATUS turns COMPLETED, TERMINATED or JOB CHANGED.
4. CORRECTIONS LOG rows: road test 1 for every required machine (TRAINING FOR when filled, else TEAM; CROSSTRAIN and TRAIN THE TRAINER always use TRAINING FOR; TRIPLE JACK = Triple_Jack); road test 2 only for machines that failed. TRAIN THE TRAINER gets rows too (TTT_ROAD_TEST_ROWS = true). It never deletes a row.
5. INCIDENTS: fills DATE, LOCATION and EQUIPMENT if blank (PIT - Triple Jack phase = TRIPLE JACK).
6. ATTENDANCE: fills a blank DATE with today. No Teams messages for attendance.
7. Teams messages (each once): ROAD TEST SCHEDULED / RESCHEDULED, ROAD TEST FAIL (now with a Time line), PIT SIGN-OFF COMPLETE.

Fail message example:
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
Time: 27 min (limit 25, over 2 min)
```

## Part 1. The scripts
Save each one: Automate tab > New Script (or open the existing one) > delete the code > paste > rename > Save.

### Part 1a. StampAndNotify v6 (runs every 15 minutes from the flow)

```ts
function main(workbook: ExcelScript.Workbook): string[] {
  // PIT Tracker StampAndNotify v6 (12/24/2026). Finds every column by its header name. Reads big tables in pieces.
  const OFFSET_HOURS: number = -5; // Eastern Standard Time. Change to -4 from mid-March to early November.
  const BR: string = "<br>"; // line break in Teams. If Teams shows "<br>" as text, change to "\n".
  const BEHIND_LIMIT: number = 8; // hours behind that turn ON SCHEDULE into IN PROGRESS
  const TTT_ROAD_TEST_ROWS: boolean = true; // true = also make road test rows for TRAIN THE TRAINER (like CROSSTRAIN)
  const XHIRE: string[] = ["CROSSTRAIN", "TRAIN THE TRAINER"]; // keep their real TEAM, use TRAINING FOR
  const now: number = (Date.now() + OFFSET_HOURS * 3600000) / 86400000 + 25569;
  const today: number = Math.floor(now);
  const messages: string[] = [];
  type Cell = string | number | boolean;
  type Row = Cell[];
  type FailGroup = { trow: Row; n: number; date: number; lines: string[] };
  const ENDED: string[] = ["COMPLETED", "TERMINATED", "JOB CHANGED"]; // clock stops, no more road test rows

  const upper = (x: Cell): string => String(x).trim().toUpperCase();
  // Excel Online refuses one reply over ~5 MB: read table bodies in pieces of at most 500 rows / 10,000 cells
  const readBody = (rg: ExcelScript.Range): Row[] => {
    const n: number = rg.getRowCount();
    const nc: number = rg.getColumnCount();
    const step: number = Math.max(10, Math.min(500, Math.floor(10000 / Math.max(1, nc))));
    const res: Row[] = [];
    for (let s = 0; s < n; s += step) {
      rg.getCell(s, 0).getResizedRange(Math.min(step, n - s) - 1, nc - 1).getValues().forEach((x: Row) => res.push(x));
    }
    return res;
  };
  const num = (x: Cell): number => typeof x === "number" ? x : (parseFloat(String(x)) || 0);
  const fmtDate = (x: Cell): string => {
    if (typeof x !== "number" || x === 0) { return String(x); }
    const d: Date = new Date(Math.round((Math.floor(x) - 25569) * 86400000));
    return (d.getUTCMonth() + 1) + "/" + d.getUTCDate() + "/" + d.getUTCFullYear();
  };
  const equipFromPhase = (p: string): string => {
    const map: string[][] = [["TRIPLE", "TRIPLE JACK"], ["END RIDER", "END RIDER"], ["CENTER RIDER", "CENTER RIDER"],
      ["FORKLIFT", "FORKLIFT (REACH TRUCK)"], ["REACH", "FORKLIFT (REACH TRUCK)"], ["DOCK TRUCK", "DOCK TRUCK"],
      ["CHERRY", "CHERRY PICKER"], ["SIT DOWN", "SIT DOWN LIFT"], ["SELECTION", "END RIDER"]];
    for (const m of map) { if (p.indexOf(m[0]) >= 0) { return m[1]; } }
    return "";
  };
  // ReqTable equipment header -> CORRECTIONS LOG PIT TYPE (the forklift is the reach truck at this site)
  const PIT_TYPE: Map<string, string> = new Map<string, string>([
    ["END RIDER", "End_Rider_Pallet_Jack"], ["CENTER RIDER", "Center_Rider_Pallet_Jack"],
    ["FORKLIFT (REACH TRUCK)", "Forklift_Reach_Truck"], ["DOCK TRUCK", "Dock_Truck"], ["CHERRY PICKER", "Cherry_Picker"],
    ["SIT DOWN LIFT", "Sit_Down_Lift"], ["TRIPLE JACK", "Triple_Jack"]]);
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
    "RT2 SCHED POSTED", "RT1 DATE", "RT2 DATE", "HOURS MISSED", "HOURS BEHIND", "TRAINED HOURS"].forEach((n: string) => {
    if (c(n) < 0) { throw new Error("Missing column on PIT TRACKER: " + n); }
  });
  const body: ExcelScript.Range = t.getRangeBetweenHeaderAndTotal();
  const v: Row[] = readBody(body);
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
    // PIT STATUS: only ON SCHEDULE <-> IN PROGRESS, from hours behind (v6: HOURS BEHIND = HOURS MISSED from ATTENDANCE)
    if (!ended) {
      const missed: number = num(row[c("HOURS MISSED")]);
      const behind: number = num(row[c("HOURS BEHIND")]);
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
    const clVals: Row[] = readBody(clBody);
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
        reason = "Auto fail: " + items.join("; ");
      }
      // v6: time is reference only (never a fail); shown so the trainer can judge it
      const mins: Cell = row[lc("MINUTES")];
      let timeLine: string = "";
      if (typeof mins === "number") {
        const lim: Cell = row[lc("TIME LIMIT")];
        timeLine = "Time: " + mins + " min (" + (typeof lim === "number" ? "limit " + lim + ", " +
          String(row[lc("OVER TIME")]).trim().toLowerCase() : "no limit") + ")";
      }
      const key: string = b + "|" + n;
      if (!groups.has(key)) { groups.set(key, { trow: v[ti], n: n === 2 ? 2 : 1, date: date, lines: [] }); }
      const grp: FailGroup = groups.get(key) as FailGroup;
      grp.lines.push("Failed machine: " + String(row[lc("MACHINE")]).trim());
      grp.lines.push("Reason: " + reason);
      if (timeLine !== "") { grp.lines.push(timeLine); }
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
    let total: number = clVals.length; // table rows (kept here, so no row count is read per new row)
    const addLogRow = (badge: Cell, test: number, pit: string): void => {
      let target: ExcelScript.Range = clBody;
      let r: number = 0;
      if (fi < free.length) { r = free[fi]; fi++; } else {
        cl.addRow();
        target = cl.getRangeBetweenHeaderAndTotal();
        r = total;
        total++;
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
      const hireType: string = upper(row[c("HIRE TYPE")]);
      if (hireType === "TRAIN THE TRAINER" && !TTT_ROAD_TEST_ROWS) { return; }
      const key: string = tf !== "" ? tf : (XHIRE.indexOf(hireType) >= 0 ? "" : team);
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
    const iv: Row[] = readBody(ib);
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

  // ---- ATTENDANCE (v6): a blank DATE gets today. No Teams messages for attendance. ----
  const att: ExcelScript.Table = workbook.getTable("AttendanceLog");
  if (att) {
    const ah: string[] = att.getHeaderRowRange().getValues()[0].map((h: Cell) => upper(h));
    const ab: number = ah.indexOf("BADGE");
    const ad: number = ah.indexOf("DATE");
    if (ab >= 0 && ad >= 0) {
      const abody: ExcelScript.Range = att.getRangeBetweenHeaderAndTotal();
      readBody(abody).forEach((row: Row, r: number) => {
        if (String(row[ab]).trim() !== "" && String(row[ad]).trim() === "") {
          const cell: ExcelScript.Range = abody.getCell(r, ad);
          cell.setValue(today); cell.setNumberFormat("m/d/yyyy");
        }
      });
    }
  }
  return messages;
}
```

### Part 1b. ImportFromV5 (run ONCE by hand in the new v6 file, after pasting the V5 tabs; not part of the flow)

```ts
interface Bounds { r0: number; c0: number; nr: number; nc: number; }
interface V5Data { tab: string; found: boolean; heads: string[]; rows: (string | number | boolean)[][]; note: string; }
interface ColFix { (h: string, v5: V5Data): (string | number | boolean)[] | undefined; }
interface Plan { label: string; sheet: string; r0: number; c0: number; n: number; cols: number[];
  data: (string | number | boolean)[][]; }

function main(workbook: ExcelScript.Workbook): string[] {
  // PIT Tracker: ImportFromV5 (12/24/2026). Run ONCE by hand in the NEW PIT_TRACKER_v6 file, after pasting your v5 tabs
  // (values only, headers included) into the grey V5 tabs. Copies by header name into the v6 tables (typed and flow
  // columns only; formula columns stay formulas). Rows keep their place (row 5 in v5 = row 5 in v6), so a second run
  // writes the same data again and never adds rows. Your v5 file is not touched.
  type Cell = string | number | boolean;
  type Row = Cell[];
  const READ_ROWS: number = 500;      // most rows per read (Excel Online reply limit ~5 MB)
  const READ_CELLS: number = 10000;   // most cells per read
  const WRITE_ROWS: number = 150;     // most rows per write (Excel Online request limit ~5 MB)
  const WRITE_CHARS: number = 1500000; // most text per write
  const TIME_AF: string = "SAFETY ABSOLUTE: AUTO FAIL - EXCEEDED THE TIME LIMIT";
  const OLD_TIME_MARK: string = "SAFETY ABSOLUTE: AUTO FAIL - EXCEEDED THE TIME LIMIT (V5 RULE, KEPT BY THE V6 UPGRADE)";
  const out: string[] = [];
  const warn: string[] = [];
  let errorsDropped: number = 0;

  const upper = (x: Cell): string => String(x).trim().toUpperCase();
  const blank = (x: Cell): boolean => String(x).trim() === "";
  const num = (x: Cell): number => typeof x === "number" ? x : (parseFloat(String(x)) || 0);
  const short = (xs: string[]): string => xs.length <= 15 ? xs.join(", ") : xs.slice(0, 15).join(", ") + " and " + (xs.length - 15) + " more";
  const flush = (ws: ExcelScript.Worksheet): void => { ws.getRange("A1").getValues(); }; // a read sends the queued writes
  const colNum = (s: string): number => { let n: number = 0; for (let i = 0; i < s.length; i++) { n = n * 26 + s.charCodeAt(i) - 64; } return n - 1; };
  // Range position from its address (one read instead of four)
  const bounds = (rg: ExcelScript.Range): Bounds => {
    const a: string = rg.getAddress();
    const ref: string = a.slice(a.lastIndexOf("!") + 1).replace(/\$/g, "");
    const p: string[] = ref.split(":");
    const m1: RegExpExecArray | null = /^([A-Z]+)(\d+)$/.exec(p[0]);
    const m2: RegExpExecArray | null = /^([A-Z]+)(\d+)$/.exec(p.length > 1 ? p[1] : p[0]);
    if (m1 === null || m2 === null) { throw new Error("Unexpected address " + a); }
    const r0: number = parseInt(m1[2]) - 1; const c0: number = colNum(m1[1]);
    return { r0: r0, c0: c0, nr: parseInt(m2[2]) - r0, nc: colNum(m2[1]) - c0 + 1 };
  };
  // A pasted value, made safe to write back: error texts dropped, text that Excel would turn into a number, date or
  // formula keeps its text (leading apostrophe, like typing it).
  const clean = (x: Cell): Cell => {
    if (typeof x !== "string") { return x; }
    const s: string = x;
    if (s.trim() === "") { return ""; }
    if (/^#(N\/A|REF!|VALUE!|DIV\/0!|NAME\?|NUM!|NULL!|SPILL!|CALC!|GETTING_DATA|BUSY!)/.test(s.trim())) { errorsDropped++; return ""; }
    if (/^[=+\-@']/.test(s) || /^[\d\s.,:\/$%()]+(\s*[AP]M)?$/i.test(s) || /^(TRUE|FALSE)$/i.test(s.trim())) { return "'" + s; }
    return s;
  };
  // Reads rows [r, r + n) of columns [0, nc) of ws in small pieces
  const readRows = (ws: ExcelScript.Worksheet, r: number, n: number, c: number, nc: number): Row[] => {
    const res: Row[] = [];
    const step: number = Math.max(10, Math.min(READ_ROWS, Math.floor(READ_CELLS / Math.max(1, nc))));
    for (let s = 0; s < n; s += step) {
      const k: number = Math.min(step, n - s);
      ws.getRangeByIndexes(r + s, c, k, nc).getValues().forEach((x: Row) => res.push(x));
    }
    return res;
  };
  // Writes rows of values at (r0, c0) in pieces of at most WRITE_ROWS rows / WRITE_CHARS characters
  const writeRows = (ws: ExcelScript.Worksheet, r0: number, c0: number, vals: Row[]): void => {
    let s: number = 0;
    while (s < vals.length) {
      let k: number = 0; let chars: number = 0;
      while (s + k < vals.length && k < WRITE_ROWS) {
        const len: number = vals[s + k].reduce((t: number, x: Cell) => t + String(x).length + 8, 0);
        if (k > 0 && chars + len > WRITE_CHARS) { break; }
        chars += len; k++;
      }
      ws.getRangeByIndexes(r0 + s, c0, k, vals[0].length).setValues(vals.slice(s, s + k));
      flush(ws);
      s += k;
    }
  };

  // ---------- read a V5 tab (pasted at A1, header row found in the first 12 rows) ----------
  const readV5 = (tab: string, mustHave: string[], keyHead: string): V5Data => {
    const res: V5Data = { tab: tab, found: false, heads: [], rows: [], note: "" };
    const ws: ExcelScript.Worksheet = workbook.getWorksheet(tab);
    if (!ws) { res.note = tab + ": tab not found (skipped)"; return res; }
    const used: ExcelScript.Range = ws.getUsedRange(true);
    if (!used) { res.note = tab + ": empty (skipped)"; return res; }
    const ub: Bounds = bounds(used);
    const nr: number = ub.r0 + ub.nr;
    const nc: number = Math.min(250, ub.c0 + ub.nc);
    if (nr < 2) { res.note = tab + ": nothing pasted (skipped)"; return res; }
    const top: Row[] = ws.getRangeByIndexes(0, 0, Math.min(12, nr), nc).getValues();
    const h: number = top.findIndex((x: Row) => mustHave.every((m: string) => x.some((y: Cell) => upper(y) === m)));
    if (h < 0) { res.note = tab + ": no " + mustHave.join(" / ") + " header row found (nothing pasted?) (skipped)"; return res; }
    res.heads = top[h].map((x: Cell) => upper(x));
    if (h + 1 >= nr) { res.found = true; return res; }
    // pasted with formulas instead of values: stop before anything is copied
    const f1: string[] = ws.getRangeByIndexes(h + 1, 0, 1, nc).getFormulas()[0].map((x: Cell) => String(x));
    if (f1.some((x: string) => x.startsWith("="))) {
      throw new Error(tab + " has formulas. Select all on that tab, Delete, then paste again with Ctrl+Shift+V (values only). " +
        "Nothing was changed.");
    }
    const k: number = res.heads.indexOf(keyHead);
    const keys: Row[] = readRows(ws, h + 1, nr - h - 1, k, 1);
    let last: number = 0;
    keys.forEach((x: Row, i: number) => { if (!blank(x[0])) { last = i + 1; } });
    res.rows = last > 0 ? readRows(ws, h + 1, last, 0, nc) : [];
    res.found = true;
    return res;
  };

  // ---------- plan one table: v5 rows -> the same rows of the v6 table, input columns only ----------
  // fix(v6 header, v5 rows) may return computed values for a v6 column (or undefined to copy by name)
  const planTable = (tableName: string, label: string, v5: V5Data, keyHead: string, fix: ColFix, known: string[]): Plan | undefined => {
    if (v5.note !== "") { out.push(v5.note); }
    if (!v5.found) { return undefined; }
    const tb: ExcelScript.Table = workbook.getTable(tableName);
    if (!tb) { throw new Error("Table " + tableName + " not found. Run this in the new PIT_TRACKER_v6 file. Nothing was changed."); }
    const ws: ExcelScript.Worksheet = tb.getWorksheet();
    const h6: string[] = tb.getHeaderRowRange().getValues()[0].map((x: Cell) => upper(x));
    const bb: Bounds = bounds(tb.getRangeBetweenHeaderAndTotal());
    const f6: string[] = ws.getRangeByIndexes(bb.r0, bb.c0, 1, bb.nc).getFormulas()[0].map((x: Cell) => String(x));
    const n: number = v5.rows.length;
    if (n > bb.nr) {
      throw new Error(label + ": v5 has " + n + " rows but the v6 table has " + bb.nr + ". Drag the table's corner down to add " +
        (n - bb.nr) + " rows, then run again. Nothing was changed.");
    }
    const k5: number = v5.heads.indexOf(keyHead);
    const k6: number = h6.indexOf(keyHead);
    // v6 rows already used: a different value at a v5 row means v6 has its own data there; stop instead of overwriting it
    const cur: Row[] = readRows(ws, bb.r0, bb.nr, bb.c0 + k6, 1);
    const clash: string[] = [];
    let below: number = 0;
    cur.forEach((x: Row, i: number) => {
      if (blank(x[0])) { return; }
      if (i >= n) { below++; return; }
      if (upper(x[0]) !== upper(String(clean(v5.rows[i][k5])).replace(/^'/, ""))) { clash.push("row " + (bb.r0 + i + 1) + " (" + String(x[0]).trim() + ")"); }
    });
    if (clash.length > 0) {
      throw new Error(label + " in v6 already has other data at " + short(clash) + ". Clear those rows in v6 (or start from a " +
        "fresh copy of PIT_TRACKER_v6), then run again. Nothing was changed.");
    }
    const cols: number[] = [];
    const data: Row[] = [];
    for (let i = 0; i < n; i++) { data.push([]); }
    const missing: string[] = [];
    h6.forEach((h: string, j: number) => {
      if (h === "" || f6[j].startsWith("=")) { return; } // formula column: stays a formula
      const fixed: Cell[] | undefined = fix(h, v5);
      const i5: number = v5.heads.indexOf(h);
      if (fixed === undefined && i5 < 0) { missing.push(h); return; }
      cols.push(j);
      for (let i = 0; i < n; i++) { data[i].push(fixed !== undefined ? fixed[i] : clean(i5 < v5.rows[i].length ? v5.rows[i][i5] : "")); }
    });
    const ignored: string[] = v5.heads.filter((h: string) => h !== "" && h6.indexOf(h) < 0 && known.indexOf(h) < 0);
    out.push(label + ": " + n + " rows from v5 (" + cols.length + " typed columns)" + (below > 0 ? "; " + below +
      " rows already below them in v6 were left as they are" : ""));
    if (ignored.length > 0) { out.push(label + ": v5 columns not in v6 (not copied): " + short(ignored)); }
    if (missing.length > 0) { out.push(label + ": not in your v5 (left as they are in v6): " + short(missing)); }
    return { label: label, sheet: ws.getName(), r0: bb.r0, c0: bb.c0, n: n, cols: cols, data: data };
  };
  const noFix: ColFix = (h: string, v5: V5Data): Cell[] | undefined => undefined;

  // ================= read everything first (nothing is written until all checks pass) =================
  const T5: V5Data = readV5("V5 PIT TRACKER", ["BADGE", "HIRE DATE", "COMP STATUS"], "BADGE");
  const G5: V5Data = readV5("V5 CORRECTIONS LOG", ["BADGE", "ROAD TEST #", "PIT TYPE", "ISSUE 1"], "BADGE");
  const I5: V5Data = readV5("V5 INCIDENTS", ["INC ID", "BADGE", "TYPE"], "BADGE");
  const A5: V5Data = readV5("V5 TRAINER AUDIT", ["AUDIT #", "TRAINER", "OBSERVER"], "TRAINER");
  const AT5: V5Data = readV5("V5 ATTENDANCE", ["DATE", "BADGE", "STATUS"], "BADGE");
  const TT5: V5Data = readV5("V5 TTT CHECKLIST", ["BADGE", "TRACK"], "BADGE");
  if (!T5.found) { throw new Error("V5 PIT TRACKER: " + T5.note + ". Paste your v5 PIT TRACKER tab there first (values only)."); }

  // ---- PIT TRACKER: v6 HOURS MISSED is automatic (ATTENDANCE); typed v5 totals go to HOURS MISSED BEFORE V6 ----
  const tb6: ExcelScript.Table = workbook.getTable("PITTrackerTable");
  if (!tb6) { throw new Error("Table PITTrackerTable not found. Run this in the new PIT_TRACKER_v6 file. Nothing was changed."); }
  if (tb6.getHeaderRowRange().getValues()[0].map((x: Cell) => upper(x)).indexOf("HOURS MISSED BEFORE V6") < 0) {
    throw new Error("This v6 file has no HOURS MISSED BEFORE V6 column. Use the PIT_TRACKER_v6.xlsx from 12/24. Nothing was changed.");
  }
  const tb5: number = T5.heads.indexOf("BADGE");
  const iBefore: number = T5.heads.indexOf("HOURS MISSED BEFORE V6");
  const iMissed: number = T5.heads.indexOf("HOURS MISSED");
  const iMadeUp: number = T5.heads.indexOf("HOURS MADE UP");
  const carried: string[] = [];
  const carry: Cell[] = T5.rows.map((x: Row): Cell => {
    if (blank(x[tb5])) { return ""; }
    // the old upgrade script already moved the typed totals (HOURS MISSED became a formula): use that column
    const v: number = iBefore >= 0 ? num(x[iBefore]) :
      Math.max(0, (iMissed >= 0 ? num(x[iMissed]) : 0) - (iMadeUp >= 0 ? num(x[iMadeUp]) : 0));
    if (v > 0) { carried.push(String(x[tb5]).trim() + " (" + v + ")"); }
    return v > 0 ? v : "";
  });
  const schedFix: string[] = [];
  const trackerFix: ColFix = (h: string, v5: V5Data): Cell[] | undefined => {
    if (h === "HOURS MISSED BEFORE V6") { return carry; }
    // the hidden SCHED POSTED columns did not come across: treat the scheduled dates as posted (no repeat messages)
    if ((h === "RT1 SCHED POSTED" || h === "RT2 SCHED POSTED") && v5.heads.indexOf(h) < 0) {
      const s: number = v5.heads.indexOf(h.slice(0, 3) + " SCHEDULED");
      if (s < 0) { return undefined; }
      schedFix.push(h);
      return v5.rows.map((x: Row): Cell => typeof x[s] === "number" ? Math.floor(x[s] as number) : "");
    }
    return undefined;
  };
  const tPlan: Plan | undefined = planTable("PITTrackerTable", "PIT TRACKER", T5, "BADGE", trackerFix,
    ["HOURS MADE UP"]);
  out.push("HOURS MISSED: " + (carried.length === 0 ? "no v5 hours to carry" : "v5 hours kept in hidden HOURS MISSED BEFORE V6 (from " +
    (iBefore >= 0 ? "v5 HOURS MISSED BEFORE V6" : "typed HOURS MISSED" + (iMadeUp >= 0 ? " minus HOURS MADE UP" : "")) + ") for " +
    short(carried)) + ". New missed time goes on ATTENDANCE.");
  if (schedFix.length > 0) {
    warn.push("v5 had no " + schedFix.join(" / ") + " column (hidden columns not copied?): scheduled dates were marked as already " +
      "posted, so no repeat 'ROAD TEST SCHEDULED' messages.");
  }

  // ---- CORRECTIONS LOG: time is reference only in v6 (time-only fails now pass) ----
  const gPlanFix: ColFix = (h: string, v5: V5Data): Cell[] | undefined => {
    if (!/^ISSUE [1-4]$/.test(h)) { return undefined; }
    const j: number = v5.heads.indexOf(h);
    if (j < 0) { return undefined; }
    return v5.rows.map((x: Row): Cell => upper(x[j]) === OLD_TIME_MARK ? "" : clean(x[j]));
  };
  const gPlan: Plan | undefined = planTable("CorrectionsLog", "CORRECTIONS LOG", G5, "BADGE", gPlanFix, []);
  if (G5.found) {
    const gh: string[] = G5.heads;
    const iss: number[] = [1, 2, 3, 4].map((k: number) => gh.indexOf("ISSUE " + k)).filter((j: number) => j >= 0);
    const flipped: string[] = []; const handPicked: string[] = []; let marks: number = 0;
    G5.rows.forEach((x: Row) => {
      const b: string = String(x[gh.indexOf("BADGE")]).trim();
      if (b === "") { return; }
      const who: string = b + " RT" + String(x[gh.indexOf("ROAD TEST #")]).trim() + " " + String(x[gh.indexOf("PIT TYPE")]).trim();
      if (iss.some((j: number) => upper(x[j]) === OLD_TIME_MARK)) { marks++; }
      if (iss.some((j: number) => upper(x[j]) === TIME_AF)) { handPicked.push(who); return; }
      const res: number = gh.indexOf("RESULT"); const ot: number = gh.indexOf("OVER TIME");
      if (res >= 0 && ot >= 0 && upper(x[res]) === "AUTO FAIL" && upper(x[ot]).startsWith("OVER") &&
        !iss.some((j: number) => upper(x[j]).indexOf("AUTO FAIL") >= 0 && upper(x[j]) !== OLD_TIME_MARK)) {
        flipped.push(who);
      }
    });
    if (flipped.length > 0) { out.push("CORRECTIONS LOG: v5 time-only fails now pass (time is reference only): " + short(flipped)); }
    if (marks > 0) { out.push("CORRECTIONS LOG: " + marks + " old 'time limit (v5 rule)' marks from the upgrade script dropped"); }
    if (handPicked.length > 0) {
      warn.push("'Exceeded the time limit' was picked by hand on " + short(handPicked) + ": still an Auto Fail. To pass it, clear " +
        "that issue on the CORRECTIONS LOG.");
    }
  }
  const iPlan: Plan | undefined = planTable("IncidentsLog", "INCIDENTS", I5, "BADGE", noFix, []);
  const aPlan: Plan | undefined = planTable("TrainerAudit", "TRAINER AUDIT", A5, "TRAINER", noFix, []);
  const atPlan: Plan | undefined = planTable("AttendanceLog", "ATTENDANCE", AT5, "BADGE", noFix, []);
  const ttPlan: Plan | undefined = planTable("TTTChecklist", "TTT CHECKLIST", TT5, "BADGE", noFix, []);

  // ---- LIST (trainer names, added phases / teams / training for / hire types, ReqTable X marks, time limits, leave setting) ----
  const L5ws: ExcelScript.Worksheet = workbook.getWorksheet("V5 LIST");
  const L6: ExcelScript.Worksheet = workbook.getWorksheet("LIST");
  let L5: Row[] = [];
  if (L5ws && L6) {
    const top: Row[] = L5ws.getRange("A1:BZ81").getValues();
    if (top[0].some((x: Cell) => upper(x) === "PIT PHASE") && top[0].some((x: Cell) => upper(x) === "TRAINERS")) {
      if (L5ws.getRange("A2:BZ2").getFormulas()[0].some((x: string) => String(x).startsWith("="))) {
        throw new Error("V5 LIST has formulas. Delete it all and paste again with Ctrl+Shift+V (values only). Nothing was changed.");
      }
      L5 = top;
    } else { out.push("V5 LIST: nothing pasted (skipped)"); }
  }
  const RT5ws: ExcelScript.Worksheet = workbook.getWorksheet("V5 RT LIST");
  const RT6: ExcelScript.Worksheet = workbook.getWorksheet("Road Test Corrections List");
  let R5: Row[] = [];
  if (RT5ws && RT6) {
    const top: Row[] = RT5ws.getRange("A1:Z81").getValues();
    if (top[0].some((x: Cell) => upper(x) === "END_RIDER_PALLET_JACK")) { R5 = top; } else { out.push("V5 RT LIST: nothing pasted (skipped)"); }
  }

  // ================= write =================
  [tPlan, gPlan, iPlan, aPlan, atPlan, ttPlan].forEach((p: Plan | undefined) => {
    if (p === undefined || p.n === 0) { return; }
    // contiguous runs of typed columns, written in small pieces
    let a: number = 0;
    while (a < p.cols.length) {
      let b: number = a;
      while (b + 1 < p.cols.length && p.cols[b + 1] === p.cols[b] + 1) { b++; }
      writeRows(workbook.getWorksheet(p.sheet), p.r0, p.c0 + p.cols[a], p.data.map((x: Row) => x.slice(a, b + 1)));
      a = b + 1;
    }
  });

  if (L5.length > 0 && L6) {
    const L: Row[] = L6.getRange("A1:BZ81").getValues();
    const h5: string[] = L5[0].map((x: Cell) => upper(x));
    const h6: string[] = L[0].map((x: Cell) => upper(x));
    const changed: Map<number, number[]> = new Map<number, number[]>(); // column -> changed rows (0-based sheet rows)
    const mark = (j: number, i: number): void => {
      const rs: number[] = changed.has(j) ? changed.get(j) as number[] : [];
      rs.push(i); changed.set(j, rs);
    };
    const colVals = (rows: Row[], j: number, last: number): string[] => {
      const r: string[] = [];
      for (let i = 1; i <= last; i++) { r.push(i < rows.length && j < rows[i].length ? String(rows[i][j]).trim() : ""); }
      return r;
    };
    // trainer names (rows 2-30): v5 is the real list
    const tj5: number = h5.indexOf("TRAINERS"); const tj6: number = h6.indexOf("TRAINERS");
    if (tj5 >= 0 && tj6 >= 0) {
      const v5n: string[] = colVals(L5, tj5, 29);
      if (v5n.some((x: string, i: number) => x !== String(L[i + 1][tj6]).trim())) {
        v5n.forEach((x: string, i: number) => { L[i + 1][tj6] = x; mark(tj6, i + 1); });
        out.push("LIST: trainer names copied (" + v5n.filter((x: string) => x !== "").length + ")");
      }
    }
    // lists you can add to: v5 entries that v6 does not have go in the first empty cells
    [["PIT PHASE", 39], ["TEAM", 40], ["TRAINING FOR", 40], ["HIRE TYPE", 9]].forEach((d: (string | number)[]) => {
      const h: string = d[0] as string; const last: number = d[1] as number;
      const j5: number = h5.indexOf(h); const j6: number = h6.indexOf(h);
      if (j5 < 0 || j6 < 0) { return; }
      const now6: string[] = colVals(L, j6, last).map((x: string) => x.toUpperCase());
      const added: string[] = [];
      colVals(L5, j5, 80).forEach((s: string) => {
        if (s === "" || (upper(s) === "CROSSTRAIN" && h === "TEAM") || now6.indexOf(upper(s)) >= 0) { return; }
        const e: number = now6.indexOf("");
        if (e < 0) { warn.push("LIST " + h + ": full, not added: " + s); return; }
        L[e + 1][j6] = s; now6[e] = upper(s); added.push(s); mark(j6, e + 1);
      });
      if (added.length > 0) { out.push("LIST " + h + ": added " + short(added)); }
    });
    // correction labels (K:L, rows 2-30) you added
    const k5: number = h5.indexOf("LABEL"); const k6: number = h6.indexOf("LABEL");
    if (k5 >= 0 && k6 >= 0) {
      const have: string[] = colVals(L, k6, 29).map((x: string) => x.toUpperCase());
      let added: number = 0;
      colVals(L5, k5, 29).forEach((s: string, i: number) => {
        if (s === "" || have.indexOf(upper(s)) >= 0) { return; }
        const e: number = have.indexOf("");
        if (e < 0) { warn.push("LIST LABEL: full, not added: " + s); return; }
        L[e + 1][k6] = s; L[e + 1][k6 + 1] = String(L5[i + 1][k5 + 1]).trim(); have[e] = upper(s); added++;
        mark(k6, e + 1); mark(k6 + 1, e + 1);
      });
      if (added > 0) { out.push("LIST: " + added + " correction labels added"); }
    }
    // coaching tips (O) for the same bucket names (N)
    const b5: number = h5.indexOf("COACHING TIP"); const b6: number = h6.indexOf("COACHING TIP");
    if (b5 > 0 && b6 > 0) {
      let tips: number = 0;
      for (let i = 1; i <= 8; i++) {
        const bucket: string = upper(L[i][b6 - 1]);
        const r5: number = L5.findIndex((x: Row, q: number) => q > 0 && upper(x[b5 - 1]) === bucket);
        if (bucket === "" || r5 < 0 || blank(L5[r5][b5]) || String(L5[r5][b5]).trim() === String(L[i][b6]).trim()) { continue; }
        L[i][b6] = String(L5[r5][b5]).trim(); tips++; mark(b6, i);
      }
      if (tips > 0) { out.push("LIST: " + tips + " coaching tips copied"); }
    }
    // time limits (reference only in v6): your v5 minutes per PIT TYPE
    const tl5: number = h5.indexOf("TIME LIMIT (MIN)"); const tl6: number = h6.indexOf("TIME LIMIT (MIN)");
    if (tl5 >= 2 && tl6 >= 2) {
      let n: number = 0;
      for (let i = 1; i < 30; i++) {
        const p: string = upper(L[i][tl6 - 2]);
        if (p === "" || p.indexOf(" ") >= 0) { break; }
        const r5: number = L5.findIndex((x: Row, q: number) => q > 0 && upper(x[tl5 - 2]) === p);
        if (r5 < 0 || typeof L5[r5][tl5] !== "number" || L5[r5][tl5] === L[i][tl6]) { continue; }
        L[i][tl6] = L5[r5][tl5]; n++; mark(tl6, i);
      }
      if (n > 0) { out.push("LIST: " + n + " time limits copied from v5 (reference only in v6)"); }
    }
    // leave setting, if the old upgrade script had added it
    const lv5: number = h5.indexOf("LEAVE COUNTS AS MISSED HOURS?"); const lv6: number = h6.indexOf("LEAVE COUNTS AS MISSED HOURS?");
    if (lv5 >= 0 && lv6 >= 0 && ["YES", "NO"].indexOf(upper(L5[1][lv5])) >= 0 && upper(L5[1][lv5]) !== upper(L[1][lv6])) {
      L[1][lv6] = upper(L5[1][lv5]); mark(lv6, 1);
      out.push("LIST: leave setting = " + upper(L5[1][lv5]) + " (from v5)");
    }
    // write only the span of changed rows in each column (the time-limit note below the table is a merged cell)
    changed.forEach((rs: number[], j: number) => {
      const a: number = Math.min(...rs); const b: number = Math.max(...rs);
      L6.getRangeByIndexes(a, j, b - a + 1, 1).setValues(L.slice(a, b + 1).map((x: Row): Row => [clean(x[j])]));
      flush(L6);
    });
    // ReqTable X marks (v5: TEAM + one column per machine, right after the second TEAM header)
    const q5: number = h5.indexOf("TEAM", h5.indexOf("TEAM") + 1);
    const req: ExcelScript.Table = workbook.getTable("ReqTable");
    if (q5 >= 0 && req) {
      const rh: string[] = req.getHeaderRowRange().getValues()[0].map((x: Cell) => upper(x));
      const rb: ExcelScript.Range = req.getRangeBetweenHeaderAndTotal();
      const rv: Row[] = rb.getValues();
      const eq5: string[] = [];
      for (let j = q5 + 1; j < h5.length && h5[j] !== ""; j++) { eq5.push(h5[j]); }
      const ch: string[] = []; const full: string[] = [];
      L5.slice(1).forEach((x: Row) => {
        const team: string = String(x[q5]).trim();
        if (team === "" || upper(team) === "CROSSTRAIN") { return; }
        let r: number = rv.findIndex((y: Row) => upper(y[0]) === upper(team));
        if (r < 0) { r = rv.findIndex((y: Row) => y.every((z: Cell) => blank(z))); }
        if (r < 0) { full.push(team); return; }
        const next: Row = rh.map((h: string, j: number): Cell => {
          if (j === 0) { return r >= 0 && !blank(rv[r][0]) ? rv[r][0] : team; }
          const k: number = eq5.indexOf(h);
          return k < 0 ? rv[r][j] : (upper(x[q5 + 1 + k]) === "X" ? "X" : "");
        });
        if (next.some((y: Cell, j: number) => upper(y) !== upper(rv[r][j]))) { rv[r] = next; ch.push(team); }
      });
      if (ch.length > 0) { rb.setValues(rv); flush(L6); }
      out.push("ReqTable: " + (ch.length > 0 ? ch.length + " rows set to your v5 marks (" + short(ch) + ")" : "already matches v5"));
      if (full.length > 0) { warn.push("ReqTable: no empty row for " + short(full)); }
    }
  }

  // ---- Road Test Corrections List: your v5 lines that v6 does not have (End_Rider lines also go to Triple_Jack) ----
  if (R5.length > 0 && RT6) {
    const R: Row[] = RT6.getRange("A1:Z81").getValues();
    const h6: string[] = R[0].map((x: Cell) => upper(x));
    const tj: number = h6.indexOf("TRIPLE_JACK");
    const changed: Set<number> = new Set<number>();
    let added: number = 0;
    const unknown: string[] = [];
    const addLine = (j: number, s: string): void => {
      const col: string[] = R.slice(1, 80).map((x: Row) => upper(x[j]));
      if (col.indexOf(upper(s)) >= 0) { return; }
      const e: number = col.indexOf("");
      if (e < 0) { warn.push("Road Test Corrections List " + R[0][j] + ": full (row 80), not added: " + s); return; }
      R[e + 1][j] = s; changed.add(j); added++;
    };
    R5[0].forEach((hc: Cell, j: number) => {
      const h: string = upper(hc);
      if (j === 0 || h === "" || h.indexOf(" ") >= 0 && h.length > 30) { return; } // Category, notes column
      const k: number = h6.indexOf(h);
      if (k < 1) { unknown.push(String(hc)); return; }
      R5.slice(1, 80).forEach((x: Row) => {
        const s: string = j < x.length ? String(x[j]).trim() : "";
        if (s === "" || upper(s) === TIME_AF || upper(s) === OLD_TIME_MARK) { return; }
        addLine(k, s);
        if (h === "END_RIDER_PALLET_JACK" && tj > 0) { addLine(tj, s); }
      });
    });
    changed.forEach((j: number) => {
      RT6.getRangeByIndexes(1, j, 79, 1).setValues(R.slice(1, 80).map((x: Row): Row => [clean(x[j])]));
      flush(RT6);
    });
    out.push("Road Test Corrections List: " + added + " of your v5 lines added (time-limit auto fail left out)");
    if (unknown.length > 0) { warn.push("Road Test Corrections List: v5 columns not in v6 (not copied): " + short(unknown)); }
  }

  if (errorsDropped > 0) { out.push(errorsDropped + " error values (#N/A, #REF!, ...) in typed v5 cells were left blank"); }
  warn.forEach((w: string) => out.push("CHECK: " + w));
  out.push("Done. Check PIT TRACKER, CORRECTIONS LOG, INCIDENTS, ATTENDANCE and LIST, then delete the grey V5 tabs " +
    "(right-click > Delete). Running this again writes the same data (no duplicates).");
  return out;
}
```

## Part 2. The flow
Moving from v5: only the File in the Run script step changes (Part 0, step 8). For a brand-new flow:
1. make.powerautomate.com (work account) > Create > Scheduled cloud flow. Name: PIT Tracker - Stamp and Notify. Repeat every 15 Minute.
2. New step: Excel Online (Business) > Run script. Location: your SharePoint site or OneDrive for Business, File: the tracker, Script: StampAndNotify.
3. New step: Control > Apply to each. Select an output: dynamic content > result (from Run script).
4. Inside Apply to each: Microsoft Teams > Post message in a chat or channel. Post as: Flow bot. Message: dynamic content > Current item.
5. Save. Test > Manually > Test. Only one flow may run against the tracker.

## Part 3. Test after the move (use a test badge, then clear it)
1. PIT TRACKER test row: badge 99999, TEAM FULL CASE FL, HIRE TYPE New Hire, HIRE DATE = a week ago, COMP STATUS ACTIVE, PIT STATUS ON SCHEDULE. Run the flow: 2 road test 1 rows appear.
2. Time is not a fail: on the Center Rider row type CATEGORY Coaching, START 9:00 AM, END 9:27 AM, one issue. RESULT = Pass w/ Corrections, OVER TIME = OVER 2 min, RT1 BY MACHINE ends with "Time: 27 min (limit 25, over 2 min)".
3. ATTENDANCE: DATE = a weekday this week, BADGE 99999, STATUS TARDY, ARRIVAL TIME 7:15 AM: HOURS MISSED 1.25; PIT TRACKER HOURS MISSED 1.25, LAST ATTENDANCE "TARDY (date)". Change the time to 8:30 AM: COUNTED AS ABSENT, 8 hours, FLAG explains. The flow turns PIT STATUS IN PROGRESS (8 hours behind).
4. Pause: another row, STATUS OFF on a weekday: HOURS MISSED 0, HOURS PAUSED 8, PIT HOURS drops by 8.
5. Triple jack: second test row 99998, TEAM DRY LOADER, HIRE TYPE CROSSTRAIN, TRAINING FOR TRIPLE JACK: REQUIRED 1, MISSING TRIPLE JACK; the flow makes one Triple_Jack row (ISSUE list = end rider list).
6. TRAINER team: TEAM TRAINER with no TRAINING FOR shows "Pick TRAINING FOR" (teal row).
7. TTT: HIRE TYPE TRAIN THE TRAINER (orange cell): TTT CHECKLIST says "Add to TTT CHECKLIST". Add the badge on TTT CHECKLIST, TRACK PALLET JACK: "IN PROGRESS (0 of 17)". Type dates in all steps but 13: COMPLETE.
8. Clean up: clear the cells you typed (select, Delete) on PIT TRACKER, CORRECTIONS LOG, ATTENDANCE and TTT CHECKLIST, plus MOVED TO PIT / STATUS DATE. Do not delete table rows.

## Good to know
- ON LEAVE: still set PIT STATUS = ON LEAVE on PIT TRACKER as before (ON LEAVE tab). The ATTENDANCE rows are what pause the clock: log one ON LEAVE row per weekday they are out.
- WEEK and DAYS PIT are calendar counts and do not pause; PIT HOURS and TRAINED HOURS do.
- Capacity: 2,000 attendance rows and 200 TTT rows (plus the v5 limits). Add rows inside the tables (next empty row).
- Daylight time: OFFSET_HOURS -4 in March, -5 in November (top of StampAndNotify).
- If StampAndNotify stops with an error, nothing after that point ran. Fix what it says and run it again. Your v5 file is the backup: until you delete it, you can always start the move again from a fresh PIT_TRACKER_v6.xlsx.
- UpgradeToV6 is retired (12/24). Do not run it.
