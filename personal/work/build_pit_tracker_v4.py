"""Build PIT_TRACKER_v4.xlsx (template, no trainee data).

Usage: python3 build_pit_tracker_v4.py OUT.xlsx [--test]
--test adds fake trainees / log rows / incidents / audits and writes spill formulas with fixed ranges
so LibreOffice can recalc them for QA. Never ship a --test build.
"""
import sys, re, zipfile, os, datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as CL
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.formula import ArrayFormula
from openpyxl.formatting.rule import FormulaRule, ColorScaleRule
from openpyxl.workbook.defined_name import DefinedName

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]
TEST = "--test" in sys.argv
N = 1000            # tracker rows
LAST = N + 1
LOGN = 4000         # corrections log rows (one per road test per machine)
LLAST = LOGN + 1
IN_ROWS = 2000      # incident rows
ILAST = IN_ROWS + 1
AUD_N = 500         # trainer audit rows
AUD0 = 7            # first audit data row (header on row 6)
ALAST = AUD0 + AUD_N - 1
LR = 41             # last LIST row for teams / ReqTable / TRAINING FOR (40 rows)

GREEN = PatternFill("solid", fgColor="00B050")        # automatic (formula) header
DKGREEN = PatternFill("solid", fgColor="375623")      # you type it
BLUE = PatternFill("solid", fgColor="2F5597")         # the flow fills it
GREY = PatternFill("solid", fgColor="808080")         # hidden helper
LTGREEN = PatternFill("solid", fgColor="E2EFDA")
HFONT = Font(bold=True, color="FFFFFF")
TFONT = Font(bold=True, size=14, color="375623")
BOLD = Font(bold=True)
WRAP = Alignment(wrap_text=True, vertical="center", horizontal="center")
TOPWRAP = Alignment(wrap_text=True, vertical="top")
DATEF = "m/d/yyyy"
DTF = "m/d/yyyy h:mm AM/PM"
TIMEF = "h:mm AM/PM"
HIDE0 = "General;-General;;@"
PT = "'PIT TRACKER'!"
LG = "'CORRECTIONS LOG'!"
TA = "'TRAINER AUDIT'!"

# ---------------- LIST data ----------------
PHASES = ["Campus South PIT - End Rider", "Campus South PIT - Center Rider", "Campus South PIT - Dock Truck",
          "Campus South PIT - Reach Truck", "Campus South PIT - Cherry-picker", "Campus South PIT - Sit Down Lift",
          "PIT - End Rider", "PIT - Center Rider", "PIT - Dock Truck", "PIT - Reach Truck", "PIT - Cherry-picker",
          "PIT - Sit Down Lift", "PIT - Road Test", "FZ PIT - Selection", "FZ PIT - Forklift", "FZ PIT - Road Test",
          "PIT - COMPLETED"]
TRAINERS = [f"TRAINER {i}" for i in range(1, 14)] + ["BACKUP"]
TEAMS = ["DRY INVENTORY", "DRY INVENTORY (3RD)", "DRY LOADER", "DRY SANITATION", "DRY TUGGER (F)", "DRY TUGGER (M)",
         "FULLCASE", "FULL CASE FL", "FZ FL", "FZ SELECTOR", "FZ INVENTORY", "FZ SANITATION", "MAINTENANCE", "S&R DRY FL",
         "FZ RECEIVING", "FZ CHERRYPICK", "SUPERVISOR", "MANAGER", "CROSSTRAIN"]
VARIABLE = ["SUPERVISOR", "MANAGER", "CROSSTRAIN"]
SCH = ["A", "B", "C", "D"]
HIRE = ["New Hire", "Rehire", "INTERNAL TRANSFER"]
PSTAT = ["NOT STARTED", "IN PROGRESS", "ON SCHEDULE", "ON HOLD", "ON LEAVE", "COMPLETED", "NOT APPLICABLE"]
CSTAT = ["ACTIVE", "COMPLETED", "TERMINATED"]
RTCAT = ["Safety", "Coaching", "Clean Pass"]
# Forklift (FL) IS the reach truck at this site: one machine, forklift form, 25 min.
FLRT = "Forklift_Reach_Truck"
PITTYPES = ["End_Rider_Pallet_Jack", "Center_Rider_Pallet_Jack", FLRT, "Dock_Truck", "Sit_Down_Lift", "Cherry_Picker"]
EQUIP = ["END RIDER", "CENTER RIDER", "FORKLIFT (REACH TRUCK)", "DOCK TRUCK", "CHERRY PICKER", "SIT DOWN LIFT"]
NE = len(EQUIP)
REQ_LAST = CL(17 + NE)   # last ReqTable column (W)
PIT_OF = {"END RIDER": "End_Rider_Pallet_Jack", "CENTER RIDER": "Center_Rider_Pallet_Jack", "FORKLIFT (REACH TRUCK)": FLRT,
          "DOCK TRUCK": "Dock_Truck", "SIT DOWN LIFT": "Sit_Down_Lift", "CHERRY PICKER": "Cherry_Picker"}
TIME_LIMIT = {"End_Rider_Pallet_Jack": 25, "Center_Rider_Pallet_Jack": 25, FLRT: 25, "Dock_Truck": 23,
              "Sit_Down_Lift": 23, "Cherry_Picker": "None"}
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
REQ = {  # team -> equipment indexes required (EQUIP order)
    "DRY INVENTORY": [0, 2, 4], "DRY INVENTORY (3RD)": [0, 2, 4], "DRY LOADER": [0, 3], "DRY SANITATION": [0, 3],
    "DRY TUGGER (F)": [0, 3], "DRY TUGGER (M)": [0, 3], "FULLCASE": [1], "FULL CASE FL": [1, 2], "FZ FL": [0, 2],
    "FZ SELECTOR": [0], "FZ INVENTORY": [0, 2, 4], "FZ SANITATION": [0, 3], "MAINTENANCE": [0, 1, 2, 3, 4, 5],
    "S&R DRY FL": [0, 2], "FZ RECEIVING": [0, 2, 4], "FZ CHERRYPICK": [4],
    "SUPERVISOR": [], "MANAGER": [], "CROSSTRAIN": []}
for j, e in enumerate(EQUIP):          # single-machine rows, used through TRAINING FOR
    REQ[e] = [j]
REQ_ROWS = TEAMS + EQUIP
TRAINING_FOR = [t for t in TEAMS if t not in VARIABLE] + EQUIP
assert len(REQ_ROWS) <= LR - 1 and len(TEAMS) <= LR - 1

# ---------------- Road Test Corrections List (from the DC road test forms) ----------------
AF = "Safety Absolute: Auto Fail - "
GEN_AUTOFAIL = [AF + "Running a stop sign",
                AF + "Entering or exiting an aisle without slowing and horn",
                AF + "Double doors / transit way without horn or slowing",
                AF + "Passing an associate without horn",
                AF + "Striking any fixed object or person",
                AF + "Near miss where the associate is at fault",
                AF + "Losing control or being thrown from the equipment",
                AF + "Violating the Safety Absolutes"]
TIME_AF = AF + "Exceeded the time limit"
ROUTE = [  # battery room to battery room, all machines with a form
    "Battery/Charge: Did not select a charged machine",
    "Battery/Charge: Did not demonstrate plugging the battery in (start, battery room)",
    "PPE/Battery: Did not stop before exiting the battery room",
    "PPE/Battery: Did not check the mirror for oncoming traffic exiting the battery room",
    "PPE/Battery: No horn exiting the battery room",
    "Maneuvering: Did not proceed with caution toward the Full Case locker",
    "Pedestrian: Did not proceed with caution through the transit way / QC audit station",
    "Pedestrian: Did not acknowledge crossing pedestrians (transit way / QC audit station)",
    "Maneuvering: Did not follow the flow of traffic (94 / 95 aisles)",
    "Staging: Did not stop and look both ways at the back wall (94 / 95 aisles)",
    "Staging: Did not stop and look both ways at the aisle end before turning right",
    "Maneuvering: Did not proceed right with caution at the aisle end",
    "Course: Hit a cone or pallet in the figure 8 (300 dock) - figure 8 started over",
    "Course: Did not complete the figure 8 around the cones / pallets (300 dock)",
    "Course: Correction on clearance around obstacles (Cones / Pallets)",
    "Maneuvering: Did not follow the flow of traffic (200 dock / 17 / 18 aisles)",
    "Hazard: Poor maneuvering around the obstacles with the load (18 aisle congestion test)",
    "Hazard: Did not look both ways at the 18 aisle end",
    "Staging: Did not look both ways before crossing a middle break (38 / 39 / 40 aisles)",
    "Pedestrian: No horn before crossing a middle break (38 / 39 / 40 aisles)",
    "Staging: Did not stop at the 40 aisle end",
    "Maneuvering: Did not proceed with caution at the 40 aisle end",
    "Course: Did not follow the road test route as directed",
    "Load Handling: Did not drop and stage the pallets at the designated spot",
    "Load Handling: Did not stage the pallets the same way they were found",
    "PPE/Battery: Did not use the mirrors returning to the battery room",
    "PPE/Battery: No horn entering the battery room",
    "Battery/Charge: Did not park properly in the battery room",
    "Battery/Charge: Did not demonstrate plugging the battery in (end, battery room)",
    "Coaching: Unsafe behavior or incorrect operation corrected by the evaluator",
]
PJ = ["Pre-Trip: Paper safety card check incomplete or incorrect",
      "Pre-Trip: Did not sign the safety card before leaving the battery room",
      "Load Handling: Did not stage the first wrapped Chep stack in front of the other",
      "Load Handling: Did not drop the forks and drive into both stacks at once (carry two stacks)",
      "Load Handling: Did not back halfway out leaving the forks in the front stack",
      "Load Handling: Did not stage the front stack beside the other at the end",
      "Coasting: Did not stop before dismounting to coast (aisle 17)",
      "Coasting: Unsafe dismount or mount",
      "Coasting: Did not demonstrate the coast function",
      "Coasting: Did not stay an arm's length from the equipment and racking while coasting",
      "Coasting: Did not stop at mid-aisle before remounting",
      "Coasting: Did not look both ways and horn before continuing after coasting",
      "Coaching: Other site-specific road test coaching (pallet jack)",
      AF + "Exited the battery room without the safety inspection",
      AF + "Exited the battery room without signing the safety card",
      AF + "Striking a fixed object or person with the pallet jack",
      AF + "Losing control of the pallet jack"]
FL = ["Pre-Trip: IWarehouse inspection incomplete or incorrect",
      "Load Handling: Did not place the first stack on top of the second straight and flush",
      "Load Handling: Did not carry the combined stack correctly",
      "Replenishment: Did not stop before dropping the load on the 39 aisle",
      "Replenishment: Did not slowly lower the load to the floor and back out (39 aisle)",
      "Replenishment: Did not place the top stack in the top slot double-deep location (example 39030N)",
      "Replenishment: Did not lower the forks to the floor after the put-away",
      "Replenishment: Did not bring the stack back down and rebuild one combined stack",
      "Load Handling: Did not split the stack in half at the 300 dock (top stack beside the bottom)",
      "Coaching: Other site-specific road test coaching (forklift / reach truck)",
      AF + "Exited the battery room without the IWarehouse inspection",
      AF + "Missed an IWarehouse inspection question"]
CP = ["Pre-Trip: IWarehouse inspection incomplete or incorrect",
      "Load Handling: Did not pick up and lock in the wrapped pallet stack (300 dock)",
      "Replenishment: Did not line up to the reserve racking at the designated Full Case location",
      "Replenishment: Did not come to a complete stop before raising",
      "Replenishment: Did not raise to the designated top reserve location",
      "Load Handling: Did not drop the pallets back at the designated area (doors 200 to 205)",
      "Coaching: Other site-specific road test coaching (cherry picker)",
      AF + "Exited the battery room without the IWarehouse inspection",
      AF + "Missed an IWarehouse inspection question"]
DK = ["Pre-Trip: Inspection card / IWarehouse inspection incomplete or incorrect",
      "Pre-Trip: Did not sign the inspection card before leaving the battery room",
      "Load Handling: Did not load both stacks into the trailer and stage them side by side",
      "Load Handling: Did not take the stacks out of the trailer one at a time",
      "Load Handling: Did not set the 2nd stack on top of the 1st to make one combined stack",
      "Load Handling: Did not split the stack in half at the 300 dock",
      "Coaching: Other site-specific road test coaching (dock truck / sit down lift)",
      AF + "Exited the battery room without the inspection",
      AF + "Missed an IWarehouse inspection question or did not fill out the inspection card properly",
      AF + "Did not check the dock plate is down and the trailer locked before entering or exiting the trailer",
      AF + "Damaged the trailer"]
RT_GENERAL = ["Battery/Charge: Did not select a charged machine",
              "Course: Correction on clearance around obstacles (Cones / Pallets)",
              "Coaching: Unsafe behavior or incorrect operation corrected by the evaluator",
              "Coaching: Other site-specific road test coaching (reach truck)",
              AF + "Exited the battery room without the inspection"]


def dedupe(xs):
    out = []
    for x in xs:
        if x not in out:
            out.append(x)
    return out


def ordered(specific, timed, general_af):
    body = specific[:]
    af = [x for x in body if "Auto Fail" in x]
    rest = [x for x in body if "Auto Fail" not in x]
    allaf = af + general_af + ([TIME_AF] if timed else [])
    if specific is RT_GENERAL:
        return dedupe(rest + allaf)
    pre = [x for x in rest if x.startswith("Pre-Trip")]
    return dedupe(pre + ROUTE + [x for x in rest if x not in pre] + allaf)


PJ_GEN = [x for x in GEN_AUTOFAIL if "Striking any" not in x and "Losing control" not in x]   # PJ has its own wording
CORR = {
    "End_Rider_Pallet_Jack": ordered(PJ, True, PJ_GEN),
    "Center_Rider_Pallet_Jack": ordered(PJ, True, PJ_GEN),
    FLRT: ordered(FL, True, GEN_AUTOFAIL),
    "Dock_Truck": ordered(DK, True, GEN_AUTOFAIL),
    "Sit_Down_Lift": ordered(DK, True, GEN_AUTOFAIL),
    "Cherry_Picker": ordered(CP, False, GEN_AUTOFAIL),
}
LBLS = [l for l, _ in LABELS]
for k, xs in CORR.items():
    for x in xs:
        assert x.split(":")[0] in LBLS, (k, x)
        assert "\u2014" not in x
    assert len(xs) <= 79, (k, len(xs))
SAFETY_COL = dedupe(GEN_AUTOFAIL + [TIME_AF] + [x for k in CORR for x in CORR[k] if "Auto Fail" in x])
COACH_COL = dedupe([x for x in ROUTE if x.startswith("Coaching")] + [x for k in CORR for x in CORR[k] if x.startswith("Coaching")])

# ---------------- workbook ----------------
wb = Workbook()
names = ["HOW TO USE (DAILY)", "PIT TRACKER", "CORRECTIONS LOG", "INCIDENTS", "TRAINER AUDIT", "DAILY SUMMARY",
         "DASHBOARD", "TRAINER ANALYTICS", "COMPLETED", "TERMINATED", "ON LEAVE", "Road Test Corrections List", "LIST",
         "SETUP", "V3 TRACKER", "V3 LOG", "V3 INCIDENTS"]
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
header(L, 1, 17, ["TEAM"] + EQUIP)          # ReqTable Q1:X41
for r, t in enumerate(REQ_ROWS):
    L.cell(r + 2, 17, t)
    for j in REQ[t]:
        L.cell(r + 2, 18 + j, "X").alignment = Alignment(horizontal="center")
