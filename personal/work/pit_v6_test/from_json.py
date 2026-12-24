"""model JSON -> xlsx. Default adds the fake attendance / TTT rows of the UpgradeToV6 test; --plain writes the model as is."""
import sys, json, re, datetime, openpyxl
from openpyxl.worksheet.formula import ArrayFormula
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.utils import get_column_letter as CL
m = json.load(open(sys.argv[1])); out = sys.argv[2]
wb = openpyxl.Workbook(); wb.remove(wb.active)
fx = lambda f: re.sub(r'(?<![._A-Za-z])(MAXIFS|TEXTJOIN)\(', r'_xlfn.\1(', f)
for s in m["sheets"]:
    ws = wb.create_sheet(s["name"])
    for k, d in s["cells"].items():
        r, c = map(int, k.split(",")); a = f"{CL(c+1)}{r+1}"
        if "f" in d:
            ws[a] = ArrayFormula(a, fx(d["f"])) if d.get("arr") else fx(d["f"])
        else:
            ws[a] = d["v"]
            if d.get("t") == "s":   # text kept as text (typed with a leading apostrophe)
                ws[a].data_type = "s"
for n, ref in m["names"].items():
    wb.defined_names[n] = DefinedName(n, attr_text=ref.lstrip("="))
if "--plain" in sys.argv:   # model as is (ImportFromV5 test), no fake rows
    wb.save(out); print("saved", out); sys.exit()
# test data (same as the v6 --test build), written by header name
def put(sheet, hrow, rec, row):
    ws = wb[sheet]; hs = {ws.cell(hrow, c).value: c for c in range(1, 200) if ws.cell(hrow, c).value}
    for h, v in rec.items(): ws.cell(row, hs[h], v)
today = datetime.date.today()
wk = lambda n: today - datetime.timedelta(days=(today.weekday() - n) % 7 + 7)
tm = datetime.time
att = [(wk(0), 9001, "TARDY", tm(7, 15), None), (wk(1), 9001, "TARDY", tm(8, 30), None), (wk(2), 9001, "OFF", None, "Scheduled off"),
       (wk(0), 9002, "ABSENT", None, None), (wk(1), 9002, "ON LEAVE", None, "FMLA"), (wk(2), 9002, None, tm(6, 45), None),
       (wk(5), 9002, "OFF", None, "Saturday")]
for i, (d, b, st, ar, why) in enumerate(att):
    put("ATTENDANCE", 1, {k: v for k, v in {"DATE": d, "BADGE": b, "STATUS": st, "ARRIVAL TIME": ar, "REASON": why}.items() if v is not None}, 2 + i)
T = wb["PIT TRACKER"]; th = {T.cell(1, c).value: c for c in range(1, 200) if T.cell(1, c).value}
# extra trainees like the v6 test: triple jack crosstrain, TTT, TRAINER team (rows 10-12)
d_ = lambda n: today - datetime.timedelta(days=n)
for row, rec in [(10, {"BADGE": 9009, "NAME": "Fake Triple", "TEAM": "DRY LOADER", "TRAINING FOR": "TRIPLE JACK", "HIRE TYPE": "CROSSTRAIN",
                       "HIRE DATE": d_(10), "COMP STATUS": "ACTIVE", "RT1 DATE": d_(1), "MOVED TO PIT": d_(9)}),
                 (11, {"BADGE": 9010, "NAME": "Fake TTT", "TEAM": "FULLCASE", "TRAINING FOR": "END RIDER", "HIRE TYPE": "TRAIN THE TRAINER",
                       "HIRE DATE": d_(12), "COMP STATUS": "COMPLETED", "SIGN OFF DATE": d_(1), "SO END RIDER": d_(2)}),
                 (12, {"BADGE": 9011, "NAME": "Fake Trainer Team", "TEAM": "TRAINER", "HIRE TYPE": "INTERNAL TRANSFER", "HIRE DATE": d_(2),
                       "COMP STATUS": "ACTIVE"})]:
    for h, v in rec.items(): T.cell(row, th[h], v)
G = wb["CORRECTIONS LOG"]; gh = {G.cell(1, c).value: c for c in range(1, 100) if G.cell(1, c).value}
r = max(rr for rr in range(2, 202) if G.cell(rr, 1).value) + 1
R = wb["Road Test Corrections List"]
tj = [R.cell(i, [c for c in range(1, 20) if R.cell(1, c).value == "Triple_Jack"][0]).value for i in range(2, 81)]
nonaf = [x for x in tj if x and "Auto Fail" not in x]
for h, v in {"BADGE": 9009, "ROAD TEST #": 1, "PIT TYPE": "Triple_Jack", "CATEGORY": "Coaching", "START TIME": tm(9, 0), "END TIME": tm(9, 27),
             "ISSUE 1": nonaf[2], "ISSUE 2": nonaf[3]}.items():
    G.cell(r, gh[h], v)
TT = wb["TTT CHECKLIST"]; tth = {TT.cell(6, c).value: c for c in range(1, 40) if TT.cell(6, c).value}
TT.cell(7, tth["BADGE"], 9010); TT.cell(7, tth["TRACK"], "PALLET JACK")
steps = [h for h in tth if h and h.split(" ")[0].isdigit()]
for k, s in enumerate(sorted(steps, key=lambda x: int(x.split(" ")[0]))):
    if k != 12: TT.cell(7, tth[s], d_(20 - k))
wb.save(out); print("saved", out)
