#!/usr/bin/env python3
"""Test 12/11/26 (Tim: "does our first basket model lean too heavy on bigs?"): guards vs bigs.

Walk-forward chain model probabilities (backtest_chain.run: no lookahead, actual starters and tip jumpers, games from
2025-12-01 plus 2026-27 to date). Target = the game's first POINTS incl FT (FanDuel rule). Games whose first points came
off the bench are kept (they are losses for every rule). Positions = ESPN box position of the starter (G / F / C; ESPN
lists some centers as F, so rule (e) also drops the tip jumper).

Rules, $1 per bet:
  (a) rank 1      the model's top player in the game
  (b) top G       the model's highest-rated guard in the game
  (c) top G/team  the highest-rated guard on each team (2 bets a game)
  (d) top non-C   the model's top player who is not listed C
  (e) top non-big the top player who is not listed C and is not his team's tip jumper

ROI at fair = bet at the model's own fair price 1/p (mean of hit/p, minus 1).
ROI at real FanDuel odds = only where out/top3_odds.csv has that player's price that night (tiny sample).
Take-at rule = bet only if the real price is fair x1.2 or longer.
Sim book = backtest_fix's synthetic book (past first-FG share x tip, 30% overround): a rough stand-in for a book that
prices on past first-basket rates, not a real price.
Significance: paired per game difference vs (a), mean / SE (|z| >= 2 about 5% level).

  python3 analysis/nba/backtest_guards.py      # prints tables, writes out/backtest_guards.json
"""
import csv, json, math, os, sys
from collections import defaultdict, Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import backtest_chain as bc  # noqa: E402

bc.KEEP_BENCH = True
RULES = ('a rank 1', 'b top G', 'c top G/team', 'd top non-C', 'e top non-big')


def pos_of(p):
    return 'G' if p in ('G', 'PG') else p


def real_odds():
    o = {}
    with open(os.path.join(HERE, 'out', 'top3_odds.csv')) as f:
        for r in csv.DictReader(f):
            o[(r['date'], r['player'])] = float(r['odds'])
    return o


def dec(am):
    return 1 + am / 100 if am > 0 else 1 + 100 / -am


def picks(r):
    g, pr = r['g'], r['probs']['chain']
    pos = {p[0]: pos_of(p[6]) for p in g['pl']}
    jump = {pid for pid, tm in g['tip']['j']}
    order = sorted(pr, key=pr.get, reverse=True)
    first = lambda f: next((p for p in order if f(p)), None)
    out = {'a rank 1': [order[0]],
           'b top G': [first(lambda p: pos[p] == 'G')],
           'c top G/team': [first(lambda p, t=t: pos[p] == 'G' and r['tmof'][p] == t) for t in (g['away'], g['home'])],
           'd top non-C': [first(lambda p: pos[p] != 'C')],
           'e top non-big': [first(lambda p: pos[p] != 'C' and p not in jump)]}
    return {k: [p for p in v if p] for k, v in out.items()}, pos


def stats(xs):
    n = len(xs)
    if n < 2:
        return (sum(xs) / n if n else 0), 0
    m = sum(xs) / n
    return m, math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1) / n)


