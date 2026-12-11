"""Build PIT_TRACKER_v2.xlsx. Usage: python3 build_pit.py OUT.xlsx [--test]"""
import sys, re, zipfile, shutil, os, datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as CL
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.formula import ArrayFormula
from openpyxl.formatting.rule import FormulaRule
from openpyxl.workbook.defined_name import DefinedName

OUT = sys.argv[1]
TEST = "--test" in sys.argv
N = 1000           # pre-sized rows (tracker + corrections log)
IN_ROWS = 2000     # pre-sized incident rows
ILAST = IN_ROWS + 1
LAST = N + 1       # last data row (301)
GREEN = PatternFill("solid", fgColor="00B050")
DKGREEN = PatternFill("solid", fgColor="375623")
LTGREEN = PatternFill("solid", fgColor="E2EFDA")
HFONT = Font(bold=True, color="FFFFFF")
TFONT = Font(bold=True, size=14, color="375623")
BOLD = Font(bold=True)
WRAP = Alignment(wrap_text=True, vertical="center", horizontal="center")
DATEF = "m/d/yyyy"
DTF = "m/d/yyyy h:mm AM/PM"
HIDE0 = "General;-General;;@"

PT = "'PIT TRACKER'!"
LG = "'CORRECTIONS LOG'!"

# ---------------- LIST data ----------------
PHASES = ["Campus South PIT - End Rider", "Campus South PIT - Center Rider", "Campus South PIT - Dock Truck",
          "Campus South PIT - Reach Truck", "Campus South PIT - Cherry-picker", "Campus South PIT - Sit Down Lift",
          "PIT - End Rider", "PIT - Center Rider", "PIT - Dock Truck", "PIT - Reach Truck", "PIT - Cherry-picker",
          "PIT - Sit Down Lift", "PIT - Road Test", "FZ PIT - Selection", "FZ PIT - Forklift", "FZ PIT - Road Test",
          "PIT - COMPLETED"]
TRAINERS = [f"TRAINER {i}" for i in range(1, 14)] + ["BACKUP"]
TEAMS = ["DRY INVENTORY", "DRY INVENTORY (3RD)", "DRY LOADER", "DRY SANITATION", "DRY TUGGER (F)", "DRY TUGGER (M)",
         "FULLCASE", "FULL CASE FL", "FZ FL", "FZ SELECTOR", "FZ INVENTORY", "FZ SANITATION", "MAINTENANCE", "S&R DRY FL"]
SCH = ["A", "B", "C", "D"]
HIRE = ["New Hire", "Rehire", "INTERNAL TRANSFER"]
PSTAT = ["NOT STARTED", "IN PROGRESS", "ON SCHEDULE", "ON HOLD", "ON LEAVE", "COMPLETED", "NOT APPLICABLE"]
CSTAT = ["ACTIVE", "COMPLETED", "TERMINATED"]
RTCAT = ["Safety", "Coaching", "Clean Pass"]
PITTYPES = ["End_Rider_Pallet_Jack", "Center_Rider_Pallet_Jack", "Forklift", "Dock_Truck", "Sit_Down_Lift",
            "Cherry_Picker", "Reach_Truck"]
LABELS = [("Pre-Trip", "Pre-Op & PPE"), ("PPE/Battery", "Battery, Door & Attendance"),
          ("Battery/Charge", "Battery, Door & Attendance"), ("Pedestrian", "Horn, Stop & 4-Point"),
          ("Staging", "Horn, Stop & 4-Point"), ("Hazard", "Clearance & Obstacles"), ("Course", "Clearance & Obstacles"),
          ("Replenishment", "Pallet Handling"), ("Load Handling", "Pallet Handling"),
          ("Maneuvering", "Travel & Height Control"), ("Coasting", "Travel & Height Control"),
          ("Safety Absolute", "Safety Absolute"), ("Coaching", "Other Coaching")]
BUCKETS = [("Pre-Op & PPE", "Walk the full pre-trip checklist with the trainee every shift"),
           ("Horn, Stop & 4-Point", "Drill horn, stop and eye contact at every intersection and staging lane exit"),
           ("Clearance & Obstacles", "More cone and pallet weave reps before road test"),
           ("Pallet Handling", "Approach square, forks level, center and tilt back before lifting"),
           ("Travel & Height Control", "Forks trailing, load low, controlled speed and turns"),
           ("Battery, Door & Attendance", "Battery room inspection and charger hookup every time"),
           ("Safety Absolute", "Stop and retrain the absolute before any more drive time"),
           ("Other Coaching", "Review the road test notes with the trainee")]
EQUIP = ["END RIDER", "CENTER RIDER", "FORKLIFT", "DOCK TRUCK", "REACH TRUCK", "CHERRY PICKER", "SIT DOWN LIFT"]
REQ = {  # team -> equipment indexes required
    "DRY INVENTORY": [0, 2, 5], "DRY INVENTORY (3RD)": [0, 2, 5], "DRY LOADER": [0, 3], "DRY SANITATION": [0, 3],
    "DRY TUGGER (F)": [0, 3], "DRY TUGGER (M)": [0, 3], "FULLCASE": [1], "FULL CASE FL": [1, 2], "FZ FL": [0, 2],
    "FZ SELECTOR": [0], "FZ INVENTORY": [0, 2, 5], "FZ SANITATION": [0, 3], "MAINTENANCE": [0, 1, 2, 3, 4, 5, 6],
    "S&R DRY FL": [0, 2]}

wb = Workbook()
names = ["PIT TRACKER", "CORRECTIONS LOG", "INCIDENTS", "DAILY SUMMARY", "DASHBOARD", "TRAINER ANALYTICS", "COMPLETED",
         "TERMINATED", "ON LEAVE", "Road Test Corrections List", "LIST", "SETUP"]
wb.active.title = names[0]
for n in names[1:]:
    wb.create_sheet(n)
S = {n: wb[n] for n in names}


def header(ws, row, col, labels, fill=GREEN, height=32):
    for i, h in enumerate(labels):
        c = ws.cell(row, col + i, h)
        c.fill, c.font, c.alignment = fill, HFONT, WRAP
    ws.row_dimensions[row].height = height


def dv_list(ws, src, rng, allow_blank=True):
    dv = DataValidation(type="list", formula1=src, allow_blank=allow_blank, showErrorMessage=False)
    for part in rng.split():
        dv.add(part)
    ws.add_data_validation(dv)

# ---------------- LIST ----------------
L = S["LIST"]
cols = [("A", "PIT PHASE", PHASES), ("B", "TRAINERS", TRAINERS), ("C", "TEAM", TEAMS), ("D", "SCH", SCH),
        ("E", "HIRE TYPE", HIRE), ("F", "PIT STATUS", PSTAT), ("G", "COMP STATUS", CSTAT),
        ("H", "RT CATEGORY", RTCAT), ("I", "PIT TYPE", PITTYPES)]
for col, h, vals in cols:
    header(L, 1, ord(col) - 64, [h])
    for i, v in enumerate(vals):
        L[f"{col}{i+2}"] = v
header(L, 1, 11, ["LABEL", "BUCKET"])
for i, (a, b) in enumerate(LABELS):
    L.cell(i + 2, 11, a); L.cell(i + 2, 12, b)
header(L, 1, 14, ["BUCKET", "COACHING TIP"])
for i, (a, b) in enumerate(BUCKETS):
    L.cell(i + 2, 14, a); L.cell(i + 2, 15, b)
# ReqTable Q1:X15
header(L, 1, 17, ["TEAM"] + EQUIP)
for r, t in enumerate(TEAMS):
    L.cell(r + 2, 17, t)
    for j in REQ[t]:
        L.cell(r + 2, 18 + j, "X").alignment = Alignment(horizontal="center")
INCTYPES = ["Incident", "Impact", "Near Miss", "Checklist Failure"]
INCLOC = ["Campus South", "Main"]
ACTIONS = ["Coaching", "Retrained", "Re-test", "Write-up", "Removed from equipment", "Other"]
for ci, (h, vals) in enumerate([("INC TYPE", INCTYPES), ("LOCATION", INCLOC), ("ACTION TAKEN", ACTIONS),
                                ("YES/NO", ["Yes", "No"]), ("EQUIPMENT", EQUIP)]):
    header(L, 1, 28 + ci, [h])
    for i, v in enumerate(vals):
        L.cell(i + 2, 28 + ci, v)
    L.column_dimensions[CL(28 + ci)].width = 22
tab = Table(displayName="ReqTable", ref="Q1:X15")
tab.tableStyleInfo = TableStyleInfo(name="TableStyleLight1", showRowStripes=True)
L.add_table(tab)
L["Z1"] = "Notes"; L["Z1"].font = BOLD
L["Z2"] = "Type real trainer names over TRAINER 1..13 in column B (add more below, up to row 30)."
L["Z3"] = "Labels in K are the text before the colon in each correction (e.g. 'Pedestrian:'). Buckets in L must match N."
L["Z4"] = "ReqTable (Q:X): X = that team must be signed off on that equipment. Bucket order in N is used by hidden tracker columns; rename text freely, do not reorder."
for c, w in zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", [32, 16, 22, 6, 11, 14, 14, 13, 26, 2, 16, 26, 2, 26, 70, 2,
                                                22, 11, 13, 11, 11, 12, 14, 14, 2, 60]):
    L.column_dimensions[c].width = w

