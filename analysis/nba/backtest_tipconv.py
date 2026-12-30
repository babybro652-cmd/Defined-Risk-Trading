#!/usr/bin/env python3
"""Model test 12/30/26 (tip-team overrate; Tim approved). The chain says the tip winner scores first about 68.7%; actual
62.2% (2026-27) and 65.7% (2025-26). Where does the excess come from, and does a fix help first basket?

Same walk-forward games as backtest_chain.py / backtest_firstshot.py (actual starters and jumpers, no lookahead, chain on
the calibrated tip). Tune on 2025-26, check on 2026-27.

Part 1, decomposition (tip winner's opening, model vs actual from the chain_data opening sequence):
  poss    tip winner has the first event of the game (shot, FT trip or turnover)
  to      first possession ends in a turnover
  trip    first event is an FT trip;  make  first FGA goes in;  oreb  offensive rebound after that miss
Part 2, fixes (all post-hoc on the default chain's own play(); chain_model.py untouched):
  poss p    tip winner gets the first possession with chance p (else the other team): mixes the two chain runs
  shrink s  P(team scores first | it had the ball first) pulled toward 50%: c' = .5 + s (c - .5); each team's players
            scaled to the new team total (who scores within a team unchanged)
  open x    first possession of each team: make rates x x (FGA and putbacks), later possessions as built

  python3 analysis/nba/backtest_tipconv.py     # tables, writes out/backtest_tipconv.json
"""
import json, math, os, sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import backtest_firstshot as fs  # noqa: E402  (patches backtest_chain / chain_model for the stash)
import backtest_chain as bc  # noqa: E402
import chain_model as cm  # noqa: E402
from build_nba_tab import tip_cal  # noqa: E402


class Clone:
    def __init__(self, T, x, tr=1, ob=1):
        self.P = [dict(p, fg=min(.95, p['fg'] * x), pm=min(.95, p['pm'] * x), tr=p['tr'] * tr) for p in T.P]
        self.q1, self.q2, self.q1b = T.q1, T.q2, T.q1b
        self.to, self.ob, self.cred, self.rho = T.to, T.ob * ob, T.cred, T.rho


def play_open(teams, first, x, c=cm.CH):
    """cm.play with each team's opening possession (fresh phase 0 / 1 and its resets) at make rates x x."""
    if x == 1:
        return cm.play(teams, first, c)
    open_t = [Clone(t, x) for t in teams]
    absorb = [[0.0] * len(t.P) for t in teams]
    fresh, resets = {(first, 0): 1.0}, {}
    for _ in range(c['steps']):
        nf, nr, tot = {}, {}, 0.0
        for kind, (ti, ph), m in [('f', k, v) for k, v in fresh.items()] + [('r', k, v) for k, v in resets.items()]:
            if m < 1e-12:
                continue
            tot += m
            T = open_t[ti] if ph in (0, 1) else teams[ti]
            q = (T.q1b if ph == 0 else T.q1) if kind == 'f' and ph in (0, 1) else T.q2
            reb = []
            out = cm._segment(T, q, m, absorb[ti], None, reb)
            rs, o2 = cm._rebounds(T, reb, absorb[ti])
            nr[(ti, ph)] = nr.get((ti, ph), 0) + rs
            out += o2
            nph = 1 if ph == 0 else 2
            nf[(1 - ti, nph)] = nf.get((1 - ti, nph), 0) + out
        fresh, resets = nf, nr
        if tot < 1e-9:
            break
    return absorb


def norm(a):
    s = sum(a[0]) + sum(a[1])
    return [[v / s for v in a[0]], [v / s for v in a[1]]]


def shrink(a, f, s):
    """a: chain run with team f first (normalized). Pull team f's total toward .5 by s."""
    cf = sum(a[f])
    cn = .5 + s * (cf - .5)
    k = [0, 0]; k[f] = cn / cf; k[1 - f] = (1 - cn) / (1 - cf)
    return [[v * k[t] for v in a[t]] for t in (0, 1)]


def lgt(p):
    return math.log(p / (1 - p))


