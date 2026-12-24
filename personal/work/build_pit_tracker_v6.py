"""Build PIT_TRACKER_v6.xlsx (clean template for fresh starts, no trainee data).

v6 (12/23/2026), on top of v5:
1. Time limit is reference only: going over never fails or adds a correction. The Corrections Log shows
   OVER TIME as "OVER 2 min" / "UNDER 3 min" and the tracker / Teams fail message show "Time: 27 min (limit 25, over 2 min)".
2. ATTENDANCE tab (only days not on time: TARDY / ABSENT / OFF / ON LEAVE). HOURS MISSED on PIT TRACKER is a SUMIFS
   from it; HOURS MADE UP is gone; HOURS BEHIND = HOURS MISSED; OFF and ON LEAVE weekdays pause the PIT HOURS clock.
   LAST ATTENDANCE column. LIST setting "Leave counts as missed hours?" (NO, Tim confirmed 12/23).
3. TRIPLE JACK: crosstrain-only machine on the end rider form (Triple_Jack list, 25 min reference, SO column).
4. TEAM TRAINER (works like SUPERVISOR: picks a job in TRAINING FOR), teal.
5. HIRE TYPE TRAIN THE TRAINER (works like CROSSTRAIN), orange, with the TTT CHECKLIST tab.
Moving from v5 (12/24/2026): the in-place UpgradeToV6 script is retired (Excel Online limits). This clean v6 file has
V5 paste tabs; Tim pastes his v5 tabs there as values and runs ImportFromV5 (ImportFromV5.ts), like v3 -> v5.
HOURS MISSED BEFORE V6 (hidden) holds the v5 typed totals; attendance after the end of a trainee's clock is not counted.

Usage: python3 build_pit_tracker_v6.py OUT.xlsx [--test | --qa]
--test adds fake trainees / log rows / incidents / audits / attendance / TTT rows and writes spill formulas with fixed
ranges so LibreOffice can recalc them for QA. --qa = fixed spill ranges only (no fake rows), for the ImportFromV5 test.
Never ship a --test or --qa build.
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
QA = "--qa" in sys.argv    # fixed spill ranges for LibreOffice, no fake rows
FIXED = TEST or QA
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
          "PIT - Sit Down Lift", "PIT - Triple Jack", "PIT - Road Test", "FZ PIT - Selection", "FZ PIT - Forklift", "FZ PIT - Road Test",
          "PIT - COMPLETED"]
TRAINERS = [f"TRAINER {i}" for i in range(1, 14)] + ["BACKUP"]
TEAMS = ["DRY INVENTORY", "DRY INVENTORY (3RD)", "DRY LOADER", "DRY SANITATION", "DRY TUGGER (F)", "DRY TUGGER (M)",
         "FULLCASE", "FULL CASE FL", "FZ FL", "FZ SELECTOR", "FZ INVENTORY", "FZ SANITATION", "MAINTENANCE", "S&R DRY FL",
         "FZ RECEIVING", "FZ CHERRYPICK", "SUPERVISOR", "MANAGER", "TRAINER"]
VARIABLE = ["SUPERVISOR", "MANAGER", "TRAINER"]   # teams that pick a job in TRAINING FOR
SCH = ["A", "B", "C", "D"]
TTT = "TRAIN THE TRAINER"
HIRE = ["New Hire", "Rehire", "INTERNAL TRANSFER", "CROSSTRAIN", TTT]
XHIRE = ["CROSSTRAIN", TTT]   # hire types that keep their real TEAM and pick TRAINING FOR
PSTAT = ["NOT STARTED", "IN PROGRESS", "ON SCHEDULE", "ON HOLD", "ON LEAVE", "COMPLETED", "NOT APPLICABLE"]
CSTAT = ["ACTIVE", "COMPLETED", "TERMINATED", "JOB CHANGED"]
ENDED = ["COMPLETED", "TERMINATED", "JOB CHANGED"]   # clock stops, leaves the active counts
RTCAT = ["Safety", "Coaching", "Clean Pass"]
# Forklift (FL) IS the reach truck at this site: one machine, forklift form, 25 min.
FLRT = "Forklift_Reach_Truck"
FZPJ, FZFL = "FZ_Pallet_Jack", "FZ_Forklift"   # freezer road test forms (FZ teams / FZ TRAINING FOR)
TJ = "Triple_Jack"   # v6: crosstrain-only, end rider (dry) form
PITTYPES = ["End_Rider_Pallet_Jack", "Center_Rider_Pallet_Jack", FLRT, "Dock_Truck", "Sit_Down_Lift", "Cherry_Picker",
            FZPJ, FZFL, TJ]
NP = len(PITTYPES)
PT_LAST = NP + 1    # last LIST row of the PIT TYPE lists (I, AJ:AM)
EQUIP = ["END RIDER", "CENTER RIDER", "FORKLIFT (REACH TRUCK)", "DOCK TRUCK", "CHERRY PICKER", "SIT DOWN LIFT", "TRIPLE JACK"]
NE = len(EQUIP)
REQ_LAST = CL(17 + NE)   # last ReqTable column (W)
PIT_OF = {"END RIDER": "End_Rider_Pallet_Jack", "CENTER RIDER": "Center_Rider_Pallet_Jack", "FORKLIFT (REACH TRUCK)": FLRT,
          "DOCK TRUCK": "Dock_Truck", "SIT DOWN LIFT": "Sit_Down_Lift", "CHERRY PICKER": "Cherry_Picker",
          "TRIPLE JACK": TJ}
TIME_LIMIT = {"End_Rider_Pallet_Jack": 25, "Center_Rider_Pallet_Jack": 25, FLRT: 25, "Dock_Truck": 23,
              "Sit_Down_Lift": 23, "Cherry_Picker": "None", FZPJ: 25, FZFL: 25, TJ: 25}
MACHINE_NAME = {FZPJ: "FZ PALLET JACK (END RIDER)", FZFL: "FZ FORKLIFT (REACH TRUCK)", TJ: "TRIPLE JACK"}   # display names on the log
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
    "SUPERVISOR": [], "MANAGER": [], "TRAINER": []}   # TRIPLE JACK: no team needs it (crosstrain only)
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
TIME_AF_OLD = AF + "Exceeded the time limit"   # v5 only: removed in v6 (time limit is reference only)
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

# Freezer road test (photos 12/18: "PIT Safety Evaluation Freezer" = pallet jack, "PIT Safety Evaluation FZ Forklift").
# These replace the dry route (Full Case locker, 94/95 / 17/18 / 38-40 aisles, 300 dock) on FZ_ lists; every
# machine item and auto fail from the general forms still applies. Same 3 corrections allowed per machine.
FZ_AUTOFAIL = [AF + "Running into the freezer doors / not waiting for the green light",
               AF + "Going through the freezer doors with another associate",
               AF + "Coming out of the freezer or battery room doors without horn or caution"]
FZ_ROUTE = [  # battery room to battery room, both freezer forms
    "Battery/Charge: Did not select a charged machine",
    "Battery/Charge: Did not demonstrate plugging the battery in (start, battery room)",
    "PPE/Battery: Did not stop before exiting the battery room",
    "PPE/Battery: Did not pull the door cord ONE time / wait for the GREEN light exiting the battery room",
    "PPE/Battery: No horn exiting the battery room",
    "Staging: Did not look both ways exiting the battery room",
    "Maneuvering: Did not proceed right toward the new Freezer locker",
    "Pedestrian: Did not proceed with caution through the transit way / QC audit station",
    "Pedestrian: Did not acknowledge crossing pedestrians (transit way / QC audit station)",
    "Staging: Did not come to a complete stop at the first freezer door",
    "PPE/Battery: Did not pull the cord ONE time / wait for the GREEN light at the first freezer door",
    "Pedestrian: No horn going through the first freezer door",
    "Maneuvering: Did not follow the flow of traffic (B1 to C2)",
    "Pedestrian: No horn passing pedestrians (B1 to C2)",
    "Maneuvering: Did not stay right so faster pedestrians can pass (B1 to C2)",
    "Staging: Did not stop and horn at the middle breaks (B1 to C2)",
    "Staging: Did not stop, look both ways and horn at the aisle ends (B1 to C2)",
    "PPE/Battery: Did not stop / pull the cord ONE time / wait for the GREEN light at the middle door (end of C2)",
    "Pedestrian: No horn or no caution going through the middle door onto the dock",
    "Pedestrian: Did not horn and acknowledge pedestrians and loaders (back toward the extended dock)",
    "Pedestrian: No horn at the freezer locker entrance (battery room coming up on the left)",
    "Hazard: Did not pass the battery room cautiously with the horn, looking for equipment and pedestrians",
    "Maneuvering: Did not stay right on the extended dock (room for oncoming equipment, recoup / audit areas)",
    "Hazard: Did not approach the double doors with caution and horn (old freezer locker traffic, to door 400)",
    "Course: Did not complete 3 figure 8s in the Freezer PIT area",
    "Course: Hit a pallet in the figure 8 (Freezer PIT area) - figure 8 started over",
    "Course: Correction on clearance around obstacles (Cones / Pallets)",
    "Load Handling: Did not pick up the pallet stacks after the figure 8s",
    "Staging: Did not come to a complete stop at the Old Freezer Locker door",
    "PPE/Battery: Did not let the Old Freezer Locker doors open completely before entering",
    "Pedestrian: No horn entering the Old Freezer Locker",
    "Staging: Did not come to a complete stop at the designated aisle",
    "Course: Did not follow the road test route as directed",
    "PPE/Battery: Did not stop / pull the cord ONE time / wait for the GREEN light and door fully open (battery room return)",
    "PPE/Battery: No horn entering the battery room",
    "Maneuvering: Did not stay right inside the battery room",
    "Pedestrian: Did not acknowledge pedestrians in the battery room",
    "Battery/Charge: Did not park at the correct angle (room for the spaces beside, without hitting the bottom bar)",
    "Battery/Charge: Did not demonstrate plugging the battery in (end, battery room)",
    "Coaching: Unsafe behavior or incorrect operation corrected by the evaluator",
]
FZ_PJ = ["Course: Did not repeat the figure 8s in reverse (pallet jack)",
         "Staging: Did not dismount at the designated aisle (pallet jack)",
         "Coasting: Did not mount and disengage coast to pass the obstacle in the aisle",
         "Coasting: Did not stop and dismount after passing the obstacle",
         "Coasting: Did not keep coasting to the aisle end",
         "Staging: Did not stop and horn at the aisle end before the freezer exit",
         "PPE/Battery: Did not stop and wait for the freezer exit doors to open fully",
         "Pedestrian: No horn or no caution exiting the freezer",
         "Maneuvering: Did not stay as close to the right lane as possible (back toward the battery room)",
         "Pedestrian: Did not acknowledge people in the recoup area"]
FZ_FL = ["Replenishment: Did not put the pallet stack away in the designated reserve slot",
         "Replenishment: Did not replenish the remaining stack into the designated location, properly squared",
         "Replenishment: Improper letdown from the put-away location",
         "Replenishment: Did not complete the second replenishment after the letdown",
         "PPE/Battery: Did not stop and wait until the freezer door was fully engaged before exiting",
         "Staging: Did not horn and look both ways exiting the freezer",
         "Maneuvering: Did not go right toward the new Freezer locker after exiting the freezer"]


def dedupe(xs):
    out = []
    for x in xs:
        if x not in out:
            out.append(x)
    return out


def ordered(specific, timed, general_af, route=None, extra=()):
    body = specific[:]
    af = [x for x in body if "Auto Fail" in x]
    rest = [x for x in body if "Auto Fail" not in x]
    allaf = af + general_af   # v6: no time-limit auto fail (timed kept for the call sites)
    if specific is RT_GENERAL:
        return dedupe(rest + allaf)
    pre = [x for x in rest if x.startswith("Pre-Trip")]
    route = ROUTE if route is None else route
    return dedupe(pre + route + list(extra) + [x for x in rest if x not in pre] + allaf)


PJ_GEN = [x for x in GEN_AUTOFAIL if "Striking any" not in x and "Losing control" not in x]   # PJ has its own wording
CORR = {
    "End_Rider_Pallet_Jack": ordered(PJ, True, PJ_GEN),
    "Center_Rider_Pallet_Jack": ordered(PJ, True, PJ_GEN),
    FLRT: ordered(FL, True, GEN_AUTOFAIL),
    "Dock_Truck": ordered(DK, True, GEN_AUTOFAIL),
    "Sit_Down_Lift": ordered(DK, True, GEN_AUTOFAIL),
    "Cherry_Picker": ordered(CP, False, GEN_AUTOFAIL),
    # freezer: freezer route + freezer items, then the general machine items and every general auto fail
    FZPJ: ordered(PJ, True, PJ_GEN + FZ_AUTOFAIL, FZ_ROUTE, FZ_PJ),
    FZFL: ordered(FL, True, GEN_AUTOFAIL + FZ_AUTOFAIL, FZ_ROUTE, FZ_FL),
    TJ: ordered(PJ, True, PJ_GEN),   # v6: same list as the dry end rider form
}
assert CORR[TJ] == CORR["End_Rider_Pallet_Jack"]
LBLS = [l for l, _ in LABELS]
for k, xs in CORR.items():
    for x in xs:
        assert x.split(":")[0] in LBLS, (k, x)
        assert "\u2014" not in x
    assert len(xs) <= 79, (k, len(xs))
assert not any("time limit" in x.lower() for k in CORR for x in CORR[k])
SAFETY_COL = dedupe(GEN_AUTOFAIL + [x for k in CORR for x in CORR[k] if "Auto Fail" in x])
COACH_COL = dedupe([x for x in ROUTE if x.startswith("Coaching")] + [x for k in CORR for x in CORR[k] if x.startswith("Coaching")])

# ---------------- workbook ----------------
# one-time import tabs (12/24): Tim pastes each v5 tab here as values, then runs ImportFromV5. ATTENDANCE and
# TTT CHECKLIST only exist in a v5 file the old UpgradeToV6 script touched.
V5_TABS = [("V5 PIT TRACKER", "PIT TRACKER"), ("V5 CORRECTIONS LOG", "CORRECTIONS LOG"), ("V5 INCIDENTS", "INCIDENTS"),
           ("V5 TRAINER AUDIT", "TRAINER AUDIT"), ("V5 LIST", "LIST"), ("V5 RT LIST", "Road Test Corrections List"),
           ("V5 ATTENDANCE", "ATTENDANCE"), ("V5 TTT CHECKLIST", "TTT CHECKLIST")]
wb = Workbook()
names = ["HOW TO USE (DAILY)", "PIT TRACKER", "CORRECTIONS LOG", "INCIDENTS", "ATTENDANCE", "TRAINER AUDIT",
         "TTT CHECKLIST", "DAILY SUMMARY", "DASHBOARD", "TRAINER ANALYTICS", "COMPLETED", "TERMINATED", "JOB CHANGED",
         "ON LEAVE", "Road Test Corrections List", "LIST", "SETUP"] + [t for t, _ in V5_TABS]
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
    L.cell(i + 2, 37, MACHINE_NAME.get(p) or [e for e in EQUIP if PIT_OF[e] == p][0])
    L.cell(i + 2, 38, TIME_LIMIT[p]).alignment = Alignment(horizontal="center")
    L.cell(i + 2, 39, {"End_Rider_Pallet_Jack": "Pallet jack (Standard / End Rider form)",
                       "Center_Rider_Pallet_Jack": "Pallet jack (Center Rider form)",
                       "Dock_Truck": "Dock Lift / Sit Down Lift form", "Sit_Down_Lift": "Dock Lift / Sit Down Lift form",
                       "Cherry_Picker": "No time limit on the form",
                       FZPJ: "Freezer pallet jack form (FZ teams). Same 25 min limit as dry",
                       FZFL: "Freezer forklift form (FZ teams). Same 25 min limit as dry",
                       FLRT: "Forklift form (the forklift is the reach truck here)",
                       TJ: "Triple jack (end rider form). Crosstrain only"}[p])
L[f"AJ{PT_LAST+1}"] = ("REFERENCE ONLY (v6, 12/23): going over the time limit is not an auto fail and not a correction. "
             "Pass / fail on time is the trainer's call. The log shows OVER / UNDER; idle time outside the operator's "
             "control (IDLE MIN) is taken out first.")
L[f"AJ{PT_LAST+1}"].alignment = TOPWRAP
L.merge_cells(f"AJ{PT_LAST+1}:AM{PT_LAST+3}")
for ci, (h, vals) in enumerate([("ROAD TEST #", [1, 2]), ("", []), ("AUDIT SCORE", [1, 2, 3, "N/O", "N/A"]),
                                ("PHASE", ["PIT", "OTJ"]), ("FEEDBACK DISCUSSED", ["Yes", "No", "Pending"]),
                                ("FOLLOW-UP", ["Not needed", "Planned"])]):
    if not h:
        continue
    header(L, 1, 41 + ci, [h])                # AO, AQ, AR, AS, AT
    for i, v in enumerate(vals):
        L.cell(i + 2, 41 + ci, v)
    L.column_dimensions[CL(41 + ci)].width = 14
# v6 settings and lists (AV:AX)
LEAVE_NAME = "LeaveCountsAsMissed"
header(L, 1, 48, ["LEAVE COUNTS AS MISSED HOURS?", "ATTENDANCE STATUS", "TTT TRACK"], height=45)   # AV, AW, AX
L["AV2"] = "NO"
L["AV2"].font = Font(bold=True, size=12); L["AV2"].alignment = Alignment(horizontal="center")
L["AV2"].fill = PatternFill("solid", fgColor="FFF2CC")
L["AV3"] = ("NO (Tim confirmed 12/23) = ON LEAVE pauses the clock like OFF: 0 hours missed and the day is not counted "
            "in PIT HOURS. YES = an ON LEAVE weekday counts as 8 hours missed.")
L["AV3"].alignment = TOPWRAP
L.merge_cells("AV3:AV8")
ATT_STATUS = ["TARDY", "ABSENT", "OFF", "ON LEAVE"]
TTT_TRACK = ["PALLET JACK", "FORKLIFT", "BOTH"]
for i, v in enumerate(ATT_STATUS):
    L.cell(i + 2, 49, v)
for i, v in enumerate(TTT_TRACK):
    L.cell(i + 2, 50, v)
for c_, w_ in zip(["AU", "AV", "AW", "AX"], [2, 30, 18, 14]):
    L.column_dimensions[c_].width = w_
wb.defined_names[LEAVE_NAME] = DefinedName(LEAVE_NAME, attr_text="LIST!$AV$2")
dv_list(L, "LIST!$AE$2:$AE$3", "AV2", allow_blank=False)
L["Z1"] = "Notes"; L["Z1"].font = BOLD
L["Z2"] = "Type real trainer names over TRAINER 1..13 in column B (add more below, up to row 30)."
L["Z3"] = "Labels in K are the text before the colon in each correction (e.g. 'Pedestrian:'). Buckets in L must match N."
L["Z4"] = ("ReqTable (Q:X): X = that team must be signed off on that equipment. Rows below the teams are the single "
           "machines used by TRAINING FOR. Add new teams in an empty row (up to row 41) and in column C.")
L["Z5"] = ("TRAINING FOR (AH): job teams + single machines. TEAM SUPERVISOR / MANAGER / TRAINER pick a job; HIRE TYPE "
           "CROSSTRAIN and TRAIN THE TRAINER pick what they train on (their TEAM stays their real team).")
L["Z8"] = "TRIPLE JACK (v6): crosstrain only (no team row has an X). Road test on the end rider form (Triple_Jack list)."
L["Z9"] = "AV2: does ON LEAVE count as missed hours? NO = pauses the clock (Tim confirmed 12/23). Type YES to count 8 hours."
L["Z7"] = ("Freezer: when TEAM or TRAINING FOR starts with FZ, the flow makes END RIDER road test rows as FZ_Pallet_Jack and "
           "FORKLIFT (REACH TRUCK) rows as FZ_Forklift (the freezer forms).")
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
for i in range(1, 4 + NP):
    R.column_dimensions[CL(i)].width = 12 if i == 1 else 48
for row in R.iter_rows(min_row=2, max_row=80, max_col=3 + NP):
    for c in row:
        c.alignment = Alignment(wrap_text=True, vertical="top")
RN = CL(5 + NP)   # notes column
R[f"{RN}1"] = "From the DC road test forms (12/2026). Each machine column is a named range (rows 2-80) used by the ISSUE dropdowns."
R[f"{RN}2"] = "Keep 'Label:' at the start of each line (e.g. 'Pedestrian: ...') so buckets work."
R[f"{RN}3"] = "Every automatic failure contains 'Auto Fail'; any issue with those words makes THAT MACHINE an Auto Fail."
R[f"{RN}4"] = "Add your own lines in the empty cells under a machine (up to row 80). FORKLIFT (REACH TRUCK) is one machine here."
R[f"{RN}5"] = ("FZ_Pallet_Jack / FZ_Forklift = the freezer forms (12/18): freezer route, freezer auto fails, plus every general "
               "pallet jack / forklift item and auto fail. Used for FZ teams.")
R[f"{RN}1"].font = BOLD
R.column_dimensions[RN].width = 100
R.freeze_panes = "A2"
for i, nm in enumerate(PITTYPES):
    col = CL(4 + i)
    wb.defined_names[nm] = DefinedName(nm, attr_text=f"'Road Test Corrections List'!${col}$2:${col}$80")

# ---------------- PIT TRACKER ----------------
T = S["PIT TRACKER"]
SO_COLS = ["SO " + e for e in EQUIP]
TH = (["BADGE", "NAME", "TEAM", "TRAINING FOR", "SCH", "HIRE TYPE", "WEEK", "PIT PHASE", "PIT STATUS", "HIRE DATE",
       "BEGINNING TRAINER", "MIDDLE TRAINER", "COMP STATUS", "RT1 SCHEDULED", "RT1 DATE", "ROAD TEST", "RT1 BY MACHINE",
       "RETEST OK FROM", "RT2 SCHEDULED", "RT2 DATE", "ROAD TEST 2", "RT2 BY MACHINE", "ROAD TEST OVERALL",
       "SIGN OFF DATE", "ENDING TRAINER", "OPPORTUNITY", "ROADTEST SUMMARY", "ROADTEST SUMMARY 2",
       "MOVED TO PIT", "STATUS DATE", "DAYS CAMPUS SOUTH", "DAYS PIT", "PIT HOURS", "HOURS MISSED",
       "LAST ATTENDANCE", "HOURS BEHIND", "TRAINED HOURS", "PACE"] + SO_COLS +
      ["REQUIRED", "SIGNED", "EQUIP PROGRESS", "MISSING", "SIGN-OFF CHECK", "TTT CHECKLIST", "INCIDENTS", "IMPACTS", "NEAR MISSES",
       "CHECKLIST FAILS", "OPEN PAPERWORK", "NOTES"])
NVIS = len(TH)
SCHED_POSTED = ["RT1 SCHED POSTED", "RT2 SCHED POSTED"]   # the flow writes the date it posted (hidden)
HIDDEN = ["REQ KEY", "REQ ROW"] + SCHED_POSTED + \
         ["RT1 TESTED", "RT1 FAILED", "RT1 CORR SUM", "RT2 TESTED", "RT2 FAILED", "RT2 CORR SUM",
          "OPEN SAFETY RETESTS", "OPEN COACHING RETESTS", "RT OPEN RAW"] + \
         [f"RT1 {b}" for b, _ in BUCKETS] + [f"RT2 {b}" for b, _ in BUCKETS] + [f"ALL {b}" for b, _ in BUCKETS] + \
         ["HOURS MISSED BEFORE V6"]   # typed v5 totals (ImportFromV5 fills it); added to HOURS MISSED
TH = TH + HIDDEN
C = {h: CL(i + 1) for i, h in enumerate(TH)}
assert len(C) == len(TH)
VIS_LAST = C["NOTES"]
NCOL = len(TH)
INPUTS = ["BADGE", "NAME", "TEAM", "TRAINING FOR", "SCH", "HIRE TYPE", "PIT PHASE", "PIT STATUS", "HIRE DATE",
          "BEGINNING TRAINER", "MIDDLE TRAINER", "COMP STATUS", "RT1 SCHEDULED", "RT1 DATE", "RT2 SCHEDULED", "RT2 DATE",
          "SIGN OFF DATE", "ENDING TRAINER", "NOTES"] + SO_COLS   # v6: HOURS MISSED is a formula
FLOWCOLS = ["MOVED TO PIT", "STATUS DATE"]
header(T, 1, 1, TH, height=45)
for h in TH:
    cell = T[f"{C[h]}1"]
    cell.fill = DKGREEN if h in INPUTS else (BLUE if h in FLOWCOLS else (GREY if h in HIDDEN else GREEN))

# Corrections Log columns: one row = one machine on one road test. Each row has its own result.
GH = ["BADGE", "NAME", "BEG TRAINER", "MID TRAINER", "END TRAINER", "ROAD TEST #", "PIT TYPE", "CATEGORY",
      "START TIME", "END TIME", "IDLE MIN", "MINUTES", "TIME LIMIT", "OVER TIME", "COAST CERTIFIED", "ISSUE 1",
      "ISSUE 2", "ISSUE 3", "ISSUE 4", "NOTES", "CORRECTIONS", "AUTO FAIL", "RESULT", "RETEST", "TEST DATE",
      "FAIL POSTED", "TESTED", "FAILED", "MACHINE", "MACHINE RESULT", "ROW SUMMARY"] + [f"B {b}" for b, _ in BUCKETS]
GC = {h: CL(i + 1) for i, h in enumerate(GH)}
GINPUT = ["BADGE", "CATEGORY", "START TIME", "END TIME", "IDLE MIN", "COAST CERTIFIED", "ISSUE 1", "ISSUE 2",
          "ISSUE 3", "ISSUE 4", "NOTES"]
GFLOW = ["ROAD TEST #", "PIT TYPE", "FAIL POSTED"]
GHIDDEN = ["TESTED", "FAILED", "MACHINE", "MACHINE RESULT", "ROW SUMMARY"] + [f"B {b}" for b, _ in BUCKETS]
FAILS = ["Auto Fail", "Fail - 4+ Corrections"]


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


# ATTENDANCE (v6): one row per day a trainee was NOT on time
ATH = ["DATE", "BADGE", "NAME", "TEAM", "TRAINER", "STATUS", "ARRIVAL TIME", "COUNTED AS", "HOURS MISSED", "HOURS PAUSED",
       "FLAG", "REASON", "NOTES"]
ATC = {h: CL(i + 1) for i, h in enumerate(ATH)}
AT_N = 2000
ATLAST = AT_N + 1
ATINPUT = ["DATE", "BADGE", "STATUS", "ARRIVAL TIME", "REASON", "NOTES"]


def at(h):
    c = ATC[h]
    return f"ATTENDANCE!${c}$2:${c}${ATLAST}"


# TTT CHECKLIST (v6): ADUSA "Distribution Center Train the Trainer Process for Powered Industrial Truck Trainers"
TTT_STEPS = [
    "1 CERTIFIED ON THE PIT(S) THEY WILL TRAIN ON (prerequisite)",
    "2 SHOWN WHERE THE PIT SAFETY TRAINING MATERIALS ARE (supply chain intranet safety page) AND REVIEWED THEM ALL",
    "3 CLASSROOM: TABLE OF CONTENTS (New Equipment Training, Bi-Annual Recertification, Post-accident / Near Miss / Unsafe operation)",
    "4 CLASSROOM: TRAINING GUIDE",
    "5 CLASSROOM: PROPER DOCUMENTATION AND TIMEFRAME RECOMMENDATIONS FOR EACH SECTION",
    "6 CLASSROOM: PIT SAFETY VIDEO",
    "7 CLASSROOM: POWERED INDUSTRIAL TRUCK SAFETY GUIDELINES",
    "8 CLASSROOM: SAFETY TEST",
    "9 CLASSROOM: TRAINERS GUIDE ON CONDUCTING OPERATOR EVALUATION",
    "10 CLASSROOM: NEW OPERATOR SKILLS EVALUATION",
    "11 CLASSROOM: 30-60-90 DAY EVALUATION",
    "12 CLASSROOM: RECERTIFICATION EVALUATIONS (incl. Non-Production Associate versions)",
    "13 CLASSROOM: SAFETY CAGE AND HARNESS (FORKLIFT ONLY)",
    "14 CLASSROOM: NEW EQUIPMENT TRAINING GUIDE AND SIGN OFF",
    "15 OBSERVATION OF SAFE LIFTING TECHNIQUES",
    "16 OBSERVED ALL HANDS-ON EVALUATION AND RECERTIFICATION PROCESSES",
    "17 DEMONSTRATED CLASSROOM, HANDS-ON EVALUATION AND RECERTIFICATION WITH NEW OPERATORS (certified trainer present)",
    "18 NEW-OPERATOR TRAINEE DOCUMENT SIGNED BY TRAINER, TRAINEE AND SUPERVISOR (with the truck type trained on)"]
FL_ONLY_STEP = 12   # index of step 13 (forklift only)
TTH = (["BADGE", "NAME", "TEAM", "TRAINING FOR", "TRACK", "CERTIFIED TRAINER"] + TTT_STEPS +
       ["STEPS DONE", "STEPS NEEDED", "PROGRESS", "COMPLETE", "LAST STEP DATE", "NOTES"])
TTC = {h: CL(i + 1) for i, h in enumerate(TTH)}
TT0 = 6              # header row
TT_N = 200
TTLAST = TT0 + TT_N
TTINPUT = ["BADGE", "TRACK", "CERTIFIED TRAINER", "NOTES"] + TTT_STEPS


def ttr(h):
    c = TTC[h]
    return f"'TTT CHECKLIST'!${c}${TT0+1}:${c}${TTLAST}"


def tj(a, cond, col="MACHINE", sep=", "):
    """TEXTJOIN of a log column over this badge's rows that meet cond (array formula)."""
    return f'_xlfn.TEXTJOIN("{sep}",TRUE,IF(({lg("BADGE")}={a})*{cond},{lg(col)},""))'


