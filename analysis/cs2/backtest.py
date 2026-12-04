#!/usr/bin/env python3
"""Walk-forward backtest of the CS2 maps 1+2 model vs a naive line.

Naive line = player's last-10-map average x2, set at the nearest .5 (a stand-in for a book line;
real Underdog lines are sharper). For every Bo3 with maps 1 and 2 played, after --warmup days,
each player with 10+ prior maps gets a projection from data before that match only.
A pick = side with P >= EDGE. Reports hit rate, plus model vs naive error.

  python3 analysis/cs2/backtest.py [--warmup 45] [--edge 0.58]
"""
import argparse, csv, os
from collections import defaultdict
from datetime import date, timedelta
import numpy as np
import model as M


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--warmup", type=int, default=45)
    ap.add_argument("--edge", type=float, default=M.EDGE)
    a = ap.parse_args()
    maps, matches = M.load()
    cal = M.Calib(maps, matches)
    start = (date.fromisoformat(maps[0]["date"]) + timedelta(days=a.warmup)).isoformat()
    by_player = defaultdict(list)
    for r in maps:
        by_player[r["player_id"]].append(r)
    # player-match: maps 1 and 2
    pm = defaultdict(dict)
    for r in maps:
        m = matches.get(r["match_id"])
        if m and m["bo"] == "3" and r["map_no"] in (1, 2) and r["date"] >= start:
            pm[(r["match_id"], r["player_id"])][r["map_no"]] = r
    rows = []
    for (mid, pid), d in pm.items():
        if 1 not in d or 2 not in d:
            continue
        hist = [r for r in by_player[pid] if r["date"] < d[1]["date"]]
        if len(hist) < 10:
            continue
        p = d[1].get("_p", 0.5)
        kpr, hs, hk = M.rates(hist, cal)
        for prop, key in (("kills", "kills"), ("hs", "headshots")):
            if d[1][key] is None or d[2][key] is None:
                continue
            actual = d[1][key] + d[2][key]
            avg = np.mean([r[key] for r in hist[-10:]]) * 2
            line = np.floor(avg) + 0.5
            sims = M.simulate(kpr, hs, hk, p, cal, prop, n=3000, seed=len(rows))
            po = float((sims > line).mean())
            rows.append({"prop": prop, "date": d[1]["date"], "player": d[1]["player"], "p_team": round(p, 3),
                         "line": line, "proj": round(float(sims.mean()), 2), "naive": round(avg, 2),
                         "p_over": round(po, 3), "actual": actual})
    out = os.path.join(M.DATA, "backtest.csv")
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"Backtest from {start}, {len(rows)} player-props. Saved {out}")
    for prop in ("kills", "hs"):
        R = [r for r in rows if r["prop"] == prop]
        if not R:
            continue
        mae_m = np.mean([abs(r["proj"] - r["actual"]) for r in R])
        mae_n = np.mean([abs(r["naive"] - r["actual"]) for r in R])
        print(f"\n{prop}: n={len(R)}  MAE model {mae_m:.2f} vs naive {mae_n:.2f}  "
              f"(over rate vs naive line {np.mean([r['actual'] > r['line'] for r in R]):.0%})")
        for edge in (0.55, a.edge, 0.62, 0.65):
            picks = [(r, r["p_over"] >= edge) for r in R if r["p_over"] >= edge or 1 - r["p_over"] >= edge]
            if not picks:
                continue
            hits = [(r["actual"] > r["line"]) == hi for r, hi in picks]
            nh = sum(1 for _, hi in picks if hi)
            print(f"  edge {edge:.2f}: {len(picks)} picks ({nh} higher / {len(picks) - nh} lower), hit {np.mean(hits):.1%}")
        # calibration
        bins = [(0, .35), (.35, .45), (.45, .55), (.55, .65), (.65, 1.01)]
        cal_s = []
        for lo, hi in bins:
            B = [r for r in R if lo <= r["p_over"] < hi]
            if B:
                cal_s.append(f"{lo:.2f}-{hi:.2f}: pred {np.mean([r['p_over'] for r in B]):.0%} "
                             f"real {np.mean([r['actual'] > r['line'] for r in B]):.0%} (n {len(B)})")
        print("  calibration: " + "; ".join(cal_s))
    print(f"\nFit: league KPR {cal.kpr:.3f}, HS% {cal.hs:.0%}, KPR slope on win prob {cal.slope:.2f}, NB r {cal.nb_r:.1f}")


if __name__ == "__main__":
    main()
