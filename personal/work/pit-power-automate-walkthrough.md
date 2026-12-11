# PIT Tracker: Power Automate walkthrough (v3, updated 12/11/2026)

For PIT_TRACKER_v3.xlsx. One flow does everything every 15 minutes:
1. Stamps MOVED TO PIT when a trainee's phase changes from Campus South to PIT.
2. Stamps STATUS DATE when COMP STATUS turns COMPLETED or TERMINATED (this drives the Completed/Terminated tabs and stops WEEK, DAYS PIT and PIT HOURS).
3. Adds each new trainee's badge to the first empty Corrections Log row.
4. INCIDENTS: fills DATE (today), LOCATION (Campus South or Main) and EQUIPMENT from the trainee's PIT PHASE at that moment, if you left them blank. Incidents do NOT post to Teams.
5. Builds a ready-to-post Teams message for every newly completed trainee (once, when STATUS DATE is stamped).

It only fills empty cells. It never overwrites, moves or deletes anything.

## Before you turn it on (one time)
- Upload PIT_TRACKER_v3.xlsx to your team's SharePoint site (Documents > Upload > Files) or your OneDrive for work, open it in Excel in the browser, and paste your trainees in as values only. Use the 12/11 version (PIT STATUS includes ON SCHEDULE and NOT APPLICABLE). The flow does not read PIT STATUS, so those options need no flow changes.
- For trainees ALREADY completed or terminated: type their sign-off date into STATUS DATE. For trainees ALREADY at PIT: type the date they moved into MOVED TO PIT. Otherwise the first run stamps them all with today and announces every old completion in Teams.

## Part 1. Save the script in the workbook
1. Open the file in Excel (browser).
2. Automate tab > New Script.
3. Delete the sample code, paste the script below.
4. Rename it StampAndNotify (click the name at the top), then Save.
5. Click Run once to test. It should finish with no error.

