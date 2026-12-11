#!/usr/bin/env python3
"""Does late-season playoff motivation beat the closing line? (Tim, 12/10/26)

Data: nflverse games.csv (analysis/nfl/raw/games.csv; downloaded if missing) and,
for the resting-starters check, nflverse snap_counts_<year>.csv (2013+).

Status before each game in weeks 14+ (2012-2025), rebuilt walk-forward from final
scores of earlier games only (ties = half a win, no tiebreakers, so every rule is
conservative: a tie at the cutoff counts as still alive / not clinched):

  spots   = playoff spots per conference: 6 through 2019 (4 division + 2 WC),
            7 from 2020 (4 + 3).  wc = spots - 4.
  max     = current wins + games left (this game included).
  Clinched    division clinched (no division rival's max reaches my wins), or
              at most wc-1 other conference teams can reach my wins.
  Eliminated  some division rival already has more wins than my max, AND the
              conference teams already above my max, minus one per division
              they come from (each division sends only one winner), number at
              least wc.
  In the hunt not clinched or eliminated, and within 1 game (standard games
              back) of my division leader or of the last wild card spot
              (the wc-th best team that is not a division leader).
  Long shot   alive but more than 1 game back.

Measures vs the closing line, from the named team's side:
  ATS cover % (pushes dropped), SU win % vs no-vig moneyline implied %,
  points scored minus implied team total ((total + team spread)/2).
p-values: two-sided binomial vs 50%, and one-sided binomial P(X >= k | 52.4%).

Usage:
  python3 analysis/nfl/test_playoff_motivation.py [--snaps-dir DIR] [--no-snaps]
"""
import argparse
import csv
import math
import os
import urllib.request
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
GAMES = os.path.join(HERE, "raw", "games.csv")
GAMES_URL = "https://github.com/nflverse/nflverse-data/releases/download/schedules/games.csv"
SNAP_URL = "https://github.com/nflverse/nflverse-data/releases/download/snap_counts/snap_counts_{y}.csv"

DIV = {
    "AFC East": "BUF MIA NE NYJ", "AFC North": "BAL CIN CLE PIT",
    "AFC South": "HOU IND JAX TEN", "AFC West": "DEN KC LV OAK LAC SD",
    "NFC East": "DAL NYG PHI WAS", "NFC North": "CHI DET GB MIN",
    "NFC South": "ATL CAR NO TB", "NFC West": "ARI LA STL SEA SF",
}
TEAM_DIV = {t: d for d, ts in DIV.items() for t in ts.split()}
FIRST, LAST = 2012, 2025
LATE_WEEK = 14


# ---------- stats helpers ----------
def binom_two_sided(k, n, p=0.5):
    if n == 0:
        return float("nan")
    pk = [math.comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(n + 1)]
    obs = pk[k]
    return min(1.0, sum(x for x in pk if x <= obs * (1 + 1e-9)))


def binom_upper(k, n, p):
    """P(X >= k) for X ~ Bin(n, p)."""
    if n == 0:
        return float("nan")
    return sum(math.comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(k, n + 1))


def ml_prob(ml):
    ml = float(ml)
    return 100 / (ml + 100) if ml > 0 else -ml / (-ml + 100)


# ---------- load ----------
def load_games():
    if not os.path.exists(GAMES):
        os.makedirs(os.path.dirname(GAMES), exist_ok=True)
        urllib.request.urlretrieve(GAMES_URL, GAMES)
    rows = [r for r in csv.DictReader(open(GAMES)) if r["game_type"] == "REG"
            and FIRST <= int(r["season"]) <= LAST and r["home_score"] != ""]
    for r in rows:
        r["season"], r["week"] = int(r["season"]), int(r["week"])
        r["hs"], r["as"] = int(r["home_score"]), int(r["away_score"])
    return rows


def conf(t):
    return TEAM_DIV[t][:3]