tab = Table(displayName="ReqTable", ref=f"Q1:{REQ_LAST}{LR}")
tab.tableStyleInfo = TableStyleInfo(name="TableStyleLight1", showRowStripes=True)
L.add_table(tab)
INCTYPES = ["Incident", "Impact", "Near Miss", "Checklist Failure"]
INCLOC = ["Campus South", "Main"]
ACTIONS = ["Coaching", "Retrained", "Re-test", "Write-up", "Removed from equipment", "Other"]
for ci, (h, vals) in enumerate([("INC TYPE", INCTYPES), ("LOCATION", INCLOC), ("ACTION TAKEN", ACTIONS),
                                ("YES/NO", ["Yes", "No"]), ("EQUIPMENT", EQUIP)]):
    header(L, 1, 28 + ci, [h])                # AB:AF
    for i, v in enumerate(vals):
        L.cell(i + 2, 28 + ci, v)
    L.column_dimensions[CL(28 + ci)].width = 22
header(L, 1, 34, ["TRAINING FOR"])           # AH
for i, v in enumerate(TRAINING_FOR):
    L.cell(i + 2, 34, v)
header(L, 1, 36, ["PIT TYPE", "EQUIPMENT", "TIME LIMIT (MIN)", "NOTE"])   # AJ:AM time limits
for i, p in enumerate(PITTYPES):
    L.cell(i + 2, 36, p)
    L.cell(i + 2, 37, [e for e in EQUIP if PIT_OF[e] == p][0])
    L.cell(i + 2, 38, TIME_LIMIT[p]).alignment = Alignment(horizontal="center")
    L.cell(i + 2, 39, {"End_Rider_Pallet_Jack": "Pallet jack (Standard / End Rider form)",
                       "Center_Rider_Pallet_Jack": "Pallet jack (Center Rider form)",
                       "Dock_Truck": "Dock Lift / Sit Down Lift form", "Sit_Down_Lift": "Dock Lift / Sit Down Lift form",
                       "Cherry_Picker": "No time limit on the form",
                       FLRT: "Forklift form (the forklift is the reach truck here)"}[p])
L["AJ10"] = ("Time limits exclude idle time outside the operator's control (congestion, waiting on other operators). "
             "Type that idle time in IDLE MIN on the Corrections Log.")
L["AJ10"].alignment = TOPWRAP
L.merge_cells("AJ10:AM12")
for ci, (h, vals) in enumerate([("ROAD TEST #", [1, 2]), ("", []), ("AUDIT SCORE", [1, 2, 3, "N/O", "N/A"]),
                                ("PHASE", ["PIT", "OTJ"]), ("FEEDBACK DISCUSSED", ["Yes", "No", "Pending"]),
                                ("FOLLOW-UP", ["Not needed", "Planned"])]):
    if not h:
        continue
    header(L, 1, 41 + ci, [h])                # AO, AQ, AR, AS, AT
    for i, v in enumerate(vals):
        L.cell(i + 2, 41 + ci, v)
    L.column_dimensions[CL(41 + ci)].width = 14
L["Z1"] = "Notes"; L["Z1"].font = BOLD
L["Z2"] = "Type real trainer names over TRAINER 1..13 in column B (add more below, up to row 30)."
L["Z3"] = "Labels in K are the text before the colon in each correction (e.g. 'Pedestrian:'). Buckets in L must match N."
L["Z4"] = ("ReqTable (Q:X): X = that team must be signed off on that equipment. Rows below the teams are the single "
           "machines used by TRAINING FOR. Add new teams in an empty row (up to row 41) and in column C.")
L["Z5"] = "TRAINING FOR (AH): job teams + single machines. SUPERVISOR / MANAGER pick a job, CROSSTRAIN picks one machine."
L["Z6"] = "Bucket order in N is used by hidden tracker columns; rename text freely, do not reorder."
for c, w in zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", [32, 16, 22, 6, 11, 14, 14, 13, 26, 2, 16, 26, 2, 26, 70, 2,
                                                22, 11, 13, 11, 11, 12, 14, 14, 2, 60]):
    L.column_dimensions[c].width = w
for c, w in zip(["AH", "AJ", "AK", "AL", "AM"], [22, 26, 16, 12, 34]):
    L.column_dimensions[c].width = w

# ---------------- Road Test Corrections List ----------------
R = S["Road Test Corrections List"]
rheads = ["Category", "Safety", "Coaching"] + PITTYPES
header(R, 1, 1, rheads)
for i, v in enumerate(RTCAT):
    R.cell(i + 2, 1, v)
for i, v in enumerate(SAFETY_COL):
    R.cell(i + 2, 2, v)
for i, v in enumerate(COACH_COL):
    R.cell(i + 2, 3, v)
for j, p in enumerate(PITTYPES):
    for i, v in enumerate(CORR[p]):
        R.cell(i + 2, 4 + j, v)
for i in range(1, 11):
    R.column_dimensions[CL(i)].width = 12 if i == 1 else 48
for row in R.iter_rows(min_row=2, max_row=80, max_col=10):
    for c in row:
        c.alignment = Alignment(wrap_text=True, vertical="top")
R["L1"] = "From the DC road test forms (12/2026). Each machine column is a named range (rows 2-80) used by the ISSUE dropdowns."
R["L2"] = "Keep 'Label:' at the start of each line (e.g. 'Pedestrian: ...') so buckets work."
R["L3"] = "Every automatic failure contains 'Auto Fail'; any issue with those words makes the road test an Auto Fail."
R["L4"] = "Add your own lines in the empty cells under a machine (up to row 80). FORKLIFT (REACH TRUCK) is one machine here."
R["L1"].font = BOLD
R.column_dimensions["L"].width = 100
R.freeze_panes = "A2"
for i, nm in enumerate(PITTYPES):
    col = CL(4 + i)
    wb.defined_names[nm] = DefinedName(nm, attr_text=f"'Road Test Corrections List'!${col}$2:${col}$80")

# ---------------- PIT TRACKER ----------------
T = S["PIT TRACKER"]
SO_COLS = ["SO " + e for e in EQUIP]
TH = (["BADGE", "NAME", "TEAM", "TRAINING FOR", "SCH", "HIRE TYPE", "WEEK", "PIT PHASE", "PIT STATUS", "HIRE DATE",
       "BEGINNING TRAINER", "MIDDLE TRAINER", "COMP STATUS", "RT1 DATE", "ROAD TEST", "RT2 DATE", "ROAD TEST 2",
       "SIGN OFF DATE", "ENDING TRAINER", "OPPORTUNITY", "ROADTEST SUMMARY", "ROADTEST SUMMARY 2", "RT1 CORRECTIONS",
       "RT2 CORRECTIONS", "MOVED TO PIT", "STATUS DATE", "DAYS CAMPUS SOUTH", "DAYS PIT", "PIT HOURS", "HOURS MISSED",
       "HOURS MADE UP", "HOURS BEHIND", "TRAINED HOURS", "PACE"] + SO_COLS +
      ["REQUIRED", "SIGNED", "EQUIP PROGRESS", "MISSING", "SIGN-OFF CHECK", "INCIDENTS", "IMPACTS", "NEAR MISSES",
       "CHECKLIST FAILS", "OPEN PAPERWORK", "NOTES"])
NVIS = len(TH)
HIDDEN = ["REQ KEY", "REQ ROW", "RT1 AUTO FAILS", "RT2 AUTO FAILS"] + [f"RT1 {b}" for b, _ in BUCKETS] + \
         [f"RT2 {b}" for b, _ in BUCKETS] + [f"ALL {b}" for b, _ in BUCKETS]
TH = TH + HIDDEN
C = {h: CL(i + 1) for i, h in enumerate(TH)}
VIS_LAST = C["NOTES"]
NCOL = len(TH)
INPUTS = ["BADGE", "NAME", "TEAM", "TRAINING FOR", "SCH", "HIRE TYPE", "PIT PHASE", "PIT STATUS", "HIRE DATE",
          "BEGINNING TRAINER", "MIDDLE TRAINER", "COMP STATUS", "RT1 DATE", "RT2 DATE", "SIGN OFF DATE",
          "ENDING TRAINER", "HOURS MISSED", "HOURS MADE UP", "NOTES"] + SO_COLS
FLOWCOLS = ["MOVED TO PIT", "STATUS DATE"]
header(T, 1, 1, TH, height=45)
for h in TH:
    cell = T[f"{C[h]}1"]
    cell.fill = DKGREEN if h in INPUTS else (BLUE if h in FLOWCOLS else (GREY if h in HIDDEN else GREEN))

# Corrections Log columns
GH = ["BADGE", "NAME", "BEG TRAINER", "MID TRAINER", "END TRAINER", "ROAD TEST #", "PIT TYPE", "CATEGORY",
      "START TIME", "END TIME", "IDLE MIN", "MINUTES", "TIME LIMIT", "OVER TIME", "COAST CERTIFIED", "ISSUE 1",
      "ISSUE 2", "ISSUE 3", "ISSUE 4", "NOTES", "CORRECTIONS", "AUTO FAIL", "TESTED", "ROW SUMMARY"] + \
     [f"B {b}" for b, _ in BUCKETS]
GC = {h: CL(i + 1) for i, h in enumerate(GH)}
GINPUT = ["BADGE", "CATEGORY", "START TIME", "END TIME", "IDLE MIN", "COAST CERTIFIED", "ISSUE 1", "ISSUE 2",
          "ISSUE 3", "ISSUE 4", "NOTES"]
GFLOW = ["ROAD TEST #", "PIT TYPE"]
GHIDDEN = ["TESTED", "ROW SUMMARY"] + [f"B {b}" for b, _ in BUCKETS]


def lg(h):
    c = GC[h]
    return f"{LG}${c}$2:${c}${LLAST}"


# Incidents columns
IH = ["INC ID", "DATE", "BADGE", "NAME", "TEAM", "BEG TRAINER", "MID TRAINER", "END TRAINER", "TYPE", "LOCATION",
      "EQUIPMENT", "CHARGED TO OVERRIDE", "CHARGED TO", "PAPERWORK REQUIRED", "PAPERWORK DONE", "TRAINEE STATEMENT", "TRAINER STATEMENT",
      "TRAINEE: TAUGHT CHECKLIST CORRECTLY?", "TRAINER: TAUGHT CHECKLIST CORRECTLY?", "ANSWERS MATCH",
      "ACTION TAKEN", "NOTES", "STATUS", "DAYS OPEN", "RETENTION"]
IC = {h: CL(i + 1) for i, h in enumerate(IH)}


def ir(h):
    c = IC[h]
    return f"INCIDENTS!${c}$2:${c}${ILAST}"


def tr(h):
    c = C[h]
    return f"{PT}${c}$2:${c}${LAST}"


SUMMARY_CELLS = []


def row_formulas(r):
    a = f"$A{r}"
    x = lambda h: f"${C[h]}{r}"
    rq = x("REQ ROW")
    f = {}
    ENDX = (f'IF({x("SIGN OFF DATE")}<>"",{x("SIGN OFF DATE")},IF(AND(OR(TRIM({x("COMP STATUS")})="COMPLETED",'
            f'TRIM({x("COMP STATUS")})="TERMINATED"),ISNUMBER({x("STATUS DATE")})),INT({x("STATUS DATE")}),TODAY()))')
    hd, mv = x("HIRE DATE"), x("MOVED TO PIT")
    f["WEEK"] = f'=IF(OR({a}="",{hd}=""),"",INT(({ENDX}-{hd})/7)+1)'
    f["REQ KEY"] = f'=IF({a}="","",IF(TRIM({x("TRAINING FOR")})<>"",TRIM({x("TRAINING FOR")}),TRIM({x("TEAM")})))'
    m = f'MATCH({x("REQ KEY")},LIST!$Q$2:$Q${LR},0)'
    f["REQ ROW"] = (f'=IF(OR({a}="",{x("REQ KEY")}=""),"",IFERROR(IF(COUNTIF(INDEX(LIST!$R$2:${REQ_LAST}${LR},{m},0),"X")=0,"",'
                    f'{m}),""))')
    for t, date, cnt, res, summ, afc in [(1, "RT1 DATE", "RT1 CORRECTIONS", "ROAD TEST", "ROADTEST SUMMARY", "RT1 AUTO FAILS"),
                                         (2, "RT2 DATE", "RT2 CORRECTIONS", "ROAD TEST 2", "ROADTEST SUMMARY 2", "RT2 AUTO FAILS")]:
        key = f'{lg("BADGE")},{a},{lg("ROAD TEST #")},{t}'
        f[cnt] = f'=IF({a}="","",SUMIFS({lg("CORRECTIONS")},{key}))'
        f[afc] = f'=IF({a}="","",SUMIFS({lg("AUTO FAIL")},{key}))'
        cn = x(cnt)
        f[res] = (f'=IF(OR({a}="",{x(date)}=""),"",IF(N({x(afc)})>0,"Auto Fail",'
                  f'IF(N({cn})>=4,"Fail - 4+ Corrections",IF(N({cn})=0,"Pass","Pass w/ Corrections"))))')
        f[summ] = ("ARRAY", f'=IF({a}="","",_xlfn.TEXTJOIN(" || ",TRUE,IF(({lg("BADGE")}={a})*({lg("ROAD TEST #")}={t}),'
                            f'{lg("ROW SUMMARY")},"")))')
        for b, _ in BUCKETS:
            f[f"RT{t} {b}"] = f'=IF({a}="",0,SUMIFS({lg("B " + b)},{key}))'
    for b, _ in BUCKETS:
        f[f"ALL {b}"] = f"={C['RT1 ' + b]}{r}+{C['RT2 ' + b]}{r}"
    al = f"{C['ALL ' + BUCKETS[0][0]]}{r}:{C['ALL ' + BUCKETS[-1][0]]}{r}"
    f["OPPORTUNITY"] = f'=IF({a}="","",IF(SUM({al})=0,"",INDEX(LIST!$O$2:$O$9,MATCH(MAX({al}),{al},0))))'
    f["DAYS CAMPUS SOUTH"] = f'=IF(OR({a}="",{hd}=""),"",MAX(0,IF({mv}="",TODAY(),INT({mv}))-{hd}))'
    f["DAYS PIT"] = f'=IF(OR({a}="",{mv}=""),"",MAX(0,{ENDX}-INT({mv})))'
    f["PIT HOURS"] = f'=IF(OR({a}="",{hd}=""),"",MAX(0,NETWORKDAYS({hd}+1,{ENDX}))*8)'
    f["HOURS BEHIND"] = f'=IF({a}="","",MAX(0,N({x("HOURS MISSED")})-N({x("HOURS MADE UP")})))'
    f["TRAINED HOURS"] = f'=IF(OR({a}="",{x("PIT HOURS")}=""),"",MAX(0,{x("PIT HOURS")}-N({x("HOURS BEHIND")})))'
    ph = x("TRAINED HOURS")
    f["PACE"] = (f'=IF({ph}="","",IF({ph}>60,"Held back",IF(AND({ph}<40,{x("SIGN OFF DATE")}<>""),"Rushed",'
                 f'IF({ph}<40,"In progress","On pace"))))')
    reqrow = f"INDEX(LIST!$R$2:${REQ_LAST}${LR},{rq},0)"
    so_rng = f"{x(SO_COLS[0])}:{x(SO_COLS[-1])}"
    f["REQUIRED"] = f'=IF(OR({a}="",{rq}=""),"",COUNTIF({reqrow},"X"))'
    f["SIGNED"] = f'=IF(OR({a}="",{rq}=""),"",SUMPRODUCT(({reqrow}="X")*({so_rng}<>"")))'
    f["EQUIP PROGRESS"] = f'=IF({x("REQUIRED")}="","",{x("SIGNED")}&" of "&{x("REQUIRED")})'
    mparts = []
    for j in range(NE):
        lc = CL(18 + j)
        mparts.append(f'IF(AND(INDEX(LIST!${lc}$2:${lc}${LR},{rq})="X",{x(SO_COLS[j])}=""),", "&LIST!${lc}$1,"")')
    f["MISSING"] = (f'=IF({a}="","",IF({rq}="",IF({x("TEAM")}<>"","Pick TRAINING FOR",""),'
                    f'MID({"&".join(mparts)},3,500)))')
    rqd, sg = x("REQUIRED"), x("SIGNED")
    f["SIGN-OFF CHECK"] = (f'=IF({a}="","",IF(AND(TRIM({x("COMP STATUS")})="COMPLETED",{rqd}<>"",N({sg})<N({rqd})),'
                           f'"CHECK: "&{x("MISSING")},IF(AND({rqd}<>"",{sg}={rqd}),"All signed off","")))')
    for h, ty in [("INCIDENTS", "Incident"), ("IMPACTS", "Impact"), ("NEAR MISSES", "Near Miss"),
                  ("CHECKLIST FAILS", "Checklist Failure")]:
        f[h] = f'=IF({a}="","",COUNTIFS({ir("BADGE")},{a},{ir("TYPE")},"{ty}"))'
    f["OPEN PAPERWORK"] = f'=IF({a}="","",COUNTIFS({ir("BADGE")},{a},{ir("STATUS")},"Open"))'
    return f


