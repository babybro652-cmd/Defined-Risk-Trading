"""ImportFromV5 test: check a recalculated v6 workbook against the V5 tabs that were pasted into it.
Usage: python3 verify_import.py pasted_model.json v6_after_import_recalculated.xlsx v6_after_import_formulas.xlsx"""
import sys, json, openpyxl
pm, x, fx = sys.argv[1:4]
wf = openpyxl.load_workbook(fx)
COMPUTED = {}
for sh, hr in [("PIT TRACKER", 1), ("CORRECTIONS LOG", 1), ("INCIDENTS", 1), ("TRAINER AUDIT", 6), ("ATTENDANCE", 1), ("TTT CHECKLIST", 6)]:
    w = wf[sh]
    COMPUTED[sh] = {str(w.cell(hr, c).value).strip().upper() for c in range(1, 200)
                    if w.cell(hr, c).value and not isinstance(w.cell(hr + 1, c).value, (int, float, type(None)))
                    and (not isinstance(w.cell(hr + 1, c).value, str) or w.cell(hr + 1, c).value.startswith("="))}
m = json.load(open(pm))
S = {s["name"]: s["cells"] for s in m["sheets"]}
wb = openpyxl.load_workbook(x, data_only=True)
fails = []
def check(ok, msg):
    if not ok:
        fails.append(msg)
def v5rows(tab, keyh):
    cells = S[tab]
    if not cells:
        return None, []
    grid = {}
    for k, d in cells.items():
        r, c = map(int, k.split(",")); grid[(r, c)] = d.get("v")
    hr = next((r for r in range(12) if any(str(grid.get((r, c), "")).strip().upper() == keyh for c in range(250))), None)
    if hr is None:
        return None, []
    hs = {str(v).strip().upper(): c for (r, c), v in grid.items() if r == hr and v not in (None, "")}
    last = max([r for (r, c), v in grid.items() if c == hs[keyh] and r > hr and str(v).strip() != ""] or [hr])
    rows = [{h: grid.get((r, c), "") for h, c in hs.items()} for r in range(hr + 1, last + 1)]
    return hs, rows
def v6rows(sheet, hrow, n):
    ws = wb[sheet]
    hs = {str(ws.cell(hrow, c).value).strip().upper(): c for c in range(1, 200) if ws.cell(hrow, c).value}
    return hs, [{h: ws.cell(hrow + 1 + i, c).value for h, c in hs.items()} for i in range(n)]
norm = lambda v: "" if v is None else (round(v, 6) if isinstance(v, float) else (str(v).strip() if isinstance(v, str) else v))
def same(a, b):
    a, b = norm(a), norm(b)
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) < 1e-6
    return str(a) == str(b)
summary = {}
import datetime
TODAY = (datetime.date.today() - datetime.date(1899, 12, 30)).days
def ser(v):
    if isinstance(v, datetime.datetime):
        return (v - datetime.datetime(1899, 12, 30)).total_seconds() / 86400
    if isinstance(v, datetime.date):
        return (v - datetime.date(1899, 12, 30)).days
    return v
AW = wb["ATTENDANCE"]
ah = {AW.cell(1, c).value: c for c in range(1, 20) if AW.cell(1, c).value}
ATT = [(norm(AW.cell(r, ah["BADGE"]).value), ser(AW.cell(r, ah["DATE"]).value), AW.cell(r, ah["HOURS MISSED"]).value or 0)
       for r in range(2, AW.max_row + 1) if AW.cell(r, ah["BADGE"]).value not in (None, "")]
def row_end(t):
    so, cs, sd = ser(t["SIGN OFF DATE"]), str(t["COMP STATUS"] or "").strip(), ser(t["STATUS DATE"])
    if so not in (None, ""):
        return so
    if cs in ("COMPLETED", "TERMINATED", "JOB CHANGED") and isinstance(sd, (int, float)):
        return int(sd)
    return TODAY