def main():
    recs = bc.run({'chain': {}})
    odds = real_odds()
    seasons = {'2025-26': lambda d: d < '2026-07-01', '2026-27': lambda d: d >= '2026-07-01', 'both': lambda d: True}
    res = {}
    ctx = {}
    for sn, f in seasons.items():
        rs = [r for r in recs if f(r['d'])]
        per = {k: defaultdict(list) for k in RULES}   # per game: hit, fair-ROI return, sim-book return
        bets = {k: Counter() for k in RULES}
        real = {k: [] for k in RULES}
        posc, winc = Counter(), Counter()
        cal = defaultdict(lambda: [0, 0.0, 0])   # all starters by position: n, model chance, first points
        for r in rs:
            g, pr, win = r['g'], r['probs']['chain'], r['win']
            P, pos = picks(r)
            posc[pos[P['a rank 1'][0]]] += 1
            winc[pos.get(win, 'bench') if win in r['tmof'] else 'bench'] += 1
            for p, v in pr.items():
                for key in (pos[p], pos[p] + (' jumper' if p in {j for j, _ in g['tip']['j']} else ' other')):
                    c = cal[key]; c[0] += 1; c[1] += v; c[2] += p == win
            for k, ps in P.items():
                n = len(ps)
                hit = sum(p == win for p in ps)
                per[k]['hit'].append(hit / n)
                per[k]['fair'].append(sum((p == win) / pr[p] for p in ps) / n - 1)
                bk = r['book']
                per[k]['book'].append(sum((p == win) * (1 / bk[p]) for p in ps) / n - 1)
                per[k]['p'].append(sum(pr[p] for p in ps) / n)
                bets[k]['n'] += n; bets[k]['hit'] += hit
                for p in ps:
                    bets[k][pos[p]] += 1
                    am = odds.get((r['d'], g['nm'].get(p, '')))
                    if am is not None:
                        real[k].append((p == win, dec(am), pr[p]))
        out = {}
        for k in RULES:
            h, hse = stats(per[k]['hit'])
            fr, fse = stats(per[k]['fair'])
            br, bse = stats(per[k]['book'])
            d_h = stats([x - y for x, y in zip(per[k]['hit'], per['a rank 1']['hit'])])
            d_f = stats([x - y for x, y in zip(per[k]['fair'], per['a rank 1']['fair'])])
            d_b = stats([x - y for x, y in zip(per[k]['book'], per['a rank 1']['book'])])
            rl = real[k]
            take = [x for x in rl if x[1] >= 1.2 / x[2]]
            out[k] = dict(games=len(per[k]['hit']), bets=bets[k]['n'], hits=bets[k]['hit'], hit=h, hit_se=hse,
                          pred=sum(per[k]['p']) / len(per[k]['p']), roi_fair=fr, roi_fair_se=fse, roi_book=br,
                          roi_book_se=bse, d_hit=d_h, d_fair=d_f, d_book=d_b,
                          pos={x: bets[k][x] for x in ('G', 'F', 'C')},
                          real_n=len(rl), real_hits=sum(x[0] for x in rl),
                          real_roi=(sum(x[0] * x[1] for x in rl) / len(rl) - 1) if rl else None,
                          take_n=len(take), take_hits=sum(x[0] for x in take),
                          take_roi=(sum(x[0] * x[1] for x in take) / len(take) - 1) if take else None)
        res[sn] = out
        ctx[sn] = dict(games=len(rs), rank1_pos=dict(posc), first_scorer_pos=dict(winc),
                       calib={k: dict(n=v[0], model=v[1], actual=v[2],
                                      z=(v[2] - v[1]) / math.sqrt(max(1e-9, v[1] * (1 - v[1] / v[0]))))
                              for k, v in sorted(cal.items())})
    for sn in seasons:
        print(f"\n== {sn}: {ctx[sn]['games']} games; rank-1 pos {ctx[sn]['rank1_pos']}; first scorer {ctx[sn]['first_scorer_pos']}")
        print('calibration, all starters (model expected / actual first scorers, z):',
              '; '.join(f"{k} {v['model']:.0f}/{v['actual']} ({v['z']:+.1f})" for k, v in ctx[sn]['calib'].items()))
        print(f"{'rule':15} {'bets':>5} {'hits':>5} {'hit%':>6} {'pred':>6} {'dHit vs a':>14} {'ROI fair':>15} "
              f"{'dROI vs a':>15} {'sim book':>8} {'real n/h/ROI':>16} {'take n/h/ROI':>16}  picks G/F/C")
        for k in RULES:
            o = res[sn][k]
            dh, df = o['d_hit'], o['d_fair']
            rr = f"{o['real_n']}/{o['real_hits']}/{o['real_roi']:+.0%}" if o['real_n'] else '-'
            tk = f"{o['take_n']}/{o['take_hits']}/{o['take_roi']:+.0%}" if o['take_n'] else '-'
            print(f"{k:15} {o['bets']:5d} {o['hits']:5d} {o['hit']:6.1%} {o['pred']:6.1%} "
                  f"{dh[0]:+6.1%} ({dh[1]:.1%}) {o['roi_fair']:+6.1%} ({o['roi_fair_se']:.1%}) "
                  f"{df[0]:+6.1%} ({df[1]:.1%}) {o['roi_book']:+8.1%} {rr:>16} {tk:>16}  "
                  f"{o['pos']['G']}/{o['pos']['F']}/{o['pos']['C']}")
    json.dump({'ctx': ctx, 'res': res}, open(os.path.join(HERE, 'out', 'backtest_guards.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
