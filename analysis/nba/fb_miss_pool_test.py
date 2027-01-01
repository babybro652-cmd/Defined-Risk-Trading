#!/usr/bin/env python3
"""First-shot misses and combo pool structure (Tim 1/1/27 after SA@WSH: "Think we need to factor in these misses...
especially for Spurs"). RESEARCH ONLY: no model, skill or play-list change. Write-up: fb-miss-pool-test-2027-01-01.md.

Data: the live chain, walk-forward (backtest_chain.run via backtest_firstshot's wrappers: calibrated tip, actual starters
and jumpers, every player stat from games BEFORE the date, bench first scorers KEPT as misses). 2025-26 from 12/1/25,
2026-27 through 12/31/26. 2025-26 is the fit season for any knob; 2026-27 is out of sample.

  1  per-player first-shot fade (post-hoc on the chain's game first-basket chances, renormalized per game)
     F1 fade list   4+ past first shots, shrunk make rate (k 5 to 44%) under 36%, chance x m (12/30 used 0.9 / 0.8)
     F2 continuous  chance x (shrunk first-shot make rate / 44%)^a, shrink k pseudo shots (all players)
     F3 own FB cal  chance x (H + k) / (E + k): H = his past first baskets, E = the model's past expected (walk-forward)
     F3f            same, fades only (multiplier capped at 1)
  2  pool structure per game: (a) top 2 overall, (b) tip-team #1 + other team #1, (c) top 2 unless same team then #2 ->
     other team's #1, (d) tip-team top 2 (the live tipteam / tip60 pool). Per game "one of the two scores first", and
     2-leg / 3-leg 2x2 grids (one leg per game, every leg combination) over the play-list games of each night.
     ROI at FD-like prices (fb_combo_research price curve fit on live FanDuel prices) and at fair.
  3  Spurs only: model vs actual team first score, tip, after-tip-win, per-player first baskets.

  python3 analysis/nba/fb_miss_pool_test.py     # about 2 min (FBMP_CACHE=<pickle> to skip the chain rerun)
"""
import collections, itertools, math, os, pickle, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import backtest_firstshot as bfs  # noqa: E402  (patches chain_model: calibrated tip, first-shot snapshots)
import backtest_chain as bc  # noqa: E402
from build_nba_tab import tip_cal  # noqa: E402
from fb_combo_research import fd_dec  # noqa: E402

CACHE = os.environ.get('FBMP_CACHE')
LG = bfs.LG_FS


def season(d):
    return '2025-26' if d < '2026-07-01' else '2026-27'


def build():
    if CACHE and os.path.exists(CACHE):
        return pickle.load(open(CACHE, 'rb'))
    bc.KEEP_BENCH = True
    recs = bc.run({'chain': {'_stash': True}})
    assert len(bfs.STASH) == len(recs)
    out = []
    for r, (teams, pt, snap) in zip(recs, bfs.STASH):
        g = r['g']
        f = 0 if g['tip']['w'] == g['away'] else 1
        qa = tip_cal(r['pt'])
        fav = 0 if qa >= .5 else 1
        out.append(dict(d=r['d'], s=season(r['d']), gid=g['id'], a=g['away'], h=g['home'], qa=qa, win=r['win'],
                        winteam=g['fp'][1], tipw=g['tip']['w'], pr=dict(r['probs']['chain']), tmof=dict(r['tmof']),
                        nm=g.get('nm', {}), snap=snap, tp=dict(r['tp']), ts=dict(g.get('ts', {})),
                        tsm=dict(g.get('tsm', {})),
                        # P(team scores first | it wins the tip), model, for each side
                        ptf={g['away']: bfs.tipteam_first(teams, 0), g['home']: bfs.tipteam_first(teams, 1)},
                        fav=(g['away'], g['home'])[fav], g=g, pt=r['pt'], probs={'chain': dict(r['probs']['chain'])},
                        book=r['book']))
    if CACHE:
        pickle.dump(out, open(CACHE, 'wb'))
    return out


def norm(pr):
    s = sum(pr.values())
    return {p: v / s for p, v in pr.items()}


# ---------------- part 1: fades ----------------
def shrunk(z, k):
    return (z.get('fsM', 0) + k * LG) / (z.get('fsA', 0) + k)