for tab, sheet, hrow, key, inputs in [
        ("V5 PIT TRACKER", "PIT TRACKER", 1, "BADGE", None), ("V5 CORRECTIONS LOG", "CORRECTIONS LOG", 1, "BADGE", None),
        ("V5 INCIDENTS", "INCIDENTS", 1, "BADGE", None), ("V5 TRAINER AUDIT", "TRAINER AUDIT", 6, "TRAINER", None),
        ("V5 ATTENDANCE", "ATTENDANCE", 1, "BADGE", None), ("V5 TTT CHECKLIST", "TTT CHECKLIST", 6, "BADGE", None)]:
    h5, r5 = v5rows(tab, key)
    if h5 is None:
        continue
    h6, r6 = v6rows(sheet, hrow, len(r5) + 3)
    # typed columns = headers whose first v6 body cell is not a formula (read from the formula workbook model)
    summary[sheet] = len(r5)
    for i, row in enumerate(r5):
        for h, v in row.items():
            if h not in h6 or h in ("HOURS MISSED", "HOURS MISSED BEFORE V6"):
                continue
            w = r6[i][h]
            formula_col = False
            if sheet == "PIT TRACKER" and h in ("NAME",):   # NAME is typed on the tracker
                pass
            if isinstance(v, str) and v.startswith("#"):
                v = ""
            # only typed columns are compared exactly; computed ones are checked below
            if h in COMPUTED.get(sheet, ()):
                continue
            if not same(v, w):
                fails.append(f"{sheet} row {i+2+hrow-1} {h}: v5 {v!r} v6 {w!r}")
                break
    for j in range(len(r5), len(r5) + 3):
        check(norm(r6[j][key]) == "", f"{sheet}: extra row {j}")
    if sheet == "PIT TRACKER":
        for i, row in enumerate(r5):
            if norm(row["BADGE"]) == "":
                continue
            if "HOURS MISSED BEFORE V6" in row:
                exp = float(row["HOURS MISSED BEFORE V6"] or 0)
            else:
                exp = max(0, float(row.get("HOURS MISSED") or 0) - float(row.get("HOURS MADE UP") or 0))
            got = r6[i]["HOURS MISSED BEFORE V6"] or 0
            check(abs(got - exp) < 1e-9, f"carry {row['BADGE']}: {got} vs {exp}")
            # HOURS MISSED = carried v5 hours + ATTENDANCE hours up to the end of the trainee's clock
            end = row_end(r6[i])
            att = sum(h_ for b_, d_, h_ in ATT if b_ == norm(row["BADGE"]) and isinstance(d_, (int, float)) and d_ < int(end) + 1)
            check(abs((r6[i]["HOURS MISSED"] or 0) - exp - att) < 1e-9,
                  f"HOURS MISSED {row['BADGE']}: {r6[i]['HOURS MISSED']} vs carry {exp} + attendance {att}")
            if norm(row["BADGE"]) >= 10000:   # synthetic bulk rows have no v5 formula results
                continue
            for h in ["WEEK", "PIT HOURS", "TRAINED HOURS", "HOURS BEHIND", "REQUIRED", "SIGNED", "MISSING", "PACE"]:
                if h in ("REQUIRED", "SIGNED", "MISSING") and norm(row["TEAM"]) == "MAINTENANCE" and "--custom" in sys.argv:
                    continue   # the --custom paste changed MAINTENANCE's ReqTable marks on purpose
                check(same(row.get(h, ""), r6[i][h]), f"{h} {row['BADGE']}: v5 {row.get(h)!r} v6 {r6[i][h]!r}")
# no error values anywhere outside the V5 tabs
errs = []
for ws in wb:
    if ws.title.startswith("V5 "):
        continue
    for row in ws.iter_rows():
        for c in row:
            if isinstance(c.value, str) and (c.value.startswith("#") and c.value.rstrip("!?/0A").upper() in
                                             ("#N/", "#REF", "#VALUE", "#DIV", "#NAME", "#NUM", "#NULL", "#SPILL", "#CALC")
                                             or c.value.startswith("Err:")):
                errs.append(f"{ws.title}!{c.coordinate} {c.value}")
# this LibreOffice has no FILTER / SORTBY: the 6 spill cells show #NAME? here (fine in Excel, same in every v6 build)
SPILL = {"DAILY SUMMARY!A38", "DAILY SUMMARY!J38", "COMPLETED!A2", "TERMINATED!A2", "JOB CHANGED!A2", "ON LEAVE!A2"}
errs = [e for e in errs if not (e.rsplit(" ", 1)[0] in SPILL and e.endswith("#NAME?"))]
check(not errs, f"{len(errs)} error cells, e.g. {errs[:8]}")
print("rows checked:", summary)
print("FAIL" if fails else "OK", len(fails))
for f in fails[:40]:
    print("  ", f)