DATECOLS = ["HIRE DATE", "RT1 DATE", "RT2 DATE", "SIGN OFF DATE", "MOVED TO PIT"] + SO_COLS
for r in range(2, LAST + 1):
    for h, fx in row_formulas(r).items():
        if isinstance(fx, tuple):
            T[f"{C[h]}{r}"] = ArrayFormula(f"{C[h]}{r}", fx[1])
        else:
            T[f"{C[h]}{r}"] = fx
    for h in DATECOLS:
        T[f"{C[h]}{r}"].number_format = DATEF
    T[f"{C['STATUS DATE']}{r}"].number_format = DTF
    for h in ["WEEK", "DAYS CAMPUS SOUTH", "DAYS PIT", "PIT HOURS", "RT1 CORRECTIONS", "RT2 CORRECTIONS",
              "HOURS BEHIND", "TRAINED HOURS"]:
        T[f"{C[h]}{r}"].number_format = "0"
    T[f"{C['NOTES']}{r}"].alignment = TOPWRAP
tab = Table(displayName="PITTrackerTable", ref=f"A1:{CL(NCOL)}{LAST}")
tab.tableStyleInfo = TableStyleInfo(name="TableStyleLight1", showRowStripes=True)
T.add_table(tab)
T.freeze_panes = "C2"
widths = {"BADGE": 10, "NAME": 22, "TEAM": 18, "TRAINING FOR": 18, "SCH": 6, "HIRE TYPE": 10, "WEEK": 7,
          "PIT PHASE": 28, "PIT STATUS": 13, "HIRE DATE": 11, "BEGINNING TRAINER": 15, "MIDDLE TRAINER": 15,
          "COMP STATUS": 12, "RT1 DATE": 11, "ROAD TEST": 20, "RT2 DATE": 11, "ROAD TEST 2": 20, "SIGN OFF DATE": 11,
          "ENDING TRAINER": 15, "OPPORTUNITY": 40, "ROADTEST SUMMARY": 60, "ROADTEST SUMMARY 2": 60,
          "MOVED TO PIT": 12, "STATUS DATE": 18, "MISSING": 28, "SIGN-OFF CHECK": 34, "EQUIP PROGRESS": 10,
          "NOTES": 60}
for h in TH:
    T.column_dimensions[C[h]].width = widths.get(h, 11)
for h in HIDDEN:
    T.column_dimensions[C[h]].hidden = True


def rng(h, last=LAST):
    return f"{C[h]}2:{C[h]}{last}"


dv_list(T, f"LIST!$C$2:$C${LR}", rng("TEAM"))
dv_list(T, f"LIST!$AH$2:$AH${LR}", rng("TRAINING FOR"))
dv_list(T, "LIST!$D$2:$D$5", rng("SCH"))
dv_list(T, "LIST!$E$2:$E$10", rng("HIRE TYPE"))
dv_list(T, "LIST!$A$2:$A$40", rng("PIT PHASE"))
dv_list(T, "LIST!$F$2:$F$12", rng("PIT STATUS"))
dv_list(T, "LIST!$B$2:$B$30", f'{rng("BEGINNING TRAINER")} {rng("MIDDLE TRAINER")} {rng("ENDING TRAINER")}')
dv_list(T, "LIST!$G$2:$G$4", rng("COMP STATUS"))

# ---------------- CORRECTIONS LOG ----------------
G = S["CORRECTIONS LOG"]
header(G, 1, 1, GH, height=40)
for h in GH:
    G[f"{GC[h]}1"].fill = DKGREEN if h in GINPUT else (BLUE if h in GFLOW else (GREY if h in GHIDDEN else GREEN))
g = lambda h, r: f"${GC[h]}{r}"
for r in range(2, LLAST + 1):
    a = f"$A{r}"
    m = f"MATCH({a},{PT}$A$2:$A${LAST},0)"
    for col, src in [("NAME", "NAME"), ("BEG TRAINER", "BEGINNING TRAINER"), ("MID TRAINER", "MIDDLE TRAINER"),
                     ("END TRAINER", "ENDING TRAINER")]:
        G[f"{GC[col]}{r}"] = f'=IF({a}="","",IFERROR(INDEX({tr(src)},{m})&"",""))'
    iss = f'{g("ISSUE 1", r)}:{g("ISSUE 4", r)}'
    G[f"{GC['MINUTES']}{r}"] = (f'=IF(OR({g("START TIME", r)}="",{g("END TIME", r)}=""),"",'
                                f'MAX(0,ROUND(MOD({g("END TIME", r)}-{g("START TIME", r)},1)*1440,0)-N({g("IDLE MIN", r)})))')
    G[f"{GC['TIME LIMIT']}{r}"] = (f'=IF({g("PIT TYPE", r)}="","",IFERROR(INDEX(LIST!$AL$2:$AL$8,'
                                   f'MATCH({g("PIT TYPE", r)},LIST!$AJ$2:$AJ$8,0)),""))')
    G[f"{GC['OVER TIME']}{r}"] = (f'=IF(OR({g("MINUTES", r)}="",NOT(ISNUMBER({g("TIME LIMIT", r)}))),"",'
                                  f'IF({g("MINUTES", r)}>{g("TIME LIMIT", r)},"OVER","OK"))')
    G[f"{GC['CORRECTIONS']}{r}"] = f'=IF({a}="","",COUNTIF({iss},"?*"))'
    G[f"{GC['AUTO FAIL']}{r}"] = f'=IF({a}="","",COUNTIF({iss},"*Auto Fail*")+({g("OVER TIME", r)}="OVER"))'
    G[f"{GC['TESTED']}{r}"] = (f'=IF({a}="","",IF(OR({g("CATEGORY", r)}<>"",{g("START TIME", r)}<>"",'
                               f'COUNTIF({iss},"?*")>0),1,0))')
    parts = [f'IF({g("CATEGORY", r)}="",""," | "&{g("CATEGORY", r)})',
             f'IF({g("OVER TIME", r)}="OVER"," | OVER TIME ("&{g("MINUTES", r)}&" of "&{g("TIME LIMIT", r)}&" min)","")']
    parts += [f'IF({g(h, r)}="",""," | "&{g(h, r)})' for h in ["ISSUE 1", "ISSUE 2", "ISSUE 3", "ISSUE 4"]]
    G[f"{GC['ROW SUMMARY']}{r}"] = (f'=IF(N({g("TESTED", r)})=0,"",SUBSTITUTE({g("PIT TYPE", r)},"_"," ")&": "&'
                                    f'MID({"&".join(parts)},4,2000))')
    for i, (b, _) in enumerate(BUCKETS):
        G[f"{GC['B ' + b]}{r}"] = (f'=IF({a}="",0,SUMPRODUCT((LIST!$L$2:$L$30=LIST!$N${i+2})*'
                                   f'COUNTIF({iss},LIST!$K$2:$K$30&":*")))')
    G[f"{GC['START TIME']}{r}"].number_format = TIMEF
    G[f"{GC['END TIME']}{r}"].number_format = TIMEF
    G[f"{GC['NOTES']}{r}"].alignment = TOPWRAP
tab = Table(displayName="CorrectionsLog", ref=f"A1:{CL(len(GH))}{LLAST}")
tab.tableStyleInfo = TableStyleInfo(name="TableStyleLight1", showRowStripes=True)
G.add_table(tab)
G.freeze_panes = "C2"
gw = {"BADGE": 10, "NAME": 20, "BEG TRAINER": 13, "MID TRAINER": 13, "END TRAINER": 13, "ROAD TEST #": 8,
      "PIT TYPE": 24, "CATEGORY": 12, "START TIME": 10, "END TIME": 10, "IDLE MIN": 7, "MINUTES": 8,
      "TIME LIMIT": 8, "OVER TIME": 8, "COAST CERTIFIED": 9, "NOTES": 40, "CORRECTIONS": 11, "AUTO FAIL": 8}
for h in GH:
    G.column_dimensions[GC[h]].width = gw.get(h, 40 if h.startswith("ISSUE") else 11)
for h in GHIDDEN:
    G.column_dimensions[GC[h]].hidden = True


def grng(h):
    return f"{GC[h]}2:{GC[h]}{LLAST}"


dv_list(G, f"{PT}$A$2:$A${LAST}", grng("BADGE"))
dv_list(G, "LIST!$AO$2:$AO$3", grng("ROAD TEST #"))
dv_list(G, "LIST!$I$2:$I$8", grng("PIT TYPE"))
dv_list(G, "LIST!$H$2:$H$10", grng("CATEGORY"))
dv_list(G, "LIST!$AE$2:$AE$3", grng("COAST CERTIFIED"))
dv_list(G, f"INDIRECT(${GC['PIT TYPE']}2)", f"{GC['ISSUE 1']}2:{GC['ISSUE 4']}{LLAST}")

# ---------------- INCIDENTS ----------------
I = S["INCIDENTS"]
header(I, 1, 1, IH, height=48)
IINPUT = ("DATE", "BADGE", "TYPE", "LOCATION", "EQUIPMENT", "CHARGED TO OVERRIDE", "PAPERWORK DONE", "TRAINEE STATEMENT", "TRAINER STATEMENT",
          "TRAINEE: TAUGHT CHECKLIST CORRECTLY?", "TRAINER: TAUGHT CHECKLIST CORRECTLY?", "ACTION TAKEN", "NOTES")
for h in IH:
    if h in IINPUT:
        I[f"{IC[h]}1"].fill = DKGREEN
q = lambda h, r: f"${IC[h]}{r}"
for r in range(2, ILAST + 1):
    b = q("BADGE", r)
    m = f"MATCH({b},{PT}$A$2:$A${LAST},0)"
    I[f"A{r}"] = f'=IF({b}="","","INC-"&TEXT(ROW()-1,"000"))'
    for col, src in [("NAME", "NAME"), ("TEAM", "TEAM"), ("BEG TRAINER", "BEGINNING TRAINER"),
                     ("MID TRAINER", "MIDDLE TRAINER"), ("END TRAINER", "ENDING TRAINER")]:
        I[f"{IC[col]}{r}"] = f'=IF({b}="","",IFERROR(INDEX({tr(src)},{m})&"",""))'
    main = f'TRIM({q("LOCATION", r)})="Main"'
    bg, md, en = q("BEG TRAINER", r), q("MID TRAINER", r), q("END TRAINER", r)
    ov = q("CHARGED TO OVERRIDE", r)
    I[f"{IC['CHARGED TO']}{r}"] = (f'=IF({b}="","",IF({ov}<>"",{ov},IF({main},IF({md}<>"",{md},IF({en}<>"",{en},{bg})),{bg})))')
    ty = q("TYPE", r)
    I[f"{IC['PAPERWORK REQUIRED']}{r}"] = f'=IF(OR({b}="",{ty}=""),"",IF({ty}="Checklist Failure","Checklist questions","Yes"))'
    p1, p2 = q("TRAINEE: TAUGHT CHECKLIST CORRECTLY?", r), q("TRAINER: TAUGHT CHECKLIST CORRECTLY?", r)
    I[f"{IC['ANSWERS MATCH']}{r}"] = (f'=IF(OR({p1}="",{p2}=""),"",IF(AND({p1}="No",{p2}="No"),"Teaching gap",'
                                      f'IF({p1}<>{p2},"Follow up","OK")))')
    act = q("ACTION TAKEN", r)
    I[f"{IC['STATUS']}{r}"] = (f'=IF(OR({b}="",{ty}=""),"",IF({ty}="Checklist Failure",'
                               f'IF(AND({p1}<>"",{p2}<>"",{act}<>""),"Complete","Open"),'
                               f'IF(AND({q("PAPERWORK DONE", r)}="Yes",{q("TRAINEE STATEMENT", r)}<>"",'
                               f'{q("TRAINER STATEMENT", r)}<>"",{act}<>""),"Complete","Open")))')
    dtc = q("DATE", r)
    I[f"{IC['DAYS OPEN']}{r}"] = f'=IF({q("STATUS", r)}="Open",TODAY()-INT(IF(ISNUMBER({dtc}),{dtc},TODAY())),"")'
    I[f"{IC['DATE']}{r}"].number_format = DATEF
    I[f"{IC['DAYS OPEN']}{r}"].number_format = "0"
    I[f"{IC['RETENTION']}{r}"] = (f'=IF({b}="","",IF(AND(ISNUMBER({dtc}),{dtc}<EDATE(TODAY(),-60)),'
                                  f'"Past 5 yrs - OK to clear","Keep"))')
    for h in ["TRAINEE STATEMENT", "TRAINER STATEMENT", "NOTES"]:
        I[f"{IC[h]}{r}"].alignment = TOPWRAP
tab = Table(displayName="IncidentsLog", ref=f"A1:{CL(len(IH))}{ILAST}")
tab.tableStyleInfo = TableStyleInfo(name="TableStyleLight1", showRowStripes=False)
I.add_table(tab)
I.freeze_panes = "D2"
iw = [9, 11, 10, 20, 16, 14, 14, 14, 16, 13, 15, 14, 14, 14, 11, 45, 45, 16, 16, 13, 18, 30, 10, 8, 22]
for h, w in zip(IH, iw):
    I.column_dimensions[IC[h]].width = w


def irng(h):
    return f"{IC[h]}2:{IC[h]}{ILAST}"


dv_list(I, f"{PT}$A$2:$A${LAST}", irng("BADGE"))
dv_list(I, "LIST!$AB$2:$AB$5", irng("TYPE"))
dv_list(I, "LIST!$AC$2:$AC$3", irng("LOCATION"))
dv_list(I, "LIST!$AF$2:$AF$8", irng("EQUIPMENT"))
dv_list(I, "LIST!$AE$2:$AE$3", " ".join(irng(h) for h in ["PAPERWORK DONE", "TRAINEE: TAUGHT CHECKLIST CORRECTLY?",
                                                         "TRAINER: TAUGHT CHECKLIST CORRECTLY?"]))
dv_list(I, "LIST!$AD$2:$AD$7", irng("ACTION TAKEN"))
dv_list(I, "LIST!$B$2:$B$30", irng("CHARGED TO OVERRIDE"))
assert len(iw) == len(IH)