def model_probs(teams, pt, fix, cache):
    kind, v = fix
    if kind == 'opn':   # v = (FT trip scale, OREB scale, tip slope b on the raw tip; b .5 = live calibration)
        tr, ob, b = v
        key = ('opn', tr, ob)
        if key not in cache:
            cl = [Clone(t, 1, tr, ob) for t in teams]
            cache[key] = (norm(cm.play(cl, 0)), norm(cm.play(cl, 1)), cl)
        a, bb, cl = cache[key]
        raw = 1 / (1 + math.exp(-lgt(pt) / 0.5))
        p2 = 1 / (1 + math.exp(-b * lgt(raw)))
        return a, bb, [[p2 * x_ + (1 - p2) * y for x_, y in zip(a[t], bb[t])] for t in (0, 1)], cl
    x = v if kind == 'open' else 1
    key = ('open', x)
    if key not in cache:
        cache[key] = (norm(play_open(teams, 0, x)), norm(play_open(teams, 1, x)))
    a, b = cache[key]
    if kind == 'poss':
        a, b = ([[v * a[t][i] + (1 - v) * b[t][i] for i in range(len(a[t]))] for t in (0, 1)],
                [[v * b[t][i] + (1 - v) * a[t][i] for i in range(len(a[t]))] for t in (0, 1)])
    if kind == 'shrink':
        a, b = shrink(a, 0, v), shrink(b, 1, v)
    return a, b, [[pt * x_ + (1 - pt) * y for x_, y in zip(a[t], b[t])] for t in (0, 1)], None


def decompose(recs):
    seqs = {}
    for s in ('2025-26', '2026-27'):
        for k, v in fs.bf.load('chain', s).items():
            seqs[k] = v.get('seq') or []
    out = {}
    for p0, lo, hi in (('2025-26', '0', '2026-07-01'), ('2026-27', '2026-07-01', '9')):
        M = defaultdict(float); A = defaultdict(float); N = defaultdict(int)
        for r, (teams, pt, _) in zip(recs, fs.STASH):
            if not (lo <= r['d'] < hi):
                continue
            g = r['g']; w = g['tip']['w']; f = 0 if w == g['away'] else 1
            seq = seqs.get(g['id'])
            if not seq:
                continue
            T = teams[f]
            q = T.q1b
            ptrip = sum(qi * x['tr'] for qi, x in zip(q, T.P))
            pmake = sum(qi * (1 - x['tr']) * x['fg'] for qi, x in zip(q, T.P)) / sum(qi * (1 - x['tr']) for qi, x in zip(q, T.P))
            e0 = next((e for e in seq if e[0] in ('S', 'F', 'T')), None)
            if not e0:
                continue
            N['poss'] += 1; M['poss'] += 1; A['poss'] += e0[1] == w
            if e0[1] != w:
                continue
            N['to'] += 1; M['to'] += T.to; A['to'] += e0[0] == 'T'
            if e0[0] == 'T':
                continue
            N['trip'] += 1; M['trip'] += ptrip; A['trip'] += e0[0] == 'F'
            if e0[0] == 'F':
                N['trip_score'] += 1; A['trip_score'] += bool(e0[4])
                M['trip_score'] += sum(qi * x['tr'] * x['trs'] for qi, x in zip(q, T.P)) / ptrip
                continue
            N['make'] += 1; M['make'] += pmake; A['make'] += bool(e0[4])
            if not e0[4]:
                i = seq.index(e0)
                nxt = next((e for e in seq[i + 1:] if e[0] in ('O', 'D')), None)
                if nxt:
                    N['oreb'] += 1; M['oreb'] += T.ob; A['oreb'] += nxt[0] == 'O'
        out[p0] = {k: dict(n=N[k], model=M[k] / N[k], actual=A[k] / N[k]) for k in N}
    return out


def fname(fix):
    if fix[0] == 'base':
        return 'chain'
    if fix[0] == 'opn':
        return 'opn {}/{}/b{}'.format(*fix[1])
    return f'{fix[0]} {fix[1]}'