def row_formulas(r):
    a = f"$A{r}"
    x = lambda h: f"${C[h]}{r}"
    rq = x("REQ ROW")
    f = {}
    cs = f'TRIM({x("COMP STATUS")})'
    ended = "OR(" + ",".join(f'{cs}="{e}"' for e in ENDED) + ")"
    ENDX = (f'IF({x("SIGN OFF DATE")}<>"",{x("SIGN OFF DATE")},IF(AND({ended},ISNUMBER({x("STATUS DATE")})),'
            f'INT({x("STATUS DATE")}),TODAY()))')
    hd, mv = x("HIRE DATE"), x("MOVED TO PIT")
    f["WEEK"] = f'=IF(OR({a}="",{hd}=""),"",INT(({ENDX}-{hd})/7)+1)'
    ht = f'TRIM({x("HIRE TYPE")})'
    xhire = "OR(" + ",".join(f'{ht}="{h_}"' for h_ in XHIRE) + ")"
    f["REQ KEY"] = (f'=IF({a}="","",IF(TRIM({x("TRAINING FOR")})<>"",TRIM({x("TRAINING FOR")}),'
                    f'IF({xhire},"",TRIM({x("TEAM")}))))')
    m = f'MATCH({x("REQ KEY")},LIST!$Q$2:$Q${LR},0)'
    f["REQ ROW"] = (f'=IF(OR({a}="",{x("REQ KEY")}=""),"",IFERROR(IF(COUNTIF(INDEX(LIST!$R$2:${REQ_LAST}${LR},{m},0),"X")=0,"",'
                    f'{m}),""))')
    for t, date, res, bym, summ in [(1, "RT1 DATE", "ROAD TEST", "RT1 BY MACHINE", "ROADTEST SUMMARY"),
                                    (2, "RT2 DATE", "ROAD TEST 2", "RT2 BY MACHINE", "ROADTEST SUMMARY 2")]:
        key = f'{lg("BADGE")},{a},{lg("ROAD TEST #")},{t}'
        tt, ff, cc = x(f"RT{t} TESTED"), x(f"RT{t} FAILED"), x(f"RT{t} CORR SUM")
        f[f"RT{t} TESTED"] = f'=IF({a}="",0,COUNTIFS({key},{lg("TESTED")},1))'
        f[f"RT{t} FAILED"] = f'=IF({a}="",0,COUNTIFS({key},{lg("FAILED")},1))'
        f[f"RT{t} CORR SUM"] = f'=IF({a}="",0,SUMIFS({lg("CORRECTIONS")},{key}))'
        thist = f'({lg("ROAD TEST #")}={t})'
        f[res] = ("ARRAY", f'=IF(OR({a}="",{x(date)}="",N({tt})=0),"",IF(N({ff})=0,IF(N({cc})=0,"Pass","Pass w/ Corrections"),'
                           f'"Fail: "&{tj(a, thist + "*(" + lg("FAILED") + "=1)")}))')
        f[bym] = ("ARRAY", f'=IF({a}="","",{tj(a, thist, "MACHINE RESULT", " | ")})')
        f[summ] = ("ARRAY", f'=IF({a}="","",{tj(a, thist, "ROW SUMMARY", " || ")})')
        for b, _ in BUCKETS:
            f[f"RT{t} {b}"] = f'=IF({a}="",0,SUMIFS({lg("B " + b)},{key}))'
    for b, _ in BUCKETS:
        f[f"ALL {b}"] = f"={C['RT1 ' + b]}{r}+{C['RT2 ' + b]}{r}"
    # 10-hour retest rule (8-hour days): the failed machine can be retested from the 2nd workday after RT1.
    f["RETEST OK FROM"] = f'=IF(OR({a}="",NOT(ISNUMBER({x("RT1 DATE")})),N({x("RT1 FAILED")})=0),"",WORKDAY(INT({x("RT1 DATE")}),2))'
    k1 = f'{lg("BADGE")},{a},{lg("ROAD TEST #")},1'
    f["OPEN SAFETY RETESTS"] = f'=IF({a}="",0,COUNTIFS({k1},{lg("RESULT")},"Auto Fail",{lg("RETEST")},"Open"))'
    f["OPEN COACHING RETESTS"] = f'=IF({a}="",0,COUNTIFS({k1},{lg("RESULT")},"Fail - 4+ Corrections",{lg("RETEST")},"Open"))'
    t1 = f'({lg("ROAD TEST #")}=1)'
    parts = []
    for lbl, crit, cond in [("Failed twice", '"Failed RT2"', f'({lg("RETEST")}="Failed RT2")'),
                            ("Retest", '"Open"', f'({lg("RETEST")}="Open")'),
                            ("Not tested", "0", f'({lg("TESTED")}=0)')]:
        col = "RETEST" if lbl != "Not tested" else "TESTED"
        parts.append(f'IF(COUNTIFS({k1},{lg(col)},{crit})>0,"{lbl}: "&{tj(a, t1 + "*" + cond)}&" | ","")')
    f["RT OPEN RAW"] = ("ARRAY", f'=IF({a}="","",' + "&".join(parts) + ")")
    raw = x("RT OPEN RAW")
    f["ROAD TEST OVERALL"] = (f'=IF(OR({a}="",{x("RT1 DATE")}=""),"",IF({raw}="",IF(N({x("RT1 TESTED")})=0,"","All passed"),'
                              f'LEFT({raw},LEN({raw})-3)))')
    al = f"{C['ALL ' + BUCKETS[0][0]]}{r}:{C['ALL ' + BUCKETS[-1][0]]}{r}"
    f["OPPORTUNITY"] = f'=IF({a}="","",IF(SUM({al})=0,"",INDEX(LIST!$O$2:$O$9,MATCH(MAX({al}),{al},0))))'
    f["DAYS CAMPUS SOUTH"] = f'=IF(OR({a}="",{hd}=""),"",MAX(0,IF({mv}="",TODAY(),INT({mv}))-{hd}))'
    f["DAYS PIT"] = f'=IF(OR({a}="",{mv}=""),"",MAX(0,{ENDX}-INT({mv})))'
    # v6: OFF / ON LEAVE weekdays on ATTENDANCE (HOURS PAUSED) come off the clock
    f["PIT HOURS"] = (f'=IF(OR({a}="",{hd}=""),"",MAX(0,MAX(0,NETWORKDAYS({hd}+1,{ENDX}))*8-SUMIFS({at("HOURS PAUSED")},'
                      f'{at("BADGE")},{a},{at("DATE")},">="&({hd}+1),{at("DATE")},"<"&(INT({ENDX})+1))))')
    # attendance after the end of the clock is not counted (Tim 12/24); v5 typed totals are carried in BEFORE V6
    f["HOURS MISSED"] = (f'=IF({a}="","",SUMIFS({at("HOURS MISSED")},{at("BADGE")},{a},{at("DATE")},"<"&(INT({ENDX})+1))'
                         f'+N({x("HOURS MISSED BEFORE V6")}))')
    md = f'_xlfn.MAXIFS({at("DATE")},{at("BADGE")},{a})'
    f["LAST ATTENDANCE"] = ("ARRAY", f'=IF({a}="","",IFERROR(LOOKUP(2,1/(({at("BADGE")}={a})*({at("DATE")}={md})*'
                                     f'({at("COUNTED AS")}<>"")),{at("COUNTED AS")})&" "&TEXT({md},"m/d/yyyy"),""))')
    f["HOURS BEHIND"] = f'=IF({a}="","",N({x("HOURS MISSED")}))'
    f["TRAINED HOURS"] = f'=IF(OR({a}="",{x("PIT HOURS")}=""),"",MAX(0,{x("PIT HOURS")}-N({x("HOURS BEHIND")})))'
    ph = x("TRAINED HOURS")
    f["PACE"] = (f'=IF({ph}="","",IF({ph}>60,"Held back",IF(AND({ph}<40,{x("SIGN OFF DATE")}<>""),"Rushed",'
                 f'IF({ph}<40,"In progress","On pace"))))')
    reqrow = f"INDEX(LIST!$R$2:${REQ_LAST}${LR},{rq},0)"
    f["REQUIRED"] = f'=IF(OR({a}="",{rq}=""),"",COUNTIF({reqrow},"X"))'
    sparts = [f'(INDEX(LIST!${CL(18+j)}$2:${CL(18+j)}${LR},{rq})="X")*({x(SO_COLS[j])}<>"")' for j in range(NE)]
    f["SIGNED"] = f'=IF(OR({a}="",{rq}=""),"",' + "+".join(sparts) + ")"   # by machine, any SO column order
    f["EQUIP PROGRESS"] = f'=IF({x("REQUIRED")}="","",{x("SIGNED")}&" of "&{x("REQUIRED")})'
    mparts = []
    for j in range(NE):
        lc = CL(18 + j)
        mparts.append(f'IF(AND(INDEX(LIST!${lc}$2:${lc}${LR},{rq})="X",{x(SO_COLS[j])}=""),", "&LIST!${lc}$1,"")')
    f["MISSING"] = (f'=IF({a}="","",IF({rq}="",IF(OR({x("TEAM")}<>"",{xhire}),'
                    f'"Pick TRAINING FOR",""),MID({"&".join(mparts)},3,500)))')
    rqd, sg = x("REQUIRED"), x("SIGNED")
    tc = x("TTT CHECKLIST")
    f["SIGN-OFF CHECK"] = (f'=IF({a}="","",IF(AND({cs}="COMPLETED",{rqd}<>"",N({sg})<N({rqd})),'
                           f'"CHECK: "&{x("MISSING")},IF(AND({cs}="COMPLETED",{tc}<>"",{tc}<>"COMPLETE"),'
                           f'"CHECK: TTT checklist "&{tc},IF(AND({rqd}<>"",{sg}={rqd}),"All signed off",""))))')
    tm_ = f'MATCH({a},{ttr("BADGE")},0)'
    f["TTT CHECKLIST"] = (f'=IF({a}="","",IF({ht}<>"{TTT}","",IFERROR(IF(INDEX({ttr("COMPLETE")},{tm_})="COMPLETE","COMPLETE",'
                          f'INDEX({ttr("COMPLETE")},{tm_})&" ("&INDEX({ttr("PROGRESS")},{tm_})&")"),"Add to TTT CHECKLIST")))')
    for h, ty in [("INCIDENTS", "Incident"), ("IMPACTS", "Impact"), ("NEAR MISSES", "Near Miss"),
                  ("CHECKLIST FAILS", "Checklist Failure")]:
        f[h] = f'=IF({a}="","",COUNTIFS({ir("BADGE")},{a},{ir("TYPE")},"{ty}"))'
    f["OPEN PAPERWORK"] = f'=IF({a}="","",COUNTIFS({ir("BADGE")},{a},{ir("STATUS")},"Open"))'
    return f