# ---------------- Road Test Corrections List ----------------
R = S["Road Test Corrections List"]
rheads = ["Category", "Safety", "Coaching"] + PITTYPES[:4] + ["Sit_Down_Lift", "Cherry_Picker", "Reach_Truck"]
rheads = ["Category", "Safety", "Coaching", "End_Rider_Pallet_Jack", "Center_Rider_Pallet_Jack", "Forklift",
          "Dock_Truck", "Sit_Down_Lift", "Cherry_Picker", "Reach_Truck"]
header(R, 1, 1, rheads)
for i in range(1, 11):
    R.column_dimensions[CL(i)].width = 30 if i > 3 else 16
R["L1"] = "Paste the existing list from the old file into A2:J60 (values only). Keep these headers."
R["L2"] = "Each equipment column is a named range (rows 2-60) used by the ISSUE dropdowns on CORRECTIONS LOG."
R["L3"] = "Keep the 'Label:' at the start of each correction (e.g. 'Pedestrian: no horn') so buckets work."
R["L1"].font = BOLD
R.freeze_panes = "A2"
for i, nm in enumerate(rheads[3:]):
    col = CL(4 + i)
    wb.defined_names[nm] = DefinedName(nm, attr_text=f"'Road Test Corrections List'!${col}$2:${col}$60")

# ---------------- PIT TRACKER ----------------
T = S["PIT TRACKER"]
TH = ["BADGE", "NAME", "TEAM", "SCH", "HIRE TYPE", "WEEK", "PIT PHASE", "PIT STATUS", "HIRE DATE",
      "BEGINNING TRAINER", "COMP STATUS", "RT1 DATE", "ROAD TEST", "RT2 DATE", "ROAD TEST 2", "SIGN OFF DATE",
      "ENDING TRAINER", "OPPORTUNITY", "ROADTEST SUMMARY", "ROADTEST SUMMARY 2", "RT1 CORRECTIONS",
      "RT2 CORRECTIONS", "MOVED TO PIT", "STATUS DATE", "DAYS CAMPUS SOUTH", "DAYS PIT", "PIT HOURS", "PACE",
      "SO END RIDER", "SO CENTER RIDER", "SO FORKLIFT", "SO DOCK TRUCK", "SO REACH TRUCK", "SO CHERRY PICKER",
      "SO SIT DOWN LIFT", "REQUIRED", "SIGNED", "EQUIP PROGRESS", "MISSING", "SIGN-OFF CHECK",
      "INCIDENTS", "IMPACTS", "NEAR MISSES", "CHECKLIST FAILS", "OPEN PAPERWORK",
      "LOG ROW", "REQ ROW"] + [f"RT1 {b}" for b, _ in BUCKETS] + [f"RT2 {b}" for b, _ in BUCKETS] + \
     [f"ALL {b}" for b, _ in BUCKETS]
C = {h: CL(i + 1) for i, h in enumerate(TH)}
VIS_LAST = C["OPEN PAPERWORK"]
NCOL = len(TH)
header(T, 1, 1, TH, height=45)
for h in TH[45:]:
    T[f"{C[h]}1"].fill = DKGREEN


def row_formulas(r):
    a = f"$A{r}"
    lr = f"${C['LOG ROW']}{r}"
    rq = f"${C['REQ ROW']}{r}"
    f = {}
    ENDX = (f'IF($P{r}<>"",$P{r},IF(AND(OR(TRIM($K{r})="COMPLETED",TRIM($K{r})="TERMINATED"),'
            f'ISNUMBER($X{r})),INT($X{r}),TODAY()))')
    f["WEEK"] = f'=IF(OR({a}="",$I{r}=""),"",INT(({ENDX}-$I{r})/7)+1)'
    f["LOG ROW"] = f'=IF({a}="","",IFERROR(MATCH({a},{LG}$A$2:$A${LAST},0),""))'
    f["REQ ROW"] = f'=IF(OR({a}="",$C{r}=""),"",IFERROR(MATCH($C{r},LIST!$Q$2:$Q$15,0),""))'
    for t, iss, cat, pit, date, cnt, res, summ in [
            (1, "$G$2:$J$" + str(LAST), "E", "F", "L", "RT1 CORRECTIONS", "ROAD TEST", "ROADTEST SUMMARY"),
            (2, "$M$2:$P$" + str(LAST), "K", "L", "N", "RT2 CORRECTIONS", "ROAD TEST 2", "ROADTEST SUMMARY 2")]:
        f[cnt] = f'=IF({a}="","",IF({lr}="",0,COUNTIF(INDEX({LG}{iss},{lr},0),"?*")))'
        cntc = f"${C[cnt]}{r}"
        f[res] = (f'=IF(OR({a}="",${date}{r}=""),"",IF({lr}="","Pass",'
                  f'IF(COUNTIF(INDEX({LG}{iss},{lr},0),"*Auto Fail*")>0,"Auto Fail",'
                  f'IF({cntc}>=4,"Fail - 4+ Corrections",IF({cntc}=0,"Pass","Pass w/ Corrections")))))')
        issue_cols = ["G", "H", "I", "J"] if t == 1 else ["M", "N", "O", "P"]
        parts = []
        for col in [cat, pit] + issue_cols:
            ix = f"INDEX({LG}${col}$2:${col}${LAST},{lr})"
            parts.append(f'IF({ix}="",""," | "&{ix})')
        f[summ] = f'=IF({lr}="","",MID({"&".join(parts)},4,2000))'
        for i, (b, _) in enumerate(BUCKETS):
            f[f"RT{t} {b}"] = (f'=IF({lr}="",0,SUMPRODUCT((LIST!$L$2:$L$30=LIST!$N${i+2})*'
                               f'COUNTIF(INDEX({LG}{iss},{lr},0),LIST!$K$2:$K$30&":*")))')
    for i, (b, _) in enumerate(BUCKETS):
        f[f"ALL {b}"] = f"={C['RT1 ' + b]}{r}+{C['RT2 ' + b]}{r}"
    al = f"{C['ALL ' + BUCKETS[0][0]]}{r}:{C['ALL ' + BUCKETS[-1][0]]}{r}"
    f["OPPORTUNITY"] = f'=IF({a}="","",IF(SUM({al})=0,"",INDEX(LIST!$O$2:$O$9,MATCH(MAX({al}),{al},0))))'
    f["DAYS CAMPUS SOUTH"] = f'=IF(OR({a}="",$I{r}=""),"",IF($W{r}="",TODAY(),INT($W{r}))-$I{r})'
    f["DAYS PIT"] = f'=IF(OR({a}="",$W{r}=""),"",{ENDX}-INT($W{r}))'
    f["PIT HOURS"] = f'=IF(OR({a}="",$I{r}=""),"",NETWORKDAYS($I{r}+1,{ENDX})*8)'
    ph = f"$AA{r}"
    f["PACE"] = (f'=IF({ph}="","",IF({ph}>60,"Held back",IF(AND({ph}<40,$P{r}<>""),"Rushed",'
                 f'IF({ph}<40,"In progress","On pace"))))')
    reqrow = f"INDEX(LIST!$R$2:$X$15,{rq},0)"
    f["REQUIRED"] = f'=IF(OR({a}="",{rq}=""),"",COUNTIF({reqrow},"X"))'
    f["SIGNED"] = f'=IF(OR({a}="",{rq}=""),"",SUMPRODUCT(({reqrow}="X")*($AC{r}:$AI{r}<>"")))'
    f["EQUIP PROGRESS"] = f'=IF($AJ{r}="","",$AK{r}&" of "&$AJ{r})'
    mparts = []
    for j in range(7):
        lc, tc = CL(18 + j), CL(29 + j)
        mparts.append(f'IF(AND(INDEX(LIST!${lc}$2:${lc}$15,{rq})="X",${tc}{r}=""),", "&LIST!${lc}$1,"")')
    f["MISSING"] = f'=IF(OR({a}="",{rq}=""),"",MID({"&".join(mparts)},3,500))'
    f["SIGN-OFF CHECK"] = (f'=IF({a}="","",IF(AND(TRIM($K{r})="COMPLETED",$AJ{r}<>"",N($AK{r})<N($AJ{r})),'
                           f'"CHECK: "&$AM{r},IF(AND($AJ{r}<>"",$AK{r}=$AJ{r}),"All signed off","")))')
    IR = f"INCIDENTS!$C$2:$C${ILAST}"
    for h, ty in [("INCIDENTS", "Incident"), ("IMPACTS", "Impact"), ("NEAR MISSES", "Near Miss"),
                  ("CHECKLIST FAILS", "Checklist Failure")]:
        f[h] = f'=IF({a}="","",COUNTIFS({IR},{a},INCIDENTS!$H$2:$H${ILAST},"{ty}"))'
    f["OPEN PAPERWORK"] = f'=IF({a}="","",COUNTIFS({IR},{a},INCIDENTS!$U$2:$U${ILAST},"Open"))'
    return f


DATECOLS = ["HIRE DATE", "RT1 DATE", "RT2 DATE", "SIGN OFF DATE"] + [h for h in TH if h.startswith("SO ")]
for r in range(2, LAST + 1):
    for h, fx in row_formulas(r).items():
        T[f"{C[h]}{r}"] = fx
    for h in DATECOLS:
        T[f"{C[h]}{r}"].number_format = DATEF
    for h in ["MOVED TO PIT", "STATUS DATE"]:
        T[f"{C[h]}{r}"].number_format = DTF
    for h in ["WEEK", "DAYS CAMPUS SOUTH", "DAYS PIT", "PIT HOURS", "RT1 CORRECTIONS", "RT2 CORRECTIONS"]:
        T[f"{C[h]}{r}"].number_format = "0"
