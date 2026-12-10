# PIT Tracker build guide (12/10/2026)

No trainee data in this file. Formulas use the header names I read from the screenshots. If a header is spelled differently in the file, match it exactly. Make a backup copy (File > Save a Copy, inside SharePoint) before starting.

## Step 1. PIT TRACKER: add columns (inside the table)
Add these at the right end of PITTrackerTable:
- RT1 DATE, RT2 DATE (you type the test dates here; ROAD TEST and ROAD TEST 2 become automatic results)
- ROADTEST SUMMARY 2
- RT1 CORRECTIONS, RT2 CORRECTIONS (counts)
- MOVED TO PIT, STATUS DATE (Power Automate fills these, Step 6)
- DAYS CAMPUS SOUTH, DAYS PIT, PIT HOURS, PACE

Formulas (type in the first data row; the table fills down):

WEEK (week number in training)
`=IF([@[HIRE DATE]]="","",INT((IF([@[SIGN OFF DATE]]="",TODAY(),[@[SIGN OFF DATE]])-[@[HIRE DATE]])/7)+1)`

RT1 CORRECTIONS
`=LET(r,XMATCH([@BADGE],'CORRECTIONS LOG'!$A:$A),IF(ISNA(r),0,SUM(--(INDEX('CORRECTIONS LOG'!$E:$H,r,0)<>""))))`

RT2 CORRECTIONS (same, with $K:$N)

ROAD TEST (result, automatic)
`=LET(r,XMATCH([@BADGE],'CORRECTIONS LOG'!$A:$A),iss,IF(ISNA(r),"",INDEX('CORRECTIONS LOG'!$E:$H,r,0)),n,SUM(--(iss<>"")),IF([@[RT1 DATE]]="","",IF(SUM(--ISNUMBER(SEARCH("Auto Fail",iss)))>0,"Auto Fail",IF(n>=4,"Fail - 4+ Corrections",IF(n=0,"Pass","Pass w/ Corrections")))))`

ROAD TEST 2: same formula with $K:$N and [@[RT2 DATE]].

ROADTEST SUMMARY (test 1)
`=LET(r,XMATCH([@BADGE],'CORRECTIONS LOG'!$A:$A),IF(ISNA(r),"",TEXTJOIN(" | ",TRUE,INDEX('CORRECTIONS LOG'!$C:$H,r,0))))`

ROADTEST SUMMARY 2: same with $I:$N.

DAYS CAMPUS SOUTH
`=IF([@[HIRE DATE]]="","",IF([@[MOVED TO PIT]]="",TODAY(),INT([@[MOVED TO PIT]]))-[@[HIRE DATE]])`

DAYS PIT
`=IF([@[MOVED TO PIT]]="","",IF([@[SIGN OFF DATE]]="",TODAY(),[@[SIGN OFF DATE]])-INT([@[MOVED TO PIT]]))`

PIT HOURS (estimate: 8-hr shifts, day 1 = the day after hire)
`=IF([@[HIRE DATE]]="","",NETWORKDAYS([@[HIRE DATE]]+1,IF([@[SIGN OFF DATE]]="",TODAY(),[@[SIGN OFF DATE]]))*8)`
This counts Mon-Fri. If a schedule (A/B/C/D) works other days, use NETWORKDAYS.INTL with that schedule's days off.

PACE (40 hr min, 60 hr max)
`=IF([@[PIT HOURS]]="","",IF([@[PIT HOURS]]>60,"Held back",IF(AND([@[PIT HOURS]]<40,[@[SIGN OFF DATE]]<>""),"Rushed",IF([@[PIT HOURS]]<40,"In progress","On pace"))))`

## Step 2. CORRECTIONS LOG: link by badge, add Issue 4
1. Fail needs 4+ corrections, but each test only has 3 issue columns. Insert ISSUE 4 after column G (test 1) and after the test 2 ISSUE 3.
   Final layout: A BADGE, B NAME, C CATEGORY, D PIT TYPE 1, E-H ISSUE 1-4, I CATEGORY 2, J PIT TYPE 2, K-N ISSUE 1-4.
