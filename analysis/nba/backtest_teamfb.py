#!/usr/bin/env python3
"""Team first basket recheck 12/24/26 (scorecard RECHECK NOW: live 18% hit vs 26% expected).

Same walk-forward games as backtest_chain.py (no lookahead, actual starters and jumpers), KEEP_BENCH on so games whose
first points came off the bench stay in. Target = each team's own first points scorer (FT count, FanDuel rule; OP 'tp').

Variants of "P(player scores HIS TEAM's first points)", per team over its 5 starters:
  live      what the build logs today (team_share in fb_candidates.json): P(he scores the GAME's first points) /
            P(his team scores the game's first points), calibrated tip (b 0.5). Conditions on his team scoring first.
  live_raw  same on the raw tip
  tf        chain team_first(): the team's own first points chain, tip and opponent ignored (what backtest_tpshare scored)
  tf_tip    tip-aware team chain: ptip x team_first(jumper boost on the opening possession) + (1 - ptip) x team_first()
  X_sS      the same shrunk toward 1/5: (1 - S) x p + S / 5 (S picked on 2025-26, read on 2026-27)
  (bench check: team first points by a non-starter are 0.1-0.2% of team-games, so no bench term)

Scores: hit rate and expected for the team's #1 and #2 (what we log), calibration by bucket of those picks, log loss
over the 5 starters (bench scorer excluded from LL, counted as a miss in hit rates), paired SE vs live.
  python3 analysis/nba/backtest_teamfb.py          # writes out/backtest_teamfb.json
"""
import json, math, os, sys
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import backtest_chain as bc  # noqa: E402
import chain_model as cm  # noqa: E402

bc.KEEP_BENCH = True
SHRINK = (0.1, 0.2, 0.3, 0.4)
STASH = []
_gp = cm.game_probs


def logit(p): return math.log(p / (1 - p))
def inv(x): return 1 / (1 + math.exp(-x))


def game_probs(teams, ptip_a, c=cm.CH):
    STASH.append((teams, ptip_a))
    return _gp(teams, ptip_a, c)


cm.game_probs = game_probs


def tf_with(T, q1):
    keep = T.q1
    T.q1 = q1
    try:
        return cm.team_first(T)[0]
    finally:
        T.q1 = keep


