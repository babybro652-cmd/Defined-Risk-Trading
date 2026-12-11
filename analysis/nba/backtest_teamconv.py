#!/usr/bin/env python3
"""Test 12/10/26 (Tim approved): team-specific tip conversion instead of the flat league rate.

Today P(team scores first) = P(win tip) x lg + P(lose tip) x (1 - lg), lg = league rate that the tip winner scores the
first points (about 64-66%, walk-forward), for the 11/5 "current" first points model; the live chain model gets its
team totals from its own possession chain. This test replaces / adjusts the team totals with each team's OWN record
(our game data only, never cheat sheets):
  offW[T] = P(T scores first | T won the tip)       (offense converting the tip)
  allW[T] = P(opp scores first | T lost the tip)     (defense allowing the tip winner to convert) = 1 - offL[T]
each shrunk toward the league rate with k pseudo games; 2026-27 games count W_DEFAULT (3) x, plus all 2025-26 games
(same season weighting as the model; 2025-26 alone during 2025-26). Combined additive in logit (log5):
  logit c(W beats L) = logit lg + a x [(logit offW[W] - logit lg) + (logit allW[L] - logit lg)]
  P(A first) = ptip_A x c(A, B) + (1 - ptip_A) x (1 - c(B, A))
Applied two ways to each model: 'repl' = team total replaced by the new P(A first); 'adj' = team total shifted in logit by
(new - flat-league) (keeps the chain's own team-efficiency term). Player split inside each team unchanged.
Walk-forward, time-ordered: only games before each date feed the rates. Same games as backtest_chain.py.

  python3 analysis/nba/backtest_teamconv.py
"""
import math, os, sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import backtest_chain as bc  # noqa: E402
import backtest_fix as bf  # noqa: E402
from build_nba_tab import W_DEFAULT  # noqa: E402

lgt = lambda p: math.log(p / (1 - p))
sig = lambda x: 1 / (1 + math.exp(-x))


def team_history():
    """date -> snapshot function: rates from games strictly before that date."""
    games = []
    for s in ('2025-26', '2026-27'):
        games += [x for x in bf.load('games', s).values() if x['type'] == 2 and x.get('fp') and x.get('tip')]
    games.sort(key=lambda x: (x['date'], x['id']))
    return games


def build_snapshots(games, dates):
    """For each date in dates: per-season counts before that date. Returns {date: (cnt, lgcnt)}."""
    cnt = {s: defaultdict(lambda: [0, 0, 0, 0]) for s in ('2025-26', '2026-27')}   # wn, ws, ln, ls (ls = T scored first after losing)
    lg = {s: [0, 0] for s in cnt}
    snaps, i = {}, 0
    for d in sorted(dates):
        while i < len(games) and games[i]['date'] < d:
            g = games[i]; s = bf.season_of(g['date']); w = g['tip']['w']; fpt = g['fp'][1]
            lo = g['home'] if w == g['away'] else g['away']
            c = cnt[s][w]; c[0] += 1; c[1] += fpt == w
            c = cnt[s][lo]; c[2] += 1; c[3] += fpt == lo
            lg[s][0] += 1; lg[s][1] += fpt == w
            i += 1
        snaps[d] = ({s: {t: list(v) for t, v in cnt[s].items()} for s in cnt}, {s: list(v) for s, v in lg.items()})
    return snaps


def conv(snap, d, k, a=1.0):
    cnt, lgc = snap
    s = bf.season_of(d)
    wt = W_DEFAULT if s == '2026-27' else 1
    def tot(t):
        cur = cnt[s].get(t, [0, 0, 0, 0])
        prev = cnt['2025-26'].get(t, [0, 0, 0, 0]) if s == '2026-27' else [0, 0, 0, 0]
        return [wt * x + y for x, y in zip(cur, prev)]
    ln = wt * lgc[s][0] + (lgc['2025-26'][0] if s == '2026-27' else 0)
    lw = wt * lgc[s][1] + (lgc['2025-26'][1] if s == '2026-27' else 0)
    L = lw / ln

    def c(W, Lo):
        tw, tl = tot(W), tot(Lo)
        offw = (tw[1] + k * L) / (tw[0] + k)
        allw = (tl[2] - tl[3] + k * L) / (tl[2] + k)
        return sig(lgt(L) + a * ((lgt(offw) - lgt(L)) + (lgt(allw) - lgt(L))))
    return c, L


def apply(r, model, mode, cfun, L):
    g = r['g']; A, B = g['away'], g['home']; pt = r['pt']
    pr = r['probs'][model]
    new_a = pt * cfun(A, B) + (1 - pt) * (1 - cfun(B, A))
    flat_a = pt * L + (1 - pt) * (1 - L)
    ta = sum(v for p, v in pr.items() if r['tmof'][p] == A); tb = sum(v for p, v in pr.items() if r['tmof'][p] == B)
    cur_a = ta / (ta + tb)
    tgt = new_a if mode == 'repl' else sig(lgt(cur_a) + lgt(new_a) - lgt(flat_a))
    tot = ta + tb
    return {p: v * (tgt * tot / ta if r['tmof'][p] == A else (1 - tgt) * tot / tb) for p, v in pr.items()}


