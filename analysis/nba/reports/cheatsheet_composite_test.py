#!/usr/bin/env python3
"""Backtest of the 'Composite Score' first basket method (Gemini, from the @NBAFirstBasket cheat sheets).

Composite = Team 1st Score rate x Player 1st Bsk % x positional matchup edge.
Tested against our model (out/top3_log.csv), the sheet's own 1st Bsk and 1st Gm columns,
and FanDuel prices where we logged them. Comparison only: never changes a pick.

Inputs
  out/cheatsheet/composite_test/tip.csv   hand-transcribed Tip-Off Cheat Sheets (tip %, team 1st score, C/F/G splits)
  out/cheatsheet/composite_test/fb.csv    hand-transcribed First Basket Cheat Sheets (Dec slates + 12/23)
  out/cheatsheet/fbsheet_log.csv          November First Basket sheets (positions = row order PG SG SF PF C)
  out/top3_log.csv                        our model's #1-#3 per game, first scorer (first points incl FT), FD price

Run: python3 analysis/nba/reports/cheatsheet_composite_test.py [--date 2026-12-23]
"""
import argparse, csv, math, os, random, re
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "out")
CT = os.path.join(OUT, "cheatsheet", "composite_test")
ABBR = {"WAS": "WSH", "NOP": "NO", "GSW": "GS", "SAS": "SA", "NYK": "NY", "UTA": "UTAH"}
POSG = {"PG": "G", "SG": "G", "SF": "F", "PF": "F", "C": "C"}


def team(t):
    return ABBR.get(t, t)


def game(g):
    a, h = [x.strip() for x in g.split("@")]
    return f"{team(a)} @ {team(h)}"


def norm(n):
    n = n.lower().replace(".", "").replace("'", "").replace("-", " ")
    n = re.sub(r"\b(jr|sr|ii|iii|iv)\b", "", n)
    return re.sub(r"[^a-z]", "", n)


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def load():
    tips = {}
    for r in csv.DictReader(open(os.path.join(CT, "tip.csv"))):
        tips[(r["date"], game(r["game"]), team(r["team"]))] = r
    fb = defaultdict(list)
    for r in csv.DictReader(open(os.path.join(CT, "fb.csv"))):
        fb[(r["date"], game(r["game"]))].append(dict(team=team(r["team"]), pos=r["pos"], player=r["player"],
                                                      bsk=f(r["bsk"]), gm=f(r["gm"]), shot=f(r["shot"])))
    seen = defaultdict(int)
    order = ["PG", "SG", "SF", "PF", "C"]
    for r in csv.DictReader(open(os.path.join(OUT, "cheatsheet", "fbsheet_log.csv"))):
        k = (r["date"], game(r["game"]))
        i = seen[(k, r["team"])]
        seen[(k, r["team"])] += 1
        fb[k].append(dict(team=team(r["team"]), pos=order[i % 5], player=r["player"], bsk=f(r["first_bsk_pct"]),
                          gm=f(r["first_gm_pct"]), shot=f(r["first_shot_pct"])))
    ours = defaultdict(list)
    for r in csv.DictReader(open(os.path.join(OUT, "top3_log.csv"))):
        ours[(r["date"], r["game"])].append(r)
    return tips, fb, ours


def log5(a, b):
    a, b = min(max(a, .05), .95), min(max(b, .05), .95)
    return a * (1 - b) / (a * (1 - b) + b * (1 - a))


def composite(players, tips, d, g, variant):
    """Return {player: score} for one game."""
    away, home = g.split(" @ ")
    ta, th = tips.get((d, g, away)), tips.get((d, g, home))
    if not ta or not th:
        return None
    t = {away: ta, home: th}
    opp = {away: home, home: away}
    tipn = {away: log5(float(ta["tip_win"]) / 100, float(th["tip_win"]) / 100)}
    tipn[home] = 1 - tipn[away]
    t1a, t1h = float(ta["team_1st"]), float(th["team_1st"])
    t1n = {away: t1a / (t1a + t1h), home: t1h / (t1a + t1h)}
    # league-average share allowed by position, from every tip sheet row (baseline for the "edge")
    out = {}
    for p in players:
        if p["bsk"] is None:
            continue
        tm = p["team"]
        pos = POSG[p["pos"]].lower()
        allowed = float(t[opp[tm]]["a" + pos]) / 100
        if variant == "raw":          # printed team 1st score x 1st Bsk x matchup
            team_rate = float(t[tm]["team_1st"]) / 100
        else:                         # 'adjusted for tip': average of normalized 1st score and log5 tip
            team_rate = (t1n[tm] + tipn[tm]) / 2
        edge = allowed / BASE[pos]
        if variant == "nomatch":
            edge = 1.0
        out[p["player"]] = team_rate * (p["bsk"] / 100) * edge
    return out


