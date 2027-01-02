#!/usr/bin/env python3
"""Tip-team bump test (Tim approved 1/1/27, after fb-miss-pool-test-2027-01-01.md). RESEARCH ONLY: no live model or
skill change. Write-up: fb-tipteam-bump-test-2027-01-01.md.

The chain says the tip-favored team scores first 57-58% in play-list games; it did 61-62% in both seasons. Test a
post-hoc bump on P(tip-favored team scores first) = T (sum of that team's starters' game first-basket chances),
then renormalize: tip-team players x T'/T, the other team x (1-T')/(1-T) (order inside each team never changes).

Families (x = the knob):
  add     T' = T + x
  mult    T' = T * (1 + x)
  logit   T' = sigmoid(logit T + x)
  scaled  T' = T + x * (tip - 0.5)          tip = calibrated tip % of the favorite
  hinge   T' = T + x * max(0, tip - 0.60)   (the gap sits in 60%+ tip games)

Walk-forward / out of sample: fit x on 2025-26 (from 12/1/25), check on 2026-27 (through 12/31/26), and the reverse.
Plus an expanding monthly refit (fit on every game before the month) for 2026-01 on.
Data: fb_miss_pool_test.build() (live chain, walk-forward, calibrated tip, actual starters and jumpers, bench first
scorers kept: they count in team first score, they are dropped from the player log loss as in every backtest).

  FBMP_CACHE=<pickle> python3 analysis/nba/fb_tipteam_bump_test.py     # about 2 min without the cache
"""
import collections, itertools, json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fb_miss_pool_test as M  # noqa: E402
import backtest_firstshot as bfs  # noqa: E402
from fb_combo_research import fd_dec  # noqa: E402

GRID = {'add': [i / 100 for i in range(0, 11)],
        'mult': [i / 100 for i in range(0, 21, 2)],
        'logit': [i / 100 for i in range(0, 41, 4)],
        'scaled': [i / 100 for i in range(0, 61, 5)],
        'hinge': [i / 10 for i in range(0, 16)]}
SEASONS = ('2025-26', '2026-27')


def tipq(r):
    return max(r['qa'], 1 - r['qa'])


def bumpT(T, q, fam, x):
    if fam == 'add':
        t = T + x
    elif fam == 'mult':
        t = T * (1 + x)
    elif fam == 'logit':
        t = 1 / (1 + math.exp(-(math.log(T / (1 - T)) + x)))
    elif fam == 'scaled':
        t = T + x * (q - 0.5)
    else:
        t = T + x * max(0.0, q - 0.60)
    return min(0.97, max(0.03, t))


def apply(r, fam, x):
    pr = M.norm(r['pr']); fav = r['fav']
    T = sum(v for p, v in pr.items() if r['tmof'].get(p) == fav)
    T2 = bumpT(T, tipq(r), fam, x)
    out = {p: v * (T2 / T if r['tmof'].get(p) == fav else (1 - T2) / (1 - T)) for p, v in pr.items()}
    return out, T, T2


def team_ll(rs, fam, x):
    ll = []; br = []
    for r in rs:
        if '_T' not in r:
            r['_T'] = M.norm_team(r, r['fav'])
        t = bumpT(r['_T'], tipq(r), fam, x) if x else r['_T']
        y = r['winteam'] == r['fav']
        ll.append(-math.log(t if y else 1 - t)); br.append((t - y) ** 2)
    return ll, br


def fit(rs, fam):
    best = min(GRID[fam], key=lambda x: sum(team_ll(rs, fam, x)[0]))
    # finer pass around the grid best
    step = (GRID[fam][1] - GRID[fam][0])
    fine = [best + step * i / 10 for i in range(-10, 11) if best + step * i / 10 >= 0]
    best = min(fine, key=lambda x: sum(team_ll(rs, fam, x)[0]))
    # SE of the knob from the curvature of the team log likelihood
    h = step / 4
    f = lambda z: sum(team_ll(rs, fam, z)[0])
    c = (f(best + h) - 2 * f(best) + f(best - h)) / h ** 2
    se = 1 / math.sqrt(c) if c > 0 else float('nan')
    return best, se


