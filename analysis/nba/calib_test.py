#!/usr/bin/env python3
"""Calibration fix TEST for the chain first basket model (12/3/26). Test only: does not touch the live model.

Walk-forward chain probabilities from backtest_chain.run (live settings). Fit on 2025-26, test on 2026-27.
Variants (team totals kept, only the split inside each team changes):
  shrink-flat  p = w*p + (1-w)*team_total/5
  shrink-pos   p = w*p + (1-w)*team_total*share(position)   (position shares from 2025-26)
  shrink-rank  p = w*p + (1-w)*team_total*share(model rank)  (rank shares from 2025-26)
  power        p = p^a renormalized inside the team
Plays: proxy book from backtest_fix (overround 1.30); bet when book decimal >= take-at (fair x1.2), $1 flat.
  python3 analysis/nba/calib_test.py
"""
import math, os, sys
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import backtest_chain as bc  # noqa: E402
from build_nba_tab import POS  # noqa: E402


def teams(r):
    t = defaultdict(list)
    for p in r['probs']['chain']:
        t[r['tmof'][p]].append(p)
    return t


def transform(r, kind, x, SH):
    pr = r['probs']['chain']
    pos = {p[0]: p[6] for p in r['g']['pl']}
    out = {}
    for tm, ps in teams(r).items():
        tot = sum(pr[p] for p in ps)
        if kind == 'power':
            pw = {p: pr[p] ** x for p in ps}; z = sum(pw.values())
            out.update({p: tot * v / z for p, v in pw.items()})
            continue
        if kind == 'flat':
            base = {p: 1 / len(ps) for p in ps}
        elif kind == 'pos':
            b = {p: SH['pos'].get(pos.get(p), 0.2) for p in ps}; z = sum(b.values())
            base = {p: v / z for p, v in b.items()}
        else:
            rk = sorted(ps, key=pr.get, reverse=True)
            base = {p: SH['rank'][i] for i, p in enumerate(rk)}
        out.update({p: x * pr[p] + (1 - x) * tot * base[p] for p in ps})
    return out


def shares(recs):
    pc, rc = defaultdict(float), [0.0] * 5
    for r in recs:
        tgt = r['win']; tm = r['tmof'][tgt]; pr = r['probs']['chain']
        pos = {p[0]: p[6] for p in r['g']['pl']}
        pc[pos.get(tgt)] += 1
        rk = sorted(teams(r)[tm], key=pr.get, reverse=True)
        rc[rk.index(tgt)] += 1
    n = sum(rc)
    return {'pos': {k: v / n for k, v in pc.items() if k in POS}, 'rank': [v / n for v in rc]}


def metrics(recs, pk):
    o = dict(n=0, ll=0.0, br=0.0, top=0, exp=0.0, bets=0, bw=0, pnl=0.0, tk=[])
    pts = []
    for r in recs:
        pr, w = r[pk], r['win']
        o['n'] += 1
        o['ll'] += -math.log(max(pr[w] / sum(pr.values()), 1e-6))
        o['br'] += sum((v - (p == w)) ** 2 for p, v in pr.items())
        top = max(pr, key=pr.get); o['top'] += top == w; o['exp'] += pr[top]
        o['tk'].append(1.2 / pr[top])
        for p, v in pr.items():
            pts.append((v, p == w))
            if v / r['book'][p] >= 1.2:
                o['bets'] += 1; o['bw'] += p == w; o['pnl'] += (1 / r['book'][p] - 1) if p == w else -1
    pts.sort()
    o['dec'] = []
    for i in range(10):
        ch = pts[i * len(pts) // 10:(i + 1) * len(pts) // 10]
        o['dec'].append((sum(v for v, _ in ch) / len(ch), sum(h for _, h in ch) / len(ch)))
    o['ll'] /= o['n']; o['br'] /= o['n']
    o['tk'].sort(); o['tkmed'] = o['tk'][len(o['tk']) // 2]
    return o


def am(dec):
    return f"+{(dec - 1) * 100:.0f}" if dec >= 2 else f"{-100 / (dec - 1):.0f}"


def main():
    recs = bc.run({'chain': {}})
    tr = [r for r in recs if r['d'] < '2026-07-01']; te = [r for r in recs if r['d'] >= '2026-07-01']
    SH = shares(tr)
    grids = {'flat': [i / 20 for i in range(21)], 'pos': [i / 20 for i in range(21)],
             'rank': [i / 20 for i in range(21)], 'power': [0.5 + i / 20 for i in range(15)]}
    best = {}
    for kind, xs in grids.items():
        sc = []
        for x in xs:
            for r in tr:
                r['v'] = transform(r, kind, x, SH)
            sc.append((metrics(tr, 'v')['ll'], x))
        best[kind] = min(sc)[1]
    L = []
    L.append(f"Train 2025-26: {len(tr)} games. Test 2026-27: {len(te)} games "
             f"({sum(max(r['pt'], 1 - r['pt']) >= .7 for r in te)} with tip edge 70%+).")
    L.append(f"Fitted on 2025-26: shrink-flat w={best['flat']}, shrink-pos w={best['pos']}, shrink-rank w={best['rank']}, "
             f"power a={best['power']}.")
    L.append(f"Position shares (2025-26): " + ', '.join(f"{k} {v:.0%}" for k, v in sorted(SH['pos'].items())) +
             f". Rank shares (model #1..#5 in team): " + ', '.join(f"{v:.0%}" for v in SH['rank']))
    res = {}
    for nm, (kind, x) in [('current', ('power', 1.0))] + [(k, (k, best[k])) for k in grids]:
        for r in recs:
            r['v'] = transform(r, kind, x, SH)
        for part, rs in (('train 25-26', tr), ('test 26-27', te),
                         ('test 70%+', [r for r in te if max(r['pt'], 1 - r['pt']) >= .7])):
            res[(nm, part)] = metrics(rs, 'v')
        for r in recs:
            r[nm] = r['v']
    L.append('\n| Version | Set | Games | Log loss | Brier | #1 hit | #1 predicted | Plays | Plays W | P&L $1 flat | Median #1 take-at |')
    L.append('|---|---|---|---|---|---|---|---|---|---|---|')
    for (nm, part), o in res.items():
        L.append(f"| {nm} | {part} | {o['n']} | {o['ll']:.4f} | {o['br']:.4f} | {o['top']} ({o['top'] / o['n']:.1%}) | "
                 f"{o['exp']:.1f} ({o['exp'] / o['n']:.1%}) | {o['bets']} | {o['bw']} | {o['pnl']:+.1f} | {am(o['tkmed'])} |")
    # paired SE of log loss difference on test
    for nm in grids:
        dd = []
        for r in te:
            w = r['win']
            dd.append(-math.log(r[nm][w] / sum(r[nm].values())) + math.log(r['current'][w] / sum(r['current'].values())))
        m = sum(dd) / len(dd); se = math.sqrt(sum((x - m) ** 2 for x in dd) / (len(dd) - 1) / len(dd))
        L.append(f"\nTest log loss change {nm}: {m:+.4f} (SE {se:.4f})" if nm == 'flat' else
                 f"Test log loss change {nm}: {m:+.4f} (SE {se:.4f})")
    L.append('\nCalibration by decile, test 2026-27 (predicted / actual):')
    for nm in ['current'] + list(grids):
        L.append(f"- {nm}: " + ' '.join(f"{x:.1%}/{h:.1%}" for x, h in res[(nm, 'test 26-27')]['dec']))
    print('\n'.join(L))
    return L, res, best


if __name__ == '__main__':
    main()