def add_fades(R):
    names = []
    for m in (0.7, 0.6, 0.5):
        names.append(f'F1 fade list x{m}')
    for k in (5, 10, 20):
        for a in (1, 2):
            names.append(f'F2 cont k{k} a{a}')
    for k in (2, 5, 10):
        names += [f'F3 own cal k{k}', f'F3f fade-only k{k}']
    H = collections.defaultdict(float); E = collections.defaultdict(float)
    flagged = collections.Counter()
    by_d = collections.defaultdict(list)
    for r in R:
        by_d[r['d']].append(r)
    for d in sorted(by_d):
        for r in by_d[d]:
            base = norm(r['pr'])
            for nmx in names:
                out = {}
                for p, v in base.items():
                    z = r['snap'].get(p, {})
                    if nmx.startswith('F1'):
                        m = float(nmx.split('x')[-1])
                        fl = z.get('fsA', 0) >= 4 and shrunk(z, 5) < 0.36
                        if fl and nmx.endswith('0.5'):
                            flagged[r['nm'].get(p, p)] += 1
                        out[p] = v * (m if fl else 1)
                    elif nmx.startswith('F2'):
                        k = int(nmx.split('k')[1].split()[0]); a = int(nmx[-1])
                        out[p] = v * (shrunk(z, k) / LG) ** a
                    else:
                        k = int(nmx.split('k')[-1])
                        mlt = (H[p] + k) / (E[p] + k)
                        mlt = max(0.5, min(1.5, mlt))
                        if nmx.startswith('F3f'):
                            mlt = min(1.0, mlt)
                        out[p] = v * mlt
                r['probs'][nmx] = norm(out)
        for r in by_d[d]:   # update after the day (walk-forward)
            base = norm(r['pr'])
            for p, v in base.items():
                E[p] += v; H[p] += p == r['win']
    return names, flagged


def player_table(R):
    """Players with the most first shots (team's first FGA), both seasons: make rate, model expected FB vs actual."""
    Z = collections.defaultdict(lambda: collections.defaultdict(float))
    for r in R:
        base = norm(r['pr'])
        for p, v in base.items():
            z = Z[p]; z['nm'] = r['nm'].get(p, p)
            for s in (r['s'], 'all'):
                z[f'st{s}'] += 1; z[f'E{s}'] += v; z[f'H{s}'] += p == r['win']
        for tm, p in r['ts'].items():
            if p in base:
                for s in (r['s'], 'all'):
                    Z[p][f'fs{s}'] += 1; Z[p][f'fm{s}'] += bool(r['tsm'].get(tm))
                    # did his team still score first when his first shot missed?
                    if not r['tsm'].get(tm):
                        Z[p][f'miss{s}'] += 1; Z[p][f'misstf{s}'] += r['winteam'] == tm
    return Z


# ---------------- part 2: pools ----------------
def pools(r):
    pr = norm(r['pr']); tm = r['tmof']
    fav = r['fav']; oth = r['h'] if fav == r['a'] else r['a']
    rank = sorted(pr, key=lambda p: -pr[p])
    t1 = lambda t: next(p for p in rank if tm.get(p) == t)
    top2 = rank[:2]
    P = {'a top 2 overall': top2,
         'b tip #1 + other #1': [t1(fav), t1(oth)],
         'c top 2, split if same team': top2 if tm[top2[0]] != tm[top2[1]] else [top2[0], t1(oth if tm[top2[0]] == fav else fav)],
         'd tip-team top 2 (live)': [p for p in rank if tm.get(p) == fav][:2]}
    return {k: [(p, pr[p], p == r['win']) for p in v] for k, v in P.items()}, pr


def on_pl(r):
    pr = norm(r['pr'])
    return max(r['qa'], 1 - r['qa']) >= .60 and max(pr.values()) >= .16