DATECOLS = ["HIRE DATE", "RT1 SCHEDULED", "RT1 DATE", "RETEST OK FROM", "RT2 SCHEDULED", "RT2 DATE", "SIGN OFF DATE",
            "MOVED TO PIT"] + SO_COLS
for r in range(2, LAST + 1):
    for h, fx in row_formulas(r).items():
        if isinstance(fx, tuple):
            T[f"{C[h]}{r}"] = ArrayFormula(f"{C[h]}{r}", fx[1])
        else:
            T[f"{C[h]}{r}"] = fx
    for h in DATECOLS + SCHED_POSTED:
        T[f"{C[h]}{r}"].number_format = DATEF
    T[f"{C['STATUS DATE']}{r}"].number_format = DTF
    for h in ["WEEK", "DAYS CAMPUS SOUTH", "DAYS PIT", "PIT HOURS", "TRAINED HOURS"]:
        T[f"{C[h]}{r}"].number_format = "0"
    for h in ["HOURS MISSED", "HOURS BEHIND", "HOURS MISSED BEFORE V6"]:
        T[f"{C[h]}{r}"].number_format = "General"
    T[f"{C['NOTES']}{r}"].alignment = TOPWRAP
tab = Table(displayName="PITTrackerTable", ref=f"A1:{CL(NCOL)}{LAST}")
tab.tableStyleInfo = TableStyleInfo(name="TableStyleLight1", showRowStripes=True)
T.add_table(tab)
T.freeze_panes = "C2"
widths = {"BADGE": 10, "NAME": 22, "TEAM": 18, "TRAINING FOR": 18, "SCH": 6, "HIRE TYPE": 12, "WEEK": 7,
          "PIT PHASE": 28, "PIT STATUS": 13, "HIRE DATE": 11, "BEGINNING TRAINER": 15, "MIDDLE TRAINER": 15,
          "COMP STATUS": 13, "RT1 SCHEDULED": 11, "RT1 DATE": 11, "ROAD TEST": 24, "RT1 BY MACHINE": 44,
          "RETEST OK FROM": 11, "RT2 SCHEDULED": 11, "RT2 DATE": 11, "ROAD TEST 2": 24, "RT2 BY MACHINE": 44,
          "ROAD TEST OVERALL": 34, "SIGN OFF DATE": 11, "ENDING TRAINER": 15, "OPPORTUNITY": 40, "ROADTEST SUMMARY": 60,
          "ROADTEST SUMMARY 2": 60, "MOVED TO PIT": 12, "STATUS DATE": 18, "MISSING": 28, "SIGN-OFF CHECK": 34,
          "EQUIP PROGRESS": 10, "NOTES": 60, "LAST ATTENDANCE": 20, "TTT CHECKLIST": 24}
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
dv_list(T, "LIST!$G$2:$G$8", rng("COMP STATUS"))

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
    G[f"{GC['TIME LIMIT']}{r}"] = (f'=IF({g("PIT TYPE", r)}="","",IFERROR(INDEX(LIST!$AL$2:$AL${PT_LAST},'
                                   f'MATCH({g("PIT TYPE", r)},LIST!$AJ$2:$AJ${PT_LAST},0)),""))')
    # v6: time is reference only (OVER / UNDER caption, never a fail or a correction)
    mn, tl = g("MINUTES", r), g("TIME LIMIT", r)
    G[f"{GC['OVER TIME']}{r}"] = (f'=IF({mn}="","",IF(NOT(ISNUMBER({tl})),"NO LIMIT",IF({mn}>{tl},"OVER "&({mn}-{tl})&" min",'
                                  f'IF({mn}<{tl},"UNDER "&({tl}-{mn})&" min","AT LIMIT"))))')
    G[f"{GC['CORRECTIONS']}{r}"] = f'=IF({a}="","",COUNTIF({iss},"?*"))'
    G[f"{GC['AUTO FAIL']}{r}"] = f'=IF({a}="","",COUNTIF({iss},"*Auto Fail*"))'
    G[f"{GC['TESTED']}{r}"] = (f'=IF({a}="","",IF(OR({g("CATEGORY", r)}<>"",{g("START TIME", r)}<>"",'
                               f'COUNTIF({iss},"?*")>0),1,0))')
    cr, res, fl = g("CORRECTIONS", r), g("RESULT", r), g("FAILED", r)
    # per machine: 3 corrections allowed on THIS row; the 4th, or any auto fail, fails this machine only
    G[f"{GC['RESULT']}{r}"] = (f'=IF(N({g("TESTED", r)})=0,"",IF(N({g("AUTO FAIL", r)})>0,"Auto Fail",'
                               f'IF(N({cr})>=4,"Fail - 4+ Corrections",IF(N({cr})=0,"Pass","Pass w/ Corrections"))))')
    G[f"{GC['FAILED']}{r}"] = f'=IF({a}="","",IF(OR({res}="Auto Fail",{res}="Fail - 4+ Corrections"),1,0))'
    same2 = f'{lg("BADGE")},{a},{lg("ROAD TEST #")},2,{lg("PIT TYPE")},{g("PIT TYPE", r)}'
    G[f"{GC['RETEST']}{r}"] = (f'=IF(OR({a}="",{g("ROAD TEST #", r)}&""<>"1",N({fl})=0),"",'
                               f'IF(COUNTIFS({same2},{lg("RESULT")},"Pass*")>0,"Passed RT2",'
                               f'IF(COUNTIFS({same2},{lg("FAILED")},1)>0,"Failed RT2","Open")))')
    G[f"{GC['TEST DATE']}{r}"] = (f'=IF({a}="","",IFERROR(1/(1/IF({g("ROAD TEST #", r)}&""="2",INDEX({tr("RT2 DATE")},{m}),'
                                  f'INDEX({tr("RT1 DATE")},{m}))),""))')
    pt_ = g("PIT TYPE", r)
    G[f"{GC['MACHINE']}{r}"] = (f'=IF({pt_}="","",IFERROR(INDEX(LIST!$AK$2:$AK${PT_LAST},MATCH({pt_},LIST!$AJ$2:$AJ${PT_LAST},0)),'
                                f'SUBSTITUTE({pt_},"_"," ")))')
    mc = g("MACHINE", r)
    ot_ = g("OVER TIME", r)
    tcap = (f'IF({mn}="","","Time: "&{mn}&" min ("&IF(ISNUMBER({tl}),"limit "&{tl}&", "&LOWER({ot_}),"no limit")&")")')
    G[f"{GC['MACHINE RESULT']}{r}"] = (f'=IF({res}="","",{mc}&": "&IF({res}="Auto Fail","Auto Fail",IF(N({fl})=1,"Fail ("&{cr}&")",'
                                       f'IF(N({cr})=0,"Pass","Pass ("&{cr}&")")))&IF({mn}="",""," - "&{tcap}))')
    parts = [f'IF({g("CATEGORY", r)}="",""," | "&{g("CATEGORY", r)})',
             f'IF({mn}="",""," | "&{tcap})']
    parts += [f'IF({g(h, r)}="",""," | "&{g(h, r)})' for h in ["ISSUE 1", "ISSUE 2", "ISSUE 3", "ISSUE 4"]]
    G[f"{GC['ROW SUMMARY']}{r}"] = f'=IF(N({g("TESTED", r)})=0,"",{mc}&" ["&{res}&"]"&{"&".join(parts)})'
    for i, (b, _) in enumerate(BUCKETS):
        G[f"{GC['B ' + b]}{r}"] = (f'=IF({a}="",0,SUMPRODUCT((LIST!$L$2:$L$30=LIST!$N${i+2})*'
                                   f'COUNTIF({iss},LIST!$K$2:$K$30&":*")))')
    G[f"{GC['START TIME']}{r}"].number_format = TIMEF
    G[f"{GC['END TIME']}{r}"].number_format = TIMEF
    G[f"{GC['TEST DATE']}{r}"].number_format = DATEF
    G[f"{GC['FAIL POSTED']}{r}"].number_format = DTF
    G[f"{GC['NOTES']}{r}"].alignment = TOPWRAP
tab = Table(displayName="CorrectionsLog", ref=f"A1:{CL(len(GH))}{LLAST}")
tab.tableStyleInfo = TableStyleInfo(name="TableStyleLight1", showRowStripes=True)
G.add_table(tab)
G.freeze_panes = "C2"
gw = {"BADGE": 10, "NAME": 20, "BEG TRAINER": 13, "MID TRAINER": 13, "END TRAINER": 13, "ROAD TEST #": 8,
      "PIT TYPE": 24, "CATEGORY": 12, "START TIME": 10, "END TIME": 10, "IDLE MIN": 7, "MINUTES": 8,
      "TIME LIMIT": 8, "OVER TIME": 8, "COAST CERTIFIED": 9, "NOTES": 40, "CORRECTIONS": 11, "AUTO FAIL": 8,
      "RESULT": 20, "RETEST": 11, "TEST DATE": 11, "FAIL POSTED": 17}