2. Column A: select A2:A500, Copy, Paste Values. This freezes today's badges so rows stop following the tracker's row order.
3. A2 down: Data Validation, List, source `=INDIRECT("PITTrackerTable[BADGE]")`. New trainees: pick the badge.
4. B2: `=IFERROR(XLOOKUP(A2,PITTrackerTable[BADGE],PITTrackerTable[NAME]),"")` and fill down.
5. Add O BEG TRAINER `=IFERROR(XLOOKUP(A2,PITTrackerTable[BADGE],PITTrackerTable[BEGINNING TRAINER]),"")` and P END TRAINER (same with ENDING TRAINER). Fill down.

## Step 3. LIST tab: category buckets
Correction labels are the text before the colon ("Pedestrian:"). Add K LABEL, L BUCKET (from K2), and N BUCKET, O COACHING TIP (from N2):

| Label | Bucket |
|---|---|
| Pre-Trip | Pre-Op & PPE |
| PPE/Battery | Battery, Door & Attendance |
| Battery/Charge | Battery, Door & Attendance |
| Pedestrian | Horn, Stop & 4-Point |
| Staging | Horn, Stop & 4-Point |
| Hazard | Clearance & Obstacles |
| Course | Clearance & Obstacles |
| Replenishment | Pallet Handling |
| Load Handling | Pallet Handling |
| Maneuvering | Travel & Height Control |
| Coasting | Travel & Height Control |
| Safety Absolute | Safety Absolute |
| Coaching | Other Coaching |

Coaching tips (N:O), examples to edit:
- Pre-Op & PPE: walk the full pre-trip checklist with the trainee every shift
- Horn, Stop & 4-Point: drill horn, stop and eye contact at every intersection and staging lane exit
- Clearance & Obstacles: more cone and pallet weave reps before road test
- Pallet Handling: approach square, forks level, center and tilt back before lifting
- Travel & Height Control: forks trailing, load low, controlled speed and turns
- Battery, Door & Attendance: battery room inspection and charger hookup every time
- Safety Absolute: stop and retrain the absolute before any more drive time
- Other Coaching: review the road test notes with the trainee

## Step 4. OPPORTUNITY (tracker): top coaching point per trainee
`=LET(r,XMATCH([@BADGE],'CORRECTIONS LOG'!$A:$A),IF(ISNA(r),"",LET(iss,HSTACK(INDEX('CORRECTIONS LOG'!$E:$H,r,0),INDEX('CORRECTIONS LOG'!$K:$N,r,0)),lab,TEXTBEFORE(iss,":",,,,""),bk,XLOOKUP(lab,LIST!$K$2:$K$30,LIST!$L$2:$L$30,""),l,TOCOL(IF(bk="",NA(),bk),2),IF(ROWS(l)=0,"",LET(u,UNIQUE(l),c,BYROW(u,LAMBDA(x,SUM(--(l=x)))),XLOOKUP(INDEX(SORTBY(u,c,-1),1),LIST!$N$2:$N$20,LIST!$O$2:$O$20,"")))))))`
If the cell shows #CALC! or an error on a trainee with no corrections, wrap the whole formula in IFERROR(... ,"").

## Step 5. COMPLETED and TERMINATED tabs (copies, resets 9 AM, nothing deleted)
These show the rows. They never move or delete anything in PIT TRACKER.

COMPLETED A1: `=PITTrackerTable[#Headers]`
COMPLETED A2:
`=LET(s,TODAY()+9/24-IF(NOW()>=TODAY()+9/24,1,2),FILTER(PITTrackerTable,(TRIM(PITTrackerTable[PIT STATUS])="COMPLETED")*(TRIM(PITTrackerTable[COMP STATUS])="COMPLETED")*(PITTrackerTable[STATUS DATE]>=s),"None since 9 AM yesterday"))`

TERMINATED A2: same, with only `(TRIM(PITTrackerTable[COMP STATUS])="TERMINATED")*(PITTrackerTable[STATUS DATE]>=s)`.

Optional permanent history: in the sign-off flow you already have, add "Add a row into a table" to a COMPLETED ARCHIVE table.