def pool_tables(R, sel):
    out = {}
    for s in ('2025-26', '2026-27', 'all'):
        rs = [r for r in R if (s == 'all' or r['s'] == s) and sel(r)]
        for k in pools(rs[0])[0]:
            n = h = 0; e = 0.0; same = 0; pay = 0.0; payf = 0.0
            for r in rs:
                L = pools(r)[0][k]
                n += 1; h += any(x[2] for x in L); e += sum(x[1] for x in L)
                same += r['tmof'][L[0][0]] == r['tmof'][L[1][0]]
                for p, v, hit in L:   # both legs as $1 straights at FD-like prices
                    pay += (fd_dec(v, 'g') - 1) if hit else -1
                    payf += (1 / v - 1) if hit else -1
            out[(s, k)] = dict(n=n, h=h, e=e, same=same, roi=pay / (2 * n))
    return out


def grids(R, sel, size):
    """Each night: play-list games, every combination of `size` games, every leg product (2^size per game set)."""
    nights = collections.defaultdict(list)
    for r in R:
        if sel(r):
            nights[r['d']].append(r)
    res = {}
    for s in ('2025-26', '2026-27', 'all'):
        for k in pools(R[0])[0]:
            n = h = 0; e = 0.0; pay = 0.0; per = []; nn = 0
            for d, gs in nights.items():
                if s != 'all' and season(d) != s:
                    continue
                cs = []
                for sub in itertools.combinations(gs, size):
                    cs += list(itertools.product(*[pools(r)[0][k] for r in sub]))
                if not cs:
                    continue
                nn += 1; hn = pn = 0
                for c in cs:
                    p = math.prod(x[1] for x in c); dec = math.prod(fd_dec(x[1], 'g') for x in c)
                    hit = all(x[2] for x in c)
                    n += 1; h += hit; e += p; pay += (dec - 1) if hit else -1
                    hn += hit; pn += (dec - 1) if hit else -1
                per.append((len(cs), pn))
            roi = pay / n if n else 0
            se = math.sqrt(sum((pn - c * roi) ** 2 for c, pn in per)) / n if n else 0
            res[(s, k)] = dict(n=n, h=h, e=e, roi=roi, se=se, nights=nn)
    return res


# ---------------- part 3: Spurs ----------------
def spurs(R, team='SA'):
    out = {}
    for s in ('2025-26', '2026-27'):
        rs = [r for r in R if r['s'] == s and team in (r['a'], r['h'])]
        if not rs:
            continue
        n = len(rs)
        m_tf = sum(sum(v for p, v in norm(r['pr']).items() if r['tmof'].get(p) == team) for r in rs)
        a_tf = sum(r['winteam'] == team for r in rs)
        m_tip = sum(r['qa'] if r['a'] == team else 1 - r['qa'] for r in rs)
        a_tip = sum(r['tipw'] == team for r in rs)
        won = [r for r in rs if r['tipw'] == team]
        m_aw = sum(r['ptf'][team] for r in won); a_aw = sum(r['winteam'] == team for r in won)
        fsm = [r for r in rs if r['ts'].get(team)]
        fs_make = sum(bool(r['tsm'].get(team)) for r in fsm)
        miss = [r for r in fsm if not r['tsm'].get(team)]
        miss_tf = sum(r['winteam'] == team for r in miss)
        ply = collections.defaultdict(lambda: [0, 0.0, 0, 0, 0])
        for r in rs:
            pr = norm(r['pr'])
            for p, v in pr.items():
                if r['tmof'].get(p) == team:
                    z = ply[r['nm'].get(p, p)]; z[0] += 1; z[1] += v; z[2] += p == r['win']
            if r['win'] not in pr and r['winteam'] == team:
                ply['(bench)'][2] += 1
            p = r['ts'].get(team)
            if p:
                z = ply[r['nm'].get(p, p)]; z[3] += 1; z[4] += bool(r['tsm'].get(team))
        out[s] = dict(n=n, m_tf=m_tf, a_tf=a_tf, m_tip=m_tip, a_tip=a_tip, nwon=len(won), m_aw=m_aw, a_aw=a_aw,
                      nfs=len(fsm), fs_make=fs_make, nmiss=len(miss), miss_tf=miss_tf, ply=dict(ply))
    return out


def pct(a, b):
    return f"{100 * a / b:.1f}%" if b else '-'


