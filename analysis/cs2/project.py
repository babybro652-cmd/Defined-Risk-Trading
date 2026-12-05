#!/usr/bin/env python3
"""Project a CS2 player prop (maps 1+2) for Underdog Streaks.

  python3 analysis/cs2/project.py --match "FUT vs Spirit" --player magixx --prop kills --line 25.5
  python3 analysis/cs2/project.py --match "FUT vs Spirit" --player dem0n --prop hs --line 19.5 --odds 2.40 1.55

--odds: decimal odds for the two teams in --match order (overrides bo3.gg odds / ranks).
--p: the player's team win prob (overrides everything).
Refresh data first: python3 analysis/cs2/fetch_data.py --days 150
"""
import argparse, json, sys, urllib.request, urllib.parse
import model as M


ALIASES = {"navi": "natus vincere", "mouz": "mousesports", "faze": "faze clan", "liquid": "team liquid",
           "nip": "ninjas in pyjamas", "vp": "virtus.pro", "falcons": "falcons esports", "spirit": "spirit",
           "bb": "betboom team", "betboom": "betboom team", "fut": "fut", "mongolz": "the mongolz"}


def find_team(matches, name):
    n = name.lower().strip()
    names = {(m[f"team{s}"] or "").lower() for m in matches.values() for s in ("1", "2")}
    if n not in names and ALIASES.get(n) in names:
        n = ALIASES[n]
    best = None
    for m in sorted(matches.values(), key=lambda r: r["date"]):
        for side in ("1", "2"):
            t = (m[f"team{side}"] or "").lower()
            if t == n or (best is None and n in t):
                best = (m[f"team{side}_id"], m[f"team{side}"], m[f"team{side}_rank"])
            if t == n:
                best = (m[f"team{side}_id"], m[f"team{side}"], m[f"team{side}_rank"])
    return best  # latest rank wins (sorted by date)


def live_odds(ta, tb):
    """Pre-match odds from bo3.gg for an upcoming/live match between team ids ta and tb."""
    try:
        q = {"page[limit]": 20, "sort": "start_date", "filter[matches.status][in]": "upcoming,current",
             "filter[matches.team1_id][in]": f"{ta},{tb}", "filter[matches.discipline_id][eq]": 1}
        url = "https://api.bo3.gg/api/v1/matches?" + urllib.parse.urlencode(q)
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=20) as r:
            d = json.load(r)
        for m in d.get("results", []):
            if {str(m["team1_id"]), str(m["team2_id"])} == {str(ta), str(tb)}:
                bu = m.get("bet_updates") or {}
                o = {str((bu.get(k) or {}).get("team_id")): (bu.get(k) or {}).get("coeff") for k in ("team_1", "team_2")}
                p = M.odds_prob(o.get(str(ta)), o.get(str(tb)))
                if p is not None:
                    return p, m["slug"]
    except Exception:
        pass
    return None, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--match", required=True, help='"Team A vs Team B"')
    ap.add_argument("--player", required=True)
    ap.add_argument("--prop", choices=["kills", "hs"], default="kills")
    ap.add_argument("--line", type=float)
    ap.add_argument("--odds", nargs=2, type=float, help="decimal odds team A, team B")
    ap.add_argument("--p", type=float, help="player's team win prob")
    ap.add_argument("--before", help="use data before YYYY-MM-DD only (testing)")
    a = ap.parse_args()

    maps, matches = M.load()
    cal = M.Calib(maps, matches)
    hist = M.player_history(maps, a.player, a.before)
    if len(hist) < 5:
        sys.exit(f"Only {len(hist)} maps for {a.player}; not enough to project.")
    team_id = hist[-1]["team_id"]
    names = [s.strip() for s in a.match.lower().replace(" vs. ", " vs ").split(" vs ")]
    if len(names) != 2:
        sys.exit('--match must look like "Team A vs Team B"')
    ta, tb = find_team(matches, names[0]), find_team(matches, names[1])
    if not ta or not tb:
        sys.exit(f"Team not found in data: {names[0] if not ta else names[1]}")
    mine_is_a = str(ta[0]) == str(team_id)
    if not mine_is_a and str(tb[0]) != str(team_id):
        print(f"Note: {a.player}'s latest team in data is {hist[-1]['team']}; assuming he plays for {ta[1]}.")
        mine_is_a = True

    src = ""
    if a.p is not None:
        p, src = a.p, "given"
    elif a.odds:
        pa = M.odds_prob(*a.odds)
        p, src = (pa if mine_is_a else 1 - pa), "odds given"
    else:
        pa, slug = live_odds(ta[0], tb[0])
        if pa is not None:
            p, src = (pa if mine_is_a else 1 - pa), f"bo3.gg odds ({slug})"
        else:
            pa = M.elo_prob(cal.elo, ta[0], tb[0], ta[2], tb[2])
            p, src = (pa if mine_is_a else 1 - pa), f"Elo (bo3.gg ranks #{ta[2]} vs #{tb[2]})"

    kpr, hs, hk = M.rates(hist, cal)
    sims = M.simulate(kpr, hs, hk, p, cal, a.prop)
    s = M.summarize(sims, a.line)
    prop = "kills" if a.prop == "kills" else "headshots"
    last = hist[-10:]
    print(f"{hist[-1]['player']} ({hist[-1]['team']}) {prop}, maps 1+2, {ta[1]} vs {tb[1]}")
    print(f"  Team win prob {p:.0%} ({src}); maps in sample {len(hist)} (last {min(len(hist), M.N_KPR)} used)")
    print(f"  KPR adj {kpr:.3f} (league {cal.kpr:.3f}), HS% {hs:.0%}")
    print(f"  Last 10 maps {prop}: {[r['kills'] if a.prop == 'kills' else r['headshots'] for r in last]}")
    print(f"  Projection {s['mean']:.1f} (median {s['median']:.0f}, 80% range {s['p10']:.0f}-{s['p90']:.0f})")
    # Form flags (12/5): last-5 vs last-20 per-map average, slump vs the line's per-map pace.
    key = "kills" if a.prop == "kills" else "headshots"
    vals = [int(r[key]) for r in hist]
    a5 = sum(vals[-5:]) / max(len(vals[-5:]), 1)
    a20 = sum(vals[-20:]) / max(len(vals[-20:]), 1)
    form = "HOT" if a20 and a5 >= 1.15 * a20 else "COLD" if a20 and a5 <= 0.85 * a20 else "steady"
    msg = f"  Form: last-5 avg {a5:.1f}/map vs last-20 {a20:.1f} -> {form}"
    if a.line is not None:
        pace, streak = a.line / 2, 0
        for v in reversed(vals):
            if v < pace:
                streak += 1
            else:
                break
        msg += f"; under line pace ({pace:.2f}/map) {streak} straight maps" + (" -> SLUMP" if streak >= 3 else "")
    print(msg)
    if a.line is not None:
        po = s["p_over"]
        call = "HIGHER" if po >= M.EDGE else "LOWER" if 1 - po >= M.EDGE else "PASS (no edge)"
        print(f"  Line {a.line}: P(higher) {po:.0%}, P(lower) {1 - po:.0%} -> {call}")
    print(f"  Higher at {s['higher_at']} or below; Lower at {s['lower_at']} or above (needs {M.EDGE:.0%})")


if __name__ == "__main__":
    main()
