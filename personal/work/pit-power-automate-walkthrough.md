# PIT Tracker: Power Automate walkthrough (12/10/2026)

One flow does all three jobs every 15 minutes:
1. Stamps MOVED TO PIT when a trainee's phase changes from Campus South to PIT.
2. Stamps STATUS DATE when COMP STATUS turns COMPLETED or TERMINATED (this drives the Completed/Terminated tabs).
3. Adds each new trainee's badge to the Corrections Log, then posts a Teams message for every newly completed trainee.

It only fills empty cells. It never overwrites, moves or deletes anything.

## Before you turn it on (one time)
- Upload PIT_TRACKER_v2.xlsx to your OneDrive and paste your trainees in.
- For trainees ALREADY completed or terminated: type their sign-off date into STATUS DATE. For trainees ALREADY at PIT: type the date they moved into MOVED TO PIT. Otherwise the first run stamps them all with today and announces every old completion in Teams.

## Part 1. Save the script in the workbook
1. Open the file in Excel (browser).
2. Automate tab > New Script.
3. Delete the sample code, paste the script below.
4. Rename it StampAndNotify (click the name at the top), then Save.
5. Click Run once to test. It should finish with no error (it fills nothing if nothing is pending).

```ts
interface Completed {
  badge: string; name: string; team: string; hireDate: string; signOffDate: string;
  beginningTrainer: string; endingTrainer: string; roadTest1: string; roadTest2: string;
  equipment: string; pitHours: string; pace: string;
}

function main(workbook: ExcelScript.Workbook): Completed[] {
  const OFFSET_HOURS = -5; // Eastern Standard Time. Change to -4 from mid-March to early November.
  const now = (Date.now() + OFFSET_HOURS * 3600000) / 86400000 + 25569;
  const t = workbook.getTable("PITTrackerTable");
  const heads = t.getHeaderRowRange().getValues()[0].map(h => String(h).trim().toUpperCase());
  const c = (n: string) => heads.indexOf(n);
  ["BADGE", "PIT PHASE", "COMP STATUS", "MOVED TO PIT", "STATUS DATE"].forEach(n => {
    if (c(n) < 0) { throw new Error("Missing column: " + n); }
  });
  const body = t.getRangeBetweenHeaderAndTotal();
  const v = body.getValues();
  const txt = (row: (string | number | boolean)[], n: string): string => {
    const i = c(n); return i < 0 ? "" : String(row[i]);
  };
  const dt = (row: (string | number | boolean)[], n: string): string => {
    const i = c(n); if (i < 0) { return ""; }
    const x = row[i];
    if (typeof x !== "number" || x === 0) { return String(x); }
    const d = new Date(Math.round((x - 25569) * 86400000));
    return (d.getUTCMonth() + 1) + "/" + d.getUTCDate() + "/" + d.getUTCFullYear();
  };
  const out: Completed[] = [];

  v.forEach((row, r) => {
    if (String(row[c("BADGE")]).trim() === "") { return; }
    const phase = String(row[c("PIT PHASE")]).trim().toUpperCase();
    if (phase !== "" && !phase.startsWith("CAMPUS") && row[c("MOVED TO PIT")] === "") {
      const cell = body.getCell(r, c("MOVED TO PIT"));
      cell.setValue(now); cell.setNumberFormat("m/d/yyyy h:mm AM/PM");
    }
    const comp = String(row[c("COMP STATUS")]).trim().toUpperCase();
    if ((comp === "COMPLETED" || comp === "TERMINATED") && row[c("STATUS DATE")] === "") {
      const cell = body.getCell(r, c("STATUS DATE"));
      cell.setValue(now); cell.setNumberFormat("m/d/yyyy h:mm AM/PM");
      if (comp === "COMPLETED") {
        out.push({
          badge: txt(row, "BADGE"), name: txt(row, "NAME"), team: txt(row, "TEAM"),
          hireDate: dt(row, "HIRE DATE"), signOffDate: dt(row, "SIGN OFF DATE"),
          beginningTrainer: txt(row, "BEGINNING TRAINER"), endingTrainer: txt(row, "ENDING TRAINER"),
          roadTest1: txt(row, "ROAD TEST"), roadTest2: txt(row, "ROAD TEST 2"),
          equipment: txt(row, "EQUIP PROGRESS"), pitHours: txt(row, "PIT HOURS"), pace: txt(row, "PACE")
        });
      }
    }
  });

  // New trainees: put their badge in the next empty Corrections Log row (never deletes or reorders)
  const cl = workbook.getTable("CorrectionsLog");
  if (cl) {
    const clBody = cl.getRangeBetweenHeaderAndTotal();
    const clVals = clBody.getValues();
    const have = new Set(clVals.map(x => String(x[0]).trim()).filter(s => s !== ""));
    let next = clVals.findIndex(x => String(x[0]).trim() === "");
    v.forEach(row => {
      const b = row[c("BADGE")];
      const key = String(b).trim();
      if (key === "" || have.has(key)) { return; }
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
  return out;
}
```

## Part 2. Build the flow
1. Go to make.powerautomate.com (sign in with your work account).
2. Create > Scheduled cloud flow.
   - Name: PIT Tracker - Stamp and Notify
   - Starting: today. Repeat every: 15 Minute. Create.
3. New step: search "Excel Online (Business)" > Run script.
   - Location: OneDrive for Business
   - Document Library: OneDrive
   - File: browse to PIT_TRACKER_v2.xlsx
   - Script: StampAndNotify
4. New step: Control > Condition.
   - Left box: Expression tab, type `length(outputs('Run_script')?['body/result'])` > OK
   - Middle: is greater than. Right: 0
5. In "If yes": Add an action > Control > Apply to each.
   - Select an output: dynamic content > result (from Run script).
6. Inside Apply to each: Add an action > Microsoft Teams > Post message in a chat or channel.
   - Post as: Flow bot
   - Post in: Channel (training team channel) or Group chat (pick the chat)
   - Team / Channel (or Group chat): pick yours
   - Message: type the template below. Each {field} is a dynamic content item under "Run script" (for example "name", "team"). Click in the message box, then pick it from the dynamic content list.

```
PIT SIGN-OFF COMPLETE
Trainee: {name} (Badge {badge})
Team: {team}
Hire date: {hireDate}  |  Signed off: {signOffDate}
Trainers: {beginningTrainer} (start), {endingTrainer} (end)
Road test 1: {roadTest1}  |  Road test 2: {roadTest2}
Equipment signed off: {equipment}
PIT hours (est.): {pitHours}  |  Pace: {pace}
```
7. Save. Then Test > Manually > Test, to watch one run.

## Part 3. Test it end to end
1. Add a test row: badge 99999, name TEST, any team, PIT PHASE "PIT - End Rider", COMP STATUS ACTIVE.
2. Run the flow (Test). MOVED TO PIT fills, and badge 99999 appears in the Corrections Log.
3. Set PIT STATUS and COMP STATUS to COMPLETED, add a sign-off date, run again. STATUS DATE fills, the row shows on the COMPLETED tab, and the Teams message posts.
4. Delete the test row from the tracker and the Corrections Log.

## Good to know
- Your existing sign-off automation may also post. Turn one off if the team gets two messages.
- Daylight time: change OFFSET_HOURS to -4 in March and back to -5 in November (one number at the top of the script).
- If someone types a trainee below the table, the flow won't see them. Always add inside the table.
- Power Automate allows about 1,600 script runs a day per user. Every 15 minutes is 96 a day.
- If the flow fails, open it > Run history > the failed run shows the step and the error. Screenshot it to me.