## Step 6. Power Automate: date stamps
Excel Online has no "cell changed" trigger, so a scheduled flow runs a script every 15 minutes.
1. In the file: Automate > New Script, paste the script below, save as StampDates.
2. Power Automate: Scheduled cloud flow, every 15 min > Excel Online (Business) "Run script", Location: OneDrive for Business, File: PIT TRACKER.xlsx, Script: StampDates.

```ts
function main(workbook: ExcelScript.Workbook) {
  const OFFSET_HOURS = -5; // Eastern Standard Time. Change to -4 during daylight time (Mar-Nov).
  const t = workbook.getTable("PITTrackerTable");
  const heads = t.getHeaderRowRange().getValues()[0].map(h => String(h).trim().toUpperCase());
  const c = (n: string) => heads.indexOf(n);
  const iPhase = c("PIT PHASE"), iMove = c("MOVED TO PIT"), iComp = c("COMP STATUS"), iStat = c("STATUS DATE");
  if ([iPhase, iMove, iComp, iStat].some(i => i < 0)) { throw new Error("A header is missing or spelled differently"); }
  const body = t.getRangeBetweenHeaderAndTotal();
  const v = body.getValues();
  const now = (Date.now() + OFFSET_HOURS * 3600000) / 86400000 + 25569;
  v.forEach((row, r) => {
    const phase = String(row[iPhase]).trim().toUpperCase();
    if (phase !== "" && !phase.startsWith("CAMPUS") && row[iMove] === "") {
      const cell = body.getCell(r, iMove); cell.setValue(now); cell.setNumberFormat("m/d/yyyy h:mm AM/PM");
    }
    const comp = String(row[iComp]).trim().toUpperCase();
    if ((comp === "COMPLETED" || comp === "TERMINATED") && row[iStat] === "") {
      const cell = body.getCell(r, iStat); cell.setValue(now); cell.setNumberFormat("m/d/yyyy h:mm AM/PM");
    }
  });

  // New trainees: add their badge to the Corrections Log once (never deletes or reorders)
  const iBadge = c("BADGE");
  const cl = workbook.getTable("CorrectionsLog");
  if (iBadge >= 0 && cl) {
    const have = new Set(cl.getRangeBetweenHeaderAndTotal().getValues().map(x => String(x[0]).trim()));
    v.forEach(row => {
      const b = row[iBadge];
      if (String(b).trim() !== "" && !have.has(String(b).trim())) {
        cl.addRow();
        cl.getRangeBetweenHeaderAndTotal().getLastRow().getCell(0, 0).setValue(b);
        have.add(String(b).trim());
      }
    });
  }
}
```
It only writes into empty MOVED TO PIT and STATUS DATE cells, and adds missing badges to the Corrections Log. It never overwrites or deletes. For trainees already past Campus South, type their real move date by hand once.

## Step 7. DASHBOARD fixes
- Top: Total Active `=COUNTIFS(PITTrackerTable[COMP STATUS],"ACTIVE")`; Total Signed Off `=COUNTIFS(PITTrackerTable[COMP STATUS],"COMPLETED")`
- Open Safety Retests `=COUNTIFS(PITTrackerTable[ROAD TEST],"Auto Fail",PITTrackerTable[RT2 DATE],"",PITTrackerTable[COMP STATUS],"ACTIVE")`
- Open Coaching Retests: same with "Fail - 4+ Corrections"
- Team table row 10 (fixes the off-by-one row and the blank-row count), then fill down to row 23:
  - IN TRAINING `=COUNTIFS(PITTrackerTable[TEAM],$A10,PITTrackerTable[COMP STATUS],"ACTIVE")`
  - SIGNED OFF `=COUNTIFS(PITTrackerTable[TEAM],$A10,PITTrackerTable[COMP STATUS],"COMPLETED")`
  - TOTAL ON TEAM `=B10+C10`
  - PENDING RETEST `=SUMPRODUCT((PITTrackerTable[TEAM]=$A10)*(PITTrackerTable[COMP STATUS]="ACTIVE")*(PITTrackerTable[RT2 DATE]="")*((PITTrackerTable[ROAD TEST]="Auto Fail")+(PITTrackerTable[ROAD TEST]="Fail - 4+ Corrections")))`
