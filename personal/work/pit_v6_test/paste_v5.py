"""ImportFromV5 test: put a (recalculated) FAKE v5 workbook's tab values into the V5 tabs of a v6 model JSON, the way
Tim pastes them (Ctrl+A, Ctrl+C, Ctrl+Shift+V at A1 = values only, headers included). Adds synthetic bulk rows
(fake badges 10000+) so the import has to chunk its reads (>500 rows) and writes (>150 rows).
Usage: python3 paste_v5.py v6.json v5_recalculated.xlsx out.json [--bulk N]"""
import sys, json, datetime, openpyxl
v6, v5x, out = sys.argv[1:4]
BULK = int(sys.argv[sys.argv.index("--bulk") + 1]) if "--bulk" in sys.argv else 300
m = json.load(open(v6))
wb = openpyxl.load_workbook(v5x, data_only=True)
TABS = {"V5 PIT TRACKER": "PIT TRACKER", "V5 CORRECTIONS LOG": "CORRECTIONS LOG", "V5 INCIDENTS": "INCIDENTS",
        "V5 TRAINER AUDIT": "TRAINER AUDIT", "V5 LIST": "LIST", "V5 RT LIST": "Road Test Corrections List",
        "V5 ATTENDANCE": "ATTENDANCE", "V5 TTT CHECKLIST": "TTT CHECKLIST"}
def ser(v):
    if isinstance(v, datetime.datetime):
        return (v - datetime.datetime(1899, 12, 30)).total_seconds() / 86400
    if isinstance(v, datetime.date):
        return (v - datetime.date(1899, 12, 30)).days
    if isinstance(v, datetime.time):
        return (v.hour * 3600 + v.minute * 60 + v.second) / 86400
    return v
grid = {}
for dst, src in TABS.items():
    if src not in wb.sheetnames:
        continue
    ws = wb[src]
    cells = {}
    for row in ws.iter_rows():
        for c in row:
            if c.value is None or c.value == "":
                continue
            cells[(c.row - 1, c.column - 1)] = ser(c.value)
    grid[dst] = cells
def heads(tab, hrow):
    return {v: c for (r, c), v in grid[tab].items() if r == hrow and isinstance(v, str)}
def last_row(tab, col):
    return max([r for (r, c) in grid[tab] if c == col and grid[tab][(r, c)] not in ("", None)] or [0])
# ---- synthetic bulk rows (fake badges only) ----
th = heads("V5 PIT TRACKER", 0)
r0 = last_row("V5 PIT TRACKER", th["BADGE"]) + 1
gh = heads("V5 CORRECTIONS LOG", 0)
g0 = last_row("V5 CORRECTIONS LOG", gh["BADGE"]) + 1
ih = heads("V5 INCIDENTS", 0)
i0 = last_row("V5 INCIDENTS", ih["BADGE"]) + 1
base = 46350
for i in range(BULK):
    b = 10000 + i
    rec = {"BADGE": b, "NAME": f"Fake Bulk {i}", "TEAM": "FULL CASE FL", "SCH": "ABCD"[i % 4], "HIRE TYPE": "New Hire",
           "PIT PHASE": "PIT - Road Test", "PIT STATUS": "ON SCHEDULE", "HIRE DATE": base + i % 20, "COMP STATUS": "ACTIVE",
           "BEGINNING TRAINER": "TRAINER 1", "ENDING TRAINER": "TRAINER 3", "MOVED TO PIT": base + i % 20 + 1,
           "RT1 SCHEDULED": base + 25, "RT1 SCHED POSTED": base + 25, "NOTES": "3/4 done" if i % 50 == 0 else ("Bulk note " * 8)}
    if i % 7 == 0:
        if "HOURS MISSED BEFORE V6" in th:
            rec["HOURS MISSED BEFORE V6"] = 2
            rec["HOURS MISSED"] = 2    # formula result in an upgraded v5 (BEFORE V6 + attendance)
        else:
            rec["HOURS MISSED"] = 6
            rec["HOURS MADE UP"] = 2
    for h, v in rec.items():
        if h in th:
            grid["V5 PIT TRACKER"][(r0 + i, th[h])] = v
    for k, (pit, iss) in enumerate([("Center_Rider_Pallet_Jack", "Pedestrian: Did not acknowledge crossing pedestrians (transit way / QC audit station)"),
                                    ("Forklift_Reach_Truck", None)]):
        rr = g0 + 2 * i + k
        lrec = {"BADGE": b, "ROAD TEST #": 1, "PIT TYPE": pit, "CATEGORY": "Coaching" if iss else "", "ISSUE 1": iss or "",
                "FAIL POSTED": "", "NOTES": "x" * 120 if i % 3 == 0 else ""}
        for h, v in lrec.items():
            if h in gh and v != "":
                grid["V5 CORRECTIONS LOG"][(rr, gh[h])] = v
    if i < 160:
        for h, v in {"DATE": base + 30, "BADGE": b, "TYPE": "Near Miss", "LOCATION": "Main", "EQUIPMENT": "END RIDER",
                     "NOTES": "bulk"}.items():
            grid["V5 INCIDENTS"][(i0 + i, ih[h])] = v