tab = Table(displayName="PITTrackerTable", ref=f"A1:{CL(NCOL)}{LAST}")
tab.tableStyleInfo = TableStyleInfo(name="TableStyleLight1", showRowStripes=True)
T.add_table(tab)
T.freeze_panes = "C2"
widths = {"BADGE": 10, "NAME": 22, "TEAM": 18, "SCH": 6, "HIRE TYPE": 10, "WEEK": 7, "PIT PHASE": 28,
          "PIT STATUS": 13, "HIRE DATE": 11, "BEGINNING TRAINER": 15, "COMP STATUS": 12, "RT1 DATE": 11,
          "ROAD TEST": 20, "RT2 DATE": 11, "ROAD TEST 2": 20, "SIGN OFF DATE": 11, "ENDING TRAINER": 15,
          "OPPORTUNITY": 40, "ROADTEST SUMMARY": 45, "ROADTEST SUMMARY 2": 45, "MOVED TO PIT": 18,
          "STATUS DATE": 18, "MISSING": 28, "SIGN-OFF CHECK": 34, "EQUIP PROGRESS": 10}
for h in TH:
    T.column_dimensions[C[h]].width = widths.get(h, 11)
for h in TH[45:]:
    T.column_dimensions[C[h]].hidden = True
dv_list(T, "LIST!$C$2:$C$15", f"C2:C{LAST}")
dv_list(T, "LIST!$D$2:$D$5", f"D2:D{LAST}")
dv_list(T, "LIST!$E$2:$E$10", f"E2:E{LAST}")
dv_list(T, "LIST!$A$2:$A$18", f"G2:G{LAST}")
dv_list(T, "LIST!$F$2:$F$8", f"H2:H{LAST}")
dv_list(T, "LIST!$B$2:$B$30", f"J2:J{LAST} Q2:Q{LAST}")
dv_list(T, "LIST!$G$2:$G$4", f"K2:K{LAST}")

# ---------------- CORRECTIONS LOG ----------------
G = S["CORRECTIONS LOG"]
GH = ["BADGE", "NAME", "BEG TRAINER", "END TRAINER", "RT1 CATEGORY", "RT1 PIT TYPE", "RT1 ISSUE 1", "RT1 ISSUE 2",
      "RT1 ISSUE 3", "RT1 ISSUE 4", "RT2 CATEGORY", "RT2 PIT TYPE", "RT2 ISSUE 1", "RT2 ISSUE 2", "RT2 ISSUE 3",
      "RT2 ISSUE 4"]
header(G, 1, 1, GH)
for r in range(2, LAST + 1):
    m = f"MATCH($A{r},{PT}$A$2:$A${LAST},0)"
    for col, src in [("B", "B"), ("C", "J"), ("D", "Q")]:
        G[f"{col}{r}"] = f'=IF($A{r}="","",IFERROR(INDEX({PT}${src}$2:${src}${LAST},{m})&"",""))'
tab = Table(displayName="CorrectionsLog", ref=f"A1:P{LAST}")
tab.tableStyleInfo = TableStyleInfo(name="TableStyleLight1", showRowStripes=True)
G.add_table(tab)
G.freeze_panes = "B2"
for i, h in enumerate(GH):
    G.column_dimensions[CL(i + 1)].width = 10 if h == "BADGE" else (22 if i < 4 else (14 if "CAT" in h else (24 if "TYPE" in h else 34)))
dv_list(G, f"{PT}$A$2:$A${LAST}", f"A2:A{LAST}")
dv_list(G, "LIST!$H$2:$H$10", f"E2:E{LAST} K2:K{LAST}")
dv_list(G, "LIST!$I$2:$I$8", f"F2:F{LAST} L2:L{LAST}")
dv_list(G, "INDIRECT($F2)", f"G2:J{LAST}")
dv_list(G, "INDIRECT($L2)", f"M2:P{LAST}")

# ---------------- INCIDENTS ----------------
I = S["INCIDENTS"]
IH = ["INC ID", "DATE", "BADGE", "NAME", "TEAM", "BEG TRAINER", "END TRAINER", "TYPE", "LOCATION", "EQUIPMENT",
      "CHARGED TO", "PAPERWORK REQUIRED", "PAPERWORK DONE", "TRAINEE STATEMENT", "TRAINER STATEMENT",
      "TRAINEE: TAUGHT CHECKLIST CORRECTLY?", "TRAINER: TAUGHT CHECKLIST CORRECTLY?", "ANSWERS MATCH",
      "ACTION TAKEN", "NOTES", "STATUS", "DAYS OPEN", "RETENTION"]
assert CL(len(IH)) == "W"
header(I, 1, 1, IH, height=48)
for i, h in enumerate(IH):
    if h in ("DATE", "BADGE", "TYPE", "LOCATION", "EQUIPMENT", "PAPERWORK DONE", "TRAINEE STATEMENT", "TRAINER STATEMENT",
             "TRAINEE: TAUGHT CHECKLIST CORRECTLY?", "TRAINER: TAUGHT CHECKLIST CORRECTLY?", "ACTION TAKEN", "NOTES"):
        I.cell(1, i + 1).fill = DKGREEN   # dark green header = you type it
for r in range(2, ILAST + 1):
    m = f"MATCH($C{r},{PT}$A$2:$A${LAST},0)"
    I[f"A{r}"] = f'=IF($C{r}="","","INC-"&TEXT(ROW()-1,"000"))'
    for col, src in [("D", "B"), ("E", "C"), ("F", "J"), ("G", "Q")]:
        I[f"{col}{r}"] = f'=IF($C{r}="","",IFERROR(INDEX({PT}${src}$2:${src}${LAST},{m})&"",""))'
    I[f"K{r}"] = f'=IF($C{r}="","",IF(AND(TRIM($I{r})="Main",$G{r}<>"",$G{r}<>$F{r}),$F{r}&" + "&$G{r},$F{r}))'
    I[f"L{r}"] = f'=IF(OR($C{r}="",$H{r}=""),"",IF($H{r}="Checklist Failure","Checklist questions","Yes"))'
    I[f"R{r}"] = (f'=IF(OR($P{r}="",$Q{r}=""),"",IF(AND($P{r}="No",$Q{r}="No"),"Teaching gap",'
                  f'IF($P{r}<>$Q{r},"Follow up","OK")))')
    I[f"U{r}"] = (f'=IF(OR($C{r}="",$H{r}=""),"",IF($H{r}="Checklist Failure",'
                  f'IF(AND($P{r}<>"",$Q{r}<>"",$S{r}<>""),"Complete","Open"),'
                  f'IF(AND($M{r}="Yes",$N{r}<>"",$O{r}<>"",$S{r}<>""),"Complete","Open")))')
    I[f"V{r}"] = f'=IF($U{r}="Open",TODAY()-INT(IF(ISNUMBER($B{r}),$B{r},TODAY())),"")'
    I[f"B{r}"].number_format = DATEF
    I[f"V{r}"].number_format = "0"
    I[f"W{r}"] = (f'=IF($C{r}="","",IF(AND(ISNUMBER($B{r}),$B{r}<EDATE(TODAY(),-60)),'
                  f'"Past 5 yrs - OK to clear","Keep"))')
    for col in "NOT":
        I[f"{col}{r}"].alignment = Alignment(wrap_text=True, vertical="top")
tab = Table(displayName="IncidentsLog", ref=f"A1:W{ILAST}")
tab.tableStyleInfo = TableStyleInfo(name="TableStyleLight1", showRowStripes=False)
I.add_table(tab)
I.freeze_panes = "D2"
for col, w in zip("ABCDEFGHIJKLMNOPQRSTUVW", [9, 11, 10, 20, 16, 14, 14, 16, 13, 15, 22, 14, 11, 45, 45, 16, 16,
                                             13, 18, 30, 10, 8, 22]):
    I.column_dimensions[col].width = w
dv_list(I, f"{PT}$A$2:$A${LAST}", f"C2:C{ILAST}")
dv_list(I, "LIST!$AB$2:$AB$5", f"H2:H{ILAST}")
dv_list(I, "LIST!$AC$2:$AC$3", f"I2:I{ILAST}")
dv_list(I, "LIST!$AF$2:$AF$8", f"J2:J{ILAST}")
dv_list(I, "LIST!$AE$2:$AE$3", f"M2:M{ILAST} P2:P{ILAST} Q2:Q{ILAST}")
dv_list(I, "LIST!$AD$2:$AD$7", f"S2:S{ILAST}")
def ir(col):
    return f"INCIDENTS!${col}$2:${col}${ILAST}"

# shorthand full-column refs on tracker
def tr(h):
    c = C[h]
    return f"{PT}${c}$2:${c}${LAST}"

# ---------------- DASHBOARD ----------------
D = S["DASHBOARD"]
D["A1"] = "PIT TRAINING DASHBOARD"; D["A1"].font = TFONT
D["A2"] = "Live. Reads PIT TRACKER rows with a badge only."
kpis = [("Total Active", f'=COUNTIFS({tr("COMP STATUS")},"ACTIVE")'),
        ("Total Signed Off", f'=COUNTIFS({tr("COMP STATUS")},"COMPLETED")'),
        ("Open Safety Retests", f'=COUNTIFS({tr("ROAD TEST")},"Auto Fail",{tr("RT2 DATE")},"",{tr("COMP STATUS")},"ACTIVE")'),
        ("Open Coaching Retests", f'=COUNTIFS({tr("ROAD TEST")},"Fail - 4+ Corrections",{tr("RT2 DATE")},"",{tr("COMP STATUS")},"ACTIVE")'),
        ("On Leave", f'=COUNTIFS({tr("PIT STATUS")},"ON LEAVE")'),
        ("Sign-off checks (missing equipment)", f'=COUNTIF({tr("SIGN-OFF CHECK")},"CHECK*")')]