for h in GH:
    G.column_dimensions[GC[h]].width = gw.get(h, 40 if h.startswith("ISSUE") else 11)
for h in GHIDDEN:
    G.column_dimensions[GC[h]].hidden = True


def grng(h):
    return f"{GC[h]}2:{GC[h]}{LLAST}"


dv_list(G, f"{PT}$A$2:$A${LAST}", grng("BADGE"))
dv_list(G, "LIST!$AO$2:$AO$3", grng("ROAD TEST #"))
dv_list(G, f"LIST!$I$2:$I${PT_LAST}", grng("PIT TYPE"))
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
dv_list(I, f"LIST!$AF$2:$AF${1+NE}", irng("EQUIPMENT"))
dv_list(I, "LIST!$AE$2:$AE$3", " ".join(irng(h) for h in ["PAPERWORK DONE", "TRAINEE: TAUGHT CHECKLIST CORRECTLY?",
                                                         "TRAINER: TAUGHT CHECKLIST CORRECTLY?"]))
dv_list(I, "LIST!$AD$2:$AD$7", irng("ACTION TAKEN"))
dv_list(I, "LIST!$B$2:$B$30", irng("CHARGED TO OVERRIDE"))
assert len(iw) == len(IH)

# ---------------- ATTENDANCE (v6) ----------------
# Shift 6:00 AM - 2:30 PM = 8 training hours. TARDY: 6:01-8:00, hours missed = arrival - 6:00. After 8:00 or no show =
# ABSENT = 8. OFF = 0 missed, the weekday pauses the PIT HOURS clock. ON LEAVE = same as OFF unless LIST!AV2 = YES (8 missed).


def att_formulas(r, trk, own_last):
    """ATTENDANCE row formulas. trk(h) = absolute tracker column range; own_last = last attendance row. Shared logic
    with UpgradeToV6.ts (keep the two the same)."""
    a, b, st_, g_, h_ = f"$A{r}", f"$B{r}", f'UPPER(TRIM($F{r}))', f"$G{r}", f"$H{r}"
    mins = f"ROUND(MOD({g_},1)*1440,0)"
    m = f"MATCH({b},{trk('BADGE')},0)"
    idx = lambda h: f'INDEX({trk(h)},{m})&""'
    leave_yes = f'UPPER(TRIM({LEAVE_NAME}))="YES"'
    f = {}
    f["NAME"] = f'=IF({b}="","",IFERROR({idx("NAME")},""))'
    f["TEAM"] = f'=IF({b}="","",IFERROR({idx("TEAM")},""))'
    f["TRAINER"] = (f'=IF({b}="","",IFERROR(IF({idx("ENDING TRAINER")}<>"",{idx("ENDING TRAINER")},'
                    f'IF({idx("MIDDLE TRAINER")}<>"",{idx("MIDDLE TRAINER")},{idx("BEGINNING TRAINER")})),""))')
    f["COUNTED AS"] = (f'=IF({b}="","",IF(OR({st_}="ABSENT",{st_}="OFF",{st_}="ON LEAVE"),{st_},'
                       f'IF(ISNUMBER({g_}),IF({mins}>480,"ABSENT","TARDY"),IF({st_}="TARDY","TARDY",""))))')
    f["HOURS MISSED"] = (f'=IF({h_}="","",IF({h_}="ABSENT",8,IF({h_}="OFF",0,IF({h_}="ON LEAVE",IF({leave_yes},8,0),'
                         f'IF(ISNUMBER({g_}),MAX(0,MIN(8,({mins}-360)/60)),"")))))')
    f["HOURS PAUSED"] = (f'=IF({h_}="","",IF(AND(OR({h_}="OFF",AND({h_}="ON LEAVE",NOT({leave_yes}))),ISNUMBER({a}),'
                         f'WEEKDAY({a},2)<=5),8,0))')
    f["FLAG"] = (f'=IF({b}="","",IF(NOT(ISNUMBER({a})),"Type the DATE",IF(ISNA({m}),"Badge not on PIT TRACKER",'
                 f'IF(AND({st_}<>"",{st_}<>"TARDY",{st_}<>"ABSENT",{st_}<>"OFF",{st_}<>"ON LEAVE"),"Pick STATUS from the list",'
                 f'IF(AND({st_}="TARDY",ISNUMBER({g_}),{mins}>480),"After 8:00 AM: counted as ABSENT (8 hrs)",'
                 f'IF(AND({st_}="TARDY",NOT(ISNUMBER({g_}))),"Type ARRIVAL TIME",'
                 f'IF(AND({st_}="TARDY",{mins}<=360),"6:00 AM or earlier: not late?",'
                 f'IF(AND({st_}="ABSENT",ISNUMBER({g_}),{mins}<=480),"Arrived by 8:00 AM: TARDY?",'
                 f'IF({st_}="",IF(ISNUMBER({g_}),"Pick STATUS (counted from the time)","Pick STATUS"),'
                 f'IF(COUNTIFS($B$2:$B${own_last},{b},$A$2:$A${own_last},{a})>1,"Same badge and date twice","")))))))))')
    return f


AT = S["ATTENDANCE"]
header(AT, 1, 1, ATH, height=40)
for h in ATH:
    AT[f"{ATC[h]}1"].fill = DKGREEN if h in ATINPUT else GREEN
for r in range(2, ATLAST + 1):
    for h, fx in att_formulas(r, tr, ATLAST).items():
        AT[f"{ATC[h]}{r}"] = fx
    AT[f"A{r}"].number_format = DATEF
    AT[f"G{r}"].number_format = TIMEF
    for h in ["REASON", "NOTES"]:
        AT[f"{ATC[h]}{r}"].alignment = TOPWRAP
tab = Table(displayName="AttendanceLog", ref=f"A1:{CL(len(ATH))}{ATLAST}")
tab.tableStyleInfo = TableStyleInfo(name="TableStyleLight1", showRowStripes=True)
AT.add_table(tab)
AT.freeze_panes = "C2"
for h, w in zip(ATH, [11, 10, 22, 18, 15, 12, 11, 12, 9, 9, 34, 30, 40]):
    AT.column_dimensions[ATC[h]].width = w
dv_list(AT, f"{PT}$A$2:$A${LAST}", f"B2:B{ATLAST}")
dv_list(AT, f"LIST!$AW$2:$AW${1+len(ATT_STATUS)}", f"F2:F{ATLAST}")
AT.sheet_properties.tabColor = "1F4E78"

# ---------------- TTT CHECKLIST (v6) ----------------


def ttt_formulas(r, trk):
    """TTT CHECKLIST row formulas (shared logic with UpgradeToV6.ts)."""
    b = f"$A{r}"
    m = f"MATCH({b},{trk('BADGE')},0)"
    f = {}
    for h in ["NAME", "TEAM", "TRAINING FOR"]:
        f[h] = f'=IF({b}="","",IFERROR(INDEX({trk(h)},{m})&"",""))'
    s1, s18 = TTC[TTT_STEPS[0]], TTC[TTT_STEPS[-1]]
    s13 = TTC[TTT_STEPS[FL_ONLY_STEP]]
    pj = f'UPPER(TRIM(${TTC["TRACK"]}{r}))="PALLET JACK"'
    f["STEPS DONE"] = f'=IF({b}="","",COUNT(${s1}{r}:${s18}{r})-IF({pj},COUNT(${s13}{r}),0))'
    f["STEPS NEEDED"] = f'=IF({b}="","",IF({pj},{len(TTT_STEPS)-1},{len(TTT_STEPS)}))'
    dn, nd = f'${TTC["STEPS DONE"]}{r}', f'${TTC["STEPS NEEDED"]}{r}'
    f["PROGRESS"] = f'=IF({b}="","",{dn}&" of "&{nd})'
    f["COMPLETE"] = (f'=IF({b}="","",IF(TRIM(${TTC["TRACK"]}{r})="","Pick TRACK",IF({dn}>={nd},"COMPLETE","IN PROGRESS")))')
    f["LAST STEP DATE"] = f'=IF(OR({b}="",COUNT(${s1}{r}:${s18}{r})=0),"",MAX(${s1}{r}:${s18}{r}))'
    return f


TC_ = S["TTT CHECKLIST"]
TC_["A1"] = "TRAIN THE TRAINER CHECKLIST  (ADUSA Distribution Center Train the Trainer Process for PIT Trainers)"
TC_["A1"].font = TFONT
TC_["A2"] = ("One row per TRAIN THE TRAINER trainee (HIRE TYPE on PIT TRACKER). Pick BADGE and TRACK (PALLET JACK, FORKLIFT or "
             "BOTH), then type the date each step is done. Step 13 is forklift only (grey and not needed for PALLET JACK). "
             "Classroom steps 3-14: review only the documents for the truck type they will train.")
TC_["A3"] = ("Trainers Guide on Conducting a PIT Operator Evaluation: review the form first; record start and end times; "
             "minimum 20 minutes per observation; mark Yes / No for each section; comments are required for every "
             "behavioral opportunity; ask the knowledge questions; pass corrective actions to leadership; trainer and "
             "operator both sign; file the evaluation.")
TC_["A4"] = ("COMPLETE shows when every needed step has a date. It does not change PIT STATUS or COMP STATUS: set those to "
             "COMPLETED on PIT TRACKER as usual.")
for c_ in ("A2", "A3", "A4"):
    TC_[c_].alignment = Alignment(wrap_text=True, vertical="top")
    TC_.merge_cells(f"{c_}:{CL(14)}{c_[1:]}")
    TC_.row_dimensions[int(c_[1:])].height = 48
TC_["A3"].font = Font(italic=True, color="1F4E78")
header(TC_, TT0, 1, TTH, fill=GREEN, height=120)
for h in TTH:
    if h in TTINPUT:
        TC_[f"{TTC[h]}{TT0}"].fill = DKGREEN
for r in range(TT0 + 1, TTLAST + 1):
    for h, fx in ttt_formulas(r, tr).items():
        TC_[f"{TTC[h]}{r}"] = fx
    for h in TTT_STEPS + ["LAST STEP DATE"]:
        TC_[f"{TTC[h]}{r}"].number_format = DATEF
    TC_[f"{TTC['NOTES']}{r}"].alignment = TOPWRAP
tab = Table(displayName="TTTChecklist", ref=f"A{TT0}:{CL(len(TTH))}{TTLAST}")
tab.tableStyleInfo = TableStyleInfo(name="TableStyleLight1", showRowStripes=True)
TC_.add_table(tab)
TC_.freeze_panes = f"C{TT0+1}"
for h in TTH:
    TC_.column_dimensions[TTC[h]].width = (10 if h == "BADGE" else 20 if h in ("NAME", "TEAM", "TRAINING FOR") else
                                           13 if h in ("TRACK", "PROGRESS", "COMPLETE") else 16 if h == "CERTIFIED TRAINER"
                                           else 40 if h == "NOTES" else 12)
dv_list(TC_, f"{PT}$A$2:$A${LAST}", f"A{TT0+1}:A{TTLAST}")
dv_list(TC_, f"LIST!$AX$2:$AX${1+len(TTT_TRACK)}", f"{TTC['TRACK']}{TT0+1}:{TTC['TRACK']}{TTLAST}")
dv_list(TC_, "LIST!$B$2:$B$30", f"{TTC['CERTIFIED TRAINER']}{TT0+1}:{TTC['CERTIFIED TRAINER']}{TTLAST}")
TC_.sheet_properties.tabColor = "F9B872"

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
D["A2"] = "Live. Reads PIT TRACKER rows with a badge only. Road test counts are per machine (one machine = one retest)."
act = f'{tr("COMP STATUS")},"ACTIVE"'
kpis = [("Total Active", f'=COUNTIFS({act})'),
        ("Total Signed Off", f'=COUNTIFS({tr("COMP STATUS")},"COMPLETED")'),
        ("Open Safety Retests (machines)", f'=SUMIFS({tr("OPEN SAFETY RETESTS")},{act})'),
        ("Open Coaching Retests (machines)", f'=SUMIFS({tr("OPEN COACHING RETESTS")},{act})'),
        ("On Leave", f'=COUNTIFS({tr("PIT STATUS")},"ON LEAVE")'),
        ("Sign-off checks (missing equipment)", f'=COUNTIF({tr("SIGN-OFF CHECK")},"CHECK*")'),
        ("Behind 8+ hours (active)", f'=COUNTIFS({tr("HOURS BEHIND")},">=8",{act})'),
        ("Need TRAINING FOR", f'=COUNTIF({tr("MISSING")},"Pick TRAINING FOR")'),
        ("On Hold (active)", f'=COUNTIFS({tr("PIT STATUS")},"ON HOLD",{act})'),
        ("Terminated (all time)", f'=COUNTIFS({tr("COMP STATUS")},"TERMINATED")'),
        ("Job Changed (all time)", f'=COUNTIFS({tr("COMP STATUS")},"JOB CHANGED")'),
        ("Crosstrain (active)", f'=COUNTIFS({tr("HIRE TYPE")},"CROSSTRAIN",{act})'),
        ("Road tests scheduled, next 7 days", "=" + "+".join(
            f'COUNTIFS({tr(h)},">="&TODAY(),{tr(h)},"<"&(TODAY()+7))' for h in ["RT1 SCHEDULED", "RT2 SCHEDULED"]))]
for i, (k, fx) in enumerate(kpis):
    D.cell(3 + i, 1, k).font = BOLD
    D.cell(3 + i, 2, fx).fill = LTGREEN
T0 = 3 + len(kpis) + 1   # team table header row
header(D, T0, 1, ["TEAM", "IN TRAINING", "SIGNED OFF", "TOTAL ON TEAM", "PENDING RETESTS (machines)",
                  "TERMINATED / JOB CHANGED"])
for i, t in enumerate(TEAMS):
    r = T0 + 1 + i
    D[f"A{r}"] = t
    D[f"B{r}"] = f'=COUNTIFS({tr("TEAM")},$A{r},{act})'
    D[f"C{r}"] = f'=COUNTIFS({tr("TEAM")},$A{r},{tr("COMP STATUS")},"COMPLETED")'
    D[f"D{r}"] = f"=B{r}+C{r}"
    D[f"E{r}"] = (f'=SUMIFS({tr("OPEN SAFETY RETESTS")},{tr("TEAM")},$A{r},{act})+'
                  f'SUMIFS({tr("OPEN COACHING RETESTS")},{tr("TEAM")},$A{r},{act})')
    D[f"F{r}"] = (f'=COUNTIFS({tr("TEAM")},$A{r},{tr("COMP STATUS")},"TERMINATED")+'
                  f'COUNTIFS({tr("TEAM")},$A{r},{tr("COMP STATUS")},"JOB CHANGED")')
trow = T0 + 1 + len(TEAMS)
D[f"A{trow}"] = "TOTAL"; D[f"A{trow}"].font = BOLD
for col in "BCDEF":
    D[f"{col}{trow}"] = f"=SUM({col}{T0+1}:{col}{trow-1})"; D[f"{col}{trow}"].font = BOLD
er = trow + 3
header(D, er, 1, ["EQUIPMENT", "IN TRAINING (phase)", "SIGNED OFF", "STILL NEEDS SIGN-OFF (active)"])
pats = [["*End Rider*"], ["*Center Rider*"], ["*Forklift*", "*Reach*"], ["*Dock Truck*"], ["*Cherry*"], ["*Sit Down*"],
        ["*Triple Jack*"]]
for j, e in enumerate(EQUIP):
    r = er + 1 + j
    so = tr("SO " + e)
    lc = CL(18 + j)
    D[f"A{r}"] = e
    D[f"B{r}"] = "=" + "+".join(f'COUNTIFS({tr("PIT PHASE")},"{pt}",{act})' for pt in pats[j])
    D[f"C{r}"] = f"=COUNT({so})"
    D[f"D{r}"] = (f'=SUMPRODUCT(({tr("COMP STATUS")}="ACTIVE")*({so}="")*'
                  f'(COUNTIFS(LIST!$Q$2:$Q${LR},{tr("REQ KEY")},LIST!${lc}$2:${lc}${LR},"X")>0))')
mr = er + NE + 4
D[f"A{mr-1}"] = "ROAD TESTS BY MACHINE (Corrections Log, all time; one row = one machine on one road test, its own result)"
D[f"A{mr-1}"].font = BOLD
header(D, mr, 1, ["PIT TYPE", "TESTS LOGGED", "CORRECTIONS", "AVG CORRECTIONS / TEST", "AUTO FAILS", "OVER TIME (info)",
                  "CLEAN PASS", "AVG MINUTES", "TIME LIMIT", "FAILED", "FAIL %", "OPEN RETESTS"], height=40)