# ---------- standings / status ----------
def season_status(games):
    """Return {(game_id, team): dict(status, wins, gb, games_left)} for weeks >= LATE_WEEK."""
    season = games[0]["season"]
    spots = 6 if season <= 2019 else 7
    wc = spots - 4
    n_games = 16 if season <= 2020 else 17
    teams = {g["home_team"] for g in games} | {g["away_team"] for g in games}
    out = {}
    for wk in sorted({g["week"] for g in games}):
        prior = [g for g in games if g["week"] < wk]
        W = defaultdict(float)
        GP = defaultdict(int)
        for g in prior:
            h, a = g["home_team"], g["away_team"]
            GP[h] += 1
            GP[a] += 1
            if g["hs"] > g["as"]:
                W[h] += 1
            elif g["hs"] < g["as"]:
                W[a] += 1
            else:
                W[h] += 0.5
                W[a] += 0.5
        if wk < LATE_WEEK:
            continue
        left = {t: n_games - GP[t] for t in teams}
        mx = {t: W[t] + left[t] for t in teams}
        L = {t: GP[t] - W[t] for t in teams}  # losses incl half ties
        gb = lambda a, b: ((W[a] - W[b]) + (L[b] - L[a])) / 2  # games b trails a
        leaders = {}
        for d in DIV:
            mem = [t for t in teams if TEAM_DIV[t] == d]
            leaders[d] = max(mem, key=lambda t: (W[t] - L[t], W[t]))
        status = {}
        for t in teams:
            c, d = conf(t), TEAM_DIV[t]
            others = [o for o in teams if conf(o) == c and o != t]
            rivals = [o for o in others if TEAM_DIV[o] == d]
            div_clinch = all(mx[o] < W[t] for o in rivals)
            can_reach = [o for o in others if mx[o] >= W[t]]
            if div_clinch or len(can_reach) <= wc - 1:
                st = "Clinched"
            else:
                cant_div = any(W[o] > mx[t] for o in rivals)
                above = [o for o in others if W[o] > mx[t]]
                non_winners = len(above) - len({TEAM_DIV[o] for o in above})
                if cant_div and non_winners >= wc:
                    st = "Eliminated"
                else:
                    gb_div = gb(leaders[d], t) if leaders[d] != t else 0
                    pool = sorted([o for o in others if o not in leaders.values()],
                                  key=lambda o: -(W[o] - L[o]))
                    last_wc = pool[wc - 1]
                    gb_wc = gb(last_wc, t)
                    st = "In the hunt" if min(gb_div, gb_wc) <= 1 else "Long shot"
            status[t] = st
        for g in games:
            if g["week"] != wk:
                continue
            for t in (g["home_team"], g["away_team"]):
                out[(g["game_id"], t)] = {"status": status[t], "left": left[t],
                                          "final_week": left[t] == 1}
    return out


def team_rows(games):
    """One row per team per late-season game with status and line results."""
    rows = []
    by_season = defaultdict(list)
    for g in games:
        by_season[g["season"]].append(g)
    for s, gs in sorted(by_season.items()):
        st = season_status(gs)
        for g in gs:
            if g["week"] < LATE_WEEK or g["spread_line"] == "" or g["total_line"] == "":
                continue
            spread = float(g["spread_line"])  # expected home margin
            total = float(g["total_line"])
            ph = pa = None
            if g["home_moneyline"] and g["away_moneyline"]:
                rh, ra = ml_prob(g["home_moneyline"]), ml_prob(g["away_moneyline"])
                ph, pa = rh / (rh + ra), ra / (rh + ra)
            for side in ("home", "away"):
                t = g[f"{side}_team"]
                o = g["away_team"] if side == "home" else g["home_team"]
                pts = g["hs"] if side == "home" else g["as"]
                opp = g["as"] if side == "home" else g["hs"]
                exp_margin = spread if side == "home" else -spread
                margin = pts - opp
                ats = margin - exp_margin
                rows.append({
                    "season": s, "week": g["week"], "game_id": g["game_id"],
                    "team": t, "opp": o,
                    "status": st[(g["game_id"], t)]["status"],
                    "opp_status": st[(g["game_id"], o)]["status"],
                    "final_week": st[(g["game_id"], t)]["final_week"],
                    "left": st[(g["game_id"], t)]["left"],
                    "cover": None if ats == 0 else ats > 0,
                    "ats_margin": ats,
                    "win": 1.0 if margin > 0 else (0.5 if margin == 0 else 0.0),
                    "imp_win": ph if side == "home" else pa,
                    "pts_vs_tt": pts - (total + exp_margin) / 2,
                    "opp_pts_vs_tt": opp - (total - exp_margin) / 2,
                })
    return rows