# ---------------- TRAINER AUDIT ----------------
AU = S["TRAINER AUDIT"]
SECTIONS = [
    ("01 Safety leadership", "SAFETY AVG", [
        "Models and reinforces applicable safety absolutes and safe work methods",
        "Monitors trainee safety at a distance appropriate to task and experience",
        "Intervenes promptly when unsafe behavior occurs; explains and verifies correction",
        "Reinforces ergonomics, housekeeping and gradual work hardening over speed",
        "Maintains a respectful learning environment; addresses unsafe or disruptive conditions"]),
    ("02 Communication and instruction", "COMMUNICATION AVG", [
        "Explains the task, its purpose and expected standard clearly",
        "Demonstrates correct methods in manageable steps before independent practice",
        "Uses respectful, specific feedback and recognizes correct performance",
        "Encourages questions and adapts explanations to the trainee's needs",
        "Checks understanding through teach-back or demonstration, not just yes/no questions"]),
    ("03 Technical instruction and learning transfer", "TECHNICAL AVG", [
        "Demonstrates current SOP and function-specific quality standards accurately",
        "Identifies errors or skill gaps and provides targeted practice and correction",
        "Adjusts support as competence improves while maintaining safe supervision",
        "Verifies the trainee can perform the task correctly with appropriate independence",
        "Completes required training records accurately and communicates relevant progress"]),
    ("04 Engagement and coaching effectiveness", "ENGAGEMENT AVG", [
        "Remains calm, approachable and available during challenging tasks",
        "Uses open-ended questions to identify barriers and encourage problem-solving",
        "Sets realistic learning goals and balances encouragement with accountability",
        "Checks whether feedback is applied and adjusts coaching when needed"])]
AH0 = ["AUDIT #", "TRAINER", "OBSERVER", "DATE / TIME", "DEPARTMENT / FUNCTION", "TRAINEE / TRAINING WEEK",
       "PHASE (PIT / OTJ)"] + [s[1] for s in SECTIONS] + ["OVERALL AVG"]
ITEM_H = []
for si, (sname, _, items) in enumerate(SECTIONS):
    for k, it in enumerate(items):
        ITEM_H.append((si, f"{si+1}.{k+1} {it}", f"{si+1}.{k+1} EVIDENCE / NOTES"))
F05 = ["OBSERVED STRENGTH / EXAMPLE", "PRIORITY DEVELOPMENT OPPORTUNITY / EXAMPLE", "AGREED NEXT ACTION / SUPPORT NEEDED",
       "FOLLOW-UP OWNER / TARGET DATE", "FEEDBACK DISCUSSED", "FOLLOW-UP", "FOLLOW-UP DONE DATE", "OBSERVER INITIALS",
       "REVIEW DATE"]
AUH = AH0 + [x for _, s, e in ITEM_H for x in (s, e)] + F05
AC = {h: CL(i + 1) for i, h in enumerate(AUH)}
AU["A1"] = "TRAINER AUDIT  (DC09 Training & Development: training audit, one row per audit)"; AU["A1"].font = TFONT
AU["A2"] = ("Rating: 1 = Not demonstrated when expected | 2 = Inconsistent / needs prompting | 3 = Consistently "
            "demonstrated | N/O = Not observed | N/A = Not applicable. Record specific examples, not assumptions.")
AU["A3"] = ("Safety: address immediate hazards under existing site procedures. A numerical score does not override a "
            "safety concern.")
AU["A3"].font = Font(bold=True, color="9C0006")
AU["A4"] = "Developmental feedback only; not a disciplinary notice or formal performance review."
AU["A4"].font = Font(italic=True, color="595959")
# section banner row 5
banner = [(AC["AUDIT #"], AC["PHASE (PIT / OTJ)"], "AUDIT DETAILS"), (AC[AH0[7]], AC["OVERALL AVG"], "AVERAGES (1-3, N/O and N/A ignored)")]
pos = 0
for si, (sname, _, items) in enumerate(SECTIONS):
    first = ITEM_H[pos][1]; last = ITEM_H[pos + len(items) - 1][2]
    banner.append((AC[first], AC[last], sname))
    pos += len(items)
banner.append((AC[F05[0]], AC[F05[-1]], "05 Developmental feedback and follow-up"))
SECFILL = ["1F4E78", "375623", "7F6000", "843C0C", "5B2C6F", "0E5E57", "595959"]
for i, (c1, c2, txt) in enumerate(banner):
    AU[f"{c1}5"] = txt
    AU[f"{c1}5"].font = HFONT
    AU[f"{c1}5"].fill = PatternFill("solid", fgColor=SECFILL[i % len(SECFILL)])
    AU[f"{c1}5"].alignment = Alignment(horizontal="left", vertical="center")
    if c1 != c2:
        AU.merge_cells(f"{c1}5:{c2}5")
header(AU, 6, 1, AUH, fill=DKGREEN, height=90)
for h in AH0[7:] + ["AUDIT #"]:
    AU[f"{AC[h]}6"].fill = GREEN
for r in range(AUD0, ALAST + 1):
    tb = f"$B{r}"
    AU[f"A{r}"] = f'=IF({tb}="","","AUD-"&TEXT(ROW()-{AUD0-1},"000"))'
    allsc = []
    for si, (sname, avg, items) in enumerate(SECTIONS):
        cells = [f"{AC[s]}{r}" for (sj, s, _) in ITEM_H if sj == si]
        allsc += cells
        AU[f"{AC[avg]}{r}"] = f'=IF({tb}="","",IFERROR(AVERAGE({",".join(cells)}),""))'
    AU[f"{AC['OVERALL AVG']}{r}"] = f'=IF({tb}="","",IFERROR(AVERAGE({",".join(allsc)}),""))'
    for h in AH0[7:]:
        AU[f"{AC[h]}{r}"].number_format = "0.00"
    AU[f"{AC['DATE / TIME']}{r}"].number_format = DTF
    for h in ["FOLLOW-UP DONE DATE", "REVIEW DATE"]:
        AU[f"{AC[h]}{r}"].number_format = DATEF
tab = Table(displayName="TrainerAudit", ref=f"A6:{CL(len(AUH))}{ALAST}")
tab.tableStyleInfo = TableStyleInfo(name="TableStyleLight1", showRowStripes=True)
AU.add_table(tab)
AU.freeze_panes = f"C{AUD0}"
for h in AUH:
    w = 11
    if h in ("TRAINER", "OBSERVER", "DEPARTMENT / FUNCTION", "TRAINEE / TRAINING WEEK"):
        w = 16
    elif h == "DATE / TIME":
        w = 17
    elif "EVIDENCE" in h or h in F05[:4]:
        w = 32
    elif any(h == s for _, s, _ in ITEM_H):
        w = 14
    AU.column_dimensions[AC[h]].width = w
SCORE_COLS = [AC[s] for _, s, _ in ITEM_H]


def arng(h):
    return f"{AC[h]}{AUD0}:{AC[h]}{ALAST}"


dv_list(AU, "LIST!$B$2:$B$30", arng("TRAINER"))
dv_list(AU, "LIST!$AR$2:$AR$3", arng("PHASE (PIT / OTJ)"))
dv_list(AU, "LIST!$AQ$2:$AQ$6", " ".join(f"{c}{AUD0}:{c}{ALAST}" for c in SCORE_COLS))
dv_list(AU, "LIST!$AS$2:$AS$4", arng("FEEDBACK DISCUSSED"))
dv_list(AU, "LIST!$AT$2:$AT$3", arng("FOLLOW-UP"))


def au(h):
    c = AC[h]
    return f"{TA}${c}${AUD0}:${c}${ALAST}"


# ---------------- DASHBOARD ----------------
D = S["DASHBOARD"]
D["A1"] = "PIT TRAINING DASHBOARD"; D["A1"].font = TFONT
D["A2"] = "Live. Reads PIT TRACKER rows with a badge only."
kpis = [("Total Active", f'=COUNTIFS({tr("COMP STATUS")},"ACTIVE")'),
        ("Total Signed Off", f'=COUNTIFS({tr("COMP STATUS")},"COMPLETED")'),
        ("Open Safety Retests", f'=COUNTIFS({tr("ROAD TEST")},"Auto Fail",{tr("RT2 DATE")},"",{tr("COMP STATUS")},"ACTIVE")'),
        ("Open Coaching Retests", f'=COUNTIFS({tr("ROAD TEST")},"Fail - 4+ Corrections",{tr("RT2 DATE")},"",{tr("COMP STATUS")},"ACTIVE")'),
        ("On Leave", f'=COUNTIFS({tr("PIT STATUS")},"ON LEAVE")'),
        ("Sign-off checks (missing equipment)", f'=COUNTIF({tr("SIGN-OFF CHECK")},"CHECK*")'),
        ("Behind 8+ hours (active)", f'=COUNTIFS({tr("HOURS BEHIND")},">=8",{tr("COMP STATUS")},"ACTIVE")'),
        ("Need TRAINING FOR", f'=COUNTIF({tr("MISSING")},"Pick TRAINING FOR")')]
for i, (k, fx) in enumerate(kpis):
    D.cell(3 + i, 1, k).font = BOLD
    D.cell(3 + i, 2, fx).fill = LTGREEN
T0 = 13   # team table header row
header(D, T0, 1, ["TEAM", "IN TRAINING", "SIGNED OFF", "TOTAL ON TEAM", "PENDING RETEST"])
for i, t in enumerate(TEAMS):
    r = T0 + 1 + i
    D[f"A{r}"] = t
    D[f"B{r}"] = f'=COUNTIFS({tr("TEAM")},$A{r},{tr("COMP STATUS")},"ACTIVE")'
    D[f"C{r}"] = f'=COUNTIFS({tr("TEAM")},$A{r},{tr("COMP STATUS")},"COMPLETED")'
    D[f"D{r}"] = f"=B{r}+C{r}"
    D[f"E{r}"] = (f'=SUMPRODUCT(({tr("TEAM")}=$A{r})*({tr("COMP STATUS")}="ACTIVE")*({tr("RT2 DATE")}="")*'
                  f'(({tr("ROAD TEST")}="Auto Fail")+({tr("ROAD TEST")}="Fail - 4+ Corrections")))')
trow = T0 + 1 + len(TEAMS)
D[f"A{trow}"] = "TOTAL"; D[f"A{trow}"].font = BOLD
for col in "BCDE":
    D[f"{col}{trow}"] = f"=SUM({col}{T0+1}:{col}{trow-1})"; D[f"{col}{trow}"].font = BOLD
er = trow + 3
header(D, er, 1, ["EQUIPMENT", "IN TRAINING (phase)", "SIGNED OFF", "STILL NEEDS SIGN-OFF (active)"])
pats = [["*End Rider*"], ["*Center Rider*"], ["*Forklift*", "*Reach*"], ["*Dock Truck*"], ["*Cherry*"], ["*Sit Down*"]]
for j, e in enumerate(EQUIP):
    r = er + 1 + j
    so = tr("SO " + e)
    lc = CL(18 + j)
    D[f"A{r}"] = e
    D[f"B{r}"] = "=" + "+".join(f'COUNTIFS({tr("PIT PHASE")},"{pt}",{tr("COMP STATUS")},"ACTIVE")' for pt in pats[j])
    D[f"C{r}"] = f"=COUNT({so})"
    D[f"D{r}"] = (f'=SUMPRODUCT(({tr("COMP STATUS")}="ACTIVE")*({so}="")*'
                  f'(COUNTIFS(LIST!$Q$2:$Q${LR},{tr("REQ KEY")},LIST!${lc}$2:${lc}${LR},"X")>0))')
mr = er + 10
D[f"A{mr-1}"] = "ROAD TESTS BY MACHINE (Corrections Log, all time; one row = one machine on one road test)"
D[f"A{mr-1}"].font = BOLD
header(D, mr, 1, ["PIT TYPE", "TESTS LOGGED", "CORRECTIONS", "AVG CORRECTIONS / TEST", "AUTO FAILS", "OVER TIME",
                  "CLEAN PASS", "AVG MINUTES", "TIME LIMIT"], height=40)
for j, p in enumerate(PITTYPES):
    r = mr + 1 + j
    D[f"A{r}"] = p
    D[f"B{r}"] = f'=SUMIFS({lg("TESTED")},{lg("PIT TYPE")},$A{r})'
    D[f"C{r}"] = f'=SUMIFS({lg("CORRECTIONS")},{lg("PIT TYPE")},$A{r})'
    D[f"D{r}"] = f'=IF(B{r}=0,"",C{r}/B{r})'
    D[f"E{r}"] = f'=COUNTIFS({lg("PIT TYPE")},$A{r},{lg("AUTO FAIL")},">0")'
    D[f"F{r}"] = f'=COUNTIFS({lg("PIT TYPE")},$A{r},{lg("OVER TIME")},"OVER")'
    D[f"G{r}"] = f'=COUNTIFS({lg("PIT TYPE")},$A{r},{lg("CATEGORY")},"Clean Pass")'
    D[f"H{r}"] = f'=IFERROR(AVERAGEIFS({lg("MINUTES")},{lg("PIT TYPE")},$A{r}),"")'
    D[f"I{r}"] = f'=IFERROR(INDEX(LIST!$AL$2:$AL$8,MATCH($A{r},LIST!$AJ$2:$AJ$8,0)),"")'
    D[f"D{r}"].number_format = "0.0"
    D[f"H{r}"].number_format = "0.0"
mt = mr + 1 + len(PITTYPES)
D[f"A{mt}"] = "TOTAL"; D[f"A{mt}"].font = BOLD
for col in "BCEFG":
    D[f"{col}{mt}"] = f"=SUM({col}{mr+1}:{col}{mt-1})"; D[f"{col}{mt}"].font = BOLD
D[f"D{mt}"] = f'=IF(B{mt}=0,"",C{mt}/B{mt})'; D[f"D{mt}"].number_format = "0.0"
for c, w in zip("ABCDEFGHI", [34, 18, 14, 26, 16, 11, 11, 11, 10]):
    D.column_dimensions[c].width = w
D.column_dimensions["G"].width = 30
header(D, T0, 7, ["INCIDENT TYPE", "LAST 5 YEARS", "LAST 30 DAYS", "OPEN"])
for i, ty in enumerate(INCTYPES):
    r = T0 + 1 + i
    D[f"G{r}"] = ty
    D[f"H{r}"] = f'=COUNTIFS({ir("TYPE")},$G{r},{ir("DATE")},">="&EDATE(TODAY(),-60))'
    D[f"I{r}"] = f'=COUNTIFS({ir("TYPE")},$G{r},{ir("DATE")},">="&(TODAY()-30))'
    D[f"J{r}"] = f'=COUNTIFS({ir("TYPE")},$G{r},{ir("STATUS")},"Open")'
it = T0 + 5
D[f"G{it}"] = "TOTAL"; D[f"G{it}"].font = BOLD
for col in "HIJ":
    D[f"{col}{it}"] = f"=SUM({col}{T0+1}:{col}{it-1})"; D[f"{col}{it}"].font = BOLD
D[f"G{it+2}"] = "Open paperwork (all incidents)"; D[f"G{it+2}"].font = BOLD
D[f"H{it+2}"] = f'=COUNTIFS({ir("STATUS")},"Open")'; D[f"H{it+2}"].fill = LTGREEN
D.column_dimensions["J"].width = 9
D.column_dimensions["F"].width = 11

# ---------------- TRAINER ANALYTICS ----------------
A = S["TRAINER ANALYTICS"]
A["A1"] = ("TRAINER ANALYTICS  (road test 1 credits the beginning, middle and ending trainer; road test 2 credits "
           "the middle and ending trainer; incidents count for the CHARGED TO trainer)")