def main():
    recs = bc.run({'chain': {'_stash': True}})
    dec = decompose(recs)
    print(f"games {len(recs)}")
    for p, d in dec.items():
        print(f"decomposition {p} (tip winner's opening):",
              '  '.join(f"{k} model {v['model']:.1%} actual {v['actual']:.1%} (n {v['n']}, SE "
                        f"{math.sqrt(v['actual'] * (1 - v['actual']) / v['n']):.1%})" for k, v in d.items()))
    fixes = [('base', 0)] + [('poss', v) for v in (0.97, 0.93, 0.9, 0.85)] + \
            [('shrink', v) for v in (0.9, 0.8, 0.7, 0.6)] + [('open', v) for v in (0.9, 0.8, 0.7)] + \
            [('opn', v) for v in ((1, 1, 0.75), (1, 1, 1.0), (0.5, 1, 0.5), (1, 0.8, 0.5), (0.5, 0.8, 0.5),
                                  (0.5, 0.8, 0.75), (0.5, 0.8, 1.0), (0.65, 0.85, 0.75))]
    caches = [dict() for _ in recs]
    cal = {}
    for fix in fixes:
        name = fname(fix)
        for p0, lo, hi in (('2025-26', '0', '2026-07-01'), ('2026-27', '2026-07-01', '9')):
            cal[(name, p0)] = [0.0, 0, 0, 0.0]   # model P(tip team first | won tip), actual, n, team-first LL
        for r, (teams, pt, _), cache in zip(recs, fs.STASH, caches):
            a, b, gp, cl = model_probs(teams, pt, fix, cache)
            r['probs'][name] = {x['pid']: v for t in (0, 1) for x, v in zip(teams[t].P, gp[t])}
            g = r['g']; f = 0 if g['tip']['w'] == g['away'] else 1
            p0 = '2025-26' if r['d'] < '2026-07-01' else '2026-27'
            cc = cal[(name, p0)]
            cc[0] += sum((a if f == 0 else b)[f]); cc[1] += g['fp'][1] == g['tip']['w']; cc[2] += 1
            pa = sum(gp[0]); ya = g['fp'][1] == g['away']
            cc[3] += -math.log(pa if ya else 1 - pa)
            if cl:
                tpr = {}
                for t in (0, 1):
                    tf = cm.team_first(cl[t])[0]
                    tpr.update({x['pid']: v / sum(tf) for x, v in zip(cl[t].P, tf)})
                r['team'][name] = tpr
            elif name != 'chain':
                r['team'][name] = r['team']['chain']
    prices = fs.load_prices()
    parts = {'2025-26': [r for r in recs if r['d'] < '2026-07-01'], '2026-27': [r for r in recs if r['d'] >= '2026-07-01']}
    out = {'decomposition': dec, 'variants': {}}
    print(f"{'fix':12}" + ''.join(f" | {p}: tipteam1st mod/act  teamLL  LL (d, SE)  #1 hit  playlist hit/n/exp  ROI#1 n"
                                  for p in parts))
    for fix in fixes:
        name = fname(fix)
        row = f'{name:12}'
        out['variants'][name] = {}
        for p, rs in parts.items():
            e = fs.evaluate(rs, name, prices)
            base = fs.evaluate(rs, 'chain', prices)
            d, s = fs.se_pair(e['llg'], base['llg']) if name != 'chain' else (0, 0)
            cc = cal[(name, p)]
            pl, rt = e['pl'], e['roi_top']
            row += (f" | {cc[0] / cc[2]:.1%}/{cc[1] / cc[2]:.1%} {cc[3] / cc[2]:.4f} {e['ll']:.4f} ({d:+.4f}, {s:.4f}) "
                    f"{e['top'][0] / e['top'][1]:5.1%} {pl[0]}/{pl[1]} {pl[0] / max(1, pl[1]):5.1%}/{pl[2] / max(1, pl[1]):5.1%} "
                    f"{rt[1] / max(1, rt[0]):+5.0%} {rt[0]}")
            tl = fs.team_eval(rs, name)
            tb = fs.team_eval(rs, 'chain')
            td, tse = fs.se_pair(tl[0], tb[0]) if name != 'chain' else (0, 0)
            row += f" tFB {td:+.4f} ({tse:.4f})"
            out['variants'][name][p] = dict(team_fb_d=td, team_fb_se=tse, team_fb_cal=tl[1], tipteam_model=cc[0] / cc[2], tipteam_actual=cc[1] / cc[2], n=cc[2],
                                            teamfirst_ll=cc[3] / cc[2], ll=e['ll'], d_ll=d, se=s, brier=e['br'],
                                            top=e['top'], playlist=pl, roi_top=rt, roi_playlist=e['roi_pl'])
        print(row)
    # binary team-scores-first calibration (away scores first, by model bucket) for base and best fixes
    for name in ('chain', 'shrink 0.7', 'poss 0.9', 'opn 1/1/b1.0', 'opn 0.5/0.8/b0.5', 'opn 0.5/0.8/b0.75',
                 'opn 0.5/0.8/b1.0'):
        for p, rs in parts.items():
            pts = sorted((sum(v for q, v in r['probs'][name].items() if r['tmof'][q] == r['g']['away']),
                          r['g']['fp'][1] == r['g']['away']) for r in rs)
            pts = [(max(v, 1 - v), y if v >= .5 else not y) for v, y in pts]   # favored side
            pts.sort()
            b = [pts[i * len(pts) // 4:(i + 1) * len(pts) // 4] for i in range(4)]
            print(f"scores-first calibration {name} {p} (favored side, quartiles pred/hit):",
                  ' '.join(f"{sum(v for v, _ in c) / len(c):.1%}/{sum(y for _, y in c) / len(c):.1%}" for c in b))
    json.dump(out, open(os.path.join(HERE, 'out', 'backtest_tipconv.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