def on_pl(r, pr):
    return tipq(r) >= .60 and max(pr.values()) / sum(pr.values()) >= .16


def grid_eval(rs, key, size):
    """Tip-team top 2 of each play-list game (membership on the variant's numbers), one leg per game, every game set
    and leg combination each night. FD-like price from the BASE chain chance (the market does not move with us)."""
    nights = collections.defaultdict(list)
    for r in rs:
        pr = r['probs'][key]
        if on_pl(r, pr):
            base = M.norm(r['pr'])
            legs = sorted([p for p in pr if r['tmof'].get(p) == r['fav']], key=lambda p: -pr[p])[:2]
            nights[r['d']].append([(pr[p], base[p], p == r['win']) for p in legs])
    n = h = 0; e = 0.0; pay = 0.0; per = []
    for d, gs in nights.items():
        cs = []
        for sub in itertools.combinations(gs, size):
            cs += list(itertools.product(*sub))
        if not cs:
            continue
        pn = 0.0
        for c in cs:
            hit = all(x[2] for x in c)
            dec = math.prod(fd_dec(x[1], 'g') for x in c)
            n += 1; h += hit; e += math.prod(x[0] for x in c); pay += (dec - 1) if hit else -1; pn += (dec - 1) if hit else -1
        per.append((len(cs), pn))
    roi = pay / n if n else 0.0
    se = math.sqrt(sum((pn - k * roi) ** 2 for k, pn in per)) / n if n else 0.0
    return dict(n=n, h=h, e=e, roi=roi, se=se, nights=len(per))


def pl_pair(rs, key):
    """Per play-list game, one of the tip-team top 2 scores first: games, hits, model expected."""
    n = h = 0; e = 0.0
    for r in rs:
        pr = r['probs'][key]
        if not on_pl(r, pr):
            continue
        s = sum(pr.values())
        legs = sorted([p for p in pr if r['tmof'].get(p) == r['fav']], key=lambda p: -pr[p])[:2]
        n += 1; h += r['win'] in legs; e += sum(pr[p] for p in legs) / s
    return n, h, e


def pct(a, b):
    return f"{100 * a / b:.1f}%" if b else '-'


def full_eval(rs, key, fam, x, prices, base_ev):
    ev = bfs.evaluate(rs, key, prices)
    tl, tb = team_ll(rs, fam, x)
    tl0, tb0 = team_ll(rs, 'add', 0)
    dT, seT = bfs.se_pair(tl, tl0)
    dP, seP = bfs.se_pair(ev['llg'], base_ev['llg'])
    plist = [r for r in rs if on_pl(r, r['probs'][key])]
    Tm = sum(apply(r, fam, x)[2] for r in plist) if x else sum(M.norm_team(r, r['fav']) for r in plist)
    Ta = sum(r['winteam'] == r['fav'] for r in plist)
    return dict(ev=ev, dT=dT, seT=seT, dP=dP, seP=seP, brT=sum(tb) / len(tb), brT0=sum(tb0) / len(tb0),
                plT=(len(plist), Tm, Ta), pair=pl_pair(rs, key), g2=grid_eval(rs, key, 2), g3=grid_eval(rs, key, 3))