A["A1"].font = TFONT
A["A2"] = ("Shared trainees count in full for every trainer named on them, so a trainee with 3 trainers adds 1 to each. "
           "Column totals can be higher than the number of trainees.")
AHH = ["TRAINER", "ACTIVE TRAINEES", "TOTAL SIGNED OFF", "1ST TEST PASS", "1ST TEST FAIL", "2ND TEST PASS",
       "2ND TEST FAIL", "SAFETY FLAGS", "COACHING FLAGS", "1ST PASS %", "TRAINEE CORRECTIONS", "TOTAL FAILS",
       "FAIL %", "AVG DAYS CAMPUS SOUTH", "AVG PIT HOURS (signed off)", "RUSHED", "HELD BACK",
       "INCIDENTS", "IMPACTS", "NEAR MISSES", "CHECKLIST FAILS", "TEACHING GAPS", "OPEN PAPERWORK",
       "AS MIDDLE TRAINER", "AUDITS", "LAST AUDIT", "AVG AUDIT SCORE (1-3)", "AUDIT FOLLOW-UPS OPEN"]
header(A, 3, 1, AHH, height=45)
NT = 28
beg, mid, end = tr("BEGINNING TRAINER"), tr("MIDDLE TRAINER"), tr("ENDING TRAINER")
for i in range(NT):
    r = 4 + i
    A[f"A{r}"] = f'=IF(LIST!$B${i+2}="","",LIST!$B${i+2})'
    any3 = f"--((({beg}=$A{r})+({mid}=$A{r})+({end}=$A{r}))>0)"
    onlyend = f"--((({mid}=$A{r})+({end}=$A{r}))>0)"   # road test 2: middle + ending trainer
    rt, rt2 = tr("ROAD TEST"), tr("ROAD TEST 2")
    fx = {
        "B": f'SUMPRODUCT({any3},--({tr("COMP STATUS")}="ACTIVE"))',
        "C": f'COUNTIFS({end},$A{r},{tr("COMP STATUS")},"COMPLETED")',
        "D": f'SUMPRODUCT({any3},--(LEFT({rt},4)="Pass"))',
        "E": f'SUMPRODUCT({any3},({rt}="Auto Fail")+({rt}="Fail - 4+ Corrections"))',
        "F": f'SUMPRODUCT({onlyend},--(LEFT({rt2},4)="Pass"))',
        "G": f'SUMPRODUCT({onlyend},({rt2}="Auto Fail")+({rt2}="Fail - 4+ Corrections"))',
        "H": f'SUMPRODUCT({any3},--({rt}="Auto Fail"))+SUMPRODUCT({onlyend},--({rt2}="Auto Fail"))',
        "I": f'SUMPRODUCT({any3},--({rt}="Fail - 4+ Corrections"))+SUMPRODUCT({onlyend},--({rt2}="Fail - 4+ Corrections"))',
        "J": f'IFERROR(D{r}/(D{r}+E{r}),"")',
        "K": f'SUMPRODUCT({any3},{tr("RT1 CORRECTIONS")})+SUMPRODUCT({onlyend},{tr("RT2 CORRECTIONS")})',
        "L": f"E{r}+G{r}",
        "M": f'IFERROR((E{r}+G{r})/(D{r}+E{r}+F{r}+G{r}),"")',
        "N": f'IFERROR(AVERAGEIFS({tr("DAYS CAMPUS SOUTH")},{beg},$A{r}),"")',
        "O": f'IFERROR(AVERAGEIFS({tr("TRAINED HOURS")},{end},$A{r},{tr("COMP STATUS")},"COMPLETED"),"")',
        "P": f'COUNTIFS({end},$A{r},{tr("PACE")},"Rushed")',
        "Q": f'COUNTIFS({end},$A{r},{tr("PACE")},"Held back")',
        "X": f'COUNTIFS({mid},$A{r})',
        "Y": f'COUNTIFS({au("TRAINER")},$A{r})',
        "Z": f'IF(Y{r}=0,"",_xlfn.MAXIFS({au("DATE / TIME")},{au("TRAINER")},$A{r}))',
        "AA": f'IFERROR(AVERAGEIFS({au("OVERALL AVG")},{au("TRAINER")},$A{r}),"")',
        "AB": f'COUNTIFS({au("TRAINER")},$A{r},{au("FOLLOW-UP")},"Planned",{au("FOLLOW-UP DONE DATE")},"")'}
    five = f'--({ir("DATE")}>=EDATE(TODAY(),-60))'
    chg = f'--({ir("CHARGED TO")}=$A{r}),{five}'
    for col, ty in zip("RSTU", ["Incident", "Impact", "Near Miss", "Checklist Failure"]):
        fx[col] = f'SUMPRODUCT({chg},--({ir("TYPE")}="{ty}"))'
    fx["V"] = (f'SUMPRODUCT(--({ir("CHARGED TO")}=$A{r}),{five},--({ir("TYPE")}="Checklist Failure"),'
               f'--((({ir("ANSWERS MATCH")}="Teaching gap")+({ir("TRAINEE: TAUGHT CHECKLIST CORRECTLY?")}="No"))>0))')
    fx["W"] = f'SUMPRODUCT({chg},--({ir("STATUS")}="Open"))'
    for col, xx in fx.items():
        A[f"{col}{r}"] = f'=IF($A{r}="","",{xx})'
    for col in "JM":
        A[f"{col}{r}"].number_format = "0%"
    for col in ["N", "O"]:
        A[f"{col}{r}"].number_format = "0.0"
    A[f"Z{r}"].number_format = DATEF
    A[f"AA{r}"].number_format = "0.00"
g0 = 4 + NT + 2
A[f"A{g0-1}"] = "CORRECTIONS BY BUCKET (same credit rules)"; A[f"A{g0-1}"].font = BOLD
header(A, g0, 1, ["TRAINER"], height=45)
for j in range(8):
    A.cell(g0, 2 + j, f"=LIST!$N${j+2}")
    A.cell(g0, 2 + j).fill, A.cell(g0, 2 + j).font, A.cell(g0, 2 + j).alignment = GREEN, HFONT, WRAP
header(A, g0, 10, ["TOP OPPORTUNITY"], height=45)
for i in range(NT):
    r = g0 + 1 + i
    A[f"A{r}"] = f"=A{4+i}"
    any3 = f"--((({beg}=$A{r})+({mid}=$A{r})+({end}=$A{r}))>0)"
    for j, (b, _) in enumerate(BUCKETS):
        c1, c2 = tr("RT1 " + b), tr("RT2 " + b)
        A.cell(r, 2 + j, f'=IF($A{r}="","",SUMPRODUCT({any3},{c1})+SUMPRODUCT(--((({mid}=$A{r})+({end}=$A{r}))>0),{c2}))')
    A[f"J{r}"] = (f'=IF($A{r}="","",IF(MAX(B{r}:I{r})=0,"None",'
                  f'INDEX(LIST!$O$2:$O$9,MATCH(MAX(B{r}:I{r}),B{r}:I{r},0))))')
A.column_dimensions["A"].width = 18
for i in range(2, 29):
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
    Y.cell(a0 + 1 + i, 5, f'=COUNTIFS({ir("TYPE")},$D{a0+1+i},{ir("DATE")},TODAY())')
b0 = a0 + 7
BOARD = ["ENDING TRAINER", "MIDDLE TRAINER", "BEGINNING TRAINER", "NAME", "TEAM", "PIT PHASE", "WEEK", "ROAD TEST"]
Y[f"A{b0-1}"] = "TRAINER BOARD (active trainees, sorted by ending trainer)"; Y[f"A{b0-1}"].font = BOLD
header(Y, b0, 1, BOARD)
BOARD_CELL = f"A{b0+1}"
board = ("_xlfn._xlws.SORT(_xlfn._xlws.FILTER(CHOOSE({1,2,3,4,5,6,7,8},"
         + ",".join(tr(h) for h in BOARD)
         + f'),{tr("COMP STATUS")}="ACTIVE","No active trainees"),1)')
for rr in range(b0 + 1, b0 + 1 + N):
    for cc in range(1, 9):
        Y.cell(rr, cc).number_format = HIDE0
for c, w in zip("ABCDEFGH", [30, 16, 18, 22, 20, 28, 8, 20]):
    Y.column_dimensions[c].width = w
Y[f"J{b0-1}"] = "OPEN INCIDENTS (paperwork / follow-up not complete)"; Y[f"J{b0-1}"].font = BOLD
header(Y, b0, 10, ["INC ID", "DATE", "NAME", "TEAM", "TYPE", "CHARGED TO", "DAYS OPEN"])
OPEN_CELL = f"J{b0+1}"
open_inc = ("_xlfn._xlws.FILTER(CHOOSE({1,2,3,4,5,6,7}," + ",".join(ir(h) for h in
            ["INC ID", "DATE", "NAME", "TEAM", "TYPE", "CHARGED TO", "DAYS OPEN"])
            + f'),{ir("STATUS")}="Open","No open incidents")')
for rr in range(b0 + 1, b0 + 1 + N):
    for cc in range(10, 17):
        Y.cell(rr, cc).number_format = DATEF + ";;" if cc == 11 else HIDE0
for c, w in zip("IJKLMNOP", [3, 10, 11, 20, 18, 16, 30, 9]):
    Y.column_dimensions[c].width = w

# ---------------- COMPLETED / TERMINATED / ON LEAVE ----------------
VIS = TH[:NVIS]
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
        fmt = DATEF + ";;" if h in DATECOLS else (DTF + ";;" if h == "STATUS DATE" else HIDE0)
        for rr in range(2, 2 + 60):
            W.cell(rr, i + 1).number_format = fmt
            if h == "NOTES":
                W.cell(rr, i + 1).alignment = TOPWRAP
    W.freeze_panes = "C2"
    note = {"COMPLETED": "Live copy (nothing moved): PIT STATUS and COMP STATUS = COMPLETED, STATUS DATE since 9 AM yesterday (resets 9 AM).",
            "TERMINATED": "Live copy (nothing moved): COMP STATUS = TERMINATED, STATUS DATE since 9 AM yesterday (resets 9 AM).",
            "ON LEAVE": "Live list: everyone with PIT STATUS = ON LEAVE right now."}[nm]
    W[f"{CL(len(VIS)+2)}1"] = note

# ---------------- V3 import tabs ----------------
for nm, what in [("V3 TRACKER", "PIT TRACKER"), ("V3 LOG", "CORRECTIONS LOG"), ("V3 INCIDENTS", "INCIDENTS")]:
    W = S[nm]
    W["A1"] = (f"One time only, when moving from v3: paste the v3 {what} tab here at A1 (values only, headers "
               "included; this note gets pasted over), then run the ImportFromV3 script. See SETUP, section F.")
    W["A1"].font = Font(italic=True, color="595959")
    W.sheet_properties.tabColor = "BFBFBF"