for j, p in enumerate(PITTYPES):
    r = mr + 1 + j
    D[f"A{r}"] = p
    D[f"B{r}"] = f'=SUMIFS({lg("TESTED")},{lg("PIT TYPE")},$A{r})'
    D[f"C{r}"] = f'=SUMIFS({lg("CORRECTIONS")},{lg("PIT TYPE")},$A{r})'
    D[f"D{r}"] = f'=IF(B{r}=0,"",C{r}/B{r})'
    D[f"E{r}"] = f'=COUNTIFS({lg("PIT TYPE")},$A{r},{lg("AUTO FAIL")},">0")'
    D[f"F{r}"] = f'=COUNTIFS({lg("PIT TYPE")},$A{r},{lg("OVER TIME")},"OVER*")'
    D[f"G{r}"] = f'=COUNTIFS({lg("PIT TYPE")},$A{r},{lg("CATEGORY")},"Clean Pass")'
    D[f"H{r}"] = f'=IFERROR(AVERAGEIFS({lg("MINUTES")},{lg("PIT TYPE")},$A{r}),"")'
    D[f"I{r}"] = f'=IFERROR(INDEX(LIST!$AL$2:$AL${PT_LAST},MATCH($A{r},LIST!$AJ$2:$AJ${PT_LAST},0)),"")'
    D[f"J{r}"] = f'=SUMIFS({lg("FAILED")},{lg("PIT TYPE")},$A{r})'
    D[f"K{r}"] = f'=IF(B{r}=0,"",J{r}/B{r})'
    D[f"L{r}"] = f'=COUNTIFS({lg("PIT TYPE")},$A{r},{lg("RETEST")},"Open")'
    D[f"D{r}"].number_format = "0.0"
    D[f"H{r}"].number_format = "0.0"
    D[f"K{r}"].number_format = "0%"
mt = mr + 1 + len(PITTYPES)
D[f"A{mt}"] = "TOTAL"; D[f"A{mt}"].font = BOLD
for col in "BCEFGJL":
    D[f"{col}{mt}"] = f"=SUM({col}{mr+1}:{col}{mt-1})"; D[f"{col}{mt}"].font = BOLD
D[f"D{mt}"] = f'=IF(B{mt}=0,"",C{mt}/B{mt})'; D[f"D{mt}"].number_format = "0.0"
D[f"K{mt}"] = f'=IF(B{mt}=0,"",J{mt}/B{mt})'; D[f"K{mt}"].number_format = "0%"
for c, w in zip("ABCDEFGHIJKL", [34, 18, 14, 26, 16, 14, 11, 11, 10, 11, 9, 11]):
    D.column_dimensions[c].width = w
D.column_dimensions["G"].width = 30
header(D, T0, 8, ["INCIDENT TYPE", "LAST 5 YEARS", "LAST 30 DAYS", "OPEN"])
for i, ty in enumerate(INCTYPES):
    r = T0 + 1 + i
    D[f"H{r}"] = ty
    D[f"I{r}"] = f'=COUNTIFS({ir("TYPE")},$H{r},{ir("DATE")},">="&EDATE(TODAY(),-60))'
    D[f"J{r}"] = f'=COUNTIFS({ir("TYPE")},$H{r},{ir("DATE")},">="&(TODAY()-30))'
    D[f"K{r}"] = f'=COUNTIFS({ir("TYPE")},$H{r},{ir("STATUS")},"Open")'
it = T0 + 5
D[f"H{it}"] = "TOTAL"; D[f"H{it}"].font = BOLD
for col in "IJK":
    D[f"{col}{it}"] = f"=SUM({col}{T0+1}:{col}{it-1})"; D[f"{col}{it}"].font = BOLD
D[f"H{it+2}"] = "Open paperwork (all incidents)"; D[f"H{it+2}"].font = BOLD
D[f"I{it+2}"] = f'=COUNTIFS({ir("STATUS")},"Open")'; D[f"I{it+2}"].fill = LTGREEN
D.column_dimensions["H"].width = 30
D.column_dimensions["G"].width = 11
D.column_dimensions["F"].width = 14

# v6 block (H3:I11): attendance + train the trainer
def dash_v6(trk, att, ttt):
    """(label, formula) rows for the DASHBOARD H3 block. Shared with UpgradeToV6.ts."""
    d30 = f'{att("DATE")},">="&(TODAY()-30)'
    return [("Tardies (last 30 days)", f'=COUNTIFS({att("COUNTED AS")},"TARDY",{d30})'),
            ("Absences (last 30 days)", f'=COUNTIFS({att("COUNTED AS")},"ABSENT",{d30})'),
            ("Hours missed (last 30 days)", f'=SUMIFS({att("HOURS MISSED")},{d30})'),
            ("Tardies (all time)", f'=COUNTIFS({att("COUNTED AS")},"TARDY")'),
            ("Absences (all time)", f'=COUNTIFS({att("COUNTED AS")},"ABSENT")'),
            ("Attendance rows to check (FLAG)", f'=COUNTIF({att("FLAG")},"?*")'),
            ("Train the Trainer (active)", f'=COUNTIFS({trk("HIRE TYPE")},"{TTT}",{trk("COMP STATUS")},"ACTIVE")'),
            ("TTT checklists COMPLETE", f'=COUNTIF({ttt("COMPLETE")},"COMPLETE")')]


DV6 = dash_v6(tr, at, ttr)
header(D, 3, 8, ["ATTENDANCE / TRAIN THE TRAINER", "COUNT"])
for i, (k, fx) in enumerate(DV6):
    D.cell(4 + i, 8, k).font = BOLD
    D.cell(4 + i, 9, fx).fill = LTGREEN
assert 4 + len(DV6) < T0

# ---------------- TRAINER ANALYTICS ----------------
A = S["TRAINER ANALYTICS"]
A["A1"] = ("TRAINER ANALYTICS  (road test 1 credits the beginning, middle and ending trainer; road test 2 credits "
           "the middle and ending trainer; incidents count for the CHARGED TO trainer)")
A["A1"].font = TFONT
A["A2"] = ("Road test columns count MACHINES (one Corrections Log row = one machine on one road test), so a trainee who "
           "passes the pallet jack and fails the forklift adds 1 pass and 1 fail. Shared trainees count in full for every "
           "trainer named on them.")
AHH = ["TRAINER", "ACTIVE TRAINEES", "TOTAL SIGNED OFF", "1ST TEST PASS (machines)", "1ST TEST FAIL (machines)",
       "2ND TEST PASS (machines)", "2ND TEST FAIL (machines)", "SAFETY FLAGS", "COACHING FLAGS", "1ST PASS %",
       "TRAINEE CORRECTIONS", "TOTAL FAILS", "FAIL %", "AVG DAYS CAMPUS SOUTH", "AVG PIT HOURS (signed off)", "RUSHED",
       "HELD BACK", "INCIDENTS", "IMPACTS", "NEAR MISSES", "CHECKLIST FAILS", "TEACHING GAPS", "OPEN PAPERWORK",
       "AS MIDDLE TRAINER", "AUDITS", "LAST AUDIT", "AVG AUDIT SCORE (1-3)", "AUDIT FOLLOW-UPS OPEN"]
header(A, 3, 1, AHH, height=45)
NT = 28
beg, mid, end = tr("BEGINNING TRAINER"), tr("MIDDLE TRAINER"), tr("ENDING TRAINER")
lbeg, lmid, lend = lg("BEG TRAINER"), lg("MID TRAINER"), lg("END TRAINER")
ltest, lres = lg("ROAD TEST #"), lg("RESULT")
for i in range(NT):
    r = 4 + i
    A[f"A{r}"] = f'=IF(LIST!$B${i+2}="","",LIST!$B${i+2})'
    any3 = f"--((({beg}=$A{r})+({mid}=$A{r})+({end}=$A{r}))>0)"
    l3 = f"--((({lbeg}=$A{r})+({lmid}=$A{r})+({lend}=$A{r}))>0),--({ltest}=1)"     # road test 1 log rows
    l2 = f"--((({lmid}=$A{r})+({lend}=$A{r}))>0),--({ltest}=2)"                    # road test 2: middle + ending
    fx = {
        "B": f'SUMPRODUCT({any3},--({tr("COMP STATUS")}="ACTIVE"))',
        "C": f'COUNTIFS({end},$A{r},{tr("COMP STATUS")},"COMPLETED")',
        "D": f'SUMPRODUCT({l3},--(LEFT({lres},4)="Pass"))',
        "E": f'SUMPRODUCT({l3},({lres}="Auto Fail")+({lres}="Fail - 4+ Corrections"))',
        "F": f'SUMPRODUCT({l2},--(LEFT({lres},4)="Pass"))',
        "G": f'SUMPRODUCT({l2},({lres}="Auto Fail")+({lres}="Fail - 4+ Corrections"))',
        "H": f'SUMPRODUCT({l3},--({lres}="Auto Fail"))+SUMPRODUCT({l2},--({lres}="Auto Fail"))',
        "I": f'SUMPRODUCT({l3},--({lres}="Fail - 4+ Corrections"))+SUMPRODUCT({l2},--({lres}="Fail - 4+ Corrections"))',
        "J": f'IFERROR(D{r}/(D{r}+E{r}),"")',
        "K": f'SUMPRODUCT({l3},{lg("CORRECTIONS")})+SUMPRODUCT({l2},{lg("CORRECTIONS")})',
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
    Y[f"B{r}"] = f'=COUNTIFS({base},{act})'
    Y[f"C{r}"] = f'=COUNTIFS({base},{act},{tr("PIT PHASE")},"Campus*")'
    Y[f"D{r}"] = f'=COUNTIFS({base},{act},{tr("PIT PHASE")},"<>Campus*")'
    Y[f"E{r}"] = f'=COUNTIFS({base},{tr("PIT STATUS")},"ON LEAVE")'
    Y[f"F{r}"] = f'=COUNTIFS({base},{tr("SIGN OFF DATE")},TODAY())'
r = 7 + len(TEAMS)
Y[f"A{r}"] = "TOTAL"; Y[f"A{r}"].font = BOLD
for col in "BCDEF":
    Y[f"{col}{r}"] = f"=SUM({col}7:{col}{r-1})"; Y[f"{col}{r}"].font = BOLD
a0 = r + 2
header(Y, a0, 1, ["TODAY'S ACTIVITY", "COUNT"])
sd = tr("STATUS DATE")
acts = [("Road tests scheduled today", "=" + "+".join(f"COUNTIFS({tr(h)},TODAY())" for h in ["RT1 SCHEDULED", "RT2 SCHEDULED"])),
        ("Machines passed today", f'=COUNTIFS({lg("TEST DATE")},TODAY(),{lg("RESULT")},"Pass*")'),
        ("Machines failed today", f'=COUNTIFS({lg("TEST DATE")},TODAY(),{lg("FAILED")},1)'),
        ("Signed off today", f'=COUNTIFS({tr("SIGN OFF DATE")},TODAY())'),
        ("Terminated today", f'=COUNTIFS({tr("COMP STATUS")},"TERMINATED",{sd},">="&TODAY(),{sd},"<"&(TODAY()+1))'),
        ("Job changed today", f'=COUNTIFS({tr("COMP STATUS")},"JOB CHANGED",{sd},">="&TODAY(),{sd},"<"&(TODAY()+1))')]
for i, (k, fx) in enumerate(acts):
    Y.cell(a0 + 1 + i, 1, k); Y.cell(a0 + 1 + i, 2, fx)
header(Y, a0, 4, ["EVENTS TODAY", "COUNT"])
for i, ty in enumerate(INCTYPES):
    Y.cell(a0 + 1 + i, 4, ty)
    Y.cell(a0 + 1 + i, 5, f'=COUNTIFS({ir("TYPE")},$D{a0+1+i},{ir("DATE")},TODAY())')
b0 = a0 + len(acts) + 3
BOARD = ["ENDING TRAINER", "MIDDLE TRAINER", "BEGINNING TRAINER", "NAME", "TEAM", "PIT PHASE", "WEEK", "ROAD TEST OVERALL"]
Y[f"A{b0-1}"] = "TRAINER BOARD (active trainees, sorted by ending trainer)"; Y[f"A{b0-1}"].font = BOLD
header(Y, b0, 1, BOARD)
BOARD_CELL = f"A{b0+1}"
board = ("_xlfn._xlws.SORT(_xlfn._xlws.FILTER(CHOOSE({1,2,3,4,5,6,7,8},"
         + ",".join(tr(h) for h in BOARD)
         + f'),{tr("COMP STATUS")}="ACTIVE","No active trainees"),1)')
for rr in range(b0 + 1, b0 + 1 + N):
    for cc in range(1, 9):
        Y.cell(rr, cc).number_format = HIDE0
for c, w in zip("ABCDEFGH", [30, 16, 18, 22, 20, 28, 8, 34]):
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

# ---------------- COMPLETED / TERMINATED / JOB CHANGED / ON LEAVE ----------------
VIS = TH[:NVIS]
win = "(" + tr("STATUS DATE") + ">=TODAY()+9/24-IF(NOW()>=TODAY()+9/24,1,2))"
body = f"{PT}$A$2:${VIS_LAST}${LAST}"
spill = {
    "COMPLETED": f'_xlfn._xlws.FILTER({body},(TRIM({tr("PIT STATUS")})="COMPLETED")*(TRIM({tr("COMP STATUS")})="COMPLETED")*{win},"None since 9 AM yesterday")',
    "TERMINATED": f'_xlfn._xlws.FILTER({body},(TRIM({tr("COMP STATUS")})="TERMINATED")*{win},"None since 9 AM yesterday")',
    "JOB CHANGED": f'_xlfn._xlws.FILTER({body},(TRIM({tr("COMP STATUS")})="JOB CHANGED")*{win},"None since 9 AM yesterday")',
    "ON LEAVE": f'_xlfn._xlws.FILTER({body},TRIM({tr("PIT STATUS")})="ON LEAVE","Nobody on leave")'}
SPILL_TABS = list(spill)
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
            "JOB CHANGED": "Live copy (nothing moved): COMP STATUS = JOB CHANGED, STATUS DATE since 9 AM yesterday (resets 9 AM).",
            "ON LEAVE": "Live list: everyone with PIT STATUS = ON LEAVE right now."}[nm]
    W[f"{CL(len(VIS)+2)}1"] = note