# ---------- summaries ----------
def summarize(rows):
    cov = [r["cover"] for r in rows if r["cover"] is not None]
    k, n = sum(cov), len(cov)
    w = [r for r in rows if r["imp_win"] is not None]
    pts = [r["pts_vs_tt"] for r in rows]
    opp = [r["opp_pts_vs_tt"] for r in rows]
    am = [r["ats_margin"] for r in rows]
    sd = lambda xs: (sum((x - sum(xs) / len(xs)) ** 2 for x in xs) / (len(xs) - 1)) ** 0.5 if len(xs) > 1 else 0
    return {
        "games": len(rows), "k": k, "n": n,
        "cover": k / n if n else float("nan"),
        "p50": binom_two_sided(k, n), "p524": binom_upper(k, n, 0.524),
        "pfade": binom_upper(n - k, n, 0.524),
        "win": sum(r["win"] for r in w) / len(w) if w else float("nan"),
        "imp": sum(r["imp_win"] for r in w) / len(w) if w else float("nan"),
        "pts": sum(pts) / len(pts) if pts else float("nan"),
        "pts_se": sd(pts) / len(pts) ** 0.5 if len(pts) > 1 else float("nan"),
        "opp": sum(opp) / len(opp) if opp else float("nan"),
        "am": sum(am) / len(am) if am else float("nan"),
        "am_se": sd(am) / len(am) ** 0.5 if len(am) > 1 else float("nan"),
    }


HDR = ("| Group | Games | ATS W-L | Cover % | p vs 50% | p beat 52.4% | Win % | Implied % "
       "| ATS margin | Pts vs team total | Opp pts vs total |\n"
       "|---|---|---|---|---|---|---|---|---|---|---|")


def line(label, rows):
    s = summarize(rows)
    if not rows:
        return f"| {label} | 0 | | | | | | | | | |"
    return (f"| {label} | {s['games']} | {s['k']}-{s['n'] - s['k']} | {s['cover']:.1%} | "
            f"{s['p50']:.2f} | {min(s['p524'], s['pfade']):.2f}{' (fade)' if s['pfade'] < s['p524'] else ''} | "
            f"{s['win']:.1%} | {s['imp']:.1%} | {s['am']:+.1f} (se {s['am_se']:.1f}) | "
            f"{s['pts']:+.2f} (se {s['pts_se']:.2f}) | {s['opp']:+.2f} |")


def groups(rows):
    early = lambda r: r["season"] <= 2018
    late = lambda r: r["season"] >= 2019
    H, E, C, LS = "In the hunt", "Eliminated", "Clinched", "Long shot"
    sel = lambda a, b=None: [r for r in rows if r["status"] == a and (b is None or r["opp_status"] == b)]
    out = []
    sections = [
        ("In the hunt vs Eliminated (hunt team's side)", sel(H, E)),
        ("In the hunt vs Clinched (hunt team's side)", sel(H, C)),
        ("In the hunt vs Clinched, final week only", [r for r in sel(H, C) if r["final_week"]]),
        ("In the hunt vs Clinched, before final week", [r for r in sel(H, C) if not r["final_week"]]),
        ("Eliminated vs anyone not eliminated (eliminated side)",
         [r for r in sel(E) if r["opp_status"] != E]),
        ("Eliminated vs anyone, final week only",
         [r for r in sel(E) if r["opp_status"] != E and r["final_week"]]),
        ("Clinched vs anyone not clinched, final week (clinched side)",
         [r for r in sel(C) if r["opp_status"] != C and r["final_week"]]),
        ("Long shot vs Eliminated (long shot side)", sel(LS, E)),
        ("All In the hunt teams vs non-hunt opponents", [r for r in sel(H) if r["opp_status"] != H]),
    ]
    for title, rs in sections:
        out.append((title, [("All 2012-2025", rs),
                            ("2012-2018", [r for r in rs if early(r)]),
                            ("2019-2025", [r for r in rs if late(r)])]))
    return out


