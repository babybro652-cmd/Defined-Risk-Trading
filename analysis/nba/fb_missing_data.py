#!/usr/bin/env python3
"""Missing-data test (Tim 12/27/26: "There has got to be some data we are missing. I have hit 2 fb tailing someone
else"). Report only: no model change. Write-up: analysis/nba/fb-missing-data-2026-12-27.md.

Walk-forward, no lookahead, actual fives and jumpers (backtest_chain.run), target = game first POINTS incl FT.
Fit on 2025-26 (from 12/1/25), read 2026-27 out of sample. Variants vs the live chain:
  ksh1 N     chain with first-shot share shrunk less (k_sh1 = k_f3 = N, live 50): leans harder on who took the
             team's first shot (the cheat sheet "1st Shot %").
  mk w k     x (his make rate on the team's first shot, shrunk k tries to league) / league, ^w (cheat sheet "1st Bsk"
             given he shot first).
  rec w      x (his first-shot share in his last 10 starts, shrunk to his season share with 5) / season share, ^w.
  opp w k    x (opponent's team-first-points allowed share to his position G/F/C, shrunk k games to league) / league,
             ^w (cheat sheet "FB by position allowed").
  chg        subset: team-games where a starter from the team's previous game is missing (lineup change). Calibration
             of the chain there (does it miss who inherits the first shots?).
Post-hoc multipliers keep each team's total chance (the chain's team-first number) and reshare inside the team.

  python3 analysis/nba/fb_missing_data.py      # prints tables, writes out/fb_missing_data.json
"""
import collections, json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import backtest_chain as bc  # noqa: E402
import backtest_fix as bf  # noqa: E402

VAR = {'chain': {}, 'ksh1 10': dict(k_sh1=10, k_f3=10), 'ksh1 20': dict(k_sh1=20, k_f3=20)}


def history():
    """Walk-forward per-game feature snapshots: feats[gid] = {pid: dict}, opp[gid][tm] = allowed shares."""
    games = []
    for s in ('2024-25', '2025-26', '2026-27'):
        games += [x for x in bf.load('games', s).values() if isinstance(x, dict) and x.get('type') in (2, '2')]
    OP = {}
    for s in ('2024-25', '2025-26', '2026-27'):
        OP.update(bf.load('opening', s))
    games.sort(key=lambda x: (x['date'], x['id']))
    took = collections.defaultdict(list)      # pid -> list of (took first shot, made it) per start
    allow = collections.defaultdict(lambda: collections.Counter())   # team -> pos of opp team-first-points scorer
    lg = collections.Counter()
    last5 = {}                                # team -> set of starters last game
    out = {}
    by_date = collections.defaultdict(list)
    for g in games:
        by_date[g['date']].append(g)
    for d in sorted(by_date):
        for g in by_date[d]:
            pos = {p[0]: p[6] for p in g['pl']}
            st = {tm: {p[0] for p in g['pl'] if p[1] == tm and p[2]} for tm in (g['away'], g['home'])}
            f = {}
            for tm in st:
                for pid in st[tm]:
                    h = took[pid]
                    f[pid] = dict(n=len(h), t=sum(a for a, b in h), m=sum(b for a, b in h),
                                  n10=len(h[-10:]), t10=sum(a for a, b in h[-10:]), pos=pos.get(pid))
            out[g['id']] = dict(f=f, allow={tm: dict(allow[tm]) for tm in st}, lg=dict(lg),
                                chg={tm: bool(last5.get(tm)) and len(last5[tm] - st[tm]) > 0 for tm in st},
                                miss={tm: sorted(last5.get(tm, set()) - st[tm]) for tm in st})
        for g in by_date[d]:   # update after the day
            pos = {p[0]: p[6] for p in g['pl']}
            for tm in (g['away'], g['home']):
                stt = [p[0] for p in g['pl'] if p[1] == tm and p[2]]
                ts = (g.get('ts') or {}).get(tm)
                tsm = bool((g.get('tsm') or {}).get(tm))
                for pid in stt:
                    took[pid].append((pid == ts, pid == ts and tsm))
                last5[tm] = set(stt)
            tp = OP.get(g['id'], {}).get('tp', {})
            for tm, opp in ((g['away'], g['home']), (g['home'], g['away'])):
                ps = pos.get(tp.get(opp))
                if ps in ('G', 'F', 'C'):
                    allow[tm][ps] += 1; allow[tm]['n'] += 1; lg[ps] += 1; lg['n'] += 1
    return out


def lgmake(H):
    t = m = 0
    for x in H.values():
        for v in x['f'].values():
            t += v['t']; m += v['m']
    return m / max(t, 1)


