"""xlsx (formulas) + recalculated xlsx (values) -> model JSON for the ExcelScript mock."""
import sys, json, datetime, openpyxl
from openpyxl.worksheet.formula import ArrayFormula
src, calc, out = sys.argv[1:4]
wf = openpyxl.load_workbook(src)
wv = openpyxl.load_workbook(calc, data_only=True)
def ser(v):
    if isinstance(v, datetime.datetime):
        return (v - datetime.datetime(1899, 12, 30)).total_seconds() / 86400
    if isinstance(v, datetime.date):
        return (v - datetime.date(1899, 12, 30)).days
    if isinstance(v, datetime.time):
        return (v.hour * 3600 + v.minute * 60 + v.second) / 86400
    return v
m = {"sheets": [], "tables": [], "names": {}}
for ws in wf:
    cells = {}
    vs = wv[ws.title]
    for row in ws.iter_rows():
        for c in row:
            if c.value is None:
                continue
            d = {}
            if isinstance(c.value, ArrayFormula):
                d["f"] = c.value.text; d["arr"] = True
            elif isinstance(c.value, str) and c.value.startswith("="):
                d["f"] = c.value
            else:
                d["v"] = ser(c.value)
            if "f" in d:
                cv = vs.cell(c.row, c.column).value
                d["v"] = "" if cv is None else ser(cv)
            cells[f"{c.row-1},{c.column-1}"] = d
    cfs = []
    for cfr in ws.conditional_formatting:
        for rule in cfr.rules:
            f = rule.formula[0] if rule.formula else ""
            cfs.append((rule.priority, str(cfr.sqref), "=" + f if f else "", rule.type))
    cfs.sort()
    m["sheets"].append({"name": ws.title, "cells": cells, "cfs": [[a, f, t] for _, a, f, t in cfs]})
    for t in ws.tables.values():
        m["tables"].append({"name": t.name, "sheet": ws.title, "ref": t.ref})
for n, dn in wf.defined_names.items():
    m["names"][n] = "=" + dn.attr_text
json.dump(m, open(out, "w"))
print("sheets", len(m["sheets"]), "tables", [t["name"] for t in m["tables"]])