def metrics(recs, key):
    o = dict(n=0, ll=0.0, top=0, tll=0.0, tbr=0.0, jn=0, jp=0.0, ja=0, llg=[], cal=defaultdict(lambda: [0, 0.0, 0]))
    for r in recs:
        pr = r['v'][key]; w = r['win']; g = r['g']
        o['n'] += 1
        x = -math.log(pr[w] / sum(pr.values())); o['ll'] += x; o['llg'].append(x)
        o['top'] += max(pr, key=pr.get) == w
        A = g['away']; pa = sum(v for p, v in pr.items() if r['tmof'][p] == A) / sum(pr.values())
        ya = r['tmof'][w] == A
        o['tll'] -= math.log(pa if ya else 1 - pa); o['tbr'] += (pa - ya) ** 2
        fav = max(pa, 1 - pa); yf = ya if pa >= .5 else not ya
        b = min(int((fav - .5) / .05), 4)
        c = o['cal'][b]; c[0] += 1; c[1] += fav; c[2] += yf
        for pid, tm in g['tip']['j']:
            if pid in pr:
                o['jn'] += 1; o['jp'] += pr[pid] / sum(pr.values()); o['ja'] += pid == w
    o['ll'] /= o['n']; o['tll'] /= o['n']; o['tbr'] /= o['n']
    return o


def main():
    recs = bc.run({'chain': {}})
    games = team_history()
    snaps = build_snapshots(games, {r['d'] for r in recs})
    variants = {}
    for model in ('chain', 'current'):
        variants[(model, 'base', 0, 0)] = None
        for k in (10, 20, 40, 80):
            for mode in ('repl', 'adj'):
                for a in ((1.0, 0.5) if k == 20 else (1.0,)):
                    variants[(model, mode, k, a)] = (k, a)
        variants[(model, 'repl', 'flat', 0)] = 'flat'
    for r in recs:
        r['v'] = {}
        for key, spec in variants.items():
            model, mode = key[0], key[1]
            if spec is None:
                r['v'][key] = r['probs'][model]
            elif spec == 'flat':
                cf, L = conv(snaps[r['d']], r['d'], 1e9)
                r['v'][key] = apply(r, model, 'repl', cf, L)
            else:
                cf, L = conv(snaps[r['d']], r['d'], spec[0], spec[1])
                r['v'][key] = apply(r, model, mode, cf, L)
    parts = {'2025-26': [r for r in recs if r['d'] < '2026-07-01'], '2026-27': [r for r in recs if r['d'] >= '2026-07-01']}
    res = {(key, p): metrics(rs, key) for key in variants for p, rs in parts.items()}
    print('games', {p: len(v) for p, v in parts.items()})
    hdr = (f"{'variant':30} {'LL25':>7} {'dSE':>11} {'LL26':>7} {'dSE':>11} {'top25':>5} {'top26':>5} "
           f"{'teamLL25':>8} {'teamLL26':>8} {'jump25 e/a':>12} {'jump26 e/a':>12}")
    print(hdr)
    for key in variants:
        base = (key[0], 'base', 0, 0)
        row = f"{' '.join(map(str, key)):30}"
        for p in parts:
            o, b = res[(key, p)], res[(base, p)]
            dd = [x - y for x, y in zip(o['llg'], b['llg'])]
            m = sum(dd) / len(dd)
            se = math.sqrt(sum((x - m) ** 2 for x in dd) / (len(dd) - 1) / len(dd)) if any(dd) else 0
            row += f" {o['ll']:7.4f} {m:+.4f}({se:.4f})"
        row += f" {res[(key, '2025-26')]['top']:5d} {res[(key, '2026-27')]['top']:5d}"
        row += f" {res[(key, '2025-26')]['tll']:8.4f} {res[(key, '2026-27')]['tll']:8.4f}"
        for p in parts:
            o = res[(key, p)]
            row += f" {o['jp']:6.1f}/{o['ja']:<4d}"
        print(row)
    print('\nTeam-first calibration (favored team: n pred/hit by fav bucket 50-55,55-60,60-65,65-70,70+):')
    for key in variants:
        if key[1] == 'base' or key[2] in (20, 'flat'):
            for p in parts:
                c = res[(key, p)]['cal']
                print(f"{' '.join(map(str, key)):26} {p}: " +
                      '  '.join(f"{c[b][0]} {c[b][1] / c[b][0]:.1%}/{c[b][2] / c[b][0]:.1%}" for b in sorted(c)))
    return res


if __name__ == '__main__':
    main()