def main():
    recs = bc.run({'chain': {}})
    assert len(STASH) == len(recs), (len(STASH), len(recs))
    bench_n = bench_k = 0   # running league bench share of team first points (past days only)
    rows = []
    day_buf = []
    last_d = None
    for r, (TT, pt) in zip(recs, STASH):
        if r['d'] != last_d:   # fold the previous day's teams into the bench rate
            for b in day_buf:
                bench_n += 1; bench_k += b
            day_buf, last_d = [], r['d']
        br = (bench_k + 1) / (bench_n + 20) if bench_n else 0.06
        ptc = inv(0.5 * logit(min(max(pt, 1e-6), 1 - 1e-6)))
        g = r['g']
        gl = {'live_raw': _gp(TT, pt), 'live': _gp(TT, ptc)}
        for t, tm in enumerate((g['away'], g['home'])):
            tgt = r['tp'].get(tm)
            if not tgt:
                continue
            pids = [x['pid'] for x in TT[t].P]
            on = tgt in pids
            day_buf.append(0 if on else 1)
            ptip = ptc if t == 0 else 1 - ptc
            v = {}
            for k in ('live', 'live_raw'):
                z = sum(gl[k][t]); v[k] = [x / z for x in gl[k][t]]
            tf = cm.team_first(TT[t])[0]; z = sum(tf); v['tf'] = [x / z for x in tf]
            a = tf_with(TT[t], TT[t].q1b); za = sum(a)
            v['tf_tip'] = [ptip * x / za + (1 - ptip) * y for x, y in zip(a, v['tf'])]
            for k in ('live', 'tf', 'tf_tip'):
                for sh in SHRINK:
                    v[f'{k}_s{sh}'] = [(1 - sh) * x + sh / 5 for x in v[k]]
            rows.append(dict(d=r['d'], tm=tm, tgt=tgt, on=on, pids=pids, v=v, ptip=ptip,
                             won_tip=(g['tip'].get('w') == tm) if isinstance(g.get('tip'), dict) else None,
                             first=(r['tmof'].get(r['win']) == tm)))
    parts = {'2025-26': [x for x in rows if x['d'] < '2026-07-01'], '2026-27': [x for x in rows if x['d'] >= '2026-07-01']}
    names = ['live', 'live_raw', 'tf', 'tf_tip'] + [f'{k}_s{sh}' for k in ('live', 'tf', 'tf_tip') for sh in SHRINK]
    out = {}
    for p, rs in parts.items():
        print(f"\n{p}: {len(rs)} team-games, team first points off the bench {sum(not x['on'] for x in rs)} "
              f"({sum(not x['on'] for x in rs) / len(rs):.1%})")
        print(f"{'variant':14} {'#1 hit':>7} {'#1 exp':>7} {'#2 hit':>7} {'#2 exp':>7} {'top2':>6} {'top2 exp':>8} {'LL':>7} {'dLL vs live (SE)':>18}")
        base = None
        out[p] = {}
        for k in names:
            h1 = e1 = h2 = e2 = 0; ll = []
            buck = defaultdict(lambda: [0, 0, 0.0])
            for x in rs:
                pr = x['v'][k]
                o = sorted(range(5), key=lambda i: -pr[i])
                for rank, i in ((1, o[0]), (2, o[1])):
                    hit = x['pids'][i] == x['tgt']
                    if rank == 1: h1 += hit; e1 += pr[i]
                    else: h2 += hit; e2 += pr[i]
                    bb = min(int(pr[i] * 20) * 5, 40)
                    q = buck[bb]; q[0] += 1; q[1] += hit; q[2] += pr[i]
                if x['on']:
                    ll.append(-math.log(max(pr[x['pids'].index(x['tgt'])], 1e-6)))
                else:
                    ll.append(None)
            n = len(rs)
            lv = [y for y in ll if y is not None]
            if k == 'live':
                base = ll
            d = [a - b for a, b in zip(ll, base) if a is not None]
            m = sum(d) / len(d); se = math.sqrt(sum((y - m) ** 2 for y in d) / (len(d) - 1) / len(d)) if len(d) > 1 else 0
            print(f"{k:14} {h1 / n:7.1%} {e1 / n:7.1%} {h2 / n:7.1%} {e2 / n:7.1%} {(h1 + h2) / n:6.1%} {(e1 + e2) / n:8.1%} "
                  f"{sum(lv) / len(lv):7.4f} {m:+.4f} ({se:.4f})")
            out[p][k] = dict(n=n, h1=h1, e1=e1, h2=h2, e2=e2, ll=sum(lv) / len(lv), dll=m, se=se,
                             buckets={str(b): v for b, v in sorted(buck.items())})
        for k in ('live', 'tf', 'tf_s0.2', 'live_s0.2'):
            print(f"  calibration {k} (#1 and #2 picks): " + '; '.join(
                f"{b}-{b + 5}%: {v[1]}/{v[0]} = {v[1] / v[0]:.0%} vs {v[2] / v[0]:.0%}" for b, v in
                sorted(((int(b), v) for b, v in out[p][k]['buckets'].items())) if v[0] >= 15))
        top2 = lambda pr: set(sorted(range(5), key=lambda i: -pr[i])[:2])
        ch = sum(top2(x['v']['live']) != top2(x['v']['tf']) for x in rs)
        c1 = sum(max(range(5), key=lambda i: -x['v']['live'][i] * -1) != max(range(5), key=lambda i: x['v']['tf'][i]) for x in rs)
        print(f"  top 2 set differs live vs tf: {ch} of {len(rs)} ({ch / len(rs):.0%}); #1 differs {c1} ({c1 / len(rs):.0%})")
        # situations: did the team score the game's first points / win the tip
        for k in ('live', 'tf', 'tf_s0.2'):
            for lab, f in (('team scored game first', lambda x: x['first']), ('team did not', lambda x: not x['first'])):
                sub = [x for x in rs if f(x)]
                h = e = 0
                for x in sub:
                    pr = x['v'][k]; o = sorted(range(5), key=lambda i: -pr[i])[:2]
                    h += sum(x['pids'][i] == x['tgt'] for i in o); e += sum(pr[i] for i in o)
                print(f"  {k:9} {lab:24} n={len(sub):5} top2 hit {h / len(sub):.1%} vs exp {e / len(sub):.1%}")
    json.dump(out, open(os.path.join(HERE, 'out', 'backtest_teamfb.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