# ---------------- V5 import tabs (one time) ----------------
for nm, what in V5_TABS:
    W = S[nm]
    opt = " (only if your v5 file has an ATTENDANCE / TTT CHECKLIST tab with rows; else leave this tab as it is)" \
        if what in ("ATTENDANCE", "TTT CHECKLIST") else ""
    W["A1"] = (f"One time only, moving from v5: paste your v5 {what} tab here at A1 (select all, Ctrl+C, then here "
               f"Ctrl+Shift+V = values only, headers included; this note gets pasted over){opt}. Then run ImportFromV5. "
               "See SETUP, section F. Delete this tab when the import is done.")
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
    ("ROW COLORS ON PIT TRACKER (the whole row)", "boxh"),
    ("COMPLETED = grey.  TERMINATED = red, italic.  JOB CHANGED = purple.  ON HOLD (PIT STATUS) = gold.", "box"),
    ("If two apply, COMP STATUS wins (example: a COMPLETED trainee still marked ON HOLD shows grey).", "box"),
    ("", None),
    ("STEP 1. NEW TRAINEE (day 1, Campus South)", "h"),
    ("A training day = 8 hours (shift 6:00 AM to 2:30 PM, 8 hours paid with a 30-minute lunch). Every hours number on the sheet uses 8 hours per day.", "i"),
    ("Tab: PIT TRACKER, next empty row. Type or pick:", None),
    ("   BADGE, NAME, TEAM, SCH, HIRE TYPE (New Hire, Rehire, INTERNAL TRANSFER, CROSSTRAIN or TRAIN THE TRAINER), HIRE DATE (day 1)", None),
    ("   TRAINING FOR: only when TEAM is SUPERVISOR, MANAGER or TRAINER (pick the job they train for) or HIRE TYPE is CROSSTRAIN / TRAIN THE TRAINER (pick the machine). Leave blank for everyone else.", None),
    ("   CROSSTRAIN: TEAM = the team they are on, HIRE TYPE = CROSSTRAIN, TRAINING FOR = the one machine (TRIPLE JACK is crosstrain only).", None),
    ("   TRAIN THE TRAINER: TEAM = their real team, HIRE TYPE = TRAIN THE TRAINER, TRAINING FOR = what they will train on. Then add them on the TTT CHECKLIST tab.", None),
    ("   PIT PHASE: the Campus South phase.  PIT STATUS: ON SCHEDULE.  COMP STATUS: ACTIVE.  BEGINNING TRAINER.", None),
    ("Updates by itself: WEEK, REQUIRED (machines needed), MISSING, EQUIP PROGRESS, DAYS CAMPUS SOUTH.", "auto"),
    ("If MISSING says 'Pick TRAINING FOR', fill TRAINING FOR.", None),
    ("", None),
    ("STEP 2. MOVES TO PIT (the day after the hire date)", "h"),
    ("The flow fills MOVED TO PIT with HIRE DATE + 1 day. You do not type it.", "auto"),
    ("You change PIT PHASE to the PIT phase they are on (example: PIT - End Rider).", None),
    ("The flow also adds this trainee's road test 1 rows on CORRECTIONS LOG (one row per machine they need). FZ teams get the freezer forms (FZ_Pallet_Jack, FZ_Forklift).", "auto"),
    ("", None),
    ("STEP 3. EVERY DAY WHILE TRAINING", "h"),
    ("PIT PHASE: change it when they move to the next machine.", None),
    ("MIDDLE TRAINER: pick a name if another trainer takes them for part of training. ENDING TRAINER: the trainer who finishes them.", None),
    ("Not on time? Add ONE row on the ATTENDANCE tab (see ATTENDANCE below). Do not type on PIT TRACKER: HOURS MISSED adds itself up.", None),
    ("The flow switches PIT STATUS from ON SCHEDULE to IN PROGRESS when HOURS BEHIND (= HOURS MISSED) reaches 8. Hours are not made up.", "auto"),
    ("NOTES: anything important about the trainee (wide column at the end of the visible columns).", None),
    ("", None),
    ("PIT STATUS vs COMP STATUS", "boxh"),
    ("PIT STATUS = where they are day to day: NOT STARTED, ON SCHEDULE, IN PROGRESS (behind), ON HOLD, ON LEAVE, COMPLETED, NOT APPLICABLE.", "box"),
    ("COMP STATUS = the overall result: ACTIVE (still training), COMPLETED, TERMINATED, JOB CHANGED. It drives the counts on the dashboards and the COMPLETED / TERMINATED / JOB CHANGED tabs.", "box"),
    ("The flow only ever changes ON SCHEDULE and IN PROGRESS. It never touches ON HOLD, ON LEAVE, COMPLETED, NOT STARTED or NOT APPLICABLE.", "box"),
    ("", None),
    ("STEP 4. EQUIPMENT SIGN-OFFS", "h"),
    ("When they are signed off on a machine, type the date in that SO column (SO END RIDER, SO FORKLIFT (REACH TRUCK) ...).", None),
    ("Updates by itself: SIGNED, EQUIP PROGRESS (2 of 3), MISSING shrinks. Pink SO cell = still needed. Grey = not needed for this team.", "auto"),
    ("", None),
    ("STEP 5. ROAD TEST 1", "h"),
    ("When it is booked: type RT1 SCHEDULED (the test date). The flow posts 'ROAD TEST SCHEDULED (RT1)' in Teams once (again only if you change the date).", None),
    ("Test day: type RT1 DATE.", None),
    ("CORRECTIONS LOG: find the badge's ROAD TEST # 1 rows (ONE ROW PER MACHINE, made by the flow). On each machine's row type:", None),
    ("   CATEGORY (Safety, Coaching or Clean Pass), START TIME and END TIME (example 9:05 AM), IDLE MIN only if they sat waiting on congestion or other operators.", None),
    ("   COAST CERTIFIED (Yes / No): pallet jack rows only.  ISSUE 1 to ISSUE 4: that machine's corrections, picked from the list.  NOTES if needed.", None),
    ("Do not touch NAME, trainers, MINUTES, TIME LIMIT, OVER TIME, CORRECTIONS, AUTO FAIL, RESULT, RETEST, TEST DATE, FAIL POSTED.", None),
    ("Each log row shows its own RESULT: Pass / Pass w/ Corrections / Fail - 4+ Corrections / Auto Fail.", "auto"),
    ("PIT TRACKER updates by itself: ROAD TEST (Pass, Pass w/ Corrections, or Fail: the failed machines), RT1 BY MACHINE (example: CENTER RIDER: Pass (2) | FORKLIFT (REACH TRUCK): Pass (3)), ROAD TEST OVERALL, ROADTEST SUMMARY, OPPORTUNITY.", "auto"),
    ("A machine fails: the flow posts 'ROAD TEST FAIL (RT1)' in Teams once, with the machine and the reason. RETEST OK FROM shows the first day the retest is allowed.", "auto"),
    ("No row for a machine? Add one in the next empty log row: BADGE, ROAD TEST #, PIT TYPE.", None),
    ("", None),
    ("ROAD TEST RULES (PER MACHINE)", "ruleh"),
    ("Each machine on the road test is scored on its own. 3 corrections are allowed PER MACHINE; corrections on different machines never add together.", "rule"),
    ("Example: FULL CASE FL road test = center rider + forklift. 2 corrections on the center rider and 3 on the forklift = both machines PASS.", "rule"),
    ("The 4th correction on a machine fails THAT machine only. A trainee can pass the pallet jack and fail the forklift.", "rule"),
    ("Any 'Auto Fail' issue fails that machine.", "rule"),
    ("TIME LIMIT (v6): reference only. Going over is NOT an auto fail and NOT a correction; pass / fail on time is the trainer's call. The log shows OVER TIME (example OVER 2 min) and PIT TRACKER shows 'Time: 27 min (limit 25, over 2 min)'. Limits: pallet jacks and triple jack 25, forklift / reach truck 25, dock truck / sit down lift 23, cherry picker none. Idle time (IDLE MIN) is taken out first.", "rule"),
    ("TRIPLE JACK: crosstrain only, same road test form, corrections, auto fails and retest rules as the end rider pallet jack.", "rule"),
    ("After a fail: 10 more hours of training before retesting the failed machine (RETEST OK FROM = the 2nd workday after RT1). RT2 SCHEDULED or RT2 DATE earlier than that turns red.", "rule"),
    ("A 2nd fail on a machine can mean termination, depending on alternative role availability.", "rule"),
    ("Forklift, existing associate: after a 2nd fail, wait 6 months before restarting. No third attempt after failing twice again.", "rule"),
    ("A pass continues to OTJ training and counts as the certification for that machine (freezer: pallet jack pass = selection training, forklift pass = OTJ / replenishment training; evaluator completes the ADUSA certification form).", "rule"),
    ("", None),
    ("STEP 6. RETEST (only the machines that failed)", "h"),
    ("PIT TRACKER: type RT2 SCHEDULED (Teams message 'ROAD TEST SCHEDULED (RT2)'), then RT2 DATE on test day.", None),
    ("The flow adds ROAD TEST # 2 rows ONLY for the machines that failed road test 1. Fill them like Step 5. ROAD TEST 2 and RT2 BY MACHINE show the results.", "auto"),
    ("ROAD TEST OVERALL: 'All passed', or what is still open: 'Retest: FORKLIFT (REACH TRUCK)', 'Failed twice: ...', 'Not tested: ...'.", "auto"),
    ("", None),
    ("STEP 7. COMPLETED", "h"),
    ("PIT TRACKER: SIGN OFF DATE, ENDING TRAINER, PIT PHASE = PIT - COMPLETED, PIT STATUS = COMPLETED, COMP STATUS = COMPLETED.", None),
    ("The flow fills STATUS DATE and posts the sign-off message in Teams. The row turns grey. The trainee shows on the COMPLETED tab until 9 AM the next day. Nothing is moved; the row stays on PIT TRACKER.", "auto"),
    ("SIGN-OFF CHECK turns red (CHECK: ...) if a required machine has no SO date. Fill it in.", None),
    ("", None),
    ("OTHER ENDINGS", "h"),
    ("Terminated: COMP STATUS = TERMINATED. The flow fills STATUS DATE (the clock stops); shows on the TERMINATED tab until 9 AM the next day. Row turns red italic.", None),
    ("Job changed: COMP STATUS = JOB CHANGED (moved to another job before finishing). Same as Terminated: STATUS DATE, clock stops, leaves the active counts, JOB CHANGED tab until 9 AM the next day. Row turns purple.", None),
    ("On leave: PIT STATUS = ON LEAVE (shows on the ON LEAVE tab). When they come back, set PIT STATUS back to ON SCHEDULE.", None),
    ("On hold: PIT STATUS = ON HOLD. Put the reason in NOTES. Row turns gold.", None),
    ("", None),
    ("INCIDENTS (impact, near miss, incident, checklist failure)", "h"),
    ("Tab: INCIDENTS, next empty row: pick BADGE and TYPE. The flow fills DATE, LOCATION and EQUIPMENT (fix them if wrong).", None),
    ("CHARGED TO fills by itself: Campus South = the BEGINNING trainer. Main = the MIDDLE trainer, or the ENDING trainer if there is no middle trainer.", "auto"),
    ("If a different trainer was actually with them, pick that trainer in CHARGED TO OVERRIDE. It wins over the automatic choice.", None),
    ("Then fill: PAPERWORK DONE, TRAINEE STATEMENT, TRAINER STATEMENT (or for a Checklist Failure the two TAUGHT CHECKLIST answers), and ACTION TAKEN.", None),
    ("STATUS turns Complete when everything is in. Incidents do not post to Teams.", "auto"),
    ("", None),
    ("ATTENDANCE (only days a trainee is NOT on time)", "h"),
    ("Shift 6:00 AM to 2:30 PM = 8 training hours. On time = no row. Tab: ATTENDANCE, next empty row: DATE, BADGE, STATUS, ARRIVAL TIME (tardy only), REASON (OFF / ON LEAVE), NOTES.", None),
    ("TARDY: arrived 6:01 to 8:00. Hours missed = arrival minus 6:00 (7:15 = 1.25).  ABSENT: after 8:00 or no show = 8 hours.", None),
    ("TARDY with a time after 8:00 counts as ABSENT (8) and FLAG says so.  OFF: scheduled day off, 0 missed.  ON LEAVE: 0 missed.", None),
    ("OFF and ON LEAVE weekdays pause the clock: they come off PIT HOURS (and so TRAINED HOURS). LIST AV2 'Leave counts as missed hours?' = NO (Tim confirmed 12/23); YES makes ON LEAVE 8 hours missed instead.", None),
    ("NAME, TEAM, TRAINER (current: ending, else middle, else beginning), COUNTED AS, HOURS MISSED, HOURS PAUSED and FLAG fill by themselves. Fix anything FLAG lists. DATE left blank is filled with today by the flow.", "auto"),
    ("PIT TRACKER: HOURS MISSED = total from ATTENDANCE (plus hours carried from v5), HOURS BEHIND = HOURS MISSED, LAST ATTENDANCE = latest status and date. No Teams messages for attendance.", "auto"),
    ("Once a trainee is signed off (SIGN OFF DATE) or COMPLETED / TERMINATED / JOB CHANGED, attendance after that date is not counted. Stop adding rows for them.", None),
    ("", None),
    ("TRAIN THE TRAINER (TTT CHECKLIST tab)", "h"),
    ("One row per TRAIN THE TRAINER trainee: BADGE, TRACK (PALLET JACK, FORKLIFT or BOTH), CERTIFIED TRAINER, then the date each of the 18 steps is done.", None),
    ("Step 13 (safety cage and harness) is forklift only. PROGRESS shows '12 of 17'; COMPLETE shows when every needed step has a date.", "auto"),
    ("PIT TRACKER TTT CHECKLIST shows the progress or COMPLETE. When it is COMPLETE, sign them off the usual way (Step 7). SIGN-OFF CHECK warns if COMPLETED is set before the checklist is done.", None),
    ("", None),
    ("TRAINER AUDIT (when you observe a trainer)", "h"),
    ("Tab: TRAINER AUDIT, next empty row: TRAINER, OBSERVER, DATE / TIME, DEPARTMENT, TRAINEE / WEEK, PHASE. Score each line 1, 2, 3, N/O or N/A with a real example in the EVIDENCE column next to it. Then section 05.", None),
    ("Averages fill by themselves (N/O and N/A are skipped) and roll into TRAINER ANALYTICS.", "auto"),
    ("", None),
    ("WHAT THE FLOW DOES (every 15 minutes)", "h"),
    ("Fills MOVED TO PIT (hire date + 1), switches ON SCHEDULE / IN PROGRESS from hours behind, fills STATUS DATE on Completed / Terminated / Job Changed, adds Corrections Log rows (road test 1: every required machine; road test 2: only failed machines; none for TRAIN THE TRAINER), fills incident DATE / LOCATION / EQUIPMENT and a blank ATTENDANCE DATE. It never deletes anything.", None),
    ("Teams messages (each one once): road test scheduled (RT1 / RT2), road test fail (per machine), PIT sign-off complete.", None),
    ("Changes can take up to 15 minutes to appear.", None),
    ("", None),
    ("WEEKLY / YEARLY", "h"),
    ("Weekly: DASHBOARD (open retests by machine, sign-off checks, 8+ hours behind, open paperwork, tardies / absences, TTT) and TRAINER ANALYTICS.", None),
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
SCRIPT = open(os.path.join(HERE, "StampAndNotify_v6.ts")).read().rstrip("\n")
IMPORT = open(os.path.join(HERE, "ImportFromV5.ts")).read().rstrip("\n")
_md = open(os.path.join(HERE, "pit-power-automate-walkthrough-v6.md")).read()
_blocks = [b.rstrip("\n") for b in re.findall(r"```ts\n(.*?)```", _md, re.S)]
assert _blocks == [SCRIPT, IMPORT], "walkthrough v6 code blocks must match the .ts files (run sync_walkthrough_v6.py)"
assert "\u2014" not in SCRIPT + IMPORT
for h in ["RT1 SCHEDULED", "RT2 SCHEDULED", "RT1 SCHED POSTED", "RT2 SCHED POSTED", "HOURS MISSED", "HOURS BEHIND",
          "TRAINED HOURS", "WEEK", "HIRE TYPE", "STATUS DATE", "MOVED TO PIT", "RT1 DATE", "RT2 DATE"]:
    assert f'"{h}"' in SCRIPT and h in TH, h
assert '"HOURS MADE UP"' not in SCRIPT
for h in ["RESULT", "FAIL POSTED", "MACHINE", "CORRECTIONS", "AUTO FAIL", "OVER TIME", "MINUTES", "TIME LIMIT",
          "START TIME", "END TIME", "ROAD TEST #", "PIT TYPE"]:
    assert f'"{h}"' in SCRIPT and h in GH, h
for p_ in PITTYPES:
    assert f'"{p_}"' in SCRIPT, p_
for nm, _ in V5_TABS:
    assert f'"{nm}"' in IMPORT, nm
for tb in ["PITTrackerTable", "CorrectionsLog", "IncidentsLog", "TrainerAudit", "AttendanceLog", "TTTChecklist", "ReqTable"]:
    assert f'"{tb}"' in IMPORT, tb
for h in ["HOURS MISSED BEFORE V6", "HOURS MISSED", "HOURS MADE UP", "RT1 SCHED POSTED", "BADGE", "TRAINER", "TIME LIMIT (MIN)",
          "LEAVE COUNTS AS MISSED HOURS?", "TRAINERS", "PIT PHASE", "TRAINING FOR", "LABEL", "COACHING TIP"]:
    assert f'"{h}"' in IMPORT, h