def adjust(r, H, kind, w, k, LM):
    pr = r['probs']['chain']
    h = H.get(r['g']['id'])
    if not h:
        return pr
    mult = {}
    for pid in pr:
        v = h['f'].get(pid)
        tm = r['tmof'][pid]
        opp = r['g']['home'] if tm == r['g']['away'] else r['g']['away']
        x = 1.0
        if v and kind == 'mk':
            x = ((v['m'] + k * LM) / (v['t'] + k)) / LM
        elif v and kind == 'rec':
            seas = (v['t'] + 5 * 0.2) / (v['n'] + 5)
            x = ((v['t10'] + 5 * seas) / (v['n10'] + 5)) / seas
        elif v and kind == 'opp' and v['pos'] in ('G', 'F', 'C') and h['lg'].get('n'):
            L = h['lg'][v['pos']] / h['lg']['n']
            a = h['allow'][opp]
            x = ((a.get(v['pos'], 0) + k * L) / (a.get('n', 0) + k)) / L
        mult[pid] = x ** w
    new = {}
    for tm in (r['g']['away'], r['g']['home']):
        ps = [p for p in pr if r['tmof'][p] == tm]
        tot = sum(pr[p] for p in ps)
        z = sum(pr[p] * mult[p] for p in ps)
        new.update({p: pr[p] * mult[p] / z * tot for p in ps})
    return new


def scores(recs, key):
    ll, top1, top2 = [], 0, 0
    for r in recs:
        pr = r['probs'][key]
        ll.append(-math.log(max(pr.get(r['win'], 1e-6), 1e-6)))
        o = sorted(pr, key=pr.get, reverse=True)
        top1 += r['win'] == o[0]; top2 += r['win'] in o[:2]
    return ll, top1, top2


def main():
    H = history()
    recs = bc.run(VAR)
    LM = lgmake(H)
    grid = [('mk', w, k) for w in (0.5, 1.0) for k in (5, 15)] + [('rec', w, 0) for w in (0.25, 0.5, 1.0)] + \
           [('opp', w, k) for w in (0.5, 1.0) for k in (10, 30)]
    for r in recs:
        for kind, w, k in grid:
            r['probs'][f'{kind} w{w} k{k}' if kind != 'rec' else f'rec w{w}'] = adjust(r, H, kind, w, k, LM)
    parts = {'2025-26': [r for r in recs if r['d'] < '2026-07-01'], '2026-27': [r for r in recs if r['d'] >= '2026-07-01']}
    keys = list(recs[0]['probs'])
    base = {p: scores(rs, 'chain') for p, rs in parts.items()}
    res = {}
    print(f"league first-shot make rate {LM:.3f}; games {', '.join(f'{p} {len(v)}' for p, v in parts.items())}")
    print(f"{'variant':16} {'dLL 25-26':>10} {'SE':>6} {'dLL 26-27':>10} {'SE':>6} {'#1 25/26':>10} {'top2 25/26':>11}")
    for kk in keys:
        row = {}
        for p, rs in parts.items():
            ll, t1, t2 = scores(rs, kk)
            dd = [a - b for a, b in zip(ll, base[p][0])]
            m = sum(dd) / len(dd)
            se = math.sqrt(sum((x - m) ** 2 for x in dd) / (len(dd) - 1) / len(dd)) if any(dd) else 0
            row[p] = dict(ll=sum(ll) / len(ll), d=m, se=se, top1=t1, top2=t2, n=len(rs))
        res[kk] = row
        a, b = row['2025-26'], row['2026-27']
        print(f"{kk:16} {a['d']:+10.4f} {a['se']:6.4f} {b['d']:+10.4f} {b['se']:6.4f} {a['top1']:4}/{b['top1']:<4} "
              f"{a['top2']:5}/{b['top2']:<5}  LL {a['ll']:.4f} / {b['ll']:.4f}")
    # lineup-change subset: team-games where a previous-game starter is missing
    chg = {'chg': [0, 0.0, 0], 'same': [0, 0.0, 0]}   # n team-games, sum pred of team #1, hits of team #1
    ben = [0, 0.0, 0]
    for r in parts['2026-27'] + parts['2025-26']:
        h = H.get(r['g']['id'])
        if not h:
            continue
        tpr = r['team']['chain']
        for tm in (r['g']['away'], r['g']['home']):
            tgt = r['tp'].get(tm)
            ps = sorted((p for p in tpr if r['tmof'][p] == tm), key=tpr.get, reverse=True)
            if not tgt or not ps:
                continue
            c = chg['chg' if h['chg'][tm] else 'same']
            c[0] += 1; c[1] += tpr[ps[0]]; c[2] += tgt == ps[0]
            if h['chg'][tm]:   # all starters' team-first chance vs hit, on changed lineups
                for p in ps:
                    ben[0] += 1; ben[1] += tpr[p]; ben[2] += tgt == p
    print('lineup change (team-first #1): ' + '; '.join(f"{k} n {v[0]} pred {v[1] / max(v[0], 1):.3f} hit {v[2] / max(v[0], 1):.3f}"
                                                         for k, v in chg.items()))
    print(f"changed lineups, all starters: pred {ben[1]:.1f} hits {ben[2]} of {ben[0]}")
    json.dump(dict(res=res, chg=chg, ben=ben, lm=LM), open(os.path.join(HERE, 'out', 'fb_missing_data.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