# ---------------- HOW TO USE (DAILY) ----------------
H = S["HOW TO USE (DAILY)"]
H.column_dimensions["A"].width = 3
H.column_dimensions["B"].width = 120
H.sheet_properties.tabColor = "375623"
BOX = PatternFill("solid", fgColor="FFF2CC")
RULEBOX = PatternFill("solid", fgColor="FCE4D6")
thin = Side(style="thin", color="BF9000")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)
how = [
    ("PIT TRACKER: HOW TO USE (DAILY)", "title"),
    ("For the backup. Follow one trainee from day 1 to Completed. Type only where this sheet says to.", "i"),
    ("", None),
    ("COLOR KEY (top row of every tab)", "h"),
    ("DARK GREEN header = you type or pick it.", "dk"),
    ("BRIGHT GREEN header = automatic formula. Never type in it, never delete it.", "gr"),
    ("BLUE header = the flow fills it every 15 minutes. Leave it blank.", "bl"),
    ("Use the dropdown arrows. Never delete a row: to undo, select the cells you typed and press Delete.", None),
    ("Add new things in the NEXT EMPTY ROW of the table (no gaps, never below the table).", None),
    ("", None),
    ("STEP 1. NEW TRAINEE (day 1, Campus South)", "h"),
    ("A training day = 8 hours (shift 6:00 AM to 2:30 PM, 8 hours paid with a 30-minute lunch). Every hours number on the sheet uses 8 hours per day.", "i"),
    ("Tab: PIT TRACKER, next empty row. Type or pick:", None),
    ("   BADGE, NAME, TEAM, SCH, HIRE TYPE, HIRE DATE (day 1)", None),
    ("   TRAINING FOR: only when TEAM is SUPERVISOR, MANAGER or CROSSTRAIN. Pick the job they train for (CROSSTRAIN: pick the one machine the supervisor asked for). Leave blank for everyone else.", None),
    ("   PIT PHASE: the Campus South phase.  PIT STATUS: ON SCHEDULE.  COMP STATUS: ACTIVE.  BEGINNING TRAINER.", None),
    ("Updates by itself: WEEK, REQUIRED (machines needed), MISSING, EQUIP PROGRESS, DAYS CAMPUS SOUTH.", "auto"),
    ("If MISSING says 'Pick TRAINING FOR', fill TRAINING FOR.", None),
    ("", None),
    ("STEP 2. MOVES TO PIT (the day after the hire date)", "h"),
    ("The flow fills MOVED TO PIT with HIRE DATE + 1 day. You do not type it.", "auto"),
    ("You change PIT PHASE to the PIT phase they are on (example: PIT - End Rider).", None),
    ("The flow also adds this trainee's road test 1 rows on CORRECTIONS LOG (one row per machine they need).", "auto"),
    ("", None),
    ("STEP 3. EVERY DAY WHILE TRAINING", "h"),
    ("PIT PHASE: change it when they move to the next machine.", None),
    ("MIDDLE TRAINER: pick a name if another trainer takes them for part of training. ENDING TRAINER: the trainer who finishes them.", None),
    ("Missed time: add the hours to HOURS MISSED (8 for a missed day; keep a running total, example 8 then 12).", None),
    ("Made up time: add the hours to HOURS MADE UP (running total).", None),
    ("The flow switches PIT STATUS from ON SCHEDULE to IN PROGRESS when HOURS BEHIND reaches 8, and back to ON SCHEDULE when the time is made up.", "auto"),
    ("NOTES: anything important about the trainee (wide column at the end of the visible columns).", None),
    ("", None),
    ("PIT STATUS vs COMP STATUS", "boxh"),
    ("PIT STATUS = where they are day to day: NOT STARTED, ON SCHEDULE, IN PROGRESS (behind), ON HOLD, ON LEAVE, COMPLETED, NOT APPLICABLE.", "box"),
    ("COMP STATUS = the overall result: ACTIVE (still training), COMPLETED, TERMINATED. It drives the counts on the dashboards and the COMPLETED / TERMINATED tabs.", "box"),
    ("The flow only ever changes ON SCHEDULE and IN PROGRESS. It never touches ON HOLD, ON LEAVE, COMPLETED, NOT STARTED or NOT APPLICABLE.", "box"),
    ("", None),
    ("STEP 4. EQUIPMENT SIGN-OFFS", "h"),
    ("When they are signed off on a machine, type the date in that SO column (SO END RIDER, SO FORKLIFT (REACH TRUCK) ...).", None),
    ("Updates by itself: SIGNED, EQUIP PROGRESS (2 of 3), MISSING shrinks. Pink SO cell = still needed. Grey = not needed for this team.", "auto"),
    ("", None),
    ("STEP 5. ROAD TEST 1", "h"),
    ("PIT TRACKER: type RT1 DATE.", None),
    ("CORRECTIONS LOG: find the badge's ROAD TEST # 1 rows (one per machine, made by the flow). On each row type:", None),
    ("   CATEGORY (Safety, Coaching or Clean Pass), START TIME and END TIME (example 9:05 AM), IDLE MIN only if they sat waiting on congestion or other operators.", None),
    ("   COAST CERTIFIED (Yes / No): pallet jack rows only.  ISSUE 1 to ISSUE 4: pick each correction from the list.  NOTES if needed.", None),
    ("Do not touch NAME, trainers, MINUTES, TIME LIMIT, OVER TIME, CORRECTIONS, AUTO FAIL.", None),
    ("Updates by itself on PIT TRACKER: ROAD TEST (Pass / Pass w/ Corrections / Fail - 4+ Corrections / Auto Fail), RT1 CORRECTIONS, ROADTEST SUMMARY, OPPORTUNITY.", "auto"),
    ("No row for a machine? Add one in the next empty log row: BADGE, ROAD TEST #, PIT TYPE.", None),
    ("", None),
    ("ROAD TEST RULES", "ruleh"),
    ("3 corrections are allowed (all machines on the road test added together). The 4th correction is a failed attempt.", "rule"),
    ("Any 'Auto Fail' issue, or going over the time limit (pallet jack 25 min, forklift / reach truck 25 min, dock truck / sit down lift 23 min), is an Auto Fail. Idle time outside the operator's control does not count.", "rule"),
    ("After a 1st fail: 10 more hours of training before the retest.", "rule"),
    ("A 2nd fail can mean termination, depending on alternative role availability.", "rule"),
    ("Forklift, existing associate: after a 2nd fail, wait 6 months before restarting. No third attempt after failing twice again.", "rule"),
    ("A pass continues to OTJ training and counts as the certification for that machine.", "rule"),
    ("", None),
    ("STEP 6. RETEST (only after a fail)", "h"),
    ("PIT TRACKER: type RT2 DATE. The flow adds ROAD TEST # 2 rows (same machines). Fill them like Step 5. ROAD TEST 2 shows the result.", None),
    ("", None),
    ("STEP 7. COMPLETED", "h"),
    ("PIT TRACKER: SIGN OFF DATE, ENDING TRAINER, PIT PHASE = PIT - COMPLETED, PIT STATUS = COMPLETED, COMP STATUS = COMPLETED.", None),
    ("The flow fills STATUS DATE and posts the sign-off message in Teams. The trainee shows on the COMPLETED tab until 9 AM the next day. Nothing is moved; the row stays on PIT TRACKER.", "auto"),
    ("SIGN-OFF CHECK turns red (CHECK: ...) if a required machine has no SO date. Fill it in.", None),
    ("", None),
    ("OTHER ENDINGS", "h"),
    ("Terminated: COMP STATUS = TERMINATED. The flow fills STATUS DATE; shows on the TERMINATED tab until 9 AM the next day. Row turns grey italic.", None),
    ("On leave: PIT STATUS = ON LEAVE (shows on the ON LEAVE tab). When they come back, set PIT STATUS back to ON SCHEDULE.", None),
    ("On hold: PIT STATUS = ON HOLD. Put the reason in NOTES.", None),
    ("", None),
    ("INCIDENTS (impact, near miss, incident, checklist failure)", "h"),
    ("Tab: INCIDENTS, next empty row: pick BADGE and TYPE. The flow fills DATE, LOCATION and EQUIPMENT (fix them if wrong).", None),
    ("CHARGED TO fills by itself: Campus South = the BEGINNING trainer. Main = the MIDDLE trainer, or the ENDING trainer if there is no middle trainer.", "auto"),
    ("If a different trainer was actually with them, pick that trainer in CHARGED TO OVERRIDE. It wins over the automatic choice.", None),
    ("Then fill: PAPERWORK DONE, TRAINEE STATEMENT, TRAINER STATEMENT (or for a Checklist Failure the two TAUGHT CHECKLIST answers), and ACTION TAKEN.", None),
    ("STATUS turns Complete when everything is in. Incidents do not post to Teams.", "auto"),
    ("", None),
    ("TRAINER AUDIT (when you observe a trainer)", "h"),
    ("Tab: TRAINER AUDIT, next empty row: TRAINER, OBSERVER, DATE / TIME, DEPARTMENT, TRAINEE / WEEK, PHASE. Score each line 1, 2, 3, N/O or N/A with a real example in the EVIDENCE column next to it. Then section 05.", None),
    ("Averages fill by themselves (N/O and N/A are skipped) and roll into TRAINER ANALYTICS.", "auto"),
    ("", None),
    ("WHAT THE FLOW DOES (every 15 minutes)", "h"),
    ("Fills MOVED TO PIT (hire date + 1), switches ON SCHEDULE / IN PROGRESS from hours behind, fills STATUS DATE on Completed / Terminated, adds Corrections Log rows for road test 1 and 2, fills incident DATE / LOCATION / EQUIPMENT, and posts sign-off messages in Teams. It never deletes anything.", None),
    ("Changes can take up to 15 minutes to appear.", None),
    ("", None),
    ("WEEKLY / YEARLY", "h"),
    ("Weekly: DASHBOARD (open retests, sign-off checks, 8+ hours behind, open paperwork) and TRAINER ANALYTICS.", None),
    ("New trainer: type the name in LIST column B (first empty row).", None),
    ("March: OFFSET_HOURS -4 in the script; November: back to -5 (Automate tab > StampAndNotify).", None),
    ("Once a year: INCIDENTS, filter RETENTION = 'Past 5 yrs - OK to clear', copy to an archive if wanted, then clear those typed cells.", None),
    ("Something looks wrong? Do not delete rows or formulas. Write down the badge and the tab and tell Tim.", None),
]
r = 1
for t, kind in how:
    c = H.cell(r, 2, t)
    c.alignment = Alignment(wrap_text=True, vertical="center")
    if kind == "title":
        c.font = TFONT
    elif kind == "h":
        c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="375623")
    elif kind == "i":
        c.font = Font(italic=True)
    elif kind == "dk":
        c.font = HFONT; c.fill = DKGREEN
    elif kind == "gr":
        c.font = HFONT; c.fill = GREEN
    elif kind == "bl":
        c.font = HFONT; c.fill = BLUE
    elif kind == "auto":
        c.font = Font(color="1F4E78", italic=True)
    elif kind in ("box", "rule", "boxh", "ruleh"):
        c.fill = BOX if kind.startswith("box") else RULEBOX
        c.border = BORDER
        if kind.endswith("h"):
            c.font = BOLD
    r += 1
H.sheet_view.showGridLines = False

# ---------------- SETUP ----------------
U = S["SETUP"]
U.column_dimensions["A"].width = 125
_md = open(os.path.join(HERE, "pit-power-automate-walkthrough.md")).read()
SCRIPTS = re.findall(r"```ts\n(.*?)```", _md, re.S)
SCRIPT, IMPORT = SCRIPTS[0].rstrip("\n"), SCRIPTS[1].rstrip("\n")
assert "CorrectionsLog" in SCRIPT and "HOURS MISSED" in SCRIPT and "V3 TRACKER" in IMPORT
mono = Font(name="Consolas", size=10)
grey = PatternFill("solid", fgColor="F2F2F2")
V3_TH = ["BADGE", "NAME", "TEAM", "SCH", "HIRE TYPE", "WEEK", "PIT PHASE", "PIT STATUS", "HIRE DATE",
         "BEGINNING TRAINER", "COMP STATUS", "RT1 DATE", "ROAD TEST", "RT2 DATE", "ROAD TEST 2", "SIGN OFF DATE",
         "ENDING TRAINER", "OPPORTUNITY", "ROADTEST SUMMARY", "ROADTEST SUMMARY 2", "RT1 CORRECTIONS",
         "RT2 CORRECTIONS", "MOVED TO PIT", "STATUS DATE", "DAYS CAMPUS SOUTH", "DAYS PIT", "PIT HOURS", "PACE",
         "SO END RIDER", "SO CENTER RIDER", "SO FORKLIFT", "SO DOCK TRUCK", "SO REACH TRUCK", "SO CHERRY PICKER",
         "SO SIT DOWN LIFT"]
V3_TO_V4 = {"SO FORKLIFT": "SO FORKLIFT (REACH TRUCK)", "SO REACH TRUCK": "SO FORKLIFT (REACH TRUCK)"}
V3_INPUTS = [h for h in V3_TH if V3_TO_V4.get(h, h) in INPUTS or h in FLOWCOLS]
lines = [
    ("PIT TRACKER v4: SETUP (one time; no trainee data in this file)", TFONT),
    ("Daily use is on the HOW TO USE (DAILY) tab. This tab is for setting the file up and for moving from v3.", None),
    ("", None),
    ("A. FIRST TIME", BOLD),
    ("1. Upload this file to OneDrive/SharePoint (same place as v3) and open it in Excel (browser). Keep v3 as it is until you switch.", None),
    ("2. LIST: type real trainer names over TRAINER 1..TRAINER 13 / BACKUP (column B). TRAINER ANALYTICS follows automatically.", None),
    ("3. Road Test Corrections List: built from the road test forms. Add any lines from your live v3 list in the empty cells under", None),
    ("   each machine (keep the 'Label:' at the start). Reach Truck has no form yet: add its items there.", None),
    ("4. Moving from v3: section F below, BEFORE the flow is turned on.", None),
    ("", None),
    ("B. SAVE THE SCRIPTS (Power Automate part 1)", BOLD),
    ("1. Automate tab > New Script. Delete the sample code.", None),
    ("2. Select the grey StampAndNotify cells below (first line 'function main(' to the last '}'), Ctrl+C, paste into the editor.", None),
    ("3. Rename it StampAndNotify, Save, click Run once: it should finish with no error.", None),
    ("   OFFSET_HOURS = -5 (Eastern Standard). Change to -4 from mid-March to early November.", None),
    ("4. Same for ImportFromV3 (only needed once, for section F).", None),
    ("", None),
]
r = 1


def put(t, fnt=None):
    global r
    c = U.cell(r, 1, t)
    if fnt:
        c.font = fnt
    r += 1


def block(text):
    global r
    for ln in text.split("\n"):
        c = U.cell(r, 1)
        c.value = ln if ln.strip() else " "
        c.data_type = "s"
        c.font, c.fill = mono, grey
        r += 1


for t, fnt in lines:
    put(t, fnt)
put("STAMPANDNOTIFY SCRIPT (runs every 15 minutes from the flow)", BOLD)
block(SCRIPT)
put("")
flow = [
    ("C. BUILD THE FLOW (Power Automate part 2)", BOLD),
    ("1. make.powerautomate.com (work account) > Create > Scheduled cloud flow.", None),
    ("   Name: PIT Tracker v4 - Stamp and Notify. Starting: today. Repeat every: 15 Minute. Create.", None),
    ("   (Or open the v3 flow and point its Run script step at PIT_TRACKER_v4.xlsx. Only one flow may run.)", None),
    ("2. New step: Excel Online (Business) > Run script. Location: your SharePoint site or OneDrive for Business,", None),
    ("   File: PIT_TRACKER_v4.xlsx, Script: StampAndNotify.", None),
    ("3. New step: Control > Apply to each. Select an output: dynamic content > result (from Run script).", None),
    ("4. Inside Apply to each: Microsoft Teams > Post message in a chat or channel. Post as: Flow bot. Post in: your channel or chat.", None),
    ("   Message: dynamic content > Current item.", None),
    ("5. Save. Then Test > Manually > Test.", None),
    ("", None),
    ("D. TEST IT END TO END", BOLD),
    ("1. PIT TRACKER test row: badge 99999, name TEST, TEAM DRY LOADER, PIT PHASE 'Campus South PIT - End Rider',", None),
    ("   PIT STATUS ON SCHEDULE, HIRE DATE = yesterday, all three trainers, COMP STATUS ACTIVE.", None),
    ("2. Run the flow: MOVED TO PIT = today, and CORRECTIONS LOG gets 2 rows for 99999 (End Rider, Dock Truck). Run again: no new rows.", None),
    ("3. HOURS MISSED = 8, run: PIT STATUS = IN PROGRESS. HOURS MADE UP = 8, run: back to ON SCHEDULE.", None),
    ("4. RT1 DATE = today; on the log rows type CATEGORY, times (one of them 30 minutes) and issues. ROAD TEST = Auto Fail (over time).", None),
    ("5. RT2 DATE = today, run: 2 ROAD TEST # 2 rows appear.", None),
    ("6. INCIDENTS: BADGE 99999, TYPE Near Miss, run: DATE, LOCATION (Campus South), EQUIPMENT fill. CHARGED TO = beginning trainer;", None),
    ("   set LOCATION = Main: CHARGED TO = middle trainer. Pick a name in CHARGED TO OVERRIDE: it shows that name instead.", None),
    ("7. PIT STATUS and COMP STATUS = COMPLETED + SIGN OFF DATE, run: STATUS DATE fills, COMPLETED tab shows it, Teams message posts.", None),
    ("8. Clean up: clear the cells you typed (select, Delete) on all three tabs. Do not delete table rows.", None),
    ("", None),
    ("E. LIMITS AND RULES", BOLD),
    ("- Capacity: 1,000 trainees, 4,000 Corrections Log rows, 2,000 incidents, 500 audits. The flow runs 96 times a day (limit about 1,600).", None),
    ("- ROAD TEST adds up every log row with the same BADGE and ROAD TEST #: any Auto Fail issue or OVER TIME = Auto Fail;", None),
    ("  4+ corrections = Fail - 4+ Corrections; 1-3 = Pass w/ Corrections; 0 = Pass.", None),
    ("- Required machines: ReqTable on LIST, using TRAINING FOR when filled, else TEAM. SUPERVISOR / MANAGER / CROSSTRAIN rows are blank", None),
    ("  on purpose; the single-machine rows under the teams serve CROSSTRAIN.", None),
    ("- CHARGED TO (incidents): one trainer. CHARGED TO OVERRIDE if filled; else Campus South = beginning trainer;", None),
    ("  Main = middle trainer, or the ending trainer when there is no middle (beginning if both are blank).", None),
    ("- Trainer credit: road test 1 counts for beginning, middle and ending trainer; road test 2 for the middle and ending trainer", None),
    ("  (ending only when there is no middle). Incident counts and teaching gaps go to the CHARGED TO trainer.", None),
    ("- WEEK, DAYS PIT, PIT HOURS stop at SIGN OFF DATE, else at STATUS DATE once COMPLETED/TERMINATED, else today.", None),
    ("- Training day = 8 hours (shift 6:00 AM-2:30 PM, 30-min lunch). PIT HOURS = weekdays from the day after hire x 8. TRAINED HOURS = PIT HOURS minus HOURS BEHIND. PACE uses TRAINED HOURS:", None),
    ("  over 60 Held back; under 40 and signed off Rushed.", None),
    ("- 5-YEAR RESET (once a year): INCIDENTS > filter RETENTION = 'Past 5 yrs - OK to clear' > archive if wanted > clear typed cells.", None),
    ("- If the flow fails: open it > Run history > the failed run shows the step and the error.", None),
    ("", None),
    ("F. MOVING FROM v3 (one time, BEFORE the v4 flow is turned on)", BOLD),
    ("Automatic way (recommended):", BOLD),
    ("1. v3 PIT TRACKER: select all (corner box), Ctrl+C. v4 V3 TRACKER tab: click A1, Ctrl+Shift+V (values only).", None),
    ("2. Same for v3 CORRECTIONS LOG into V3 LOG, and v3 INCIDENTS into V3 INCIDENTS.", None),
    ("3. Run the ImportFromV3 script (below). It copies trainees by column name, turns each old one-row road test into one v4 log row", None),
    ("   (ROAD TEST # 1 or 2, old PIT TYPE, CATEGORY, ISSUE 1-4), and copies incidents. Running it twice does not duplicate anything.", None),
    ("4. Check the tabs, clear the three V3 tabs, fill TRAINING FOR / MIDDLE TRAINER / HOURS MISSED where needed.", None),
    ("5. Turn off the v3 flow. Turn on the v4 flow. The flow then adds per-machine rows only for trainees with no road test rows yet.", None),
    ("By hand (if you prefer): paste VALUES ONLY, column by column, using this map (v3 column > v4 column):", BOLD),
]
for t, fnt in flow:
    put(t, fnt)