```ts
function main(workbook: ExcelScript.Workbook): string[] {
  const OFFSET_HOURS: number = -5; // Eastern Standard Time. Change to -4 from mid-March to early November.
  const BR: string = "<br>"; // line break in Teams. If Teams shows "<br>" as text, change to "\n".
  const now: number = (Date.now() + OFFSET_HOURS * 3600000) / 86400000 + 25569;
  const today: number = Math.floor(now);
  const messages: string[] = [];
  type Row = (string | number | boolean)[];

  const upper = (x: string | number | boolean): string => String(x).trim().toUpperCase();
  const fmtDate = (x: string | number | boolean): string => {
    if (typeof x !== "number" || x === 0) { return String(x); }
    const d: Date = new Date(Math.round((x - 25569) * 86400000));
    return (d.getUTCMonth() + 1) + "/" + d.getUTCDate() + "/" + d.getUTCFullYear();
  };
  const equipFromPhase = (p: string): string => {
    const map: string[][] = [["END RIDER", "END RIDER"], ["CENTER RIDER", "CENTER RIDER"], ["FORKLIFT", "FORKLIFT"],
      ["DOCK TRUCK", "DOCK TRUCK"], ["REACH", "REACH TRUCK"], ["CHERRY", "CHERRY PICKER"],
      ["SIT DOWN", "SIT DOWN LIFT"], ["SELECTION", "END RIDER"]];
    for (const m of map) { if (p.indexOf(m[0]) >= 0) { return m[1]; } }
    return "";
  };

  // ---- PIT TRACKER ----
  const t: ExcelScript.Table = workbook.getTable("PITTrackerTable");
  if (!t) { throw new Error("Table PITTrackerTable not found"); }
  const heads: string[] = t.getHeaderRowRange().getValues()[0].map((h: string | number | boolean) => upper(h));
  const c = (n: string): number => heads.indexOf(n);
  ["BADGE", "PIT PHASE", "COMP STATUS", "MOVED TO PIT", "STATUS DATE"].forEach((n: string) => {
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
    const phase: string = upper(row[c("PIT PHASE")]);
    if (phase !== "" && !phase.startsWith("CAMPUS") && row[c("MOVED TO PIT")] === "") {
      const cell: ExcelScript.Range = body.getCell(r, c("MOVED TO PIT"));
      cell.setValue(now); cell.setNumberFormat("m/d/yyyy h:mm AM/PM");
    }
    const comp: string = upper(row[c("COMP STATUS")]);
    if ((comp === "COMPLETED" || comp === "TERMINATED") && row[c("STATUS DATE")] === "") {
      const cell: ExcelScript.Range = body.getCell(r, c("STATUS DATE"));
      cell.setValue(now); cell.setNumberFormat("m/d/yyyy h:mm AM/PM");
      if (comp === "COMPLETED") {
        messages.push([
          "PIT SIGN-OFF COMPLETE",
          "Trainee: " + txt(row, "NAME") + " (Badge " + badge + ")",
          "Team: " + txt(row, "TEAM"),
          "Hire date: " + dt(row, "HIRE DATE") + "  |  Signed off: " + dt(row, "SIGN OFF DATE"),
          "Trainers: " + txt(row, "BEGINNING TRAINER") + " (start), " + txt(row, "ENDING TRAINER") + " (end)",
          "Road test 1: " + txt(row, "ROAD TEST") + "  |  Road test 2: " + txt(row, "ROAD TEST 2"),
          "Equipment signed off: " + txt(row, "EQUIP PROGRESS"),
          "PIT hours (est.): " + txt(row, "PIT HOURS") + "  |  Pace: " + txt(row, "PACE"),
          "Incidents: " + txt(row, "INCIDENTS") + "  |  Impacts: " + txt(row, "IMPACTS") +
            "  |  Near misses: " + txt(row, "NEAR MISSES") + "  |  Checklist fails: " + txt(row, "CHECKLIST FAILS")
        ].join(BR));
      }
    }
  });

  // ---- CORRECTIONS LOG: new badges go in the first empty row ----
  const cl: ExcelScript.Table = workbook.getTable("CorrectionsLog");
  if (cl) {
    const clBody: ExcelScript.Range = cl.getRangeBetweenHeaderAndTotal();
    const clVals: Row[] = clBody.getValues();
    const have: Set<string> = new Set<string>(clVals.map((x: Row) => String(x[0]).trim()).filter((s: string) => s !== ""));
    let next: number = clVals.findIndex((x: Row) => String(x[0]).trim() === "");
    byBadge.forEach((r: number, key: string) => {
      if (have.has(key)) { return; }
      const b: string | number | boolean = v[r][c("BADGE")];
      if (next >= 0 && next < clVals.length) {
        clBody.getCell(next, 0).setValue(b);
        next++;
        while (next < clVals.length && String(clVals[next][0]).trim() !== "") { next++; }
      } else {
        cl.addRow();
        cl.getRangeBetweenHeaderAndTotal().getLastRow().getCell(0, 0).setValue(b);
      }
      have.add(key);
    });
  }

  // ---- INCIDENTS ----
  const inc: ExcelScript.Table = workbook.getTable("IncidentsLog");
  if (inc) {
    const ih: string[] = inc.getHeaderRowRange().getValues()[0].map((h: string | number | boolean) => upper(h));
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

## Part 2. Build the flow (3 steps)
1. Go to make.powerautomate.com (sign in with your work account).
2. Create > Scheduled cloud flow.
   - Name: PIT Tracker - Stamp and Notify
   - Starting: today. Repeat every: 15 Minute. Create.
3. New step: Excel Online (Business) > Run script.
   - Location: the SharePoint site where you uploaded it (or OneDrive for Business if you kept it there)
   - Document Library: Documents (SharePoint) or OneDrive
   - File: browse to PIT_TRACKER_v3.xlsx
   - Script: StampAndNotify
4. New step: Control > Apply to each.
   - Select an output: dynamic content > result (from Run script).
5. Inside Apply to each: Add an action > Microsoft Teams > Post message in a chat or channel.
   - Post as: Flow bot
   - Post in: Channel (training team channel) or Group chat (pick the chat)
   - Message: dynamic content > Current item (under Apply to each). Nothing else; the script writes the whole sign-off message.
6. Save. Then Test > Manually > Test, to watch one run. When nothing is new, Apply to each simply runs zero times.

## Part 3. Test it end to end
1. PIT TRACKER: add a test row: badge 99999, name TEST, any team, PIT PHASE "PIT - End Rider", BEGINNING TRAINER and ENDING TRAINER filled, COMP STATUS ACTIVE.
2. Run the flow (Test). MOVED TO PIT fills, and badge 99999 appears in the first empty CORRECTIONS LOG row.
3. INCIDENTS: in the first empty row pick BADGE 99999 and TYPE Near Miss. Leave DATE, LOCATION, EQUIPMENT blank. Run the flow: DATE = today, LOCATION = Main, EQUIPMENT = END RIDER (no Teams message for incidents). CHARGED TO shows both trainers, RETENTION shows Keep.
4. PIT TRACKER: set PIT STATUS and COMP STATUS to COMPLETED, add a sign-off date, run again. STATUS DATE fills, the row shows on the COMPLETED tab, and the sign-off message posts (with the incident counts line).
5. Clean up: clear the test row's cells (select the typed cells, press Delete). Do not delete table rows; the formula columns must stay. Clear on PIT TRACKER: BADGE through ENDING TRAINER, MOVED TO PIT, STATUS DATE. On CORRECTIONS LOG: the BADGE cell. On INCIDENTS: DATE, BADGE, TYPE, LOCATION, EQUIPMENT.

## Good to know
- Your existing sign-off automation may also post. Turn one off if the team gets two messages.
- Daylight time: change OFFSET_HOURS to -4 in March and back to -5 in November (one number at the top of the script).
- Always add trainees and incidents inside the tables (the next empty row). Capacity: 1,000 trainees (PIT TRACKER, CORRECTIONS LOG) and 2,000 incidents (INCIDENTS).
- 5-year reset (once a year): on INCIDENTS, filter RETENTION = "Past 5 yrs - OK to clear", copy those rows to an archive file if you want them, then clear their typed cells (select, Delete). Do not delete rows. Nothing is deleted automatically. Dashboard and Trainer Analytics incident counts already cover only the last 5 years.
- Power Automate allows about 1,600 script runs a day per user. Every 15 minutes is 96 a day.
- If the flow fails, open it > Run history > the failed run shows the step and the error. Screenshot it to me.