def tonight(fam, x, path=os.path.join(HERE, 'out', 'fb_candidates.json')):
    """Apply the bump to the last build (fb_candidates.json: 1/1/27 final after Poeltl OUT)."""
    d = json.load(open(path))
    G = collections.defaultdict(list)
    for z in d:
        G[tuple(sorted((z['tm'], z['opp'])))].append(z)
    rows = []
    for k, v in G.items():
        s = sum(z['p_v2'] for z in v)
        fav = max(v, key=lambda z: z['p_tip_team'])['tm']; q = max(z['p_tip_team'] for z in v)
        T = sum(z['p_v2'] for z in v if z['tm'] == fav) / s
        T2 = bumpT(T, q, fam, x)
        new = {z['player']: z['p_v2'] / s * (T2 / T if z['tm'] == fav else (1 - T2) / (1 - T)) for z in v}
        old = {z['player']: z['p_v2'] / s for z in v}
        tm = {z['player']: z['tm'] for z in v}
        top = sorted(new, key=lambda p: -new[p])
        tt2 = [p for p in top if tm[p] == fav][:2]
        rows.append(dict(game=' / '.join(k), fav=fav, q=q, T=T, T2=T2, top=top[0], p0=old[top[0]], p1=new[top[0]],
                         top_old=max(old, key=old.get), pl0=q >= .6 and max(old.values()) >= .16,
                         pl1=q >= .6 and max(new.values()) >= .16,
                         tt2=[(p, old[p], new[p]) for p in tt2]))
    return rows


def live_check(R):
    """Live picks (top3_log tip_cal = the live calibrated tip with PROJECTED jumpers) vs first_events (actual first
    points team, tip winner). The live T is not logged (top 3 only), so it is estimated from the backtest line
    T = a + b * tip (least squares over every backtest game)."""
    import csv, re
    xs = [tipq(r) for r in R]; ys = [M.norm_team(r, r['fav']) for r in R]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs); a = my - b * mx
    fe = {}
    for z in csv.DictReader(open(os.path.join(os.path.dirname(HERE), 'first_events', 'log.csv'))):
        if z['sport'] == 'NBA':
            fe[(z['date'], z['game'].replace(' ', ''))] = z
    G = {}
    for z in csv.DictReader(open(os.path.join(HERE, 'out', 'top3_log.csv'))):
        if not z['tip_cal']:
            continue
        aw, hm = [t.strip() for t in z['game'].split('@')]
        tc = float(z['tip_cal']); oth = hm if z['team'] == aw else aw
        fav, q = (z['team'], tc) if tc >= .5 else (oth, 1 - tc)
        g = G.setdefault((z['date'], z['game']), dict(fav=fav, q=q, p1=0.0))
        if z['rank'] == '1':
            g['p1'] = float(z['p'])
    out = collections.defaultdict(lambda: [0, 0, 0.0, 0, 0.0])
    for (d, gm), g in G.items():
        e = fe.get((d, gm.replace(' ', '')))
        m = e and re.search(r'\((\w+)\)', e['first_points_any'] or '')
        if not m:
            continue
        keys = ['all', '60%+ tip' if g['q'] >= .6 else 'under 60% tip']
        if g['q'] >= .6 and g['p1'] >= .16:
            keys.append('play list')
        for k in keys:
            o = out[k]; o[0] += 1; o[1] += m.group(1) == g['fav']; o[2] += g['q']; o[3] += e['tip_winner'] == g['fav']
            o[4] += a + b * g['q']
    print(f"\n## Live check (top3_log + first_events, {min(d for d, _ in G)} to {max(d for d, _ in G)}; T est = {a:.3f} + {b:.3f} x tip)")
    print('| Games | n | Tip model | Tip won | Tip-fav first, model est | actual (SE) |\n|---|---|---|---|---|---|')
    for k in ('all', 'under 60% tip', '60%+ tip', 'play list'):
        n, h, q, w, t = out[k]
        print(f"| {k} | {n} | {pct(q, n)} | {pct(w, n)} | {pct(t, n)} | {pct(h, n)} ({100 * math.sqrt(.25 / n):.1f}) |")