for i, (k, fx) in enumerate(kpis):
    D.cell(3 + i, 1, k).font = BOLD
    D.cell(3 + i, 2, fx).fill = LTGREEN
header(D, 10, 1, ["TEAM", "IN TRAINING", "SIGNED OFF", "TOTAL ON TEAM", "PENDING RETEST"])
for i, t in enumerate(TEAMS):
    r = 11 + i
    D[f"A{r}"] = t
    D[f"B{r}"] = f'=COUNTIFS({tr("TEAM")},$A{r},{tr("COMP STATUS")},"ACTIVE")'
    D[f"C{r}"] = f'=COUNTIFS({tr("TEAM")},$A{r},{tr("COMP STATUS")},"COMPLETED")'
    D[f"D{r}"] = f"=B{r}+C{r}"
    D[f"E{r}"] = (f'=SUMPRODUCT(({tr("TEAM")}=$A{r})*({tr("COMP STATUS")}="ACTIVE")*({tr("RT2 DATE")}="")*'
                  f'(({tr("ROAD TEST")}="Auto Fail")+({tr("ROAD TEST")}="Fail - 4+ Corrections")))')
tr_ = 11 + len(TEAMS)
D[f"A{tr_}"] = "TOTAL"; D[f"A{tr_}"].font = BOLD
for col in "BCDE":
    D[f"{col}{tr_}"] = f"=SUM({col}11:{col}{tr_-1})"; D[f"{col}{tr_}"].font = BOLD
er = tr_ + 3
header(D, er, 1, ["EQUIPMENT", "IN TRAINING (phase)", "SIGNED OFF", "STILL NEEDS SIGN-OFF (active)"])
pats = ["*End Rider*", "*Center Rider*", "*Forklift*", "*Dock Truck*", "*Reach*", "*Cherry*", "*Sit Down*"]
for j, e in enumerate(EQUIP):
    r = er + 1 + j
    so = tr("SO " + e)
    lc = CL(18 + j)
    D[f"A{r}"] = e
    D[f"B{r}"] = f'=COUNTIFS({tr("PIT PHASE")},"{pats[j]}",{tr("COMP STATUS")},"ACTIVE")'
    D[f"C{r}"] = f"=COUNT({so})"
    D[f"D{r}"] = (f'=SUMPRODUCT(({tr("COMP STATUS")}="ACTIVE")*({so}="")*'
                  f'(COUNTIFS(LIST!$Q$2:$Q$15,{tr("TEAM")},LIST!${lc}$2:${lc}$15,"X")>0))')
for c, w in zip("ABCDE", [34, 18, 14, 26, 16]):
    D.column_dimensions[c].width = w
header(D, 10, 7, ["INCIDENT TYPE", "LAST 5 YEARS", "LAST 30 DAYS", "OPEN"])
for i, ty in enumerate(INCTYPES):
    r = 11 + i
    D[f"G{r}"] = ty
    D[f"H{r}"] = f'=COUNTIFS({ir("H")},$G{r},{ir("B")},">="&EDATE(TODAY(),-60))'
    D[f"I{r}"] = f'=COUNTIFS({ir("H")},$G{r},{ir("B")},">="&(TODAY()-30))'
    D[f"J{r}"] = f'=COUNTIFS({ir("H")},$G{r},{ir("U")},"Open")'
D["G15"] = "TOTAL"; D["G15"].font = BOLD
for col in "HIJ":
    D[f"{col}15"] = f"=SUM({col}11:{col}14)"; D[f"{col}15"].font = BOLD
D["G17"] = "Open paperwork (all incidents)"; D["G17"].font = BOLD
D["H17"] = f'=COUNTIFS({ir("U")},"Open")'; D["H17"].fill = LTGREEN
for c, w in zip("FGHIJ", [3, 30, 11, 13, 9]):
    D.column_dimensions[c].width = w

# ---------------- TRAINER ANALYTICS ----------------
A = S["TRAINER ANALYTICS"]
A["A1"] = "TRAINER ANALYTICS  (test 1 credits beginning + ending trainer; test 2 credits ending trainer only)"
A["A1"].font = TFONT
AH = ["TRAINER", "ACTIVE TRAINEES", "TOTAL SIGNED OFF", "1ST TEST PASS", "1ST TEST FAIL", "2ND TEST PASS",
      "2ND TEST FAIL", "SAFETY FLAGS", "COACHING FLAGS", "1ST PASS %", "TRAINEE CORRECTIONS", "TOTAL FAILS",
      "FAIL %", "AVG DAYS CAMPUS SOUTH", "AVG PIT HOURS (signed off)", "RUSHED", "HELD BACK",
      "INCIDENTS", "IMPACTS", "NEAR MISSES", "CHECKLIST FAILS", "TEACHING GAPS", "OPEN PAPERWORK"]
header(A, 3, 1, AH, height=45)
NT = 28
beg, end = tr("BEGINNING TRAINER"), tr("ENDING TRAINER")
for i in range(NT):
    r = 4 + i
    A[f"A{r}"] = f'=IF(LIST!$B${i+2}="","",LIST!$B${i+2})'
    either = f"--((({beg}=$A{r})+({end}=$A{r}))>0)"
    onlyend = f"--({end}=$A{r})"
    rt, rt2 = tr("ROAD TEST"), tr("ROAD TEST 2")
    fx = {
        "B": f'SUMPRODUCT({either},--({tr("COMP STATUS")}="ACTIVE"))',
        "C": f'COUNTIFS({end},$A{r},{tr("COMP STATUS")},"COMPLETED")',
        "D": f'SUMPRODUCT({either},--(LEFT({rt},4)="Pass"))',
        "E": f'SUMPRODUCT({either},({rt}="Auto Fail")+({rt}="Fail - 4+ Corrections"))',
        "F": f'SUMPRODUCT({onlyend},--(LEFT({rt2},4)="Pass"))',
        "G": f'SUMPRODUCT({onlyend},({rt2}="Auto Fail")+({rt2}="Fail - 4+ Corrections"))',
        "H": f'SUMPRODUCT({either},--({rt}="Auto Fail"))+SUMPRODUCT({onlyend},--({rt2}="Auto Fail"))',
        "I": f'SUMPRODUCT({either},--({rt}="Fail - 4+ Corrections"))+SUMPRODUCT({onlyend},--({rt2}="Fail - 4+ Corrections"))',
        "J": f'IFERROR(D{r}/(D{r}+E{r}),"")',
        "K": f'SUMPRODUCT({either},{tr("RT1 CORRECTIONS")})+SUMPRODUCT({onlyend},{tr("RT2 CORRECTIONS")})',
        "L": f"E{r}+G{r}",
        "M": f'IFERROR((E{r}+G{r})/(D{r}+E{r}+F{r}+G{r}),"")',
        "N": f'IFERROR(AVERAGEIFS({tr("DAYS CAMPUS SOUTH")},{beg},$A{r}),"")',
        "O": f'IFERROR(AVERAGEIFS({tr("PIT HOURS")},{end},$A{r},{tr("COMP STATUS")},"COMPLETED"),"")',
        "P": f'COUNTIFS({end},$A{r},{tr("PACE")},"Rushed")',
        "Q": f'COUNTIFS({end},$A{r},{tr("PACE")},"Held back")'}
    five = f'--({ir("B")}>=EDATE(TODAY(),-60))'
    chg = f'--((({ir("F")}=$A{r})+({ir("G")}=$A{r})*(TRIM({ir("I")})="Main"))>0),{five}'
    for col, ty in zip("RSTU", ["Incident", "Impact", "Near Miss", "Checklist Failure"]):
        fx[col] = f'SUMPRODUCT({chg},--({ir("H")}="{ty}"))'
    fx["V"] = (f'SUMPRODUCT(--({ir("F")}=$A{r}),{five},--({ir("H")}="Checklist Failure"),'
               f'--((({ir("R")}="Teaching gap")+({ir("P")}="No"))>0))')
    fx["W"] = f'SUMPRODUCT({chg},--({ir("U")}="Open"))'
    for col, x in fx.items():
        A[f"{col}{r}"] = f'=IF($A{r}="","",{x})'
    for col in "JM":
        A[f"{col}{r}"].number_format = "0%"
    for col in "NO":
        A[f"{col}{r}"].number_format = "0.0"
g0 = 4 + NT + 2   # bucket grid header row
A[f"A{g0-1}"] = "CORRECTIONS BY BUCKET (same credit rules)"; A[f"A{g0-1}"].font = BOLD
header(A, g0, 1, ["TRAINER"], height=45)
for j in range(8):
    A.cell(g0, 2 + j, f"=LIST!$N${j+2}")
    A.cell(g0, 2 + j).fill, A.cell(g0, 2 + j).font, A.cell(g0, 2 + j).alignment = GREEN, HFONT, WRAP
header(A, g0, 10, ["TOP OPPORTUNITY"], height=45)
for i in range(NT):
    r = g0 + 1 + i
    A[f"A{r}"] = f"=A{4+i}"
    either = f"--((({beg}=$A{r})+({end}=$A{r}))>0)"
    for j, (b, _) in enumerate(BUCKETS):
        c1, c2 = tr("RT1 " + b), tr("RT2 " + b)
        A.cell(r, 2 + j, f'=IF($A{r}="","",SUMPRODUCT({either},{c1})+SUMPRODUCT(--({end}=$A{r}),{c2}))')
    A[f"J{r}"] = (f'=IF($A{r}="","",IF(MAX(B{r}:I{r})=0,"None",'
                  f'INDEX(LIST!$O$2:$O$9,MATCH(MAX(B{r}:I{r}),B{r}:I{r},0))))')