assert "HOURS MISSED BEFORE V6" in TH and "HOURS MISSED BEFORE V6" in HIDDEN
mono = Font(name="Consolas", size=10)
grey = PatternFill("solid", fgColor="F2F2F2")
lines = [
    ("PIT TRACKER v6: SETUP (one time; no trainee data in this file)", TFONT),
    ("Daily use is on the HOW TO USE (DAILY) tab. Coming from v5? Section F moves your v5 data into this file (ImportFromV5). Do NOT run UpgradeToV6 (retired 12/24).", None),
    ("", None),
    ("A. FIRST TIME", BOLD),
    ("1. Upload this file to OneDrive/SharePoint (same folder as v5) and open it in Excel (browser). Coming from v5: do section F first.", None),
    ("2. LIST: type trainer names over TRAINER 1..13 (column B). Check the ReqTable X marks. LIST AV2 = NO (leave does not count as missed hours).", None),
    ("3. Road Test Corrections List: add your own lines in the empty cells under each machine (keep the 'Label:' at the start).", None),
    ("", None),
    ("B. SAVE THE SCRIPT (Power Automate part 1)", BOLD),
    ("1. Automate tab > New Script. Delete the sample code.", None),
    ("2. Select the grey StampAndNotify cells below (first line 'function main(' to the last '}'), Ctrl+C, paste into the editor.", None),
    ("3. Rename it StampAndNotify, Save, click Run once: it should finish with no error.", None),
    ("   OFFSET_HOURS = -5 (Eastern Standard). Change to -4 from mid-March to early November.", None),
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
put("STAMPANDNOTIFY SCRIPT v6 (runs every 15 minutes from the flow)", BOLD)
block(SCRIPT)
put("")
flow = [
    ("C. THE FLOW (Power Automate part 2)", BOLD),
    ("1. make.powerautomate.com (work account) > Create > Scheduled cloud flow. Name: PIT Tracker - Stamp and Notify. Repeat every 15 Minute.", None),
    ("2. New step: Excel Online (Business) > Run script. Location: your SharePoint site or OneDrive for Business, File: this file, Script: StampAndNotify.", None),
    ("3. New step: Control > Apply to each. Select an output: dynamic content > result (from Run script).", None),
    ("4. Inside Apply to each: Microsoft Teams > Post message in a chat or channel. Post as: Flow bot. Message: dynamic content > Current item.", None),
    ("5. Save. Test > Manually > Test. Only one flow may run against the tracker.", None),
    ("The flow only reads the script's result (a list of messages). It never names a column, so new columns never break it.", None),
    ("", None),
    ("D. TEST IT END TO END", BOLD),
    ("Same as the walkthrough Part 3 (pit-power-automate-walkthrough-v6). Short version: test row badge 99999 (FULL CASE FL), run, 2 log rows appear;", None),
    ("RT1 SCHEDULED posts once; a 4th issue posts a fail; an OVER time alone is still a Pass; an ATTENDANCE TARDY 7:15 row = 1.25 HOURS MISSED;", None),
    ("an OFF row on a weekday drops PIT HOURS by 8; CROSSTRAIN + TRAINING FOR TRIPLE JACK makes one Triple_Jack row. Clear the test cells after.", None),
    ("", None),
    ("E. LIMITS AND RULES", BOLD),
    ("- Capacity: 1,000 trainees, 4,000 Corrections Log rows, 2,000 incidents, 2,000 attendance rows, 200 TTT rows, 500 audits.", None),
    ("- Road test results are PER MACHINE. Any Auto Fail issue = Auto Fail; 4 corrections = Fail - 4+ Corrections; 1-3 = Pass w/ Corrections; 0 = Pass.", None),
    ("- TIME LIMIT (v6) is reference only: OVER TIME shows OVER / UNDER, never a fail. Pass / fail on time is the trainer's call.", None),
    ("- Required machines: ReqTable on LIST, using TRAINING FOR when filled, else TEAM. SUPERVISOR / MANAGER / TRAINER rows are blank on purpose;", None),
    ("  HIRE TYPE CROSSTRAIN and TRAIN THE TRAINER always use TRAINING FOR. TRIPLE JACK has no team X: crosstrain only.", None),
    ("- Attendance: HOURS MISSED = SUMIFS of ATTENDANCE by badge. HOURS BEHIND = HOURS MISSED (no made-up hours).", None),
    ("  PIT HOURS = weekdays from the day after hire x 8, minus OFF / ON LEAVE weekdays (HOURS PAUSED). TRAINED HOURS = PIT HOURS - HOURS BEHIND.", None),
    ("- TTT: everyone takes a road test (Tim 12/23); the flow makes road test rows for TRAIN THE TRAINER from TRAINING FOR.", None),
    ("- If the flow fails: open it > Run history > the failed run shows the step and the error.", None),
    ("", None),
    ("F. MOVE YOUR DATA FROM v5 (one time, on a computer, BEFORE the flow points at this file). Your v5 file is not changed: it is your backup.", BOLD),
    ("1. Power Automate: turn the PIT flow OFF, so nothing changes in v5 while you copy.", None),
    ("2. For each v5 tab below: clear any filter, click the corner box above row 1 (select all), Ctrl+C; here click A1 of the grey tab, Ctrl+Shift+V (values only).", None),
    ("   " + ".  ".join(f"v5 {what} > {nm}" for nm, what in V5_TABS) + ".", None),
    ("   ATTENDANCE / TTT CHECKLIST only if your v5 has those tabs with rows (the old upgrade script made them). Other v5 tabs: nothing to copy.", None),
    ("3. Automate tab > New Script > delete the sample > paste ImportFromV5 (below, or ImportFromV5.txt) > rename ImportFromV5 > Save > Run.", None),
    ("   About a minute. It checks everything first: if it stops with an error, nothing was written. Fix what it says and run again.", None),
    ("   It copies typed and flow columns by header name into the SAME rows (row 12 in v5 = row 12 here); formula columns stay formulas.", None),
    ("   Old typed HOURS MISSED (minus HOURS MADE UP) go to the hidden HOURS MISSED BEFORE V6 column (or that v5 column if it exists).", None),
    ("   v5 road tests that failed ONLY on time now pass. Running it twice writes the same data again (no duplicates).", None),
    ("4. Read the summary (screenshot it). Lines starting with CHECK need a look. Spot-check PIT TRACKER, CORRECTIONS LOG, INCIDENTS, LIST.", None),
    ("5. Delete the 8 grey V5 tabs (right-click > Delete).", None),
    ("6. Automate tab > All scripts > StampAndNotify > select all > paste the v6 StampAndNotify (section B) > Save.", None),
    ("7. Power Automate: PIT flow > Edit > Run script: File = this file, Script = StampAndNotify > Save > Test once > Turn on.", None),
    ("8. Do not run UpgradeToV6 on anything anymore (retired 12/24).", None),
    ("", None),
]
for t, fnt in flow:
    put(t, fnt)
put("IMPORTFROMV5 SCRIPT (run once by hand in this file after pasting the V5 tabs; not part of the flow)", BOLD)
block(IMPORT)

# SETUP legend
PAL = {"green": ("C6EFCE", "006100"), "yellow": ("FFEB9C", "9C5700"), "red": ("FFC7CE", "9C0006"),
       "orange": ("FCD5B4", "974706"), "blue": ("DDEBF7", "1F4E78"), "purple": ("E4DFEC", "5B2C6F"),
       "gray": ("EDEDED", "595959"), "ltred": ("FFE5E5", "9C0006"),
       "teal": ("D9F2EE", "0E5E57"), "dkgray": ("D0D0D0", "262626"),
       "clean": ("92D050", "0B3D0B")}
# whole-row colors on PIT TRACKER (v5). JOB CHANGED = purple (light blue is already Active / FZ teams).
ROWC = [("COMPLETED", "comp", "D9D9D9", "595959", False), ("TERMINATED", "comp", "FFC7CE", "9C0006", True),
        ("JOB CHANGED", "comp", "CCC0DA", "3F1F5C", False), ("ON HOLD", "pit", "FFD966", "7F6000", False)]
U["C1"] = "COLOR LEGEND"; U["C1"].font = BOLD
legend = [("green", "Pass / Completed / On pace / signed off / audit score 3"),
          ("yellow", "Pass w/ Corrections / 1-3 corrections / On Hold (cell) / partly signed / week 6-7 / audit score 2"),
          ("orange", "Fail - 4+ Corrections / Rushed / week 8+ / coaching flags / 8+ hours behind / OVER time (info only) / attendance FLAG"),
          ("red", "Auto Fail / 4+ corrections / Terminated / Held back / CHECK / audit score 1 / ABSENT"),
          ("ltred", "Required but still empty (SO date, TRAINING FOR)"), ("blue", "Active / In Progress / Campus South"),
          ("purple", "On Leave"), ("teal", "On Schedule"), ("clean", "Clean Pass (Corrections Log category)"),
          ("dkgray", "Not Applicable"), ("gray", "Not Started / PIT - COMPLETED / not required / not a pallet jack / N/O, N/A"),
          ]
for lbl, _, bg, fg, it_ in ROWC:
    legend.append(((bg, fg, it_), f"Whole row on PIT TRACKER = {lbl}" + (" (PIT STATUS; COMP STATUS colors win)" if lbl == "ON HOLD" else "")))
for i, (k, t) in enumerate(legend):
    c = U.cell(2 + i, 3, t)
    bg, fg, it_ = (PAL[k] + (False,)) if isinstance(k, str) else k
    c.fill, c.font = PatternFill("solid", fgColor=bg), Font(color=fg, italic=it_)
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
         ("TRAINER", ["TRAINER"], "7FD1C7", "004D45")]   # v6 teal
CROSSC = ("E6F5A6", "4A5D00")   # HIRE TYPE = CROSSTRAIN cell (was the CROSSTRAIN team color)
TTTC = ("F9B872", "7A3B00")     # v6: HIRE TYPE = TRAIN THE TRAINER cell (orange)
tk = 2 + len(legend) + 1
U.cell(tk, 3, "TEAM COLORS").font = BOLD
for i, (lbl, _, bg, fg) in enumerate(TEAMC + [("HIRE TYPE = CROSSTRAIN (that cell only)", None) + CROSSC,
                                              ("HIRE TYPE = TRAIN THE TRAINER (that cell only)", None) + TTTC]):
    c = U.cell(tk + 1 + i, 3, lbl)
    c.fill, c.font = PatternFill("solid", fgColor=bg), Font(color=fg)
hk = tk + 4 + len(TEAMC)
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
    ref = test_ref if FIXED else cell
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
        dict(BADGE=9001, NAME="Fake FullCase", TEAM="FULL CASE FL", SCH="A", **{"HIRE TYPE": "New Hire"},
             **{"PIT PHASE": "PIT - Road Test", "PIT STATUS": "ON SCHEDULE", "HIRE DATE": d(20),
                "BEGINNING TRAINER": "TRAINER 1", "MIDDLE TRAINER": "TRAINER 2", "ENDING TRAINER": "TRAINER 3",
                "COMP STATUS": "ACTIVE", "RT1 SCHEDULED": d(3), "RT1 DATE": d(3), "MOVED TO PIT": d(19),
                "SO CENTER RIDER": d(5)}),
        dict(BADGE=9002, NAME="Fake Maint", TEAM="MAINTENANCE", SCH="B",
             **{"HIRE TYPE": "Rehire", "PIT PHASE": "PIT - Road Test", "PIT STATUS": "IN PROGRESS", "HIRE DATE": d(30),
                "BEGINNING TRAINER": "TRAINER 2", "ENDING TRAINER": "TRAINER 2", "COMP STATUS": "ACTIVE",
                "RT1 DATE": d(6), "RT2 SCHEDULED": d(1), "RT2 DATE": d(1), "MOVED TO PIT": d(29)}),
        dict(BADGE=9003, NAME="Fake Sup", TEAM="SUPERVISOR", **{"TRAINING FOR": "FZ FL"}, SCH="C",
             **{"HIRE TYPE": "INTERNAL TRANSFER", "PIT PHASE": "PIT - COMPLETED", "PIT STATUS": "COMPLETED",
                "HIRE DATE": d(15), "BEGINNING TRAINER": "TRAINER 1", "MIDDLE TRAINER": "TRAINER 4",
                "ENDING TRAINER": "TRAINER 3", "COMP STATUS": "COMPLETED", "RT1 DATE": d(4), "SIGN OFF DATE": d(1),
                "MOVED TO PIT": d(14), "STATUS DATE": now, "SO END RIDER": d(6), "NOTES": "Fake note, wraps in the cell"}),
        dict(BADGE=9004, NAME="Fake Cross", TEAM="FZ SELECTOR", **{"TRAINING FOR": "FORKLIFT (REACH TRUCK)"}, SCH="D",
             **{"HIRE TYPE": "CROSSTRAIN", "PIT PHASE": "FZ PIT - Forklift", "PIT STATUS": "ON LEAVE",
                "HIRE DATE": d(16), "BEGINNING TRAINER": "TRAINER 4", "COMP STATUS": "ACTIVE", "RT1 DATE": d(8),
                "RT2 DATE": d(1), "MOVED TO PIT": d(15)}),
        dict(BADGE=9005, NAME="Fake Mgr", TEAM="MANAGER", SCH="A",
             **{"HIRE TYPE": "INTERNAL TRANSFER", "PIT PHASE": "Campus South PIT - End Rider", "PIT STATUS": "ON HOLD",
                "HIRE DATE": today, "BEGINNING TRAINER": "TRAINER 1", "COMP STATUS": "ACTIVE"}),
        dict(BADGE=9006, NAME="Fake Recv", TEAM="FZ RECEIVING", SCH="B",
             **{"HIRE TYPE": "New Hire", "PIT PHASE": "FZ PIT - Forklift", "PIT STATUS": "ON SCHEDULE",
                "HIRE DATE": d(8), "BEGINNING TRAINER": "TRAINER 5", "COMP STATUS": "TERMINATED",
                "MOVED TO PIT": d(7), "STATUS DATE": now - datetime.timedelta(hours=2)}),
        dict(BADGE=9007, NAME="Fake JobChg", TEAM="DRY LOADER", SCH="C",
             **{"HIRE TYPE": "New Hire", "PIT PHASE": "PIT - Dock Truck", "PIT STATUS": "ON HOLD",
                "HIRE DATE": d(9), "BEGINNING TRAINER": "TRAINER 6", "COMP STATUS": "JOB CHANGED",
                "MOVED TO PIT": d(8), "STATUS DATE": now - datetime.timedelta(hours=1)}),
        dict(BADGE=9008, NAME="Fake Cross NoTF", TEAM="DRY LOADER", SCH="D",
             **{"HIRE TYPE": "CROSSTRAIN", "PIT PHASE": "Campus South PIT - Dock Truck", "PIT STATUS": "ON SCHEDULE",
                "HIRE DATE": d(1), "BEGINNING TRAINER": "TRAINER 6", "COMP STATUS": "ACTIVE"}),
        dict(BADGE=9009, NAME="Fake Triple", TEAM="DRY LOADER", **{"TRAINING FOR": "TRIPLE JACK"}, SCH="A",
             **{"HIRE TYPE": "CROSSTRAIN", "PIT PHASE": "PIT - Triple Jack", "PIT STATUS": "ON SCHEDULE",
                "HIRE DATE": d(10), "BEGINNING TRAINER": "TRAINER 7", "COMP STATUS": "ACTIVE", "RT1 DATE": d(1),
                "MOVED TO PIT": d(9)}),
        dict(BADGE=9010, NAME="Fake TTT", TEAM="FULLCASE", **{"TRAINING FOR": "END RIDER"}, SCH="B",
             **{"HIRE TYPE": TTT, "PIT PHASE": "PIT - End Rider", "PIT STATUS": "ON SCHEDULE",
                "HIRE DATE": d(12), "BEGINNING TRAINER": "TRAINER 8", "COMP STATUS": "COMPLETED", "SIGN OFF DATE": d(1),
                "MOVED TO PIT": d(11), "STATUS DATE": now, "SO END RIDER": d(2)}),
        dict(BADGE=9011, NAME="Fake Trainer Team", TEAM="TRAINER", SCH="C",
             **{"HIRE TYPE": "INTERNAL TRANSFER", "PIT PHASE": "Campus South PIT - End Rider", "PIT STATUS": "ON SCHEDULE",
                "HIRE DATE": d(2), "BEGINNING TRAINER": "TRAINER 8", "COMP STATUS": "ACTIVE"}),
    ]
    for i, rw in enumerate(rows):
        for h, v in rw.items():
            T[f"{C[h]}{2+i}"] = v
    E1, CR1, F1, DT1, SD1, CP1, ZP, ZF, _TJ = PITTYPES
    nonaf = lambda p: [x for x in CORR[p] if "Auto Fail" not in x]
    afs = lambda p: [x for x in CORR[p] if "Auto Fail" in x]
    logs = [  # badge, test, pit, cat, start, end, idle, coast, issues
        (9001, 1, CR1, "Coaching", tm(9, 0), tm(9, 20), None, "Yes", nonaf(CR1)[3:5]),        # 2 corrections: pass
        (9001, 1, F1, "Coaching", tm(9, 30), tm(9, 50), None, None, nonaf(F1)[2:5]),           # 3 corrections: pass (5 total)
        (9002, 1, E1, "Clean Pass", tm(7, 0), tm(7, 20), None, "No", []),
        (9002, 1, CR1, "Coaching", tm(7, 25), tm(7, 45), None, "Yes", [nonaf(CR1)[9]]),
        (9002, 1, F1, "Safety", tm(8, 0), tm(8, 35), 5, None, []),     # 35 - 5 idle = 30 > 25: OVER = Auto Fail
        (9002, 1, DT1, "Clean Pass", tm(9, 0), tm(9, 20), None, None, []),
        (9002, 1, CP1, None, None, None, None, None, []),               # not tested yet
        (9002, 1, SD1, "Clean Pass", tm(23, 50), tm(0, 10), None, None, []),   # past midnight: 20 min
        (9002, 2, F1, "Clean Pass", tm(8, 0), tm(8, 15), None, None, []),
        (9003, 1, ZP, "Coaching", tm(9, 0), tm(9, 22), None, "Yes", [nonaf(ZP)[4]]),
        (9003, 1, ZF, "Safety", tm(9, 30), tm(9, 50), None, None, [afs(ZF)[-1]]),
        (9004, 1, ZF, "Coaching", tm(10, 0), tm(10, 20), None, None, nonaf(ZF)[5:9]),       # 4 corrections: fail
        (9004, 2, ZF, "Safety", tm(10, 0), tm(10, 20), None, None, [afs(ZF)[-2]]),          # auto fail again
        (9009, 1, TJ, "Coaching", tm(9, 0), tm(9, 27), None, "Yes", nonaf(TJ)[2:4]),        # 27 > 25: still a pass (v6)
    ]
    for i, (b, t, p, cat, st, en, idle, coast, iss) in enumerate(logs):
        r = 2 + i
        G[f"{GC['BADGE']}{r}"] = b; G[f"{GC['ROAD TEST #']}{r}"] = t; G[f"{GC['PIT TYPE']}{r}"] = p
        if cat:
            G[f"{GC['CATEGORY']}{r}"] = cat
        if st:
            G[f"{GC['START TIME']}{r}"] = st; G[f"{GC['END TIME']}{r}"] = en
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
    wk = lambda n: today - datetime.timedelta(days=(today.weekday() - n) % 7 + 7)   # weekday n of last week (0 = Mon)
    TEST_ATT = [  # date, badge, status, arrival, reason
        (wk(0), 9001, "TARDY", tm(7, 15), None),          # 1.25
        (wk(1), 9001, "TARDY", tm(8, 30), None),          # after 8:00 = ABSENT 8 + flag
        (wk(2), 9001, "OFF", None, "Scheduled off"),      # pauses 8
        (wk(0), 9002, "ABSENT", None, None),              # 8
        (wk(1), 9002, "ON LEAVE", None, "FMLA"),          # 0 missed, pauses 8 (AV2 = NO)
        (wk(2), 9002, None, tm(6, 45), None),             # no status: TARDY 0.75 + flag
        (wk(5), 9002, "OFF", None, "Saturday"),           # weekend: pauses 0
    ]
    for i, (dt_, b, st, arr, why) in enumerate(TEST_ATT):
        for h, v in zip(["DATE", "BADGE", "STATUS", "ARRIVAL TIME", "REASON"], [dt_, b, st, arr, why]):
            if v is not None:
                AT[f"{ATC[h]}{2+i}"] = v
    rr = TT0 + 1
    TC_[f"A{rr}"] = 9010; TC_[f"{TTC['TRACK']}{rr}"] = "PALLET JACK"
    for k, stp in enumerate(TTT_STEPS):
        if k != FL_ONLY_STEP:
            TC_[f"{TTC[stp]}{rr}"] = d(20 - k)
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
    """ROAD TEST / ROAD TEST 2 (Pass, Pass w/ Corrections, Fail: machines)."""
    rg = f"{col}2:{col}{last}"
    cf(ws, rg, f'LEFT({col}2,5)="Fail:"', "red", True)
    cf(ws, rg, f'{col}2="Pass w/ Corrections"', "yellow")
    cf(ws, rg, f'{col}2="Pass"', "green")