for h in V3_INPUTS:
    h4 = V3_TO_V4.get(h, h)
    put(f"   {CL(V3_TH.index(h)+1)} {h}  >  {C[h4]} {h4}" + ("  (if both v3 dates are filled, use the later one)" if h in V3_TO_V4 else ""))
put("   New in v4, fill by hand: " + ", ".join(f"{C[h]} {h}" for h in ["TRAINING FOR", "MIDDLE TRAINER", "HOURS MISSED",
                                                                      "HOURS MADE UP", "NOTES"]))
put("   Old corrections by hand: for each v3 road test, one v4 log row: BADGE, ROAD TEST # (1 or 2), PIT TYPE, CATEGORY, ISSUE 1-4.")
put("   Incidents by hand: v4 adds MID TRAINER after BEG TRAINER, so every column from END TRAINER on moves one to the right.")
put("")
put("IMPORTFROMV3 SCRIPT (run once by hand; not part of the flow)", BOLD)
block(IMPORT)

# SETUP legend
PAL = {"green": ("C6EFCE", "006100"), "yellow": ("FFEB9C", "9C5700"), "red": ("FFC7CE", "9C0006"),
       "orange": ("FCD5B4", "974706"), "blue": ("DDEBF7", "1F4E78"), "purple": ("E4DFEC", "5B2C6F"),
       "gray": ("EDEDED", "595959"), "ltred": ("FFE5E5", "9C0006"),
       "teal": ("D9F2EE", "0E5E57"), "dkgray": ("D0D0D0", "262626"),
       "clean": ("92D050", "0B3D0B")}
U["C1"] = "COLOR LEGEND"; U["C1"].font = BOLD
legend = [("green", "Pass / Completed / On pace / signed off / audit score 3"),
          ("yellow", "Pass w/ Corrections / 1-3 corrections / On Hold / partly signed / week 6-7 / audit score 2"),
          ("orange", "Fail - 4+ Corrections / Rushed / week 8+ / coaching flags / 8+ hours behind"),
          ("red", "Auto Fail / 4+ corrections / OVER TIME / Terminated / Held back / CHECK / audit score 1"),
          ("ltred", "Required but still empty (SO date, TRAINING FOR)"), ("blue", "Active / In Progress / Campus South"),
          ("purple", "On Leave"), ("teal", "On Schedule"), ("clean", "Clean Pass (Corrections Log category)"),
          ("dkgray", "Not Applicable"), ("gray", "Not Started / PIT - COMPLETED / not required / not a pallet jack / N/O, N/A"),
          (None, "Gray italic row = TERMINATED")]
for i, (k, t) in enumerate(legend):
    c = U.cell(2 + i, 3, t)
    if k:
        bg, fg = PAL[k]
        c.fill, c.font = PatternFill("solid", fgColor=bg), Font(color=fg)
    else:
        c.font = Font(color="808080", italic=True)
TEAMC = [("FZ teams (FZ FL, FZ SELECTOR, FZ INVENTORY, FZ SANITATION, FZ RECEIVING, FZ CHERRYPICK)", None, "BDD7EE", "1F4E78"),
         ("FULLCASE, FULL CASE FL", ["FULLCASE", "FULL CASE FL"], "C6EFCE", "006100"),
         ("MAINTENANCE", ["MAINTENANCE"], "FFF2CC", "7F6000"),
         ("DRY LOADER", ["DRY LOADER"], "E4DFEC", "5B2C6F"),
         ("DRY INVENTORY, DRY INVENTORY (3RD)", ["DRY INVENTORY", "DRY INVENTORY (3RD)"], "FCE4D6", "974706"),
         ("DRY TUGGER (F), DRY TUGGER (M)", ["DRY TUGGER (F)", "DRY TUGGER (M)"], "F8CBAD", "843C0C"),
         ("DRY SANITATION", ["DRY SANITATION"], "D9D9D9", "3A3A3A"),
         ("S&R DRY FL", ["S&R DRY FL"], "CCF2F2", "0B5563"),
         ("SUPERVISOR", ["SUPERVISOR"], "F4CCE5", "7A1F5C"),
         ("MANAGER", ["MANAGER"], "D9C9A3", "4D3B12"),
         ("CROSSTRAIN", ["CROSSTRAIN"], "E6F5A6", "4A5D00")]
tk = 2 + len(legend) + 1
U.cell(tk, 3, "TEAM COLORS").font = BOLD
for i, (lbl, _, bg, fg) in enumerate(TEAMC):
    c = U.cell(tk + 1 + i, 3, lbl)
    c.fill, c.font = PatternFill("solid", fgColor=bg), Font(color=fg)
hk = tk + 2 + len(TEAMC)
U.cell(hk, 3, "HEADER COLORS").font = BOLD
for i, (fill, t) in enumerate([(DKGREEN, "You type or pick it"), (GREEN, "Automatic formula: do not type"),
                               (BLUE, "The flow fills it: leave blank"), (GREY, "Hidden helper")]):
    c = U.cell(hk + 1 + i, 3, t)
    c.fill, c.font = fill, HFONT
U.column_dimensions["B"].width = 3
U.column_dimensions["C"].width = 80

# ---------------- spill formulas ----------------
SPILLS = []


def put_spill(ws, cell, fx, test_ref):
    ref = test_ref if TEST else cell
    ws[cell] = ArrayFormula(ref, "=" + fx)
    SPILLS.append((ws.title, cell))


for nm, fx in spill.items():
    put_spill(S[nm], "A2", fx, f"A2:{VIS_LAST}21")
put_spill(Y, BOARD_CELL, board, f"A{b0+1}:H{b0+20}")
put_spill(Y, OPEN_CELL, open_inc, f"J{b0+1}:P{b0+20}")

# ---------------- test rows (QA only) ----------------
if TEST:
    today = datetime.date.today()
    now = datetime.datetime.now()
    d = lambda n: today - datetime.timedelta(days=n)
    tm = lambda hh, mm: datetime.time(hh, mm)
    rows = [
        dict(BADGE=9001, NAME="Fake Normal", TEAM="DRY LOADER", SCH="A", **{"HIRE TYPE": "New Hire"},
             **{"PIT PHASE": "PIT - Road Test", "PIT STATUS": "ON SCHEDULE", "HIRE DATE": d(20),
                "BEGINNING TRAINER": "TRAINER 1", "MIDDLE TRAINER": "TRAINER 2", "ENDING TRAINER": "TRAINER 3",
                "COMP STATUS": "ACTIVE", "RT1 DATE": d(3), "RT2 DATE": d(1), "MOVED TO PIT": d(19),
                "HOURS MISSED": 8, "SO END RIDER": d(5)}),
        dict(BADGE=9002, NAME="Fake Maint", TEAM="MAINTENANCE", SCH="B",
             **{"HIRE TYPE": "Rehire", "PIT PHASE": "PIT - Road Test", "PIT STATUS": "IN PROGRESS", "HIRE DATE": d(30),
                "BEGINNING TRAINER": "TRAINER 2", "ENDING TRAINER": "TRAINER 2", "COMP STATUS": "ACTIVE",
                "RT1 DATE": d(2), "MOVED TO PIT": d(29), "HOURS MISSED": 16, "HOURS MADE UP": 4}),
        dict(BADGE=9003, NAME="Fake Sup", TEAM="SUPERVISOR", **{"TRAINING FOR": "FZ FL"}, SCH="C",
             **{"HIRE TYPE": "INTERNAL TRANSFER", "PIT PHASE": "PIT - COMPLETED", "PIT STATUS": "COMPLETED",
                "HIRE DATE": d(15), "BEGINNING TRAINER": "TRAINER 1", "MIDDLE TRAINER": "TRAINER 4",
                "ENDING TRAINER": "TRAINER 3", "COMP STATUS": "COMPLETED", "RT1 DATE": d(4), "SIGN OFF DATE": d(1),
                "MOVED TO PIT": d(14), "STATUS DATE": now, "SO END RIDER": d(6), "NOTES": "Fake note, wraps in the cell"}),
        dict(BADGE=9004, NAME="Fake Cross", TEAM="CROSSTRAIN", **{"TRAINING FOR": "FORKLIFT (REACH TRUCK)"}, SCH="D",
             **{"HIRE TYPE": "INTERNAL TRANSFER", "PIT PHASE": "PIT - Reach Truck", "PIT STATUS": "ON LEAVE",
                "HIRE DATE": d(6), "BEGINNING TRAINER": "TRAINER 4", "COMP STATUS": "ACTIVE", "RT1 DATE": d(1),
                "MOVED TO PIT": d(5)}),
        dict(BADGE=9005, NAME="Fake Mgr", TEAM="MANAGER", SCH="A",
             **{"HIRE TYPE": "INTERNAL TRANSFER", "PIT PHASE": "Campus South PIT - End Rider", "PIT STATUS": "NOT STARTED",
                "HIRE DATE": today, "BEGINNING TRAINER": "TRAINER 1", "COMP STATUS": "ACTIVE"}),
        dict(BADGE=9006, NAME="Fake Recv", TEAM="FZ RECEIVING", SCH="B",
             **{"HIRE TYPE": "New Hire", "PIT PHASE": "FZ PIT - Forklift", "PIT STATUS": "ON SCHEDULE",
                "HIRE DATE": d(8), "BEGINNING TRAINER": "TRAINER 5", "COMP STATUS": "TERMINATED",
                "MOVED TO PIT": d(7), "STATUS DATE": now - datetime.timedelta(hours=2)}),
    ]
    for i, rw in enumerate(rows):
        for h, v in rw.items():
            T[f"{C[h]}{2+i}"] = v
    E1, CR1, F1, DT1, SD1, CP1 = PITTYPES
    R1 = F1
    logs = [  # badge, test, pit, cat, start, end, idle, coast, issues
        (9001, 1, E1, "Safety", tm(9, 0), tm(9, 20), None, "Yes", [CORR[E1][3], CORR[E1][8]]),
        (9001, 1, DT1, "Coaching", tm(9, 30), tm(9, 50), None, None, [CORR[DT1][5], "Coaching: Other site-specific road test coaching (dock truck / sit down lift)"]),
        (9001, 2, E1, "Clean Pass", tm(8, 0), tm(8, 15), None, "Yes", []),
        (9001, 2, DT1, "Clean Pass", tm(8, 20), tm(8, 40), None, None, []),
        (9002, 1, E1, "Clean Pass", tm(7, 0), tm(7, 20), None, "No", []),
        (9002, 1, CR1, "Coaching", tm(7, 25), tm(7, 45), None, "Yes", [CORR[CR1][9]]),
        (9002, 1, F1, "Safety", tm(8, 0), tm(8, 35), 5, None, []),     # 35 - 5 idle = 30 > 25: OVER
        (9002, 1, DT1, "Clean Pass", tm(9, 0), tm(9, 20), None, None, []),
        (9002, 1, CP1, "Clean Pass", tm(10, 40), tm(11, 0), None, None, []),
        (9002, 1, SD1, "Clean Pass", tm(23, 50), tm(0, 10), None, None, []),   # past midnight: 20 min
        (9003, 1, E1, "Coaching", tm(9, 0), tm(9, 22), None, "Yes", [CORR[E1][4]]),
        (9003, 1, F1, "Safety", tm(9, 30), tm(9, 50), None, None, [CORR[F1][12]]),
        (9004, 1, R1, "Clean Pass", tm(10, 0), tm(10, 20), None, None, []),
    ]
    for i, (b, t, p, cat, st, en, idle, coast, iss) in enumerate(logs):
        r = 2 + i
        G[f"{GC['BADGE']}{r}"] = b; G[f"{GC['ROAD TEST #']}{r}"] = t; G[f"{GC['PIT TYPE']}{r}"] = p
        G[f"{GC['CATEGORY']}{r}"] = cat; G[f"{GC['START TIME']}{r}"] = st; G[f"{GC['END TIME']}{r}"] = en
        if idle:
            G[f"{GC['IDLE MIN']}{r}"] = idle
        if coast:
            G[f"{GC['COAST CERTIFIED']}{r}"] = coast
        for k, v in enumerate(iss):
            G[f"{GC['ISSUE ' + str(k+1)]}{r}"] = v
    incs = [(today, 9001, "Near Miss", "Main", "END RIDER"), (d(1), 9002, "Impact", "Campus South", "FORKLIFT (REACH TRUCK)"),
            (d(2), 9003, "Checklist Failure", "Main", "FORKLIFT (REACH TRUCK)")]
    for i, (dt_, b, ty, loc, eq) in enumerate(incs):
        for h, v in zip(["DATE", "BADGE", "TYPE", "LOCATION", "EQUIPMENT"], [dt_, b, ty, loc, eq]):
            I[f"{IC[h]}{2+i}"] = v
    I[f"{IC['CHARGED TO OVERRIDE']}3"] = "TRAINER 5"
    I[f"{IC['TRAINEE: TAUGHT CHECKLIST CORRECTLY?']}4"] = "No"
    I[f"{IC['TRAINER: TAUGHT CHECKLIST CORRECTLY?']}4"] = "No"
    audits = [("TRAINER 1", "Observer A", now - datetime.timedelta(days=3), [3, 3, 2, "N/O", 3, 2, 2, 3, 3, "N/A",
                                                                             3, 3, 3, 3, 3, 1, 2, 3, 3], "Planned", None),
              ("TRAINER 1", "Observer B", now - datetime.timedelta(days=1), [3] * 19, "Not needed", None),
              ("TRAINER 2", "Observer A", now - datetime.timedelta(days=2), ["N/O"] * 19, "Planned", d(0))]
    for i, (trn, obs, when, sc, fu, done) in enumerate(audits):
        r = AUD0 + i
        AU[f"{AC['TRAINER']}{r}"] = trn; AU[f"{AC['OBSERVER']}{r}"] = obs; AU[f"{AC['DATE / TIME']}{r}"] = when
        for (sj, s, _), v in zip(ITEM_H, sc):
            AU[f"{AC[s]}{r}"] = v
        AU[f"{AC['FOLLOW-UP']}{r}"] = fu
        if done:
            AU[f"{AC['FOLLOW-UP DONE DATE']}{r}"] = done

# ---------------- conditional formatting ----------------
def cf(ws, rg, formula, color, bold=False):
    bg, fg = PAL[color]
    ws.conditional_formatting.add(rg, FormulaRule(formula=[formula], fill=PatternFill("solid", fgColor=bg, bgColor=bg),
                                                  font=Font(color=fg, bold=bold)))


def rt_rules(ws, col, last=LAST):
    rg = f"{col}2:{col}{last}"
    cf(ws, rg, f'{col}2="Auto Fail"', "red", True)
    cf(ws, rg, f'{col}2="Fail - 4+ Corrections"', "orange")
    cf(ws, rg, f'{col}2="Pass w/ Corrections"', "yellow")
    cf(ws, rg, f'{col}2="Pass"', "green")


def pace_rules(ws):
    col = C["PACE"]
    rg = f"{col}2:{col}{LAST}"
    for v, k in [("On pace", "green"), ("In progress", "blue"), ("Rushed", "orange"), ("Held back", "red")]:
        cf(ws, rg, f'{col}2="{v}"', k)