A.column_dimensions["A"].width = 18
for i in range(2, 24):
    A.column_dimensions[CL(i)].width = 12
A.column_dimensions["J"].width = 14
A.freeze_panes = "B4"

# ---------------- DAILY SUMMARY ----------------
Y = S["DAILY SUMMARY"]
Y["A1"] = "PIT TRAINING DAILY SUMMARY"; Y["A1"].font = TFONT
Y["A2"] = "LIVE VIEW"; Y["A2"].font = BOLD
Y["A4"] = "REPORT DATE"; Y["A4"].font = BOLD
Y["B4"] = "=TODAY()"; Y["B4"].number_format = DATEF
header(Y, 6, 1, ["TEAM", "IN TRAINING", "CAMPUS SOUTH", "AT PIT", "ON LEAVE", "SIGNED OFF TODAY"])
for i, t in enumerate(TEAMS):
    r = 7 + i
    Y[f"A{r}"] = t
    base = f'{tr("TEAM")},$A{r}'
    Y[f"B{r}"] = f'=COUNTIFS({base},{tr("COMP STATUS")},"ACTIVE")'
    Y[f"C{r}"] = f'=COUNTIFS({base},{tr("COMP STATUS")},"ACTIVE",{tr("PIT PHASE")},"Campus*")'
    Y[f"D{r}"] = f'=COUNTIFS({base},{tr("COMP STATUS")},"ACTIVE",{tr("PIT PHASE")},"<>Campus*")'
    Y[f"E{r}"] = f'=COUNTIFS({base},{tr("PIT STATUS")},"ON LEAVE")'
    Y[f"F{r}"] = f'=COUNTIFS({base},{tr("SIGN OFF DATE")},TODAY())'
r = 7 + len(TEAMS)
Y[f"A{r}"] = "TOTAL"; Y[f"A{r}"].font = BOLD
for col in "BCDEF":
    Y[f"{col}{r}"] = f"=SUM({col}7:{col}{r-1})"; Y[f"{col}{r}"].font = BOLD
a0 = r + 2
header(Y, a0, 1, ["TODAY'S ACTIVITY", "COUNT"])
rt1d, rt2d = tr("RT1 DATE"), tr("RT2 DATE")
acts = [("Road tests scheduled", f"=COUNTIFS({rt1d},TODAY())+COUNTIFS({rt2d},TODAY())"),
        ("Road tests passed", f'=COUNTIFS({rt1d},TODAY(),{tr("ROAD TEST")},"Pass*")+COUNTIFS({rt2d},TODAY(),{tr("ROAD TEST 2")},"Pass*")'),
        ("Road tests failed", f'=COUNTIFS({rt1d},TODAY(),{tr("ROAD TEST")},"*Fail*")+COUNTIFS({rt2d},TODAY(),{tr("ROAD TEST 2")},"*Fail*")'),
        ("Signed off today", f'=COUNTIFS({tr("SIGN OFF DATE")},TODAY())')]
for i, (k, fx) in enumerate(acts):
    Y.cell(a0 + 1 + i, 1, k); Y.cell(a0 + 1 + i, 2, fx)
header(Y, a0, 4, ["EVENTS TODAY", "COUNT"])
for i, ty in enumerate(INCTYPES):
    Y.cell(a0 + 1 + i, 4, ty)
    Y.cell(a0 + 1 + i, 5, f'=COUNTIFS({ir("H")},$D{a0+1+i},{ir("B")},TODAY())')
b0 = a0 + 7
Y[f"A{b0-1}"] = "TRAINER BOARD (active trainees, sorted by ending trainer)"; Y[f"A{b0-1}"].font = BOLD
header(Y, b0, 1, ["ENDING TRAINER", "BEGINNING TRAINER", "NAME", "TEAM", "PIT PHASE", "WEEK", "ROAD TEST"])
BOARD_CELL = f"A{b0+1}"
board = ("_xlfn._xlws.SORT(_xlfn._xlws.FILTER(CHOOSE({1,2,3,4,5,6,7},"
         + ",".join(tr(h) for h in ["ENDING TRAINER", "BEGINNING TRAINER", "NAME", "TEAM", "PIT PHASE", "WEEK", "ROAD TEST"])
         + f'),{tr("COMP STATUS")}="ACTIVE","No active trainees"),1)')
for rr in range(b0 + 1, b0 + 1 + N):
    for cc in range(1, 8):
        Y.cell(rr, cc).number_format = HIDE0
for c, w in zip("ABCDEFG", [30, 18, 22, 20, 28, 8, 20]):
    Y.column_dimensions[c].width = w
Y[f"I{b0-1}"] = "OPEN INCIDENTS (paperwork / follow-up not complete)"; Y[f"I{b0-1}"].font = BOLD
header(Y, b0, 9, ["INC ID", "DATE", "NAME", "TEAM", "TYPE", "CHARGED TO", "DAYS OPEN"])
OPEN_CELL = f"I{b0+1}"
open_inc = ("_xlfn._xlws.FILTER(CHOOSE({1,2,3,4,5,6,7}," + ",".join(ir(c) for c in "ABDEHKV")
            + f'),{ir("U")}="Open","No open incidents")')
for rr in range(b0 + 1, b0 + 1 + N):
    for cc in range(9, 16):
        Y.cell(rr, cc).number_format = DATEF + ";;" if cc == 10 else HIDE0
for c, w in zip("HIJKLMNO", [3, 10, 11, 20, 18, 16, 22, 9]):
    Y.column_dimensions[c].width = w

# ---------------- COMPLETED / TERMINATED / ON LEAVE ----------------
VIS = TH[:45]
win = "(" + tr("STATUS DATE") + ">=TODAY()+9/24-IF(NOW()>=TODAY()+9/24,1,2))"
body = f"{PT}$A$2:${VIS_LAST}${LAST}"
spill = {
    "COMPLETED": f'_xlfn._xlws.FILTER({body},(TRIM({tr("PIT STATUS")})="COMPLETED")*(TRIM({tr("COMP STATUS")})="COMPLETED")*{win},"None since 9 AM yesterday")',
    "TERMINATED": f'_xlfn._xlws.FILTER({body},(TRIM({tr("COMP STATUS")})="TERMINATED")*{win},"None since 9 AM yesterday")',
    "ON LEAVE": f'_xlfn._xlws.FILTER({body},TRIM({tr("PIT STATUS")})="ON LEAVE","Nobody on leave")'}
for nm in spill:
    W = S[nm]
    header(W, 1, 1, VIS, height=45)
    for i, h in enumerate(VIS):
        W.column_dimensions[CL(i + 1)].width = widths.get(h, 11)
        fmt = DATEF + ";;" if h in DATECOLS else (DTF + ";;" if h in ("MOVED TO PIT", "STATUS DATE") else HIDE0)
        for rr in range(2, 2 + 60):
            W.cell(rr, i + 1).number_format = fmt
    W.freeze_panes = "C2"
    note = {"COMPLETED": "Live copy (nothing moved): PIT STATUS and COMP STATUS = COMPLETED, STATUS DATE since 9 AM yesterday (resets 9 AM).",
            "TERMINATED": "Live copy (nothing moved): COMP STATUS = TERMINATED, STATUS DATE since 9 AM yesterday (resets 9 AM).",
            "ON LEAVE": "Live list: everyone with PIT STATUS = ON LEAVE right now."}[nm]
    W[f"{CL(len(VIS)+2)}1"] = note

# ---------------- SETUP ----------------
U = S["SETUP"]
U.column_dimensions["A"].width = 125
_md = open("/home/user/Defined-Risk-Trading/personal/work/pit-power-automate-walkthrough.md").read()
SCRIPT = re.findall(r"```ts\n(.*?)```", _md, re.S)[0].rstrip("\n")
assert SCRIPT.startswith("function main(workbook: ExcelScript.Workbook): string[]") and "IncidentsLog" in SCRIPT
mono = Font(name="Consolas", size=10)
grey = PatternFill("solid", fgColor="F2F2F2")
lines = [
    ("PIT TRACKER v3: SETUP (no trainee data in this file)", TFONT),
    ("", None),
    ("A. LOAD YOUR DATA (one time)", BOLD),
    ("1. Upload this file to OneDrive/SharePoint and open it in Excel (browser). Keep the old file as a backup.", None),
    ("2. PIT TRACKER: paste existing trainees into the first empty rows, VALUES ONLY (Ctrl+Shift+V). Rows 2-1001 are pre-built.", None),
    ("   Paste only input columns: BADGE, NAME, TEAM, SCH, HIRE TYPE, PIT PHASE, PIT STATUS, HIRE DATE, BEGINNING TRAINER,", None),
    ("   COMP STATUS, SIGN OFF DATE, ENDING TRAINER. Never paste over WEEK or other formula columns (they already fill every row).", None),
    ("   Old ROAD TEST / ROAD TEST 2 text: put only the test DATES in RT1 DATE / RT2 DATE. The results become automatic.", None),
    ("   Type equipment sign-off dates in the SO columns (SO END RIDER ... SO SIT DOWN LIFT).", None),
    ("3. BEFORE turning on the flow: trainees already COMPLETED or TERMINATED: type their sign-off date in STATUS DATE.", None),
    ("   Trainees already at PIT: type the date they moved in MOVED TO PIT. Otherwise the first run stamps them all with today", None),
    ("   and announces every old completion in Teams.", None),
    ("4. CORRECTIONS LOG: one row per badge. Paste old corrections by badge (values only) into column A and columns E-P.", None),
    ("   NAME, BEG TRAINER, END TRAINER fill from the badge. Issues are 'Label: detail' text from the Road Test Corrections List.", None),
    ("5. Road Test Corrections List: paste the existing list from the old file into A2:J60 (values only).", None),
    ("6. LIST: type real trainer names over TRAINER 1..TRAINER 13 / BACKUP (column B). Trainer Analytics follows automatically.", None),
    ("7. INCIDENTS: paste any old incidents (values only) into the input columns. Incidents never post to Teams.", None),
    ("", None),
    ("B. SAVE THE SCRIPT (Power Automate part 1)", BOLD),
    ("1. Automate tab > New Script. Delete the sample code.", None),
    ("2. Select the grey script cells below (first line 'function main(' to the last '}'), Ctrl+C, paste into the editor.", None),
    ("3. Rename it StampAndNotify (click the name at the top), then Save. Click Run once: it should finish with no error.", None),
    ("   OFFSET_HOURS = -5 (Eastern Standard). Change to -4 from mid-March to early November.", None),
    ("", None),
]
r = 1
for t, fnt in lines:
    c = U.cell(r, 1, t)
    if fnt:
        c.font = fnt
    r += 1
