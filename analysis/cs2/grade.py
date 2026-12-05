"""Grade analysis/cs2/ledger.csv from data/maps.csv and print the running record.

Run fetch_data.py first (it pulls finished matches into data/). Fills actual + result for rows with no result,
using the player's first match on the pick date or the next day, maps 1+2. Push = void.
    python3 analysis/cs2/grade.py           # grade + report
    python3 analysis/cs2/grade.py --dry     # report only
"""
import csv, sys, datetime as dt
from collections import defaultdict
from pathlib import Path

D = Path(__file__).parent
LEDGER, MAPS = D / "ledger.csv", D / "data" / "maps.csv"


def grade(rows):
    maps = defaultdict(list)
    with open(MAPS) as f:
        for r in csv.DictReader(f):
            maps[r["player"].lower()].append(r)
    n = 0
    for row in rows:
        if row["result"]:
            continue
        d0 = dt.date.fromisoformat(row["date"])
        days = {d0.isoformat(), (d0 + dt.timedelta(days=1)).isoformat()}
        cand = sorted((r for r in maps[row["player"].lower()] if r["date"] in days), key=lambda r: (r["date"], r["match_id"]))
        if not cand:
            continue
        mid = cand[0]["match_id"]
        m12 = [r for r in cand if r["match_id"] == mid and r["map_no"] in ("1", "2")]
        if len(m12) < 2:
            continue
        key = "kills" if row["prop"] == "kills" else "headshots"
        act = sum(int(r[key]) for r in m12)
        line = float(row["line"])
        over = act > line
        row["actual"] = str(act)
        row["result"] = "void" if act == line else ("W" if over == (row["side"] == "Over") else "L")
        n += 1
    return n


def rec(rows):
    w = sum(r["result"] == "W" for r in rows)
    l = sum(r["result"] == "L" for r in rows)
    return f"{w}-{l}" + (f" ({w / (w + l):.0%})" if w + l else "")


def report(rows):
    g = [r for r in rows if r["result"] in ("W", "L")]
    model = [r for r in g if r["rank"] != "Tim"]
    print(f"All graded: {rec(g)} | model picks: {rec(model)} | Tim played: {rec([r for r in g if r['played_by_tim'] == 'Y'])}")
    print(f"Top-2 model picks: {rec([r for r in model if r['rank'] in ('1', '2')])}")
    for lab, f in (("prop", "prop"), ("side", "side"), ("tier", "tier")):
        groups = defaultdict(list)
        for r in model:
            groups[r[f]].append(r)
        print(f"By {lab}: " + "; ".join(f"{k} {rec(v)}" for k, v in sorted(groups.items())))
    p = [r for r in model if r["prob"]]
    if p:
        avg = sum(float(r["prob"]) for r in p) / len(p)
        hit = sum(r["result"] == "W" for r in p) / len(p)
        print(f"Calibration: avg prob {avg:.0%} vs hit rate {hit:.0%} (n={len(p)})")
    # streak of model picks, most recent first
    s = ""
    for r in reversed(model):
        s = s or r["result"]
        if r["result"] != s:
            break
    run = 0
    for r in reversed(model):
        if r["result"] != s:
            break
        run += 1
    print(f"Current model streak: {run} {s}" + ("  (slump: 3+ losses)" if s == "L" and run >= 3 else ""))
    print(f"Ungraded: {sum(1 for r in rows if not r['result'])}")


def main():
    with open(LEDGER) as f:
        rows = list(csv.DictReader(f))
        fields = list(rows[0].keys()) if rows else []
    if "--dry" not in sys.argv:
        n = grade(rows)
        if n:
            with open(LEDGER, "w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=fields)
                w.writeheader()
                w.writerows(rows)
        print(f"Graded {n} new rows.")
    report(rows)


if __name__ == "__main__":
    main()
