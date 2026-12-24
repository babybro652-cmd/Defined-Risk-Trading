"""Fill a model JSON's formula results from a LibreOffice-recalculated xlsx (keeps the model's tables / names).
Usage: python3 with_values.py model.json recalculated.xlsx out.json"""
import sys, json, datetime, openpyxl
mj, x, out = sys.argv[1:4]
m = json.load(open(mj))
wv = openpyxl.load_workbook(x, data_only=True)
def ser(v):
    if isinstance(v, datetime.datetime):
        return (v - datetime.datetime(1899, 12, 30)).total_seconds() / 86400
    if isinstance(v, datetime.date):
        return (v - datetime.date(1899, 12, 30)).days
    if isinstance(v, datetime.time):
        return (v.hour * 3600 + v.minute * 60 + v.second) / 86400
    return v
for s in m["sheets"]:
    ws = wv[s["name"]]
    for k, d in s["cells"].items():
        if "f" in d:
            r, c = map(int, k.split(","))
            v = ws.cell(r + 1, c + 1).value
            d["v"] = "" if v is None else ser(v)
json.dump(m, open(out, "w"))
print("values filled", out)