U.cell(r, 1, "STAMPANDNOTIFY SCRIPT").font = BOLD; r += 1
def block(text, r):
    for ln in text.split("\n"):
        c = U.cell(r, 1)
        c.value = ln if ln.strip() else " "
        c.data_type = "s"
        c.font, c.fill = mono, grey
        r += 1
    return r
r = block(SCRIPT, r) + 1
flow = [
    ("C. BUILD THE FLOW (Power Automate part 2)", BOLD),
    ("1. make.powerautomate.com (work account) > Create > Scheduled cloud flow.", None),
    ("   Name: PIT Tracker - Stamp and Notify. Starting: today. Repeat every: 15 Minute. Create.", None),
    ("2. New step: Excel Online (Business) > Run script. Location: OneDrive for Business, Document Library: OneDrive,", None),
    ("   File: PIT_TRACKER_v3.xlsx, Script: StampAndNotify.", None),
    ("3. New step: Control > Apply to each. Select an output: dynamic content > result (from Run script).", None),
    ("4. Inside Apply to each: Microsoft Teams > Post message in a chat or channel. Post as: Flow bot. Post in: your channel or group chat.", None),
    ("   Message: dynamic content > Current item. Nothing else: the script writes the whole sign-off message.", None),
    ("5. Save. Then Test > Manually > Test. When nothing is new, Apply to each runs zero times.", None),
    ("", None),
    ("D. TEST IT END TO END", BOLD),
    ("1. PIT TRACKER: test row: badge 99999, name TEST, any team, PIT PHASE 'PIT - End Rider', both trainers, COMP STATUS ACTIVE.", None),
    ("2. Run the flow. MOVED TO PIT fills, and badge 99999 appears in the first empty CORRECTIONS LOG row.", None),
    ("3. INCIDENTS: first empty row, BADGE 99999, TYPE Near Miss; leave DATE, LOCATION, EQUIPMENT blank. Run the flow:", None),
    ("   DATE = today, LOCATION = Main, EQUIPMENT = END RIDER (no Teams message for incidents). CHARGED TO shows both trainers.", None),
    ("4. Set PIT STATUS and COMP STATUS to COMPLETED, add a sign-off date, run again. STATUS DATE fills, the row shows on", None),
    ("   COMPLETED, and the sign-off message posts with the incident counts line.", None),
    ("5. Clean up: clear the test row's cells (select the typed cells, press Delete). Do not delete table rows.", None),
    ("   Tracker: BADGE through ENDING TRAINER, MOVED TO PIT, STATUS DATE. Corrections Log: BADGE. Incidents: DATE, BADGE, TYPE,", None),
    ("   LOCATION, EQUIPMENT.", None),
    ("", None),
    ("E. DAILY USE AND LIMITS", BOLD),
    ("- Type each new trainee once, in the next empty PIT TRACKER row (inside the table). Everything else updates itself.", None),
    ("- Incident: pick BADGE and TYPE in the next empty INCIDENTS row. The flow fills date, location and equipment (no Teams post).", None),
    ("  Then fill what is not grey: paperwork done + both statements (Incident/Impact/Near Miss) or the two checklist answers", None),
    ("  (Checklist Failure), and ACTION TAKEN. STATUS turns Complete when all of that is in.", None),
    ("- Charging: beginning trainer for every event; ending trainer too when LOCATION = Main. Teaching gaps count against the beginning trainer.", None),
    ("- ROAD TEST: Auto Fail if any issue contains 'Auto Fail'; 4+ issues = Fail - 4+ Corrections; 1-3 = Pass w/ Corrections; 0 = Pass.", None),
    ("- WEEK, DAYS PIT, PIT HOURS stop at SIGN OFF DATE, else at STATUS DATE once COMPLETED/TERMINATED, else today.", None),
    ("- PIT HOURS = weekdays from the day after hire x 8. PACE: over 60 Held back; under 40 and signed off Rushed.", None),
    ("- Capacity: 1,000 trainees (PIT TRACKER, CORRECTIONS LOG) and 2,000 incidents. The flow runs 96 times a day (limit about 1,600).", None),
    ("- 5-YEAR RESET (once a year): INCIDENTS > filter RETENTION = 'Past 5 yrs - OK to clear' > copy those rows to an archive file", None),
    ("  if wanted > clear their typed cells (select, Delete). Do not delete rows. Nothing is deleted automatically.", None),
    ("  Dashboard and Trainer Analytics incident counts already cover only the last 5 years.", None),
    ("- If your existing sign-off automation also posts, turn one off so the team does not get two messages.", None),
    ("- If the flow fails: open it > Run history > the failed run shows the step and the error.", None),
]
for t, fnt in flow:
    c = U.cell(r, 1, t)
    if fnt:
        c.font = fnt
    r += 1
tail = []
for t, fnt in tail:
    c = U.cell(r, 1, t)
    if fnt:
        c.font = fnt
    r += 1

# ---------------- spill formulas ----------------
SPILLS = []  # (sheet name, cell)
def put_spill(ws, cell, fx, test_ref):
    ref = test_ref if TEST else cell
    ws[cell] = ArrayFormula(ref, "=" + fx)
    SPILLS.append((ws.title, cell))

for nm, fx in spill.items():
    put_spill(S[nm], "A2", fx, f"A2:{VIS_LAST}21")
put_spill(Y, BOARD_CELL, board, f"A{b0+1}:G{b0+20}")
put_spill(Y, OPEN_CELL, open_inc, f"I{b0+1}:O{b0+20}")

# ---------------- test rows ----------------
if TEST:
    today = datetime.date.today()
    now = datetime.datetime.now()
    d = lambda n: today - datetime.timedelta(days=n)
    rows = [  # badge, name, team, sch, hire, phase, pstat, hiredate, beg, comp, rt1, rt2, signoff, end, moved, status, so dict
        (1001, "Test A", "DRY LOADER", "A", "New Hire", "PIT - COMPLETED", "COMPLETED", d(30), "TRAINER 1", "COMPLETED", d(10), None, d(2), "TRAINER 2", d(20), now, {"END RIDER": d(5)}),
        (1002, "Test B", "FZ FL", "B", "Rehire", "PIT - Road Test", "IN PROGRESS", d(14), "TRAINER 1", "ACTIVE", d(3), None, None, "TRAINER 2", d(7), None, {}),
        (1003, "Test C", "MAINTENANCE", "C", "New Hire", "Campus South PIT - End Rider", "ON LEAVE", d(4), "TRAINER 3", "ACTIVE", None, None, None, None, None, None, {}),
        (1004, "Test D", "FULLCASE", "D", "New Hire", "PIT - Center Rider", "IN PROGRESS", d(20), "TRAINER 2", "TERMINATED", d(6), d(1), None, "TRAINER 3", d(12), now - datetime.timedelta(hours=3), {}),
    ]
    for i, rw in enumerate(rows):
        r = 2 + i
        vals = dict(zip(["BADGE", "NAME", "TEAM", "SCH", "HIRE TYPE", "PIT PHASE", "PIT STATUS", "HIRE DATE",
                         "BEGINNING TRAINER", "COMP STATUS", "RT1 DATE", "RT2 DATE", "SIGN OFF DATE",
                         "ENDING TRAINER", "MOVED TO PIT", "STATUS DATE"], rw[:16]))
        for h, v in vals.items():
            if v is not None:
                T[f"{C[h]}{r}"] = v
        for e, v in rw[16].items():
            T[f"{C['SO ' + e]}{r}"] = v
    logs = [
        [1001, "Safety", "End_Rider_Pallet_Jack", "Pedestrian: no horn", "Course: hit cone", None, None],
        [1002, "Safety", "Forklift", "Pedestrian: no horn", "Pedestrian: no stop", "Hazard: close", "Load Handling: tilt"],
        [1004, "Safety", "Center_Rider_Pallet_Jack", "Safety Absolute: Auto Fail - seatbelt", None, None, None],
    ]
    for i, lg in enumerate(logs):
        r = 2 + i
        for j, v in enumerate(lg):
            if v is not None:
                G.cell(r, [1, 5, 6, 7, 8, 9, 10][j], v)
    G["K4"] = "Coaching"; G["L4"] = "Center_Rider_Pallet_Jack"; G["M4"] = "Maneuvering: wide turn"
    T[f"{C['STATUS DATE']}5"] = datetime.datetime.combine(d(5), datetime.time(10))   # terminated 5 days ago, no sign-off date
    incs = [  # date, badge, type, loc, equip, pwdone, stmt1, stmt2, ans1, ans2, action
        (today, 1002, "Near Miss", "Main", "FORKLIFT", "Yes", "x", "y", None, None, "Coaching"),
        (today, 1002, "Impact", "Campus South", "END RIDER", None, None, None, None, None, None),
        (d(8), 1003, "Checklist Failure", "Campus South", "END RIDER", None, None, None, "No", "No", "Retrained"),
        (d(4), 1004, "Checklist Failure", "Main", "CENTER RIDER", None, None, None, "No", "Yes", None),
        (d(2200), 1003, "Incident", "Campus South", "END RIDER", None, None, None, None, None, None),
    ]
    for i, row in enumerate(incs):
        for col, v in zip("BCHIJMNOPQS", row):
            if v is not None:
                I[f"{col}{2+i}"] = v