- Equipment IN TRAINING: `=COUNTIFS(PITTrackerTable[PIT PHASE],"*End Rider*",PITTrackerTable[COMP STATUS],"ACTIVE")`. Swap the text per row: *Center Rider*, *Forklift*, *Dock Truck*, *Cherry*, *Sit Down*. Add a Reach Truck row (*Reach*).

## Step 8. TRAINER ANALYTICS (credit rules: test 1 counts for both trainers, test 2 only for the ending trainer)
Row 2, fill down (A = trainer name):
- ACTIVE TRAINEES `=SUMPRODUCT(((PITTrackerTable[BEGINNING TRAINER]=$A2)+(PITTrackerTable[ENDING TRAINER]=$A2)>0)*(PITTrackerTable[COMP STATUS]="ACTIVE"))`
- TOTAL SIGNED OFF `=COUNTIFS(PITTrackerTable[ENDING TRAINER],$A2,PITTrackerTable[COMP STATUS],"COMPLETED")`
- 1ST TEST PASS `=SUMPRODUCT(((PITTrackerTable[BEGINNING TRAINER]=$A2)+(PITTrackerTable[ENDING TRAINER]=$A2)>0)*(LEFT(PITTrackerTable[ROAD TEST],4)="Pass"))`
- 1ST TEST FAIL `=SUMPRODUCT(((PITTrackerTable[BEGINNING TRAINER]=$A2)+(PITTrackerTable[ENDING TRAINER]=$A2)>0)*((PITTrackerTable[ROAD TEST]="Auto Fail")+(PITTrackerTable[ROAD TEST]="Fail - 4+ Corrections")))`
- 2ND TEST PASS `=SUMPRODUCT((PITTrackerTable[ENDING TRAINER]=$A2)*(LEFT(PITTrackerTable[ROAD TEST 2],4)="Pass"))`
- 2ND TEST FAIL `=SUMPRODUCT((PITTrackerTable[ENDING TRAINER]=$A2)*((PITTrackerTable[ROAD TEST 2]="Auto Fail")+(PITTrackerTable[ROAD TEST 2]="Fail - 4+ Corrections")))`
- SAFETY FLAGS `=SUMPRODUCT(((PITTrackerTable[BEGINNING TRAINER]=$A2)+(PITTrackerTable[ENDING TRAINER]=$A2)>0)*(PITTrackerTable[ROAD TEST]="Auto Fail"))+SUMPRODUCT((PITTrackerTable[ENDING TRAINER]=$A2)*(PITTrackerTable[ROAD TEST 2]="Auto Fail"))`
- COACHING FLAGS: same as safety, with "Fail - 4+ Corrections"
- 1ST PASS % `=IFERROR(D2/(D2+E2),"")`
- TRAINEE CORRECTIONS `=SUMPRODUCT(((PITTrackerTable[BEGINNING TRAINER]=$A2)+(PITTrackerTable[ENDING TRAINER]=$A2)>0)*PITTrackerTable[RT1 CORRECTIONS])+SUMPRODUCT((PITTrackerTable[ENDING TRAINER]=$A2)*PITTrackerTable[RT2 CORRECTIONS])`
- The L:O block repeats E and G. Replace with TOTAL FAILS `=E2+G2` and FAIL % `=IFERROR((E2+G2)/(D2+E2+F2+G2),"")`, or delete it.
- Pace columns: AVG DAYS CAMPUS SOUTH (beginning trainer) `=IFERROR(AVERAGEIFS(PITTrackerTable[DAYS CAMPUS SOUTH],PITTrackerTable[BEGINNING TRAINER],$A2),"")`; AVG PIT HOURS (ending trainer) `=IFERROR(AVERAGEIFS(PITTrackerTable[PIT HOURS],PITTrackerTable[ENDING TRAINER],$A2,PITTrackerTable[COMP STATUS],"COMPLETED"),"")`; RUSHED `=COUNTIFS(PITTrackerTable[ENDING TRAINER],$A2,PITTrackerTable[PACE],"Rushed")`; HELD BACK (same with "Held back").