# ---------- resting starters (snap counts) ----------
def snaps_check(rows, snaps_dir):
    """Final week: offense snap % of each team's top QB/RB/WR1/WR2/TE (season snaps
    before the final week) vs that player's own average earlier in the season.
    Only players who played 50%+ of snaps in the team's previous game count, so
    injured or benched starters do not show up as "rested"."""
    final = {(r["season"], r["team"]): r for r in rows if r["final_week"]}
    res = defaultdict(lambda: defaultdict(list))  # status -> pos -> [delta]
    qb_rest = defaultdict(lambda: [0, 0])
    qb_rest_rows = defaultdict(list)
    for y in range(2013, LAST + 1):
        path = os.path.join(snaps_dir, f"snap_counts_{y}.csv")
        if not os.path.exists(path):
            os.makedirs(snaps_dir, exist_ok=True)
            urllib.request.urlretrieve(SNAP_URL.format(y=y), path)
        tot = defaultdict(lambda: defaultdict(lambda: [0.0, 0.0, 0]))  # team->player->[snaps, pct sum, games]
        prev = defaultdict(lambda: defaultdict(lambda: (0, 0.0)))  # team->player->(week, pct) latest prior game
        last = defaultdict(dict)
        pos_of = {}
        final_week = {}
        for t in {k[1] for k in final if k[0] == y}:
            final_week[t] = int(final[(y, t)]["game_id"].split("_")[1])
        for s in csv.DictReader(open(path)):
            if s["game_type"] != "REG" or s["team"] not in final_week:
                continue
            wk, t, p = int(s["week"]), s["team"], s["pfr_player_id"]
            pct = float(s["offense_pct"] or 0)
            pos_of[p] = s["position"]
            if wk < final_week[t]:
                if pct > 0:
                    a = tot[t][p]
                    a[0] += float(s["offense_snaps"] or 0)
                    a[1] += pct
                    a[2] += 1
                if wk > prev[t][p][0]:
                    prev[t][p] = (wk, pct)
            elif wk == final_week[t]:
                last[t][p] = pct
        for t, players in tot.items():
            st = final[(y, t)]["status"]
            for pos, n in (("QB", 1), ("RB", 1), ("WR", 2), ("TE", 1)):
                ranked = sorted([p for p in players if pos_of.get(p) == pos],
                                key=lambda p: -players[p][0])[:n]
                for i, p in enumerate(ranked):
                    snaps, pct_sum, g = players[p]
                    team_prev = max(prev[t][q][0] for q in players)
                    if g < 6 or prev[t][p] != (team_prev, prev[t][p][1]) or prev[t][p][1] < 0.5:
                        continue
                    avg = pct_sum / g
                    now = last[t].get(p, 0.0)
                    key = pos + (str(i + 1) if n > 1 else "")
                    res[st][key].append(now - avg)
                    if pos == "QB":
                        qb_rest[st][1] += 1
                        if now < 0.5:
                            qb_rest[st][0] += 1
                            qb_rest_rows[st].append(final[(y, t)])
    return res, qb_rest, qb_rest_rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--snaps-dir", default=os.path.join(HERE, "raw", "snaps"))
    ap.add_argument("--no-snaps", action="store_true")
    a = ap.parse_args()
    rows = team_rows(load_games())
    from collections import Counter
    print("Team-games weeks 14+ by status:", dict(Counter(r["status"] for r in rows)))
    for title, parts in groups(rows):
        print(f"\n### {title}\n\n{HDR}")
        for label, rs in parts:
            print(line(label, rs))
    # by week relative to the end
    print("\n### In the hunt vs Eliminated by games left (hunt side)\n\n" + HDR)
    for left_lbl, f in (("3+ games left", lambda r: r["left"] >= 3),
                        ("2 games left", lambda r: r["left"] == 2),
                        ("final week", lambda r: r["left"] == 1)):
        print(line(left_lbl, [r for r in rows if r["status"] == "In the hunt"
                              and r["opp_status"] == "Eliminated" and f(r)]))
    if a.no_snaps:
        return
    res, qb, qbrows = snaps_check(rows, a.snaps_dir)
    print("\n### Final week: starter offense snap % vs his own season average (2013-2025)\n")
    print("| Team status | Teams (QB1 n) | QB1 | RB1 | WR1 | WR2 | TE1 | QB1 under 50% snaps |")
    print("|---|---|---|---|---|---|---|---|")
    for st in ("Clinched", "In the hunt", "Long shot", "Eliminated"):
        d = res[st]
        f = lambda k: f"{sum(d[k]) / len(d[k]):+.0%}" if d[k] else ""
        print(f"| {st} | {qb[st][1]} | {f('QB')} | {f('RB')} | {f('WR1')} | {f('WR2')} | {f('TE')} | "
              f"{qb[st][0]} ({qb[st][0] / max(qb[st][1], 1):.0%}) |")
    print("\n### Clinched teams in the final week: QB1 rested (<50%) vs played\n\n" + HDR)
    rested = {(r["season"], r["team"]) for r in qbrows["Clinched"]}
    cf = [r for r in rows if r["status"] == "Clinched" and r["final_week"]]
    print(line("QB1 rested", [r for r in cf if (r["season"], r["team"]) in rested]))
    print(line("QB1 played", [r for r in cf if (r["season"], r["team"]) not in rested and r["season"] >= 2013]))


if __name__ == "__main__":
    main()