# ---------------- conditional formatting (full color) ----------------
from openpyxl.formatting.rule import ColorScaleRule
PAL = {"green": ("C6EFCE", "006100"), "yellow": ("FFEB9C", "9C5700"), "red": ("FFC7CE", "9C0006"),
       "orange": ("FCD5B4", "974706"), "blue": ("DDEBF7", "1F4E78"), "purple": ("E4DFEC", "5B2C6F"),
       "gray": ("EDEDED", "595959"), "ltred": ("FFE5E5", "9C0006"),
       "teal": ("D9F2EE", "0E5E57"), "dkgray": ("D0D0D0", "262626"),
       "clean": ("92D050", "0B3D0B")}
def cf(ws, rng, formula, color, bold=False):
    bg, fg = PAL[color]
    ws.conditional_formatting.add(rng, FormulaRule(formula=[formula], fill=PatternFill("solid", fgColor=bg, bgColor=bg),
                                                   font=Font(color=fg, bold=bold)))
def rt_rules(ws, col, last=LAST):
    rng = f"{col}2:{col}{last}"
    cf(ws, rng, f'{col}2="Auto Fail"', "red", True)
    cf(ws, rng, f'{col}2="Fail - 4+ Corrections"', "orange")
    cf(ws, rng, f'{col}2="Pass w/ Corrections"', "yellow")
    cf(ws, rng, f'{col}2="Pass"', "green")
def pace_rules(ws, col="AB"):
    rng = f"{col}2:{col}{LAST}"
    for v, k in [("On pace", "green"), ("In progress", "blue"), ("Rushed", "orange"), ("Held back", "red")]:
        cf(ws, rng, f'{col}2="{v}"', k)
def check_rules(ws, col="AN"):
    rng = f"{col}2:{col}{LAST}"
    cf(ws, rng, f'LEFT({col}2,5)="CHECK"', "red", True)
    cf(ws, rng, f'{col}2="All signed off"', "green")

# PIT TRACKER (cell rules first = higher priority; whole-row rule last)
for col in ["M", "O"]:
    rt_rules(T, col)
for col in ["U", "V"]:
    rng = f"{col}2:{col}{LAST}"
    cf(T, rng, f'AND($A2<>"",ISNUMBER({col}2),{col}2>=4)', "red")
    cf(T, rng, f'AND($A2<>"",ISNUMBER({col}2),{col}2>=1)', "yellow")
    cf(T, rng, f'AND($A2<>"",ISNUMBER({col}2),{col}2=0)', "green")
for v, k in [("NOT STARTED", "gray"), ("IN PROGRESS", "blue"), ("ON HOLD", "yellow"), ("ON LEAVE", "purple"),
             ("COMPLETED", "green"), ("ON SCHEDULE", "teal"), ("NOT APPLICABLE", "dkgray")]:
    cf(T, f"H2:H{LAST}", f'TRIM(H2)="{v}"', k)
for v, k in [("ACTIVE", "blue"), ("COMPLETED", "green"), ("TERMINATED", "red")]:
    cf(T, f"K2:K{LAST}", f'TRIM(K2)="{v}"', k)
cf(T, f"G2:G{LAST}", 'TRIM(G2)="PIT - COMPLETED"', "gray")
cf(T, f"G2:G{LAST}", 'LEFT(G2,6)="Campus"', "blue")
cf(T, f"G2:G{LAST}", 'OR(LEFT(G2,3)="PIT",LEFT(G2,2)="FZ")', "green")
pace_rules(T)
cf(T, f"AL2:AL{LAST}", 'AND($AJ2<>"",$AK2=$AJ2)', "green")
cf(T, f"AL2:AL{LAST}", 'AND($AJ2<>"",N($AK2)<N($AJ2))', "yellow")
so = f"AC2:AI{LAST}"
req = f'INDEX(LIST!R$2:R$15,${C["REQ ROW"]}2)'
cf(T, so, f'AND($A2<>"",${C["REQ ROW"]}2<>"",AC2<>"",IFERROR({req}="X",FALSE))', "green")
cf(T, so, f'AND($A2<>"",${C["REQ ROW"]}2<>"",AC2="",IFERROR({req}="X",FALSE))', "ltred")
cf(T, so, f'AND($A2<>"",${C["REQ ROW"]}2<>"",IFERROR({req}<>"X",FALSE))', "gray")
check_rules(T)
cf(T, f"F2:F{LAST}", 'AND(TRIM($K2)="ACTIVE",ISNUMBER(F2),F2>=8)', "orange")
cf(T, f"F2:F{LAST}", 'AND(TRIM($K2)="ACTIVE",ISNUMBER(F2),F2>=6)', "yellow")

# CORRECTIONS LOG
for rng, c0 in [(f"G2:J{LAST}", "G2"), (f"M2:P{LAST}", "M2")]:
    cf(G, rng, f'OR(ISNUMBER(SEARCH("Auto Fail",{c0})),LEFT({c0},15)="Safety Absolute")', "red")
    cf(G, rng, f'{c0}<>""', "yellow")
for col in ["E", "K"]:
    rng = f"{col}2:{col}{LAST}"
    cf(G, rng, f'ISNUMBER(SEARCH("Auto Fail",{col}2))', "red")
    cf(G, rng, f'ISNUMBER(SEARCH("Fail - 4",{col}2))', "orange")
    cf(G, rng, f'ISNUMBER(SEARCH("Coaching",{col}2))', "blue")
    cf(G, rng, f'TRIM({col}2)="Clean Pass"', "clean", True)
    cf(G, rng, f'LEFT({col}2,4)="Pass"', "green")

# TRAINER ANALYTICS
ta_last = 4 + NT - 1
A.conditional_formatting.add(f"J4:J{ta_last}", ColorScaleRule(start_type="num", start_value=0.6, start_color="F8696B",
    mid_type="num", mid_value=0.75, mid_color="FFEB84", end_type="num", end_value=0.9, end_color="63BE7B"))
A.conditional_formatting.add(f"M4:M{ta_last}", ColorScaleRule(start_type="num", start_value=0.1, start_color="63BE7B",
    mid_type="num", mid_value=0.25, mid_color="FFEB84", end_type="num", end_value=0.4, end_color="F8696B"))
cf(A, f"H4:H{ta_last}", 'AND(ISNUMBER(H4),H4>0)', "red")
cf(A, f"I4:I{ta_last}", 'AND(ISNUMBER(I4),I4>0)', "orange")
cf(A, f"P4:Q{ta_last}", 'AND(ISNUMBER(P4),P4>0)', "orange")
for i in range(NT):
    r = g0 + 1 + i
    A.conditional_formatting.add(f"B{r}:I{r}", ColorScaleRule(start_type="num", start_value=0, start_color="FFFFFF",
        mid_type="percentile", mid_value=50, mid_color="FFEB84", end_type="max", end_color="F8696B"))

# DASHBOARD
cf(D, "B5", 'AND(ISNUMBER(B5),B5>0)', "red", True)       # Open Safety Retests
cf(D, "B6", 'AND(ISNUMBER(B6),B6>0)', "orange", True)    # Open Coaching Retests
cf(D, f"E11:E{10+len(TEAMS)}", 'AND(ISNUMBER(E11),E11>0)', "orange")
assert D["A5"].value == "Open Safety Retests" and D["A6"].value == "Open Coaching Retests"

# DAILY SUMMARY
assert Y.cell(a0 + 2, 1).value == "Road tests passed" and Y.cell(a0 + 3, 1).value == "Road tests failed"
cf(Y, f"B{a0+2}", f"AND(ISNUMBER(B{a0+2}),B{a0+2}>0)", "green", True)
cf(Y, f"B{a0+3}", f"AND(ISNUMBER(B{a0+3}),B{a0+3}>0)", "red", True)

# Spill tabs
for nm in ["COMPLETED", "TERMINATED", "ON LEAVE"]:
    W = S[nm]
    rt_rules(W, "M"); rt_rules(W, "O"); pace_rules(W); check_rules(W)

# v3 incident colors
for col in [C[h] for h in ["INCIDENTS", "IMPACTS", "NEAR MISSES", "CHECKLIST FAILS"]]:
    cf(T, f"{col}2:{col}{LAST}", f'AND($A2<>"",ISNUMBER({col}2),{col}2>0)', "red")