Bucket grid (row 17 headers = bucket names from LIST, A18 = trainer), cell B18, fill across and down:
`=LET(lab1,TEXTBEFORE('CORRECTIONS LOG'!$E$2:$H$500,":",,,,""),lab2,TEXTBEFORE('CORRECTIONS LOG'!$K$2:$N$500,":",,,,""),b1,XLOOKUP(lab1,LIST!$K$2:$K$30,LIST!$L$2:$L$30,""),b2,XLOOKUP(lab2,LIST!$K$2:$K$30,LIST!$L$2:$L$30,""),beg,'CORRECTIONS LOG'!$O$2:$O$500,en,'CORRECTIONS LOG'!$P$2:$P$500,SUM((b1=B$17)*(((beg=$A18)+(en=$A18))>0))+SUM((b2=B$17)*(en=$A18)))`
TOP OPPORTUNITY: `=IF(MAX(B18:I18)=0,"None",XLOOKUP(INDEX(B$17:I$17,MATCH(MAX(B18:I18),B18:I18,0)),LIST!$N$2:$N$20,LIST!$O$2:$O$20,""))` (adjust B:I to the bucket columns).

## Step 9. DAILY SUMMARY (layout like the training roster)
- A1 title, A2 "LIVE VIEW", B4 REPORT DATE `=TODAY()`
- Team table rows 7+: TEAM | IN TRAINING | CAMPUS SOUTH `COUNTIFS(TEAM,$A7,COMP,"ACTIVE",PIT PHASE,"Campus*")` | AT PIT `COUNTIFS(TEAM,$A7,COMP,"ACTIVE",PIT PHASE,"<>Campus*")` | ON LEAVE `COUNTIFS(TEAM,$A7,PIT STATUS,"ON LEAVE")` | SIGNED OFF TODAY `COUNTIFS(TEAM,$A7,SIGN OFF DATE,TODAY())`
- Today's Activity: Road tests scheduled `=COUNTIFS(PITTrackerTable[RT1 DATE],TODAY())+COUNTIFS(PITTrackerTable[RT2 DATE],TODAY())`; passed `=COUNTIFS(PITTrackerTable[RT1 DATE],TODAY(),PITTrackerTable[ROAD TEST],"Pass*")+COUNTIFS(PITTrackerTable[RT2 DATE],TODAY(),PITTrackerTable[ROAD TEST 2],"Pass*")`; failed (same with "*Fail*")
- Trainer board (one formula, spills): `=LET(t,FILTER(PITTrackerTable,PITTrackerTable[COMP STATUS]="ACTIVE"),SORT(CHOOSECOLS(t,XMATCH({"ENDING TRAINER","BEGINNING TRAINER","NAME","TEAM","PIT PHASE","WEEK","ROAD TEST"},PITTrackerTable[#Headers])),1))`

## Step 10. ON LEAVE tab
1. LIST tab: add ON LEAVE to the PIT STATUS list.
2. New tab ON LEAVE. A1 `=PITTrackerTable[#Headers]`, A2 `=FILTER(PITTrackerTable,TRIM(PITTrackerTable[PIT STATUS])="ON LEAVE","Nobody on leave")`
This shows everyone on leave right now (a live list, not the 9 AM window). Nothing is moved or deleted.
Note: leave days still count toward PIT HOURS in the estimate.

## Step 11. Equipment sign-offs by position
1. LIST tab: make a table named ReqTable. Column TEAM (every team), then one column per equipment in this order: END RIDER, CENTER RIDER, FORKLIFT, DOCK TRUCK, REACH TRUCK, CHERRY PICKER, SIT DOWN LIFT. Put X where that team needs that equipment.

ReqTable (Tim 12/10, by job function). X = required.

| TEAM | END RIDER | CENTER RIDER | FORKLIFT | DOCK TRUCK | REACH TRUCK | CHERRY PICKER | SIT DOWN LIFT |
|---|---|---|---|---|---|---|---|
| DRY INVENTORY | X | | X | | | X | |
| DRY INVENTORY (3RD) | X | | X | | | X | |
| DRY LOADER | X | | | X | | | |
| DRY SANITATION | X | | | X | | | |
| DRY TUGGER (F) | X | | | X | | | |
| DRY TUGGER (M) | X | | | X | | | |
| FULLCASE | | X | | | | | |
| FULL CASE FL | | X | X | | | | |
| FZ FL | X | | X | | | | |
| FZ SELECTOR | X | | | | | | |
| FZ INVENTORY | X | | X | | | X | |
| FZ SANITATION | X | | | X | | | |
| MAINTENANCE | X | X | X | X | X | X | X |
| S&R DRY FL | X | | X | | | | |

