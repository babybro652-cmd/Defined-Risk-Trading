# PIT Tracker: Power Automate walkthrough (v5, 12/18/2026)

For PIT_TRACKER_v5.xlsx. Same setup as v3: one scheduled flow, every 15 minutes, one script (StampAndNotify), one Teams step. A training day is 8 hours (shift 6:00 AM to 2:30 PM, 30-minute lunch). The forklift is the reach truck at this site: FORKLIFT (REACH TRUCK), one machine.

## What changed in v5
- Road tests are scored PER MACHINE. Each Corrections Log row (one machine on one road test) has its own RESULT. 3 corrections are allowed per machine, and corrections on different machines never add together. A fail on one machine does not fail the others.
- New PIT TRACKER columns: RT1 SCHEDULED, RT2 SCHEDULED (you type them), RT1 BY MACHINE, RT2 BY MACHINE, RETEST OK FROM, ROAD TEST OVERALL (formulas). ROAD TEST / ROAD TEST 2 now read Pass, Pass w/ Corrections, or "Fail: " plus the failed machines.
- New Corrections Log columns: RESULT, RETEST, TEST DATE (formulas) and FAIL POSTED (the flow fills it).
- Freezer road test lists: FZ_Pallet_Jack and FZ_Forklift. The flow uses them for FZ teams.
- COMP STATUS JOB CHANGED (works like TERMINATED). CROSSTRAIN moved from TEAM to HIRE TYPE.
- Three Teams messages instead of one: road test scheduled, road test fail, and a shorter sign-off message.
- Your live data is in v3 (v4 was never used), so v5 imports straight from v3. Also new since v3 (from v4): MIDDLE TRAINER, TRAINING FOR, HOURS MISSED / HOURS MADE UP, NOTES, the TRAINER AUDIT tab, and FORKLIFT (REACH TRUCK) as one machine.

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

## Moving from v3 (one time, before the v5 flow runs)
Your live data is in PIT_TRACKER_v3.xlsx. v4 was never used, so v5 imports straight from v3.
Order matters: import first, flow second. If the v5 flow runs first, it makes new road test 1 rows and the import then skips those badges' old v3 road tests.
1. Turn off the v3 flow (PIT Tracker - Stamp and Notify).
2. Upload PIT_TRACKER_v5.xlsx next to v3 and open it in Excel (browser).
3. For each v3 tab: click the corner box above row 1 (select all), Ctrl+C. In v5, click A1 of the matching grey tab, Ctrl+Shift+V (values only):
   - PIT TRACKER > V3 TRACKER
   - CORRECTIONS LOG > V3 LOG
   - INCIDENTS > V3 INCIDENTS
   - LIST > V3 LIST
   - Road Test Corrections List > V3 RT LIST

   The other v3 tabs (DAILY SUMMARY, DASHBOARD, TRAINER ANALYTICS, COMPLETED, TERMINATED, ON LEAVE, SETUP) are formulas or text: nothing to copy. v3 has no TRAINER AUDIT tab.
4. v5: Automate tab > New Script, paste ImportFromV3 (Part 1b), name it ImportFromV3, Save, Run. It returns a short summary. Running it again does not duplicate anything.
5. Check the summary. Badges listed under CROSSTRAIN had TEAM = CROSSTRAIN in v3: they now have HIRE TYPE = CROSSTRAIN and a blank TEAM, with the old hire type in NOTES. Pick their real TEAM and TRAINING FOR. Badges listed under "no PIT TYPE": pick the machine on that Corrections Log row.
6. v3 had no MIDDLE TRAINER, HOURS MISSED or HOURS MADE UP: fill them where needed. Check PIT TRACKER, CORRECTIONS LOG, INCIDENTS and LIST. Then clear the five V3 tabs (select all, Delete).
7. Point the flow at v5 (Part 2) and turn it on.