op = C["OPEN PAPERWORK"]
cf(T, f"{op}2:{op}{LAST}", f'AND($A2<>"",ISNUMBER({op}2),{op}2>0)', "red", True)
for v, k in [("Incident", "red"), ("Impact", "red"), ("Near Miss", "orange"), ("Checklist Failure", "yellow")]:
    cf(I, f"H2:H{ILAST}", f'$H2="{v}"', k)
cf(I, f"U2:U{ILAST}", '$U2="Open"', "red", True)
cf(I, f"U2:U{ILAST}", '$U2="Complete"', "green")
cf(I, f"R2:R{ILAST}", '$R2="Teaching gap"', "red", True)
cf(I, f"R2:R{ILAST}", '$R2="Follow up"', "orange")
cf(I, f"R2:R{ILAST}", '$R2="OK"', "green")
cf(I, f"V2:V{ILAST}", 'AND(ISNUMBER($V2),$V2>=7)', "red", True)
cf(I, f"V2:V{ILAST}", 'AND(ISNUMBER($V2),$V2>=3)', "orange")
cf(I, f"W2:W{ILAST}", '$W2<>""', "gray")
cf(I, f"N2:O{ILAST}", '$H2="Checklist Failure"', "gray")
cf(I, f"P2:Q{ILAST}", 'OR($H2="Incident",$H2="Impact",$H2="Near Miss")', "gray")
cf(A, f"R4:S{ta_last}", 'AND(ISNUMBER(R4),R4>0)', "red")
cf(A, f"T4:T{ta_last}", 'AND(ISNUMBER(T4),T4>0)', "orange")
cf(A, f"U4:U{ta_last}", 'AND(ISNUMBER(U4),U4>0)', "yellow")
cf(A, f"V4:V{ta_last}", 'AND(ISNUMBER(V4),V4>0)', "red", True)
cf(A, f"W4:W{ta_last}", 'AND(ISNUMBER(W4),W4>0)', "red", True)
cf(D, "H17", 'AND(ISNUMBER(H17),H17>0)', "red", True)
cf(D, "J11:J15", 'AND(ISNUMBER(J11),J11>0)', "orange")
for i in range(4):
    cf(Y, f"E{a0+1+i}", f'AND(ISNUMBER(E{a0+1+i}),E{a0+1+i}>0)', "red" if i < 2 else ("orange" if i == 2 else "yellow"))

# Team colors
TEAMC = [("FZ teams (FZ FL, FZ SELECTOR, FZ INVENTORY, FZ SANITATION)", None, "BDD7EE", "1F4E78"),
         ("FULLCASE, FULL CASE FL", ["FULLCASE", "FULL CASE FL"], "C6EFCE", "006100"),
         ("MAINTENANCE", ["MAINTENANCE"], "FFF2CC", "7F6000"),
         ("DRY LOADER", ["DRY LOADER"], "E4DFEC", "5B2C6F"),
         ("DRY INVENTORY, DRY INVENTORY (3RD)", ["DRY INVENTORY", "DRY INVENTORY (3RD)"], "FCE4D6", "974706"),
         ("DRY TUGGER (F), DRY TUGGER (M)", ["DRY TUGGER (F)", "DRY TUGGER (M)"], "F8CBAD", "843C0C"),
         ("DRY SANITATION", ["DRY SANITATION"], "D9D9D9", "3A3A3A"),
         ("S&R DRY FL", ["S&R DRY FL"], "CCF2F2", "0B5563")]
def team_cf(ws, rng, key, guard=None):
    for _, teams, bg, fg in TEAMC:
        fx = f'LEFT(TRIM({key}),2)="FZ"' if teams is None else "OR(" + ",".join(f'TRIM({key})="{t}"' for t in teams) + ")"
        if guard:
            fx = f"AND({guard},{fx})"
        ws.conditional_formatting.add(rng, FormulaRule(formula=[fx], fill=PatternFill("solid", fgColor=bg, bgColor=bg),
                                                       font=Font(color=fg)))
# cell/status rules above were added first = higher priority; team row fill below them
team_cf(T, f"A2:{VIS_LAST}{LAST}", "$C2", '$A2<>""')
T.conditional_formatting.add(f"A2:{VIS_LAST}{LAST}", FormulaRule(formula=['AND($A2<>"",TRIM($K2)="TERMINATED")'],
                             font=Font(color="808080", italic=True)))   # lowest: text style only
team_cf(D, f"A11:E{10 + len(TEAMS)}", "$A11")
team_cf(Y, f"A7:F{6 + len(TEAMS)}", "$A7")
for nm in ["COMPLETED", "TERMINATED", "ON LEAVE"]:
    team_cf(S[nm], f"A2:{VIS_LAST}{LAST}", "$C2", '$A2<>""')
team_cf(I, f"A2:W{ILAST}", "$E2", '$C2<>""')
team_cf(L, "C2:C15", "C2")
team_cf(L, "Q2:Q15", "Q2")
assert D["A11"].value == TEAMS[0] and Y["A7"].value == TEAMS[0]

# SETUP legend
U["C1"] = "COLOR LEGEND"; U["C1"].font = BOLD
legend = [("green", "Pass / Completed / On pace / signed off"), ("yellow", "Pass w/ Corrections / 1-3 corrections / On Hold / partly signed / week 6-7"),
          ("orange", "Fail - 4+ Corrections / Rushed / week 8+ / coaching flags"), ("red", "Auto Fail / 4+ corrections / Terminated / Held back / CHECK"),
          ("ltred", "SO date required but still empty"), ("blue", "Active / In Progress / Campus South"),
          ("purple", "On Leave"), ("teal", "On Schedule"), ("clean", "Clean Pass (Corrections Log category, no issues at all)"), ("dkgray", "Not Applicable"), ("gray", "Not Started / PIT - COMPLETED / equipment not required"),
          (None, "Gray italic row = TERMINATED")]
for i, (k, t) in enumerate(legend):
    c = U.cell(2 + i, 3, t)
    if k:
        bg, fg = PAL[k]
        c.fill, c.font = PatternFill("solid", fgColor=bg), Font(color=fg)
    else:
        c.font = Font(color="808080", italic=True)
tk = 2 + len(legend) + 1
U.cell(tk, 3, "TEAM COLORS").font = BOLD
for i, (lbl, _, bg, fg) in enumerate(TEAMC):
    c = U.cell(tk + 1 + i, 3, lbl)
    c.fill, c.font = PatternFill("solid", fgColor=bg), Font(color=fg)
U.column_dimensions["B"].width = 3
U.column_dimensions["C"].width = 70


wb.save(OUT)

# ---------------- post-process: dynamic array metadata ----------------
if not TEST:
    META = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<metadata xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
            'xmlns:xda="http://schemas.microsoft.com/office/spreadsheetml/2017/dynamicarray">'
            '<metadataTypes count="1"><metadataType name="XLDAPR" minSupportedVersion="120000" copy="1" pasteAll="1" '
            'pasteValues="1" merge="1" splitFirst="1" rowColShift="1" clearFormats="1" clearComments="1" assign="1" '
            'coerce="1" cellMeta="1"/></metadataTypes><futureMetadata name="XLDAPR" count="1"><bk><extLst>'
            '<ext uri="{bdbb8cdc-fa1e-496e-a857-3c3f30c029c3}"><xda:dynamicArrayProperties fDynamic="1" fCollapsed="0"/>'
            '</ext></extLst></bk></futureMetadata><cellMetadata count="1"><bk><rc t="1" v="0"/></bk></cellMetadata></metadata>')
    zin = zipfile.ZipFile(OUT)
    files = {n: zin.read(n) for n in zin.namelist()}
    zin.close()
    wbx = files["xl/workbook.xml"].decode()
    rels = files["xl/_rels/workbook.xml.rels"].decode()
    # map sheet name -> file
    sid = dict(re.findall(r'<sheet[^>]*name="([^"]+)"[^>]*r:id="(rId\d+)"', wbx.replace("&amp;", "&")))
    tgt = dict((rid, t) for t, rid in re.findall(r'Target="([^"]+)"[^>]*Id="(rId\d+)"', rels))
    tgt.update(dict(re.findall(r'Id="(rId\d+)"[^>]*Target="([^"]+)"', rels)))
    for sheet, cell in SPILLS:
        p = tgt[sid[sheet]].lstrip("/")
        p = p if p.startswith("xl/") else "xl/" + p
        x = files[p].decode()
        new, k = re.subn(rf'<c r="{cell}"(?![^>]*cm=)', f'<c r="{cell}" cm="1"', x, count=1)
        assert k == 1 and f'<f t="array" ref="{cell}">' in new, (sheet, cell)
        files[p] = new.encode()
    ids = [int(i) for i in re.findall(r'Id="rId(\d+)"', rels)]
    rels = rels.replace("</Relationships>",
                        f'<Relationship Id="rId{max(ids)+1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/sheetMetadata" Target="metadata.xml"/></Relationships>')
    files["xl/_rels/workbook.xml.rels"] = rels.encode()
    ct = files["[Content_Types].xml"].decode()
    ct = ct.replace("</Types>", '<Override PartName="/xl/metadata.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheetMetadata+xml"/></Types>')
    files["[Content_Types].xml"] = ct.encode()
    files["xl/metadata.xml"] = META.encode()
    tmp = OUT + ".tmp"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for n in ["[Content_Types].xml"] + [n for n in files if n != "[Content_Types].xml"]:
            z.writestr(n, files[n])
    os.replace(tmp, OUT)
print("saved", OUT, "spills:", SPILLS)