if "V5 ATTENDANCE" in grid:
    ah = heads("V5 ATTENDANCE", 0)
    a0 = last_row("V5 ATTENDANCE", ah["BADGE"]) + 1
    for i in range(520):
        for h, v in {"DATE": base + 22 + i % 5, "BADGE": 10000 + i % BULK, "STATUS": "TARDY", "ARRIVAL TIME": 0.25 + 1 / 96,
                     "COUNTED AS": "TARDY", "HOURS MISSED": 0.25}.items():
            if h in ah:
                grid["V5 ATTENDANCE"][(a0 + i, ah[h])] = v
# ---- Tim-style LIST / road test list edits in the fake v5 (no real names) ----
if "--custom" in sys.argv:
    L = grid["V5 LIST"]; lh = {}
    for (r, c), v in sorted(L.items()):
        if r == 0 and isinstance(v, str) and v not in lh:
            lh[v] = c
    q = [c for (r, c), v in L.items() if r == 0 and v == "TEAM"]
    for i in range(13):
        L[(1 + i, lh["TRAINERS"])] = f"Fake Trainer {chr(65 + i)}"
    L[(15, lh["TRAINERS"])] = "Fake Trainer Extra"
    tl = max(r for (r, c) in L if c == lh["TEAM"]) + 1
    L[(tl, lh["TEAM"])] = "FAKE NEW TEAM"
    pl = max(r for (r, c) in L if c == lh["PIT PHASE"]) + 1
    L[(pl, lh["PIT PHASE"])] = "PIT - Fake Phase"
    qc = max(q)
    rq = max(r for (r, c) in L if c == qc) + 1
    L[(rq, qc)] = "FAKE NEW TEAM"; L[(rq, qc + 1)] = "X"; L[(rq, qc + 4)] = "X"
    for (r, c), v in list(L.items()):           # MAINTENANCE: drop its DOCK TRUCK mark (col qc+4)
        if c == qc and v == "MAINTENANCE":
            L.pop((r, qc + 4), None); L[(r, qc + 6)] = "X"
    tlc = lh["TIME LIMIT (MIN)"]
    L[(4, tlc)] = 30                            # Dock_Truck 23 -> 30
    R = grid["V5 RT LIST"]; rh = {v: c for (r, c), v in R.items() if r == 0}
    er = rh["End_Rider_Pallet_Jack"]
    e = max(r for (r, c) in R if c == er) + 1
    R[(e, er)] = "Coaching: Fake custom end rider line"
    R[(1, rh["Safety"])] = "Safety Absolute: Auto Fail - Exceeded the time limit"   # v5 line that v6 drops
    if "V5 ATTENDANCE" in grid:                  # signed-off 9003: an ABSENT row after sign off must not count
        ah2 = heads("V5 ATTENDANCE", 0); a1 = last_row("V5 ATTENDANCE", ah2["BADGE"]) + 1
        today = (datetime.date.today() - datetime.date(1899, 12, 30)).days
        for h, v in {"DATE": today, "BADGE": 9003, "STATUS": "ABSENT", "HOURS MISSED": 8}.items():
            grid["V5 ATTENDANCE"][(a1, ah2[h])] = v
    T = grid["V5 PIT TRACKER"]; th2 = heads("V5 PIT TRACKER", 0)
    T[(r0 + 1, th2["NOTES"])] = "1/2"           # would turn into a date if not kept as text
    T[(r0 + 2, th2["NOTES"])] = "=not a formula"
    T[(r0 + 3, th2["NOTES"])] = "#N/A"
# ---- into the model ----
S = {s["name"]: s for s in m["sheets"]}
for tab, cells in grid.items():
    S[tab]["cells"] = {f"{r},{c}": {"v": v} for (r, c), v in cells.items()}
json.dump(m, open(out, "w"))
print("pasted", {t: len(c) for t, c in grid.items()}, "bulk tracker rows from", r0, "log from", g0)