def check_rules(ws):
    col = C["SIGN-OFF CHECK"]
    rg = f"{col}2:{col}{LAST}"
    cf(ws, rg, f'LEFT({col}2,5)="CHECK"', "red", True)
    cf(ws, rg, f'{col}2="All signed off"', "green")
    col = C["MISSING"]
    cf(ws, f"{col}2:{col}{LAST}", f'{col}2="Pick TRAINING FOR"', "ltred", True)


def status_rules(ws):
    ps, cs = C["PIT STATUS"], C["COMP STATUS"]
    for v, k in [("NOT STARTED", "gray"), ("IN PROGRESS", "blue"), ("ON HOLD", "yellow"), ("ON LEAVE", "purple"),
                 ("COMPLETED", "green"), ("ON SCHEDULE", "teal"), ("NOT APPLICABLE", "dkgray")]:
        cf(ws, f"{ps}2:{ps}{LAST}", f'TRIM({ps}2)="{v}"', k)
    for v, k in [("ACTIVE", "blue"), ("COMPLETED", "green"), ("TERMINATED", "red")]:
        cf(ws, f"{cs}2:{cs}{LAST}", f'TRIM({cs}2)="{v}"', k)


# PIT TRACKER (cell rules first = higher priority; whole-row team rule last)
for col in [C["ROAD TEST"], C["ROAD TEST 2"]]:
    rt_rules(T, col)
for col in [C["RT1 CORRECTIONS"], C["RT2 CORRECTIONS"]]:
    rg = f"{col}2:{col}{LAST}"
    cf(T, rg, f'AND($A2<>"",ISNUMBER({col}2),{col}2>=4)', "red")
    cf(T, rg, f'AND($A2<>"",ISNUMBER({col}2),{col}2>=1)', "yellow")
    cf(T, rg, f'AND($A2<>"",ISNUMBER({col}2),{col}2=0)', "green")
status_rules(T)
pp = C["PIT PHASE"]
cf(T, f"{pp}2:{pp}{LAST}", f'TRIM({pp}2)="PIT - COMPLETED"', "gray")
cf(T, f"{pp}2:{pp}{LAST}", f'LEFT({pp}2,6)="Campus"', "blue")
cf(T, f"{pp}2:{pp}{LAST}", f'OR(LEFT({pp}2,3)="PIT",LEFT({pp}2,2)="FZ")', "green")
pace_rules(T)
hb = C["HOURS BEHIND"]
cf(T, f"{hb}2:{hb}{LAST}", f'AND($A2<>"",ISNUMBER({hb}2),{hb}2>=8)', "orange", True)
tf = C["TRAINING FOR"]
cf(T, f"{tf}2:{tf}{LAST}", f'AND($A2<>"",${C["REQ ROW"]}2="",{tf}2="")', "ltred")
ep = C["EQUIP PROGRESS"]
cf(T, f"{ep}2:{ep}{LAST}", f'AND(${C["REQUIRED"]}2<>"",${C["SIGNED"]}2=${C["REQUIRED"]}2)', "green")
cf(T, f"{ep}2:{ep}{LAST}", f'AND(${C["REQUIRED"]}2<>"",N(${C["SIGNED"]}2)<N(${C["REQUIRED"]}2))', "yellow")
so0, so1 = C[SO_COLS[0]], C[SO_COLS[-1]]
so = f"{so0}2:{so1}{LAST}"
req = f'INDEX(LIST!R$2:R${LR},${C["REQ ROW"]}2)'
cf(T, so, f'AND($A2<>"",${C["REQ ROW"]}2<>"",{so0}2<>"",IFERROR({req}="X",FALSE))', "green")
cf(T, so, f'AND($A2<>"",${C["REQ ROW"]}2<>"",{so0}2="",IFERROR({req}="X",FALSE))', "ltred")
cf(T, so, f'AND($A2<>"",${C["REQ ROW"]}2<>"",IFERROR({req}<>"X",FALSE))', "gray")
check_rules(T)
wk = C["WEEK"]
cf(T, f"{wk}2:{wk}{LAST}", f'AND(TRIM(${C["COMP STATUS"]}2)="ACTIVE",ISNUMBER({wk}2),{wk}2>=8)', "orange")
cf(T, f"{wk}2:{wk}{LAST}", f'AND(TRIM(${C["COMP STATUS"]}2)="ACTIVE",ISNUMBER({wk}2),{wk}2>=6)', "yellow")
for col in [C[h] for h in ["INCIDENTS", "IMPACTS", "NEAR MISSES", "CHECKLIST FAILS"]]:
    cf(T, f"{col}2:{col}{LAST}", f'AND($A2<>"",ISNUMBER({col}2),{col}2>0)', "red")
op = C["OPEN PAPERWORK"]
cf(T, f"{op}2:{op}{LAST}", f'AND($A2<>"",ISNUMBER({op}2),{op}2>0)', "red", True)

# CORRECTIONS LOG
i1, i4 = GC["ISSUE 1"], GC["ISSUE 4"]
cf(G, f"{i1}2:{i4}{LLAST}", f'OR(ISNUMBER(SEARCH("Auto Fail",{i1}2)),LEFT({i1}2,15)="Safety Absolute")', "red")
cf(G, f"{i1}2:{i4}{LLAST}", f'{i1}2<>""', "yellow")
ca = GC["CATEGORY"]
cf(G, f"{ca}2:{ca}{LLAST}", f'TRIM({ca}2)="Clean Pass"', "clean", True)
cf(G, f"{ca}2:{ca}{LLAST}", f'TRIM({ca}2)="Safety"', "red")
cf(G, f"{ca}2:{ca}{LLAST}", f'TRIM({ca}2)="Coaching"', "blue")
ot = GC["OVER TIME"]
cf(G, f"{ot}2:{ot}{LLAST}", f'{ot}2="OVER"', "red", True)
cf(G, f"{ot}2:{ot}{LLAST}", f'{ot}2="OK"', "green")
cc = GC["CORRECTIONS"]
cf(G, f"{cc}2:{cc}{LLAST}", f'AND(ISNUMBER({cc}2),{cc}2>=4)', "red")
cf(G, f"{cc}2:{cc}{LLAST}", f'AND(ISNUMBER({cc}2),{cc}2>=1)', "yellow")
af = GC["AUTO FAIL"]
cf(G, f"{af}2:{af}{LLAST}", f'AND(ISNUMBER({af}2),{af}2>0)', "red", True)
co = GC["COAST CERTIFIED"]
cf(G, f"{co}2:{co}{LLAST}", f'AND($A2<>"",ISERROR(SEARCH("Pallet_Jack",${GC["PIT TYPE"]}2)))', "gray")
cf(G, f"{co}2:{co}{LLAST}", f'{co}2="Yes"', "green")
rtn = GC["ROAD TEST #"]
cf(G, f"A2:{GC['NOTES']}{LLAST}", f'AND($A2<>"",${rtn}2=2)', "purple")   # road test 2 rows tinted

# TRAINER ANALYTICS
ta_last = 4 + NT - 1
A.conditional_formatting.add(f"J4:J{ta_last}", ColorScaleRule(start_type="num", start_value=0.6, start_color="F8696B",
    mid_type="num", mid_value=0.75, mid_color="FFEB84", end_type="num", end_value=0.9, end_color="63BE7B"))
A.conditional_formatting.add(f"M4:M{ta_last}", ColorScaleRule(start_type="num", start_value=0.1, start_color="63BE7B",
    mid_type="num", mid_value=0.25, mid_color="FFEB84", end_type="num", end_value=0.4, end_color="F8696B"))
A.conditional_formatting.add(f"AA4:AA{ta_last}", ColorScaleRule(start_type="num", start_value=1, start_color="F8696B",
    mid_type="num", mid_value=2, mid_color="FFEB84", end_type="num", end_value=3, end_color="63BE7B"))
cf(A, f"H4:H{ta_last}", 'AND(ISNUMBER(H4),H4>0)', "red")
cf(A, f"I4:I{ta_last}", 'AND(ISNUMBER(I4),I4>0)', "orange")
cf(A, f"P4:Q{ta_last}", 'AND(ISNUMBER(P4),P4>0)', "orange")
cf(A, f"R4:S{ta_last}", 'AND(ISNUMBER(R4),R4>0)', "red")
cf(A, f"T4:T{ta_last}", 'AND(ISNUMBER(T4),T4>0)', "orange")
cf(A, f"U4:U{ta_last}", 'AND(ISNUMBER(U4),U4>0)', "yellow")
cf(A, f"V4:W{ta_last}", 'AND(ISNUMBER(V4),V4>0)', "red", True)
cf(A, f"AB4:AB{ta_last}", 'AND(ISNUMBER(AB4),AB4>0)', "orange", True)
for i in range(NT):
    r = g0 + 1 + i
    A.conditional_formatting.add(f"B{r}:I{r}", ColorScaleRule(start_type="num", start_value=0, start_color="FFFFFF",
        mid_type="percentile", mid_value=50, mid_color="FFEB84", end_type="max", end_color="F8696B"))

# TRAINER AUDIT
for c in SCORE_COLS:
    rg = f"{c}{AUD0}:{c}{ALAST}"
    cf(AU, rg, f'{c}{AUD0}=1', "red", True)
    cf(AU, rg, f'{c}{AUD0}=2', "yellow")
    cf(AU, rg, f'{c}{AUD0}=3', "green")
    cf(AU, rg, f'OR({c}{AUD0}="N/O",{c}{AUD0}="N/A")', "gray")
a1, a2 = AC[AH0[7]], AC["OVERALL AVG"]
AU.conditional_formatting.add(f"{a1}{AUD0}:{a2}{ALAST}", ColorScaleRule(start_type="num", start_value=1, start_color="F8696B",
    mid_type="num", mid_value=2, mid_color="FFEB84", end_type="num", end_value=3, end_color="63BE7B"))

# DASHBOARD
cf(D, "B5", 'AND(ISNUMBER(B5),B5>0)', "red", True)
cf(D, "B6", 'AND(ISNUMBER(B6),B6>0)', "orange", True)
cf(D, "B9", 'AND(ISNUMBER(B9),B9>0)', "orange", True)
cf(D, "B10", 'AND(ISNUMBER(B10),B10>0)', "ltred", True)
cf(D, f"E{T0+1}:E{T0+len(TEAMS)}", f'AND(ISNUMBER(E{T0+1}),E{T0+1}>0)', "orange")
assert D["A5"].value == "Open Safety Retests" and D["A6"].value == "Open Coaching Retests"
assert D["A9"].value.startswith("Behind") and D["A10"].value == "Need TRAINING FOR"
cf(D, f"E{mr+1}:F{mt}", f'AND(ISNUMBER(E{mr+1}),E{mr+1}>0)', "red")
cf(D, f"H{it+2}", f'AND(ISNUMBER(H{it+2}),H{it+2}>0)', "red", True)
cf(D, f"J{T0+1}:J{T0+5}", f'AND(ISNUMBER(J{T0+1}),J{T0+1}>0)', "orange")

# DAILY SUMMARY
assert Y.cell(a0 + 2, 1).value == "Road tests passed" and Y.cell(a0 + 3, 1).value == "Road tests failed"
cf(Y, f"B{a0+2}", f"AND(ISNUMBER(B{a0+2}),B{a0+2}>0)", "green", True)
cf(Y, f"B{a0+3}", f"AND(ISNUMBER(B{a0+3}),B{a0+3}>0)", "red", True)
for i in range(4):
    cf(Y, f"E{a0+1+i}", f'AND(ISNUMBER(E{a0+1+i}),E{a0+1+i}>0)', "red" if i < 2 else ("orange" if i == 2 else "yellow"))

# Spill tabs
for nm in ["COMPLETED", "TERMINATED", "ON LEAVE"]:
    W = S[nm]
    rt_rules(W, C["ROAD TEST"]); rt_rules(W, C["ROAD TEST 2"]); pace_rules(W); check_rules(W); status_rules(W)

# INCIDENTS
ty = IC["TYPE"]
for v, k in [("Incident", "red"), ("Impact", "red"), ("Near Miss", "orange"), ("Checklist Failure", "yellow")]:
    cf(I, f"{ty}2:{ty}{ILAST}", f'${ty}2="{v}"', k)
st = IC["STATUS"]
cf(I, f"{st}2:{st}{ILAST}", f'${st}2="Open"', "red", True)
cf(I, f"{st}2:{st}{ILAST}", f'${st}2="Complete"', "green")
am = IC["ANSWERS MATCH"]
cf(I, f"{am}2:{am}{ILAST}", f'${am}2="Teaching gap"', "red", True)
cf(I, f"{am}2:{am}{ILAST}", f'${am}2="Follow up"', "orange")
cf(I, f"{am}2:{am}{ILAST}", f'${am}2="OK"', "green")
dop = IC["DAYS OPEN"]
cf(I, f"{dop}2:{dop}{ILAST}", f'AND(ISNUMBER(${dop}2),${dop}2>=7)', "red", True)
cf(I, f"{dop}2:{dop}{ILAST}", f'AND(ISNUMBER(${dop}2),${dop}2>=3)', "orange")
rt_ = IC["RETENTION"]
cf(I, f"{rt_}2:{rt_}{ILAST}", f'${rt_}2<>""', "gray")
cf(I, f"{IC['TRAINEE STATEMENT']}2:{IC['TRAINER STATEMENT']}{ILAST}", f'${ty}2="Checklist Failure"', "gray")
cf(I, f"{IC['TRAINEE: TAUGHT CHECKLIST CORRECTLY?']}2:{IC['TRAINER: TAUGHT CHECKLIST CORRECTLY?']}{ILAST}",
   f'OR(${ty}2="Incident",${ty}2="Impact",${ty}2="Near Miss")', "gray")


# Team colors (lowest priority)
def team_cf(ws, rg, key, guard=None):
    for _, teams, bg, fg in TEAMC:
        fx = f'LEFT(TRIM({key}),2)="FZ"' if teams is None else "OR(" + ",".join(f'TRIM({key})="{t}"' for t in teams) + ")"
        if guard:
            fx = f"AND({guard},{fx})"
        ws.conditional_formatting.add(rg, FormulaRule(formula=[fx], fill=PatternFill("solid", fgColor=bg, bgColor=bg),
                                                      font=Font(color=fg)))


team_cf(T, f"A2:{VIS_LAST}{LAST}", "$C2", '$A2<>""')
T.conditional_formatting.add(f"A2:{VIS_LAST}{LAST}", FormulaRule(formula=[f'AND($A2<>"",TRIM(${C["COMP STATUS"]}2)="TERMINATED")'],
                             font=Font(color="808080", italic=True)))
team_cf(D, f"A{T0+1}:E{T0+len(TEAMS)}", f"$A{T0+1}")
team_cf(Y, f"A7:F{6 + len(TEAMS)}", "$A7")
for nm in ["COMPLETED", "TERMINATED", "ON LEAVE"]:
    team_cf(S[nm], f"A2:{VIS_LAST}{LAST}", "$C2", '$A2<>""')
team_cf(I, f"A2:{CL(len(IH))}{ILAST}", f"${IC['TEAM']}2", f"${IC['BADGE']}2<>\"\"")
team_cf(L, f"C2:C{LR}", "C2")
team_cf(L, f"Q2:Q{LR}", "Q2")
team_cf(L, f"AH2:AH{LR}", "AH2")
assert D[f"A{T0+1}"].value == TEAMS[0] and Y["A7"].value == TEAMS[0]

wb.active = 0
wb.save(OUT)

# ---------------- post-process: dynamic array metadata for the spill formulas ----------------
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
print("corrections per machine:", {k: len(v) for k, v in CORR.items()})