2. PIT TRACKER: add date columns in the same order: SO END RIDER, SO CENTER RIDER, SO FORKLIFT, SO DOCK TRUCK, SO REACH TRUCK, SO CHERRY PICKER, SO SIT DOWN LIFT. Type the date each one is signed off.
3. Add these columns:

REQUIRED
`=LET(r,XMATCH([@TEAM],ReqTable[TEAM]),IF(ISNA(r),"",COUNTIF(INDEX(ReqTable[[END RIDER]:[SIT DOWN LIFT]],r,0),"X")))`

SIGNED
`=LET(r,XMATCH([@TEAM],ReqTable[TEAM]),IF(ISNA(r),"",SUM((INDEX(ReqTable[[END RIDER]:[SIT DOWN LIFT]],r,0)="X")*(PITTrackerTable[@[SO END RIDER]:[SO SIT DOWN LIFT]]<>""))))`

EQUIP PROGRESS
`=IF([@REQUIRED]="","",[@SIGNED]&" of "&[@REQUIRED])`

MISSING
`=LET(r,XMATCH([@TEAM],ReqTable[TEAM]),IF(ISNA(r),"",TEXTJOIN(", ",TRUE,IF((INDEX(ReqTable[[END RIDER]:[SIT DOWN LIFT]],r,0)="X")*(PITTrackerTable[@[SO END RIDER]:[SO SIT DOWN LIFT]]=""),ReqTable[[#Headers],[END RIDER]:[SIT DOWN LIFT]],""))))`

SIGN-OFF CHECK (catches "Completed" with equipment still missing)
`=IF(AND(TRIM([@[COMP STATUS]])="COMPLETED",[@SIGNED]<[@REQUIRED]),"CHECK: "&[@MISSING],IF(AND([@REQUIRED]<>"",[@SIGNED]=[@REQUIRED]),"All signed off",""))`
Conditional format this column red when it starts with CHECK.

Optional: SIGN OFF DATE can fill itself when the last required piece is signed:
`=IF(AND([@REQUIRED]<>"",[@SIGNED]=[@REQUIRED]),MAX(PITTrackerTable[@[SO END RIDER]:[SO SIT DOWN LIFT]]),"")`

4. DASHBOARD equipment table:
- SIGNED OFF (Forklift row; swap the column per row) `=COUNT(PITTrackerTable[SO FORKLIFT])`
- IN TRAINING (needs it, active, not signed yet) `=SUMPRODUCT((PITTrackerTable[COMP STATUS]="ACTIVE")*(PITTrackerTable[SO FORKLIFT]="")*ISNUMBER(XMATCH(PITTrackerTable[TEAM],FILTER(ReqTable[TEAM],ReqTable[FORKLIFT]="X"))))`

## Step 12. Enter each trainee once
You only type a new trainee on PIT TRACKER (in the next empty table row, so the table grows). Everything else follows:
- Tracker formula columns (Week, results, summaries, hours, pace, progress, missing) fill down by themselves because it is a table.
- Corrections Log: turn it into a table (click A1 > Insert > Table, headers on), name it CorrectionsLog (Table Design > Table Name). The script in Step 6 adds each new badge there within 15 minutes; Name and trainer columns fill from the badge. You only type corrections after a road test.
- Dashboard, Trainer Analytics, Daily Summary, Completed, Terminated, On Leave all read the whole table, so new trainees show up with no extra steps.
- Required equipment comes from TEAM + ReqTable, so nothing to enter there either. Only the sign-off dates get typed when each one happens.
Rule: never type below the table or in a separate block; always add inside the table (Tab from the last cell, or type in the first empty row right under it).

## Answered 12/10
- Hours: estimate, 8-hr shifts (6-2:30), day 1 = day after hire.
- FZ phases count as PIT (freezer skips Campus South). The script already treats them that way.
- No On Hold tab; On Leave tab added (Step 10).
- Equipment varies by position (1, 2 or 6 pieces): Step 11 tracks each sign-off.