def bym_rules(ws, col, last=LAST):
    """RTn BY MACHINE: red if any machine failed, yellow if any corrections, green if all clean."""
    rg = f"{col}2:{col}{last}"
    cf(ws, rg, f'ISNUMBER(SEARCH("Fail",{col}2))', "red")
    cf(ws, rg, f'ISNUMBER(SEARCH("Pass (",{col}2))', "yellow")
    cf(ws, rg, f'{col}2<>""', "green")


def overall_rules(ws, last=LAST):
    col = C["ROAD TEST OVERALL"]
    rg = f"{col}2:{col}{last}"
    cf(ws, rg, f'LEFT({col}2,12)="Failed twice"', "red", True)
    cf(ws, rg, f'LEFT({col}2,6)="Retest"', "orange", True)
    cf(ws, rg, f'LEFT({col}2,10)="Not tested"', "yellow")
    cf(ws, rg, f'{col}2="All passed"', "green")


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
    for v, k in [("ACTIVE", "blue"), ("COMPLETED", "green"), ("TERMINATED", "red"), ("JOB CHANGED", "purple")]:
        cf(ws, f"{cs}2:{cs}{LAST}", f'TRIM({cs}2)="{v}"', k)
    hc = C["HIRE TYPE"]
    T_ = ws
    T_.conditional_formatting.add(f"{hc}2:{hc}{LAST}", FormulaRule(formula=[f'TRIM({hc}2)="CROSSTRAIN"'],
                                  fill=PatternFill("solid", fgColor=CROSSC[0], bgColor=CROSSC[0]), font=Font(color=CROSSC[1], bold=True)))
    T_.conditional_formatting.add(f"{hc}2:{hc}{LAST}", FormulaRule(formula=[f'TRIM({hc}2)="{TTT}"'],
                                  fill=PatternFill("solid", fgColor=TTTC[0], bgColor=TTTC[0]), font=Font(color=TTTC[1], bold=True)))


# PIT TRACKER. Whole-row status colors FIRST (highest priority, so the whole row really changes color):
# COMP STATUS (COMPLETED grey, TERMINATED red italic, JOB CHANGED purple) beats PIT STATUS ON HOLD (gold).
for lbl, kind, bg, fg, ital in ROWC:
    col = C["COMP STATUS"] if kind == "comp" else C["PIT STATUS"]
    T.conditional_formatting.add(f"A2:{VIS_LAST}{LAST}", FormulaRule(
        formula=[f'AND($A2<>"",TRIM(${col}2)="{lbl}")'], stopIfTrue=True,
        fill=PatternFill("solid", fgColor=bg, bgColor=bg), font=Font(color=fg, italic=ital)))
for col in [C["ROAD TEST"], C["ROAD TEST 2"]]:
    rt_rules(T, col)
for col in [C["RT1 BY MACHINE"], C["RT2 BY MACHINE"]]:
    bym_rules(T, col)
overall_rules(T)
ro = C["RETEST OK FROM"]
for h in ["RT2 SCHEDULED", "RT2 DATE"]:   # retest booked before the 10 training hours are done
    col = C[h]
    cf(T, f"{col}2:{col}{LAST}", f'AND(ISNUMBER({col}2),ISNUMBER(${ro}2),INT({col}2)<${ro}2)', "red", True)
cf(T, f"{ro}2:{ro}{LAST}", f'ISNUMBER({ro}2)', "orange")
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
la = C["LAST ATTENDANCE"]
cf(T, f"{la}2:{la}{LAST}", f'LEFT({la}2,6)="ABSENT"', "red")
cf(T, f"{la}2:{la}{LAST}", f'LEFT({la}2,5)="TARDY"', "yellow")
cf(T, f"{la}2:{la}{LAST}", f'OR(LEFT({la}2,3)="OFF",LEFT({la}2,8)="ON LEAVE")', "gray")
tcc = C["TTT CHECKLIST"]
cf(T, f"{tcc}2:{tcc}{LAST}", f'{tcc}2="COMPLETE"', "green", True)
cf(T, f"{tcc}2:{tcc}{LAST}", f'{tcc}2="Add to TTT CHECKLIST"', "ltred", True)
cf(T, f"{tcc}2:{tcc}{LAST}", f'{tcc}2<>""', "yellow")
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
cf(G, f"{ot}2:{ot}{LLAST}", f'LEFT({ot}2,4)="OVER"', "orange")   # v6: information only
cf(G, f"{ot}2:{ot}{LLAST}", f'OR(LEFT({ot}2,5)="UNDER",{ot}2="AT LIMIT")', "green")
cc = GC["CORRECTIONS"]
cf(G, f"{cc}2:{cc}{LLAST}", f'AND(ISNUMBER({cc}2),{cc}2>=4)', "red")
cf(G, f"{cc}2:{cc}{LLAST}", f'AND(ISNUMBER({cc}2),{cc}2>=1)', "yellow")
af = GC["AUTO FAIL"]
cf(G, f"{af}2:{af}{LLAST}", f'AND(ISNUMBER({af}2),{af}2>0)', "red", True)
rs = GC["RESULT"]
for v, k, bd in [("Auto Fail", "red", True), ("Fail - 4+ Corrections", "orange", True), ("Pass w/ Corrections", "yellow", False),
                 ("Pass", "green", False)]:
    cf(G, f"{rs}2:{rs}{LLAST}", f'{rs}2="{v}"', k, bd)
rt_c = GC["RETEST"]
for v, k, bd in [("Open", "orange", True), ("Failed RT2", "red", True), ("Passed RT2", "green", False)]:
    cf(G, f"{rt_c}2:{rt_c}{LLAST}", f'{rt_c}2="{v}"', k, bd)
co = GC["COAST CERTIFIED"]
cf(G, f"{co}2:{co}{LLAST}", f'AND($A2<>"",ISERROR(SEARCH("Pallet_Jack",${GC["PIT TYPE"]}2)),ISERROR(SEARCH("Triple_Jack",${GC["PIT TYPE"]}2)))', "gray")
cf(G, f"{co}2:{co}{LLAST}", f'{co}2="Yes"', "green")
rtn = GC["ROAD TEST #"]
cf(G, f"A2:{GC['NOTES']}{LLAST}", f'AND($A2<>"",${rtn}2=2)', "purple")   # road test 2 rows tinted

# ATTENDANCE
ca_ = ATC["COUNTED AS"]
for v, k in [("ABSENT", "red"), ("TARDY", "yellow"), ("OFF", "gray"), ("ON LEAVE", "purple")]:
    cf(AT, f"{ca_}2:{ca_}{ATLAST}", f'{ca_}2="{v}"', k, v == "ABSENT")
fg_ = ATC["FLAG"]
cf(AT, f"{fg_}2:{fg_}{ATLAST}", f'{fg_}2<>""', "orange", True)
hm_ = ATC["HOURS MISSED"]
cf(AT, f"{hm_}2:{hm_}{ATLAST}", f'AND(ISNUMBER({hm_}2),{hm_}2>0)', "yellow")
hp_ = ATC["HOURS PAUSED"]
cf(AT, f"{hp_}2:{hp_}{ATLAST}", f'AND(ISNUMBER({hp_}2),{hp_}2>0)', "gray")

# TTT CHECKLIST
s1_, s18_ = TTC[TTT_STEPS[0]], TTC[TTT_STEPS[-1]]
s13_ = TTC[TTT_STEPS[FL_ONLY_STEP]]
tk_ = TTC["TRACK"]
cf(TC_, f"{s13_}{TT0+1}:{s13_}{TTLAST}", f'UPPER(TRIM(${tk_}{TT0+1}))="PALLET JACK"', "gray")
cf(TC_, f"{s1_}{TT0+1}:{s18_}{TTLAST}", f'ISNUMBER({s1_}{TT0+1})', "green")
cf(TC_, f"{s1_}{TT0+1}:{s18_}{TTLAST}", f'AND($A{TT0+1}<>"",{s1_}{TT0+1}="")', "ltred")
cp_ = TTC["COMPLETE"]
cf(TC_, f"{cp_}{TT0+1}:{cp_}{TTLAST}", f'{cp_}{TT0+1}="COMPLETE"', "green", True)
cf(TC_, f"{cp_}{TT0+1}:{cp_}{TTLAST}", f'{cp_}{TT0+1}="IN PROGRESS"', "yellow")
cf(TC_, f"{cp_}{TT0+1}:{cp_}{TTLAST}", f'{cp_}{TT0+1}="Pick TRACK"', "ltred", True)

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
kr = {k: 3 + i for i, (k, _) in enumerate(kpis)}
for k, color in [("Open Safety Retests (machines)", "red"), ("Open Coaching Retests (machines)", "orange"),
                 ("Behind 8+ hours (active)", "orange"), ("Need TRAINING FOR", "ltred"), ("On Hold (active)", "yellow")]:
    b_ = f"B{kr[k]}"
    cf(D, b_, f'AND(ISNUMBER({b_}),{b_}>0)', color, True)
cf(D, f"E{T0+1}:E{T0+len(TEAMS)}", f'AND(ISNUMBER(E{T0+1}),E{T0+1}>0)', "orange")
cf(D, f"E{mr+1}:F{mt}", f'AND(ISNUMBER(E{mr+1}),E{mr+1}>0)', "red")
cf(D, f"L{mr+1}:L{mt}", f'AND(ISNUMBER(L{mr+1}),L{mr+1}>0)', "orange")
cf(D, f"I{it+2}", f'AND(ISNUMBER(I{it+2}),I{it+2}>0)', "red", True)
cf(D, f"K{T0+1}:K{T0+5}", f'AND(ISNUMBER(K{T0+1}),K{T0+1}>0)', "orange")
cf(D, "I4:I9", 'AND(ISNUMBER(I4),I4>0)', "yellow")
assert D[f"H{T0}"].value == "INCIDENT TYPE" and D[f"H{it+2}"].value.startswith("Open paperwork")

# DAILY SUMMARY
assert Y.cell(a0 + 2, 1).value == "Machines passed today" and Y.cell(a0 + 3, 1).value == "Machines failed today"
cf(Y, f"B{a0+2}", f"AND(ISNUMBER(B{a0+2}),B{a0+2}>0)", "green", True)
cf(Y, f"B{a0+3}", f"AND(ISNUMBER(B{a0+3}),B{a0+3}>0)", "red", True)
for i in range(4):
    cf(Y, f"E{a0+1+i}", f'AND(ISNUMBER(E{a0+1+i}),E{a0+1+i}>0)', "red" if i < 2 else ("orange" if i == 2 else "yellow"))
bo = CL(BOARD.index("ROAD TEST OVERALL") + 1)
cf(Y, f"{bo}{b0+1}:{bo}{b0+N}", f'LEFT({bo}{b0+1},6)="Retest"', "orange", True)
cf(Y, f"{bo}{b0+1}:{bo}{b0+N}", f'LEFT({bo}{b0+1},12)="Failed twice"', "red", True)

# Spill tabs
for nm in SPILL_TABS:
    W = S[nm]
    rt_rules(W, C["ROAD TEST"]); rt_rules(W, C["ROAD TEST 2"]); bym_rules(W, C["RT1 BY MACHINE"])
    bym_rules(W, C["RT2 BY MACHINE"]); overall_rules(W); pace_rules(W); check_rules(W); status_rules(W)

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
team_cf(D, f"A{T0+1}:F{T0+len(TEAMS)}", f"$A{T0+1}")
team_cf(Y, f"A7:F{6 + len(TEAMS)}", "$A7")
for nm in SPILL_TABS:
    team_cf(S[nm], f"A2:{VIS_LAST}{LAST}", "$C2", '$A2<>""')
team_cf(I, f"A2:{CL(len(IH))}{ILAST}", f"${IC['TEAM']}2", f"${IC['BADGE']}2<>\"\"")
team_cf(L, f"C2:C{LR}", "C2")
team_cf(L, f"Q2:Q{LR}", "Q2")
team_cf(L, f"AH2:AH{LR}", "AH2")
assert D[f"A{T0+1}"].value == TEAMS[0] and Y["A7"].value == TEAMS[0]
assert "CROSSTRAIN" not in TEAMS and "CROSSTRAIN" in HIRE and "JOB CHANGED" in CSTAT
assert "TRAINER" in TEAMS and "TRAINER" not in TRAINING_FOR and "TRIPLE JACK" in TRAINING_FOR and TTT in HIRE
assert not any("X" for t in TEAMS if 6 in REQ[t]) and REQ["TRIPLE JACK"] == [6]
assert "HOURS MADE UP" not in TH


wb.active = 0
wb.save(OUT)

# ---------------- post-process: dynamic array metadata for the spill formulas ----------------
if not FIXED:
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
print("tracker columns:", NVIS, "visible,", len(HIDDEN), "hidden; log columns:", len(GH))