What the import does:
- Trainees: every typed v3 column plus MOVED TO PIT and STATUS DATE, matched by column name. Badges already in v5 are skipped. SO FORKLIFT and SO REACH TRUCK become SO FORKLIFT (REACH TRUCK) (the later date when both are filled). MIDDLE TRAINER stays blank. A blank MOVED TO PIT gets HIRE DATE + 1 day (once that day has arrived; the flow fills later ones).
- Corrections Log: v3 kept one row per badge, with RT1 and RT2 for all machines together. Each v3 road test with a CATEGORY or an issue becomes one v5 row (ROAD TEST # 1 or 2) on the machine v3 named in its PIT TYPE (Forklift and Reach_Truck become Forklift_Reach_Truck), or on the first required machine when v3 left PIT TYPE blank. NOTES says "imported from v3 (overall result)". The corrections stay on that one row: they are not split or made up for other machines, so for teams with two or more machines the other machines show under "Not tested" in ROAD TEST OVERALL. To score them, add a row (BADGE, ROAD TEST #, PIT TYPE) and fill it.
- Rows that had already failed in v3 (any auto fail, or 4 issues) get FAIL POSTED = "Imported from v3", so old fails do not post to Teams. A v3 road test is skipped if v5 already has a row with the same badge and road test number. v3 rows with only a badge (or only a PIT TYPE) are not copied: the flow makes those trainees' per-machine rows.
- Incidents: copied only into an empty v5 INCIDENTS tab. FORKLIFT or REACH TRUCK equipment becomes FORKLIFT (REACH TRUCK). CHARGED TO works as in v3 (Campus South = beginning trainer, Main = ending trainer while MIDDLE TRAINER is blank).
- LIST: trainer names (only while v5 still shows TRAINER 1..13 / BACKUP), PIT phases and teams you added (CROSSTRAIN is dropped), and each v3 ReqTable row's X marks (FORKLIFT or REACH TRUCK = FORKLIFT (REACH TRUCK)). Teams v5 does not have get a new row. Teams and single-machine rows that only v5 has stay as they are.
- Road Test Corrections List: v3 lines that v5 does not already have are added under the same machine (Forklift and Reach_Truck under Forklift_Reach_Truck; Safety and Coaching under theirs), in the empty cells up to row 80.
- Old completed trainees already have a STATUS DATE from the v3 flow, so no sign-off messages repeat. v3 has no scheduled dates, so no scheduled messages post.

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

### Part 1b. ImportFromV3 (run once by hand when moving from v3; not part of the flow)
Same steps as above (New Script, paste, name it ImportFromV3, Save), then Run. Paste the five v3 tabs into the V3 tabs first (values only, at A1, headers included).

```ts
function main(workbook: ExcelScript.Workbook): string[] {
  type Cell = string | number | boolean;
  type Row = Cell[];
  const OFFSET_HOURS: number = -5; // Eastern Standard Time (same as StampAndNotify)
  const today: number = Math.floor((Date.now() + OFFSET_HOURS * 3600000) / 86400000 + 25569);
  const out: string[] = [];
  const upper = (x: Cell): string => String(x).trim().toUpperCase();
  const blank = (x: Cell): boolean => String(x).trim() === "";
  // A date cell as an Excel day number (0 when it is not a date)
  const serial = (x: Cell): number => {
    if (typeof x === "number") { return x; }
    const s: string = String(x).trim();
    if (s === "") { return 0; }
    const d: number = Date.parse(s);
    return isNaN(d) ? 0 : Math.round(d / 86400000 + 25569);
  };

  // Reads a V3 tab pasted at A1. Returns the header row first (found in the first 10 rows), or [] if nothing was pasted.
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

  // v3 had separate FORKLIFT and REACH TRUCK; v5 has one machine (the forklift is the reach truck here).
  const V3_PIT: Map<string, string> = new Map<string, string>([
    ["END_RIDER_PALLET_JACK", "End_Rider_Pallet_Jack"], ["CENTER_RIDER_PALLET_JACK", "Center_Rider_Pallet_Jack"],
    ["FORKLIFT", "Forklift_Reach_Truck"], ["REACH_TRUCK", "Forklift_Reach_Truck"], ["DOCK_TRUCK", "Dock_Truck"],
    ["SIT_DOWN_LIFT", "Sit_Down_Lift"], ["CHERRY_PICKER", "Cherry_Picker"]]);
  const pitType = (x: Cell): string => {
    const u: string = upper(x).replace(/ +/g, "_");
    return V3_PIT.has(u) ? V3_PIT.get(u) as string : String(x).trim();
  };
  // ReqTable header -> PIT TYPE, same as StampAndNotify (FZ teams use the freezer forms)
  const PIT_TYPE: Map<string, string> = new Map<string, string>([
    ["END RIDER", "End_Rider_Pallet_Jack"], ["CENTER RIDER", "Center_Rider_Pallet_Jack"],
    ["FORKLIFT (REACH TRUCK)", "Forklift_Reach_Truck"], ["DOCK TRUCK", "Dock_Truck"], ["CHERRY PICKER", "Cherry_Picker"],
    ["SIT DOWN LIFT", "Sit_Down_Lift"]]);
  const FZ_TYPE: Map<string, string> = new Map<string, string>([
    ["END RIDER", "FZ_Pallet_Jack"], ["FORKLIFT (REACH TRUCK)", "FZ_Forklift"]]);
  const FLRT: string = "FORKLIFT (REACH TRUCK)";

  // ---- LIST first (trainer names, added phases / teams, ReqTable X marks), so the rest uses your ReqTable ----
  const v3list: Row[] = readSheet("V3 LIST", "PIT PHASE");
  const L: ExcelScript.Worksheet = workbook.getWorksheet("LIST");
  const req: ExcelScript.Table = workbook.getTable("ReqTable");
  const rh: string[] = tableHeads(req);
  const rb: ExcelScript.Range = req.getRangeBetweenHeaderAndTotal();
  const rv: Row[] = rb.getValues();
  if (v3list.length > 0 && L) {
    const col3 = (j: number, n: number): string[] => v3list.slice(1, n + 1)
      .map((x: Row) => j < x.length ? String(x[j]).trim() : "");
    // trainers (B2:B30), only while v5 still has the template names
    const tr5: Row[] = L.getRange("B2:B30").getValues();
    const isTemplate: boolean = tr5.every((x: Row) => blank(x[0]) || /^(TRAINER \d+|BACKUP)$/.test(upper(x[0])));
    const tr3: string[] = col3(1, 29);
    if (isTemplate && tr3.some((s: string) => s !== "")) {
      const block: Row[] = [];
      for (let i = 0; i < 29; i++) { block.push([i < tr3.length ? tr3[i] : ""]); }
      L.getRange("B2:B30").setValues(block);
      out.push("LIST: trainer names copied");
    }
    // added PIT PHASE (A) and TEAM (C) entries; CROSSTRAIN is a HIRE TYPE now
    const appendMissing = (addr: string, j: number, label: string): void => {
      const rg: ExcelScript.Range = L.getRange(addr);
      const cur: Row[] = rg.getValues();
      const now5: string[] = cur.map((x: Row) => upper(x[0]));
      let added: number = 0;
      col3(j, 60).forEach((s: string) => {
        if (s === "" || upper(s) === "CROSSTRAIN" || now5.indexOf(upper(s)) >= 0) { return; }
        const e: number = now5.indexOf("");
        if (e < 0) { out.push("LIST " + label + ": no room for " + s); return; }
        rg.getCell(e, 0).setValue(s); now5[e] = upper(s); added++;
      });
      if (added > 0) { out.push("LIST " + label + ": " + added + " added"); }
    };
    appendMissing("A2:A40", 0, "PIT PHASE");
    appendMissing("C2:C41", 2, "TEAM");
    // ReqTable (v3 LIST Q:X: TEAM, END RIDER, CENTER RIDER, FORKLIFT, DOCK TRUCK, REACH TRUCK, CHERRY PICKER, SIT DOWN LIFT)
    const h3: string[] = v3list[0].map((x: Cell) => upper(x));
    const q3: number = 16; // column Q
    if (h3[q3] !== "TEAM") {
      out.push("ReqTable: not copied (v3 LIST column Q is not TEAM)");
    } else {
      const at = (h: string): number => { const k: number = h3.indexOf(h, q3 + 1); return k > q3 && k <= q3 + 7 ? k : -1; };
      const changed: string[] = [];
      v3list.slice(1).forEach((row: Row) => {
        const team: string = q3 < row.length ? upper(row[q3]) : "";
        if (team === "" || team === "CROSSTRAIN") { return; }
        const x = (h: string): boolean => { const k: number = at(h); return k >= 0 && k < row.length && upper(row[k]) === "X"; };
        let r: number = rv.findIndex((y: Row) => upper(y[0]) === team);
        if (r < 0) { r = rv.findIndex((y: Row) => blank(y[0])); }
        if (r < 0) { out.push("ReqTable: no room for " + team); return; }
        const next: Row = rh.map((h: string, j: number): Cell => {
          if (j === 0) { return String(row[q3]).trim(); }
          if (h === FLRT) { return x("FORKLIFT") || x("REACH TRUCK") ? "X" : ""; }
          return at(h) >= 0 ? (x(h) ? "X" : "") : rv[r][j];
        });
        if (next.some((y: Cell, j: number) => upper(y) !== upper(rv[r][j]))) {
          rb.getRow(r).setValues([next]);
          rv[r] = next;
          changed.push(team);
        }
      });
      out.push("ReqTable: " + (changed.length > 0 ? changed.length + " rows changed to match v3 (" + changed.join(", ") + ")" :
        "already matches v3"));
    }
  }
  // Required machines (PIT TYPEs) for a team or TRAINING FOR, the same way StampAndNotify finds them
  const machinesFor = (key: string, fz: boolean): string[] => {
    const res: string[] = [];
    if (key === "") { return res; }
    const row: Row | undefined = rv.find((x: Row) => upper(x[rh.indexOf("TEAM")]) === key);
    if (row === undefined) { return res; }
    rh.forEach((h: string, j: number) => {
      const p: string | undefined = fz && FZ_TYPE.has(h) ? FZ_TYPE.get(h) : PIT_TYPE.get(h);
      if (p !== undefined && upper(row[j]) === "X") { res.push(p); }
    });
    return res;
  };

  // ---- PIT TRACKER ----
  // Typed columns plus the two the flow fills. MIDDLE TRAINER is not in v3: it stays blank.
  const TRACKER_INPUTS: string[] = ["BADGE", "NAME", "TEAM", "TRAINING FOR", "SCH", "HIRE TYPE", "PIT PHASE", "PIT STATUS",
    "HIRE DATE", "BEGINNING TRAINER", "COMP STATUS", "RT1 DATE", "RT2 DATE", "SIGN OFF DATE", "ENDING TRAINER",
    "MOVED TO PIT", "STATUS DATE", "HOURS MISSED", "HOURS MADE UP", "SO END RIDER", "SO CENTER RIDER", "SO DOCK TRUCK",
    "SO CHERRY PICKER", "SO SIT DOWN LIFT", "NOTES"];
  const SO_MERGED: string = "SO FORKLIFT (REACH TRUCK)";
  const mergeSO = (a: Cell, b: Cell): Cell => {
    if (typeof a === "number" && typeof b === "number") { return Math.max(a, b); }
    return blank(a) ? b : a;
  };
  const t: ExcelScript.Table = workbook.getTable("PITTrackerTable");
  const tHeads: string[] = tableHeads(t);
  const teamOf: Map<string, string> = new Map<string, string>(); // badge -> requirement key ("FZ|" prefix = freezer)
  const keyFor = (team: string, tf: string, hire: string): string => {
    const key: string = tf !== "" ? tf : (hire === "CROSSTRAIN" ? "" : team);
    return (key.startsWith("FZ") || team.startsWith("FZ") ? "FZ|" : "|") + key;
  };
  const have: Set<string> = new Set<string>();
  t.getRangeBetweenHeaderAndTotal().getValues().forEach((x: Row) => {
    const b: string = String(x[tHeads.indexOf("BADGE")]).trim();
    if (b === "") { return; }
    have.add(b);
    teamOf.set(b, keyFor(upper(x[tHeads.indexOf("TEAM")]), upper(x[tHeads.indexOf("TRAINING FOR")]),
      upper(x[tHeads.indexOf("HIRE TYPE")])));
  });
  const v3t: Row[] = readSheet("V3 TRACKER", "BADGE");
  const tRecs: Map<string, Cell>[] = [];
  const cross: string[] = [];
  let moved: number = 0;
  if (v3t.length > 0) {
    const h3: string[] = v3t[0].map((h: Cell) => upper(h));
    v3t.slice(1).forEach((row: Row) => {
      const b: string = String(row[0]).trim();
      if (b === "" || have.has(b)) { return; }
      const rec: Map<string, Cell> = new Map<string, Cell>();
      const get = (h: string): Cell => rec.has(h) ? rec.get(h) as Cell : "";
      TRACKER_INPUTS.forEach((h: string) => { const i: number = h3.indexOf(h); if (i >= 0) { rec.set(h, row[i]); } });
      const fl: number = h3.indexOf("SO FORKLIFT");
      const rt: number = h3.indexOf("SO REACH TRUCK");
      const so: Cell = mergeSO(fl >= 0 ? row[fl] : "", rt >= 0 ? row[rt] : "");
      if (!blank(so)) { rec.set(SO_MERGED, so); }
      // MOVED TO PIT = HIRE DATE + 1 day when blank (once that day has arrived; the flow does later ones)
      const hire: number = serial(get("HIRE DATE"));
      if (blank(get("MOVED TO PIT")) && hire > 0 && Math.floor(hire) + 1 <= today) {
        rec.set("MOVED TO PIT", Math.floor(hire) + 1); moved++;
      }
      // v5: CROSSTRAIN is a HIRE TYPE, not a TEAM
      if (upper(get("TEAM")) === "CROSSTRAIN") {
        const oldHire: string = String(get("HIRE TYPE")).trim();
        const notes: string = String(get("NOTES")).trim();
        rec.set("HIRE TYPE", "CROSSTRAIN");
        rec.set("TEAM", "");
        rec.set("NOTES", (notes !== "" ? notes + " | " : "") + "v3 TEAM was CROSSTRAIN" +
          (oldHire !== "" ? ", HIRE TYPE was " + oldHire : "") + ". Pick the real TEAM and TRAINING FOR.");
        cross.push(b);
      }
      teamOf.set(b, keyFor(upper(get("TEAM")), upper(get("TRAINING FOR")), upper(get("HIRE TYPE"))));
      tRecs.push(rec);
      have.add(b);
    });
  }
  out.push("PIT TRACKER: " + writeRows("PITTrackerTable", "BADGE", tRecs) + " trainees copied (" + moved +
    " MOVED TO PIT filled from HIRE DATE + 1)");
  if (cross.length > 0) {
    out.push("CROSSTRAIN moved to HIRE TYPE for badges " + cross.join(", ") + ". Pick their TEAM and TRAINING FOR.");
  }

  // ---- CORRECTIONS LOG: v3 had one row per badge with RT1 / RT2 groups for ALL machines together ----
  // Each v3 road test with something recorded becomes ONE v5 row on the machine v3 named (its PIT TYPE), or the
  // first required machine when v3 left PIT TYPE blank. Corrections are never split or invented per machine.
  const cl: ExcelScript.Table = workbook.getTable("CorrectionsLog");
  const lh: string[] = tableHeads(cl);
  const logHave: Set<string> = new Set<string>(cl.getRangeBetweenHeaderAndTotal().getValues()
    .filter((x: Row) => !blank(x[lh.indexOf("BADGE")]))
    .map((x: Row) => String(x[lh.indexOf("BADGE")]).trim() + "|" + String(x[lh.indexOf("ROAD TEST #")]).trim()));
  const v3l: Row[] = readSheet("V3 LOG", "BADGE");
  const lRecs: Map<string, Cell>[] = [];
  const noPit: string[] = [];
  let skipped: number = 0;
  let stamped: number = 0;
  if (v3l.length > 0) {
    const h3: string[] = v3l[0].map((h: Cell) => upper(h));
    v3l.slice(1).forEach((row: Row) => {
      const b: string = String(row[0]).trim();
      if (b === "") { return; }
      let pit1: string = "";
      [1, 2].forEach((n: number) => {
        const get = (h: string): Cell => { const i: number = h3.indexOf("RT" + n + " " + h); return i < 0 ? "" : row[i]; };
        const issues: Cell[] = [get("ISSUE 1"), get("ISSUE 2"), get("ISSUE 3"), get("ISSUE 4")];
        // nothing recorded (a PIT TYPE alone is not a result): the v5 flow makes the per-machine rows instead
        if (blank(get("CATEGORY")) && issues.every((x: Cell) => blank(x))) { return; }
        if (logHave.has(b + "|" + n)) { skipped++; return; }
        let pit: string = pitType(get("PIT TYPE"));
        let note: string = "imported from v3 (overall result)";
        if (pit !== "" && pit.toUpperCase() !== upper(get("PIT TYPE"))) { note += ", v3 PIT TYPE " + String(get("PIT TYPE")).trim(); }
        if (pit === "") {
          const k: string = teamOf.has(b) ? teamOf.get(b) as string : "|";
          const m: string[] = n === 2 && pit1 !== "" ? [pit1] : machinesFor(k.slice(k.indexOf("|") + 1), k.startsWith("FZ|"));
          if (m.length > 0) { pit = m[0]; note += ", v3 had no PIT TYPE: put on the first required machine"; } else {
            noPit.push(b + " RT" + n);
          }
        }
        if (n === 1) { pit1 = pit; }
        const rec: Map<string, Cell> = new Map<string, Cell>();
        rec.set("BADGE", row[0]); rec.set("ROAD TEST #", n); rec.set("PIT TYPE", pit); rec.set("CATEGORY", get("CATEGORY"));
        issues.forEach((x: Cell, i: number) => rec.set("ISSUE " + (i + 1), x));
        rec.set("NOTES", note);
        // already failed in v3 (any auto fail, or 4 corrections): mark it so the v5 flow does not post an old fail to Teams
        const count: number = issues.filter((x: Cell) => !blank(x)).length;
        if (count >= 4 || issues.some((x: Cell) => upper(x).indexOf("AUTO FAIL") >= 0)) {
          rec.set("FAIL POSTED", "Imported from v3"); stamped++;
        }
        lRecs.push(rec);
        logHave.add(b + "|" + n);
      });
    });
  }
  out.push("CORRECTIONS LOG: " + writeRows("CorrectionsLog", "BADGE", lRecs) + " road tests copied (" + stamped +
    " old fails marked, " + skipped + " skipped as already in v5)");
  if (noPit.length > 0) {
    out.push("CORRECTIONS LOG: no PIT TYPE for " + noPit.join(", ") + ". Pick the machine on those rows.");
  }

  // ---- INCIDENTS (only into an empty INCIDENTS tab) ----
  const INC_INPUTS: string[] = ["DATE", "BADGE", "TYPE", "LOCATION", "EQUIPMENT", "PAPERWORK DONE", "TRAINEE STATEMENT",
    "TRAINER STATEMENT", "TRAINEE: TAUGHT CHECKLIST CORRECTLY?", "TRAINER: TAUGHT CHECKLIST CORRECTLY?", "ACTION TAKEN", "NOTES"];
  const inc: ExcelScript.Table = workbook.getTable("IncidentsLog");
  const ih: string[] = tableHeads(inc);
  const incUsed: boolean = inc.getRangeBetweenHeaderAndTotal().getValues().some((x: Row) => !blank(x[ih.indexOf("BADGE")]));
  const v3i: Row[] = readSheet("V3 INCIDENTS", "INC ID");
  const iRecs: Map<string, Cell>[] = [];
  if (v3i.length > 0 && incUsed) {
    out.push("INCIDENTS: skipped (the v5 INCIDENTS tab already has rows)");
  } else if (v3i.length > 0) {
    const h3: string[] = v3i[0].map((h: Cell) => upper(h));
    v3i.slice(1).forEach((row: Row) => {
      if (blank(row[h3.indexOf("BADGE")])) { return; }
      const rec: Map<string, Cell> = new Map<string, Cell>();
      INC_INPUTS.forEach((h: string) => { const i: number = h3.indexOf(h); if (i >= 0) { rec.set(h, row[i]); } });
      if (rec.has("EQUIPMENT")) {
        const e: string = upper(rec.get("EQUIPMENT") as Cell);
        if (e === "FORKLIFT" || e === "REACH TRUCK") { rec.set("EQUIPMENT", FLRT); }
      }
      iRecs.push(rec);
    });
  }
  out.push("INCIDENTS: " + writeRows("IncidentsLog", "BADGE", iRecs) + " incidents copied");

  // ---- Road Test Corrections List: your v3 lines go under the same machine in v5 (Forklift and Reach_Truck together) ----
  const v3rt: Row[] = readSheet("V3 RT LIST", "CATEGORY");
  const R: ExcelScript.Worksheet = workbook.getWorksheet("Road Test Corrections List");
  if (v3rt.length > 0 && R) {
    const area: ExcelScript.Range = R.getRange("A1:K80");
    const cur: Row[] = area.getValues();
    const h5: string[] = cur[0].map((x: Cell) => upper(x));
    const h3: string[] = v3rt[0].map((x: Cell) => upper(pitType(x)));
    let added: number = 0;
    h3.forEach((h: string, j: number) => {
      const k: number = h5.indexOf(h);
      if (j < 1 || k < 1 || h === "") { return; }
      const have5: string[] = cur.slice(1).map((x: Row) => upper(x[k]));
      v3rt.slice(1, 80).forEach((row: Row) => {
        const s: string = j < row.length ? String(row[j]).trim() : "";
        if (s === "" || have5.indexOf(upper(s)) >= 0) { return; }
        const e: number = have5.indexOf("");
        if (e < 0) { out.push("Road Test Corrections List " + h + ": full, not added: " + s); return; }
        area.getCell(e + 1, k).setValue(s); have5[e] = upper(s); cur[e + 1][k] = s; added++;
      });
    });
    out.push("Road Test Corrections List: " + added + " of your v3 lines added");
  }
  return out;
}
```

## Part 2. The flow
Shortest way: open the v3 flow (PIT Tracker - Stamp and Notify), change the File in the Run script step to PIT_TRACKER_v5.xlsx (Script: StampAndNotify, the v5 one from Part 1a), and rename it PIT Tracker v5 - Stamp and Notify. The other steps stay the same, because the script returns every message (scheduled, fail, sign-off) and Apply to each posts each one.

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

Only one flow may run against the tracker. Turn the v3 flow off (or repoint it as above).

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
- Only one flow should run against the tracker. Turn off the v3 flow when you switch, or both will post messages.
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