def main():
    R = M.build()
    live_check(R)
    prices = bfs.load_prices()
    S = {s: [r for r in R if r['s'] == s] for s in SEASONS}
    for s, rs in S.items():
        pl = [r for r in rs if on_pl(r, M.norm(r['pr']))]
        print(f"{s}: {len(rs)} games, play list {len(pl)}; tip-fav scores first model "
              f"{pct(sum(M.norm_team(r, r['fav']) for r in rs), len(rs))} actual "
              f"{pct(sum(r['winteam'] == r['fav'] for r in rs), len(rs))}; play list model "
              f"{pct(sum(M.norm_team(r, r['fav']) for r in pl), len(pl))} actual "
              f"{pct(sum(r['winteam'] == r['fav'] for r in pl), len(pl))}")

    print('\n## Where the gap sits (tip bucket): model T vs actual, tip model vs actual, after tip win / loss')
    print('| Season | Tip % | Games | Tip-fav first model | actual | Tip won model | actual | Scores first after win, model | actual |')
    print('|---|---|---|---|---|---|---|---|---|')
    for s in SEASONS:
        for lo, hi in ((.5, .55), (.55, .6), (.6, .65), (.65, .7), (.7, 1.01)):
            rs = [r for r in S[s] if lo <= tipq(r) < hi]
            n = len(rs); won = [r for r in rs if r['tipw'] == r['fav']]
            print(f"| {s} | {int(lo * 100)}-{int(min(hi, 1) * 100)} | {n} | {pct(sum(M.norm_team(r, r['fav']) for r in rs), n)} | "
                  f"{pct(sum(r['winteam'] == r['fav'] for r in rs), n)} | {pct(sum(tipq(r) for r in rs), n)} | "
                  f"{pct(sum(r['tipw'] == r['fav'] for r in rs), n)} | {pct(sum(r['ptf'][r['fav']] for r in won), len(won))} | "
                  f"{pct(sum(r['winteam'] == r['fav'] for r in won), len(won))} |")

    print('\n## Team first score log loss by knob (d vs chain x1000, negative = better), all games')
    for fam, xs in GRID.items():
        print(f"\n{fam}: " + ' | '.join(
            f"{x:g}: " + '/'.join(f"{1000 * (sum(team_ll(S[s], fam, x)[0]) - sum(team_ll(S[s], 'add', 0)[0])) / len(S[s]):+.2f}"
                                  for s in SEASONS) for x in xs))

    # fit each direction
    base = {s: bfs.evaluate(S[s], 'chain', prices) for s in SEASONS}
    fits = {}
    print('\n## Fits (team first score log loss on the fit season; SE from curvature)')
    print('| Family | Fit 25-26 (SE) | Fit 26-27 (SE) | Fit both (SE) |')
    print('|---|---|---|---|')
    for fam in GRID:
        a = fit(S['2025-26'], fam); b = fit(S['2026-27'], fam); c = fit(R, fam)
        fits[fam] = (a, b, c)
        print(f"| {fam} | {a[0]:.3f} ({a[1]:.3f}) | {b[0]:.3f} ({b[1]:.3f}) | {c[0]:.3f} ({c[1]:.3f}) |")

    print('\n## Out of sample: fit on one season, score the other')
    hdr = ('| Variant | Test | d team LL x1000 (SE) | team Brier | d FB LL x1000 (SE) | FB Brier | #1 hit | Play list '
           'n / #1 hit (exp) | Tip-fav first on PL, model / actual | PL tip-team pair hit (exp) | 2-leg grid hits/n (exp) '
           'ROI FD-like (SE) | 3-leg grid hits/n (exp) | ROI #1 real FD (n) | ROI PL real FD (n) |')
    print(hdr); print('|' + '---|' * 15)
    results = {}
    for s_fit, s_test in (('2025-26', '2026-27'), ('2026-27', '2025-26')):
        rs = S[s_test]
        rows = [('chain', 'add', 0.0)]
        for fam in GRID:
            x = fits[fam][0 if s_fit == '2025-26' else 1][0]
            rows.append((f"{fam} {x:.3f} (fit {s_fit[2:]})", fam, x))
        for name, fam, x in rows:
            key = 'chain' if name == 'chain' else f"bump {name}"
            for r in rs:
                if key != 'chain':
                    r['probs'][key] = apply(r, fam, x)[0]
            z = full_eval(rs, key, fam, x, prices, base[s_test])
            results[(s_test, name)] = z
            ev = z['ev']; plT = z['plT']; pr = z['pair']; g2 = z['g2']; g3 = z['g3']
            rt, rp = ev['roi_top'], ev['roi_pl']
            print(f"| {name} | {s_test} | {1000 * z['dT']:+.2f} ({1000 * z['seT']:.2f}) | {z['brT']:.4f} | "
                  f"{1000 * z['dP']:+.2f} ({1000 * z['seP']:.2f}) | {ev['br']:.4f} | {pct(*ev['top'])} | "
                  f"{ev['pl'][1]} / {pct(ev['pl'][0], ev['pl'][1])} ({pct(ev['pl'][2], ev['pl'][1])}) | "
                  f"{pct(plT[1], plT[0])} / {pct(plT[2], plT[0])} | {pct(pr[1], pr[0])} ({pct(pr[2], pr[0])}) | "
                  f"{g2['h']}/{g2['n']} ({100 * g2['e'] / max(1, g2['n']):.2f}%) {g2['roi']:+.0%} ({100 * g2['se']:.0f}) | "
                  f"{g3['h']}/{g3['n']} ({100 * g3['e'] / max(1, g3['n']):.2f}%) | "
                  f"{rt[1] / max(1, rt[0]):+.0%} ({rt[0]}) | {rp[1] / max(1, rp[0]):+.0%} ({rp[0]}) |")

    # expanding monthly refit, chosen families
    print('\n## Expanding walk-forward (refit each month on every game before it), 2026-01 to 2026-12')
    months = sorted({r['d'][:7] for r in R if r['d'] >= '2026-01'})
    for fam in ('add', 'scaled', 'hinge'):
        llT = []; llT0 = []; llP = []; llP0 = []; knobs = []
        for m in months:
            past = [r for r in R if r['d'][:7] < m]; cur = [r for r in R if r['d'][:7] == m]
            if not cur:
                continue
            x = fit(past, fam)[0]; knobs.append((m, x))
            a, _ = team_ll(cur, fam, x); b, _ = team_ll(cur, 'add', 0)
            llT += a; llT0 += b
            for r in cur:
                pr = apply(r, fam, x)[0]; base_p = M.norm(r['pr'])
                if r['win'] in pr:
                    llP.append(-math.log(pr[r['win']])); llP0.append(-math.log(base_p[r['win']]))
        dT, seT = bfs.se_pair(llT, llT0); dP, seP = bfs.se_pair(llP, llP0)
        print(f"{fam}: {len(llT)} games, d team LL x1000 {1000 * dT:+.2f} (SE {1000 * seT:.2f}), d FB LL x1000 "
              f"{1000 * dP:+.2f} (SE {1000 * seP:.2f}); knob by month " + ', '.join(f"{m[2:]} {x:.3f}" for m, x in knobs))

    # tonight-style
    print('\n## 1/1/27 slate (fb_candidates.json, final after Poeltl OUT), chain vs bump')
    for fam in ('add', 'scaled', 'hinge'):
        x = fits[fam][2][0]
        print(f"\n### {fam} {x:.3f} (fit both seasons)")
        print('| Game | Tip fav | Tip % | Tip-fav first chain -> bump | #1 chain -> bump | #1 % | Play list chain -> bump | Tip-team top 2 (chain -> bump) |')
        print('|---|---|---|---|---|---|---|---|')
        for z in tonight(fam, x):
            print(f"| {z['game']} | {z['fav']} | {100 * z['q']:.0f}% | {100 * z['T']:.1f}% -> {100 * z['T2']:.1f}% | "
                  f"{z['top_old']} -> {z['top']} | {100 * z['p1']:.1f}% | {'Y' if z['pl0'] else 'N'} -> {'Y' if z['pl1'] else 'N'} | "
                  + ', '.join(f"{p} {100 * a:.1f}->{100 * b:.1f}" for p, a, b in z['tt2']) + ' |')


if __name__ == '__main__':
    main()