def main():
    R = build()
    for s in ('2025-26', '2026-27'):
        rs = [r for r in R if r['s'] == s]
        print(f"{s}: {len(rs)} games, {len({r['d'] for r in rs})} nights, play list {sum(on_pl(r) for r in rs)}")

    # ---- part 1
    names, flagged = add_fades(R)
    prices = bfs.load_prices()
    parts = {s: [r for r in R if r['s'] == s] for s in ('2025-26', '2026-27')}
    res = {k: {p: bfs.evaluate(rs, k, prices) for p, rs in parts.items()} for k in ['chain'] + names}
    print('\n## Part 1: fades (d LL vs chain, SE; lower LL = better)')
    print('| Variant | d LL 25-26 | d LL 26-27 | #1 hit 25-26 / 26-27 | Play list 26-27 hit/n (exp) | ROI #1 26-27 (n) |')
    print('|---|---|---|---|---|---|')
    for k in ['chain'] + names:
        row = f'| {k} |'
        for p in parts:
            e = res[k][p]
            if k == 'chain':
                row += f" {e['ll']:.4f} |"
            else:
                d, se = bfs.se_pair(e['llg'], res['chain'][p]['llg'])
                row += f" {d:+.4f} ({se:.4f}) |"
        t = [res[k][p]['top'] for p in parts]
        pl = res[k]['2026-27']['pl']; rt = res[k]['2026-27']['roi_top']
        row += (f" {pct(*t[0])} / {pct(*t[1])} | {pl[0]}/{pl[1]} {pct(pl[0], pl[1])} ({pct(pl[2], pl[1])}) |"
                f" {rt[1] / max(1, rt[0]):+.0%} ({rt[0]}) |")
        print(row)
    print('F1 x0.5 flagged player-games (most):', flagged.most_common(12))

    print('\n## Walk-forward check: is the model overrating players with a poor first-shot record (flag uses past games only)?')
    print('| Flag (past first shots, shrunk k5 make rate) | Season | Player-games | Model exp FB | Actual FB | Actual/exp |')
    print('|---|---|---|---|---|---|')
    for lab, mn, thr in (('4+ shots, under 36% (12/30 list)', 4, .36), ('8+ shots, under 36%', 8, .36),
                         ('4+ shots, under 30%', 4, .30), ('4+ shots, 50%+', 4, .50)):
        for s in ('2025-26', '2026-27'):
            n = 0; e = 0.0; h = 0
            for r in R:
                if r['s'] != s:
                    continue
                base = norm(r['pr'])
                for p, v in base.items():
                    z = r['snap'].get(p, {})
                    if z.get('fsA', 0) >= mn and ((shrunk(z, 5) < thr) if thr < .5 else (shrunk(z, 5) >= thr)):
                        n += 1; e += v; h += p == r['win']
            print(f"| {lab} | {s} | {n} | {e:.1f} | {h} | {h / e if e else 0:.2f} (SE {math.sqrt(e) / e if e else 0:.2f}) |")

    Z = player_table(R)
    top = sorted(Z.values(), key=lambda z: -z['fsall'])[:16]
    top += [z for z in Z.values() if z['nm'] == 'Devin Vassell' and z not in top]
    print('\n## Players with the most first shots (team first FGA), both seasons')
    print('| Player | First shots | Made | Team scored first after his miss | Starts | Model exp FB | Actual FB | '
          'Actual/exp | 26-27 exp / act |')
    print('|---|---|---|---|---|---|---|---|---|')
    for z in top:
        print(f"| {z['nm']} | {int(z['fsall'])} | {int(z['fmall'])} ({pct(z['fmall'], z['fsall'])}) | "
              f"{int(z['misstfall'])}/{int(z['missall'])} | {int(z['stall'])} | {z['Eall']:.1f} | {int(z['Hall'])} | "
              f"{z['Hall'] / z['Eall']:.2f} | {z['E2026-27']:.1f} / {int(z['H2026-27'])} |")
    # group: 10+ first shots, make rate under 40%
    for lab, f in (('10+ first shots, made under 40%', lambda z: z['fsall'] >= 10 and z['fmall'] / z['fsall'] < .4),
                   ('10+ first shots, made 40%+', lambda z: z['fsall'] >= 10 and z['fmall'] / z['fsall'] >= .4),
                   ('6+ first shots, made under 35%', lambda z: z['fsall'] >= 6 and z['fmall'] / z['fsall'] < .35)):
        g = [z for z in Z.values() if f(z)]
        E = sum(z['Eall'] for z in g); H = sum(z['Hall'] for z in g)
        se = math.sqrt(E) if E else 0
        print(f"group {lab}: {len(g)} players, model exp {E:.1f}, actual {int(H)} (ratio {H / E if E else 0:.2f}, "
              f"Poisson SE of the count about {se:.1f})")

    # ---- part 2
    print('\n## Part 2: pools, per game "one of the two scores first" (bench first scorers count as misses)')
    for lab, sel in (('play-list games', on_pl), ('all games', lambda r: True)):
        T = pool_tables(R, sel)
        print(f"\n### {lab}\n| Pool | Season | Games | Hit | Model exp | Same-team pairs | ROI both legs as straights (FD-like) |")
        print('|---|---|---|---|---|---|---|')
        for (s, k), z in T.items():
            se = math.sqrt(z['h'] / z['n'] * (1 - z['h'] / z['n']) / z['n'])
            print(f"| {k} | {s} | {z['n']} | {pct(z['h'], z['n'])} (SE {100 * se:.1f}) | {pct(z['e'], z['n'])} | "
                  f"{pct(z['same'], z['n'])} | {z['roi']:+.0%} |")
    for size in (2, 3):
        G = grids(R, on_pl, size)
        print(f"\n### {size}-leg 2x2 grids, play-list games (every game set, every leg combination)")
        print('| Pool | Season | Combos | Nights | Hits | Hit % | Model exp % | ROI at fair | ROI FD-like (SE) |')
        print('|---|---|---|---|---|---|---|---|---|')
        for (s, k), z in G.items():
            if not z['n']:
                continue
            print(f"| {k} | {s} | {z['n']} | {z['nights']} | {z['h']} | {100 * z['h'] / z['n']:.2f}% | "
                  f"{100 * z['e'] / z['n']:.2f}% | {z['h'] / z['e'] - 1:+.0%} | {z['roi']:+.0%} ({100 * z['se']:.0f}) |")
    # tip-team miss: how often does the tip team lose the first score, and the pair wipe
    print('\n### Tip team first score (model vs actual), by season, all games and play list')
    for s in ('2025-26', '2026-27'):
        for lab, sel in (('all', lambda r: True), ('play list', on_pl)):
            rs = [r for r in R if r['s'] == s and sel(r)]
            m = sum(norm_team(r, r['fav']) for r in rs); a = sum(r['winteam'] == r['fav'] for r in rs)
            print(f"{s} {lab}: {len(rs)} games, tip-favored team scores first model {pct(m, len(rs))}, actual "
                  f"{pct(a, len(rs))}")

    # ---- part 3
    print('\n## Part 3: Spurs')
    for s, z in spurs(R).items():
        print(f"\n### {s}: {z['n']} games")
        print(f"SA scores first: model {z['m_tf']:.1f} ({pct(z['m_tf'], z['n'])}), actual {z['a_tf']} ({pct(z['a_tf'], z['n'])})")
        print(f"SA wins tip: model {pct(z['m_tip'], z['n'])}, actual {z['a_tip']} ({pct(z['a_tip'], z['n'])})")
        print(f"After SA wins the tip ({z['nwon']}): SA scores first model {pct(z['m_aw'], z['nwon'])}, actual "
              f"{z['a_aw']} ({pct(z['a_aw'], z['nwon'])})")
        print(f"SA first shot made {z['fs_make']}/{z['nfs']}; after a miss SA still scored first {z['miss_tf']}/{z['nmiss']}")
        print('| Player | Starts | Model exp FB | Actual FB | SA first shots (made) |\n|---|---|---|---|---|')
        for nm, v in sorted(z['ply'].items(), key=lambda kv: -kv[1][1]):
            if v[1] >= 0.5 or v[2] or v[3]:
                print(f"| {nm} | {v[0]} | {v[1]:.1f} ({pct(v[1], v[0])}) | {v[2]} | {v[3]} ({v[4]}) |")


def norm_team(r, team):
    return sum(v for p, v in norm(r['pr']).items() if r['tmof'].get(p) == team)


if __name__ == '__main__':
    main()