BASE = {}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default="2026-12-23", help="slate to print picks for (pending games)")
    a = ap.parse_args()
    tips, fb, ours = load()
    for pos in "cfg":
        vals = [float(r["a" + pos]) / 100 for r in tips.values()]
        BASE[pos] = sum(vals) / len(vals)

    games = []
    for (d, g), players in sorted(fb.items()):
        o = ours.get((d, g))
        if not o:
            continue
        scorer = o[0]["first_scorer"]
        if not scorer:
            continue
        comp = composite(players, tips, d, g, "adj")
        if comp is None:
            continue
        raw = composite(players, tips, d, g, "raw")
        nom = composite(players, tips, d, g, "nomatch")
        games.append(dict(d=d, g=g, players=players, scorer=scorer, ours=sorted(o, key=lambda r: int(r["rank"])),
                          comp=comp, raw=raw, nom=nom))

    def rank(scores, tieb=None):
        return sorted(scores, key=lambda n: (-scores[n], -(tieb or {}).get(n, 0)))

    methods = ["Composite (adj, Gemini)", "Composite (printed 1st score)", "Composite, no matchup term",
               "Sheet 1st Bsk alone", "Sheet 1st Gm alone", "Our model"]
    stats = {m: dict(h1=0, h2=0, p1=0.0, p2=0.0, n=0, hits1=[], hits2=[]) for m in methods}
    rows = []
    calib = defaultdict(lambda: [0, 0, 0.0])   # (method, bucket) -> n, hits, sum p
    fd_rows = []
    for G in games:
        sc = norm(G["scorer"])
        gm = {p["player"]: (p["gm"] or 0) for p in G["players"]}
        bsk = {p["player"]: (p["bsk"] or 0) for p in G["players"] if p["bsk"] is not None}
        picks = {}
        for m, scores in [("Composite (adj, Gemini)", G["comp"]), ("Composite (printed 1st score)", G["raw"]),
                          ("Composite, no matchup term", G["nom"])]:
            tot = sum(scores.values()) or 1
            r = rank(scores, gm)
            picks[m] = [(n, scores[n] / tot, scores[n]) for n in r[:2]]
            if m.startswith("Composite (adj"):
                for n in scores:
                    b = min(int(scores[n] / tot * 100) // 5 * 5, 40)
                    c = calib[("Composite normalized", b)]
                    c[0] += 1; c[1] += norm(n) == sc; c[2] += scores[n] / tot
                    b = min(int(scores[n] * 100) // 5 * 5, 40)
                    c = calib[("Composite raw (as Gemini prints)", b)]
                    c[0] += 1; c[1] += norm(n) == sc; c[2] += scores[n]
        r = rank(bsk, gm)
        picks["Sheet 1st Bsk alone"] = [(n, None, None) for n in r[:2]]
        r = rank(gm, bsk)
        tot = sum(gm.values()) or 1
        picks["Sheet 1st Gm alone"] = [(n, gm[n] / tot, gm[n] / 100) for n in r[:2]]
        for n in gm:
            b = min(int(gm[n]) // 5 * 5, 40)
            c = calib[("Sheet 1st Gm (printed)", b)]
            c[0] += 1; c[1] += norm(n) == sc; c[2] += gm[n] / 100
        o = G["ours"]
        picks["Our model"] = [(r["player"], float(r["p"]), float(r["p"])) for r in o[:2]]
        for r in o:
            b = min(int(float(r["p"]) * 100) // 5 * 5, 40)
            c = calib[("Our model (top 3 rows)", b)]
            c[0] += 1; c[1] += norm(r["player"]) == sc; c[2] += float(r["p"])
            if r["fd_odds"]:
                od = float(r["fd_odds"])
                fd_rows.append(dict(player=r["player"], rank=r["rank"], p=float(r["p"]), odds=od,
                                    hit=norm(r["player"]) == sc, game=(G["d"], G["g"])))
        for m in methods:
            s = stats[m]
            pk = picks[m]
            s["n"] += 1
            h1 = norm(pk[0][0]) == sc
            h2 = any(norm(x[0]) == sc for x in pk)
            s["h1"] += h1; s["h2"] += h2
            s["hits1"].append(h1); s["hits2"].append(h2)
            if pk[0][1] is not None:
                s["p1"] += pk[0][1]; s["p2"] += sum(x[1] for x in pk)
        rows.append((G, picks))

    n = len(games)
    lines = []
    P = lines.append
    P(f"Games graded: {n} ({len(set(G['d'] for G in games))} slates: "
      + ", ".join(sorted(set(G['d'][5:] for G in games))) + ")")
    P("")
    P("| Method | #1 hit | top 2 hit | #1 expected (normalized) | top 2 expected |")
    P("|---|---|---|---|---|")
    for m in methods:
        s = stats[m]
        e1 = f"{s['p1']/n:.1%}" if s["p1"] else "n/a"
        e2 = f"{s['p2']/n:.1%}" if s["p2"] else "n/a"
        P(f"| {m} | {s['h1']}/{n} ({s['h1']/n:.0%}) | {s['h2']}/{n} ({s['h2']/n:.0%}) | {e1} | {e2} |")
    P("")
    # paired bootstrap: composite vs ours, top 2
    random.seed(7)
    A, B = stats["Composite (adj, Gemini)"]["hits2"], stats["Our model"]["hits2"]
    A1, B1 = stats["Composite (adj, Gemini)"]["hits1"], stats["Our model"]["hits1"]
    diffs, diffs1 = [], []
    for _ in range(5000):
        idx = [random.randrange(n) for _ in range(n)]
        diffs.append(sum(A[i] - B[i] for i in idx) / n)
        diffs1.append(sum(A1[i] - B1[i] for i in idx) / n)
    diffs.sort(); diffs1.sort()
    P(f"Composite minus ours, top 2 hit rate: {(sum(A)-sum(B))/n:+.1%} (95% bootstrap {diffs[125]:+.1%} to {diffs[4875]:+.1%})")
    P(f"Composite minus ours, #1 hit rate: {(sum(A1)-sum(B1))/n:+.1%} (95% bootstrap {diffs1[125]:+.1%} to {diffs1[4875]:+.1%})")
    only_c = sum(1 for i in range(n) if A[i] and not B[i]); only_o = sum(1 for i in range(n) if B[i] and not A[i])
    P(f"Top 2 games only the composite hit: {only_c}; only ours hit: {only_o}")
    agree = sum(1 for G, pk in rows if norm(pk['Composite (adj, Gemini)'][0][0]) == norm(pk['Our model'][0][0]))
    P(f"Same #1 player as our model: {agree}/{n} games")
    ah = sum(1 for G, pk in rows if norm(pk['Composite (adj, Gemini)'][0][0]) == norm(pk['Our model'][0][0])
             and norm(pk['Our model'][0][0]) == norm(G['scorer']))
    oh = sum(1 for G, pk in rows if norm(pk['Composite (adj, Gemini)'][0][0]) != norm(pk['Our model'][0][0])
             and norm(pk['Our model'][0][0]) == norm(G['scorer']))
    ch = sum(1 for G, pk in rows if norm(pk['Composite (adj, Gemini)'][0][0]) != norm(pk['Our model'][0][0])
             and norm(pk['Composite (adj, Gemini)'][0][0]) == norm(G['scorer']))
    P(f"  when they agree, #1 hit {ah}/{agree}; when they differ, ours {oh}/{n-agree} vs composite {ch}/{n-agree}")
    # tiebreak test: re-rank OUR top 3 by the composite score (0 if the player is not on the sheet)
    tb1 = tb2 = 0
    for G, pk in rows:
        cn = {norm(k): v for k, v in G["comp"].items()}
        top3 = [r["player"] for r in G["ours"]]
        re3 = sorted(top3, key=lambda x: -cn.get(norm(x), 0))
        tb1 += norm(re3[0]) == norm(G["scorer"]); tb2 += any(norm(x) == norm(G["scorer"]) for x in re3[:2])
    P(f"Tiebreak test (our top 3 re-ordered by the composite): #1 {tb1}/{n}, top 2 {tb2}/{n} "
      f"(ours as ranked: #1 {sum(B1)}/{n}, top 2 {sum(B)}/{n})")
    lc = sum(math.log(max(G['comp'].get(next((k for k in G['comp'] if norm(k) == norm(G['scorer'])), ''), 0)
                          / (sum(G['comp'].values()) or 1), .01)) for G, _ in rows) / n
    P(f"Composite normalized: mean log of the scorer's chance {lc:.2f} (unlisted scorer floored at 1%)")
    P("")
    P("Calibration (predicted vs actual, every listed player / our top 3 rows):")
    P("")
    P("| Method | bucket | n | predicted | actual |")
    P("|---|---|---|---|---|")
    for m in ["Composite raw (as Gemini prints)", "Composite normalized", "Sheet 1st Gm (printed)", "Our model (top 3 rows)"]:
        for b in sorted(k[1] for k in calib if k[0] == m):
            c = calib[(m, b)]
            if c[0] < 5:
                continue
            lab = f"{b}-{b+5}%" if b < 40 else "40%+"
            P(f"| {m} | {lab} | {c[0]} | {c[2]/c[0]:.1%} | {c[1]/c[0]:.1%} |")
    P("")
    # FanDuel: prices exist only for our top 3 (logged since 12/13)
    if fd_rows:
        imp = sum(1 / (1 + (r['odds'] / 100 if r['odds'] > 0 else 100 / -r['odds'])) for r in fd_rows)
        hits = sum(r["hit"] for r in fd_rows)
        pnl = sum((r["odds"] / 100 if r["hit"] else -1) for r in fd_rows)
        P(f"FanDuel prices logged: {len(fd_rows)} of our top-3 rows ({len(set(r['game'] for r in fd_rows))} games). "
          f"Hits {hits}, FD implied {imp:.1f}, ours expected {sum(r['p'] for r in fd_rows):.1f}, $1 flat P&L {pnl:+.2f}.")
        cg = 0; ch = 0; cp = 0.0; cmiss = 0
        fdmap = {(r["game"], norm(r["player"])): r for r in fd_rows}
        for G, pk in rows:
            nm = norm(pk["Composite (adj, Gemini)"][0][0])
            r = fdmap.get(((G["d"], G["g"]), nm))
            if any(k[0] == (G["d"], G["g"]) for k in fdmap):
                if r:
                    cg += 1; ch += r["hit"]; cp += (r["odds"] / 100 if r["hit"] else -1)
                else:
                    cmiss += 1
        P(f"Composite #1 with a logged FD price: {cg} games, {ch} hits, $1 flat P&L {cp:+.2f} "
          f"({cmiss} priced games where the composite #1 was outside our top 3, so no price).")
    P("")
    P("Per game (composite top 2 | our top 2 | first points):")
    P("")
    for G, pk in rows:
        c = ", ".join(f"{x[0]} {x[1]:.0%}" for x in pk["Composite (adj, Gemini)"])
        o = ", ".join(f"{x[0]} {x[1]:.0%}" for x in pk["Our model"])
        sc = norm(G["scorer"])
        mk = lambda L: "Y" if any(norm(x[0]) == sc for x in L) else "-"
        P(f"- {G['d'][5:]} {G['g']}: C {c} [{mk(pk['Composite (adj, Gemini)'])}] | O {o} [{mk(pk['Our model'])}] | {G['scorer']}")
    print("\n".join(lines))

    # tonight
    print("\n## Pending slate", a.date)
    for (d, g), players in sorted(fb.items()):
        if d != a.date:
            continue
        comp = composite(players, tips, d, g, "adj")
        raw = composite(players, tips, d, g, "raw")
        if not comp:
            continue
        tot = sum(comp.values())
        r = sorted(comp, key=lambda k: -comp[k])[:2]
        print(f"{g}: " + ", ".join(f"{k} {comp[k]/tot:.1%} (raw {raw[k]:.1%})" for k in r))


if __name__ == "__main__":
    main()
