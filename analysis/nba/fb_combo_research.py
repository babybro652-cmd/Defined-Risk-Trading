#!/usr/bin/env python3
"""First basket combo PAIRING research (Tim 12/26/26: "I think we can figure out how to pair these fb better").
Report only: no model, rule or play-list change. Results in analysis/nba/fb-combo-pairing-2026-12-26.md.

Data: the live chain, walk-forward (backtest_chain.run: no lookahead, actual starters and tip jumpers, tip calibrated
b 0.5 inside the chain, bench first scorers kept), 2025-26 from 12/1/25 and 2026-27 through 12/25/26. Each season is
scored on its own (nothing below is fit on the season it is scored on, except the FanDuel price curve, which comes from
live 2026-27 prices and only sets the ROI-at-FD column).

Legs
  game FB    P(player scores the GAME's first points), chain, FT count (FanDuel rule).
  team FB    P(player scores HIS TEAM's first points) = chain team_first, shrunk 0.1 to 1/5 (the live 12/24 build).
Rules (one leg per game, legs from different games unless marked SGP; every combination the rule allows is built):
  a  main          tip-favored team top 2, games ordered (tip 60%+ first, then best leg), top N games for an N-leg
  b  tip60         tip-favored team top 2, games with calibrated tip 60%+ (all of them)
  b2 tip60 + #1 16 the 12/25 "play list" version: tip 60%+ AND the game's #1 pick 16%+
  c  tip65         tip-favored team top 2, games at 65%+ only
  c1 tip65 #1      tip-favored team's #1 only, 65%+ games
  d  best #1       each game's #1 (any team), the 4 games with the strongest #1
  d2 #1 16%+       each game's #1 when he is 16%+, all such games
  f1 tip60 no C    tip-favored team top 2 after dropping centers, 60%+ games
  f2 tip60 guards  tip-favored team's top 2 guards, 60%+ games
  f3 best guard    each game's top guard, the 4 games with the strongest top guard
  g  mix           one tip65 leg (top 2 of the 65%+ team) + #1 16%+ from other games
  e1 team SGP      same game: team FB #1 of each team (A #1 + B #1), every game (2-leg only)
  e2 team SGP 2x2  same game: team FB top 2 x top 2 (4 SGPs a game)
  e3 team across   team FB #1 per team, the 4 strongest #1s on the night, different games
  e4 team tip65    team FB #1 of the 65%+ tip-favored team, different games

Prices (FanDuel-like): game FB leg implied = exp(a) * p^b fitted on live top3_log fd_odds vs our p (FanDuel is flatter
than our model: longer on our favorites, shorter on our longshots); team FB leg the same fit on props_track nba_team_fb
book prices. Cross-game parlay = product of leg decimals (how FanDuel pays different-game legs). Same-game team SGP =
product x 0.87 (Tim's 12/26 NAW + Miller slip: legs +230 / +230 = +989 product, paid +853). ROI at fair = hits /
expected - 1. Standard errors cluster by night (combos on one night share legs).

  python3 analysis/nba/fb_combo_research.py            # prints every table (about 1 min)
"""
import collections, csv, itertools, json, math, os, pickle, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
CACHE = os.environ.get('FBCR_CACHE')   # optional pickle path to skip the chain rerun while iterating


def cal(p, b=0.5):
    p = min(max(p, 1e-6), 1 - 1e-6)
    return 1 / (1 + math.exp(-b * math.log(p / (1 - p))))


def season_of(d):
    return '2025-26' if d < '2026-07-01' else '2026-27'


# ---------------- build per-game records ----------------
def build():
    if CACHE and os.path.exists(CACHE):
        return pickle.load(open(CACHE, 'rb'))
    import backtest_chain as bc
    cm = bc.cm
    bc.KEEP_BENCH = True
    orig = cm.game_probs
    stash = []

    def gp(teams, pa, c=cm.CH):
        stash.append(teams)
        return orig(teams, cal(pa), c)
    cm.game_probs = gp
    recs = bc.run({'chain': {}})
    cm.game_probs = orig
    assert len(stash) == len(recs), (len(stash), len(recs))
    out = []
    for r, TT in zip(recs, stash):
        g = r['g']
        pr = r['probs']['chain']; tot = sum(pr.values())
        pos = {p[0]: p[6] for p in g['pl']}
        qa = cal(r['pt'])
        players = [dict(pid=p, tm=r['tmof'].get(p), p=v / tot, pos=pos.get(p, '?')) for p, v in pr.items()]
        team = {}
        for t, tm in enumerate((g['away'], g['home'])):
            tf = cm.team_first(TT[t])[0]; z = sum(tf)
            team[tm] = sorted(([x['pid'], 0.9 * v / z + 0.02, pos.get(x['pid'], '?')] for x, v in zip(TT[t].P, tf)),
                              key=lambda y: -y[1])
        out.append(dict(d=r['d'], s=season_of(r['d']), gid=g['id'], a=g['away'], h=g['home'], qa=qa, win=r['win'],
                        tp=dict(r['tp']), pl=players, team=team, nm=g.get('nm', {})))
    if CACHE:
        pickle.dump(out, open(CACHE, 'wb'))
    return out


# ---------------- FanDuel-like price curves ----------------
def imp(a):
    a = float(a)
    return 100 / (a + 100) if a > 0 else -a / (-a + 100)


def fit(xs, ys):
    lx = [math.log(x) for x in xs]; ly = [math.log(y) for y in ys]
    mx, my = sum(lx) / len(lx), sum(ly) / len(ly)
    b = sum((a - mx) * (c - my) for a, c in zip(lx, ly)) / sum((a - mx) ** 2 for a in lx)
    return my - b * mx, b, len(xs)


def price_curves():
    r = [x for x in csv.DictReader(open(os.path.join(HERE, 'out', 'top3_log.csv'))) if x.get('fd_odds') and x.get('p')]
    g = fit([float(x['p']) for x in r], [imp(x['fd_odds']) for x in r])
    r = [x for x in csv.DictReader(open(os.path.join(HERE, 'out', 'props_track.csv')))
         if x['model'] == 'nba_team_fb' and x['book_price'] and x['model_p']]
    t = fit([float(x['model_p']) for x in r], [imp(x['book_price']) for x in r])
    return g, t


GC, TC = price_curves()
SGP_CUT = 0.87


def fd_dec(p, kind):
    a, b, _ = GC if kind == 'g' else TC
    return 1 / min(0.95, math.exp(a) * p ** b)


# ---------------- leg pools ----------------
def fav(G):
    return (G['a'], G['qa']) if G['qa'] >= .5 else (G['h'], 1 - G['qa'])


def leg(G, x, kind='g'):
    if kind == 'g':
        return dict(game=G['gid'], p=x['p'], hit=x['pid'] == G['win'], kind='g', pos=x['pos'], pid=x['pid'])
    pid, p, pos, tm = x
    return dict(game=G['gid'], p=p, hit=G['tp'].get(tm) == pid, kind='t', pos=pos, pid=pid)


def tipteam(G, n=2, filt=None):
    t, f = fav(G)
    xs = sorted((x for x in G['pl'] if x['tm'] == t and (filt is None or filt(x))), key=lambda x: -x['p'])[:n]
    return [leg(G, x) for x in xs], f


def top1(G):
    x = max(G['pl'], key=lambda x: x['p'])
    return leg(G, x)


def topguard(G):
    xs = [x for x in G['pl'] if x['pos'] == 'G']
    return leg(G, max(xs, key=lambda x: x['p'])) if xs else None


def team1(G, tm, k=1):
    return [leg(G, x + [tm], 't') for x in G['team'][tm][:k]]


# each rule: night -> list of "slots" (one slot per game: list of candidate legs), plus optional ordering cap
def slots_for(rule, games, size):
    S = []   # (sortkey, [legs])
    for G in games:
        t, f = fav(G)
        if rule == 'a':
            L, f = tipteam(G)
            S.append(((f < .60, -L[0]['p']), L))
        elif rule in ('b', 'b2', 'c', 'c1', 'f1', 'f2'):
            lo = .65 if rule in ('c', 'c1') else .60
            if f < lo:
                continue
            if rule == 'b2' and top1(G)['p'] < .16:
                continue
            if rule == 'f1':
                L, _ = tipteam(G, 2, lambda x: x['pos'] != 'C')
            elif rule == 'f2':
                L, _ = tipteam(G, 2, lambda x: x['pos'] == 'G')
            else:
                L, _ = tipteam(G, 1 if rule == 'c1' else 2)
            if L:
                S.append(((-L[0]['p'],), L))
        elif rule == 'd':
            L = [top1(G)]; S.append(((-L[0]['p'],), L))
        elif rule == 'd2':
            L = [top1(G)]
            if L[0]['p'] >= .16:
                S.append(((-L[0]['p'],), L))
        elif rule == 'f3':
            x = topguard(G)
            if x:
                S.append(((-x['p'],), [x]))
        elif rule == 'e3':
            for tm in (G['a'], G['h']):
                L = team1(G, tm); S.append(((-L[0]['p'],), L))
        elif rule == 'e4':
            if f >= .65:
                L = team1(G, t); S.append(((-L[0]['p'],), L))
    S.sort(key=lambda z: z[0])
    if rule == 'a':
        S = S[:size]
    if rule in ('d', 'f3', 'e3'):
        S = S[:4]
    return [L for _, L in S]


def combos_for(rule, games, size):
    if rule in ('e1', 'e2'):
        if size != 2:
            return []
        out = []
        for G in games:
            k = 1 if rule == 'e1' else 2
            for x, y in itertools.product(team1(G, G['a'], k), team1(G, G['h'], k)):
                out.append((x, y))
        return out
    if rule == 'g':
        A = []; B = []
        for G in games:
            t, f = fav(G)
            if f >= .65:
                A.append(tipteam(G)[0])
            x = top1(G)
            if x['p'] >= .16:
                B.append(x)
        out = []
        for La in A:
            for x in La:
                others = [y for y in B if y['game'] != x['game']]
                for c in itertools.combinations(others, size - 1):
                    out.append((x,) + c)
        return out
    S = slots_for(rule, games, size)
    out = []
    for sub in itertools.combinations(S, size):
        if rule == 'e3' and len({L[0]['game'] for L in sub}) < size:
            continue
        out.extend(itertools.product(*sub))
    return out


RULES = [('a', 'main (tip team top 2, top N games)'), ('b', 'tip team top 2, tip 60%+'),
         ('b2', 'tip team top 2, play list (60%+ and #1 16%+)'), ('c', 'tip team top 2, tip 65%+'),
         ('c1', 'tip team #1 only, tip 65%+'), ('d', 'best #1 per game (top 4 games)'), ('d2', 'every #1 at 16%+'),
         ('f1', 'tip team top 2, no centers, 60%+'), ('f2', 'tip team top 2 guards, 60%+'),
         ('f3', 'best guard per game (top 4 games)'), ('g', 'mix: one 65%+ tip-team leg + #1 16%+'),
         ('e1', 'team FB SGP: #1 A + #1 B, same game'), ('e2', 'team FB SGP: top 2 x top 2, same game'),
         ('e3', 'team FB #1s across games (top 4)'), ('e4', 'team FB #1 of 65%+ tip team, across games')]


def evaluate(recs, rule, size, season):
    nights = collections.defaultdict(list)
    for G in recs:
        if season == 'all' or G['s'] == season:
            nights[G['d']].append(G)
    n = h = 0; e = 0.0; pay = 0.0; decs = 0.0; per = []
    for d, gs in nights.items():
        cs = combos_for(rule, gs, size)
        hn = en = pn = 0.0
        for c in cs:
            p = math.prod(L['p'] for L in c)
            dec = math.prod(fd_dec(L['p'], L['kind']) for L in c)
            if rule in ('e1', 'e2'):
                dec = 1 + (dec - 1) * SGP_CUT
            hit = all(L['hit'] for L in c)
            n += 1; h += hit; e += p; decs += dec
            hn += hit; en += p; pn += (dec - 1) if hit else -1
            pay += (dec - 1) if hit else -1
        if cs:
            per.append((len(cs), hn, en, pn))
    if not n:
        return None
    k = len(nights)
    ratio = h / e
    se_fair = math.sqrt(sum((hn - en * ratio) ** 2 for _, hn, en, _ in per)) / e
    roi = pay / n
    se_fd = math.sqrt(sum((pn - c * roi) ** 2 for c, _, _, pn in per)) / n
    return dict(n=n, nights=k, qn=len(per), h=h, e=e, roi_fair=ratio - 1, se_fair=se_fair, roi_fd=roi, se_fd=se_fd,
                dec=decs / n)


def leg_table(recs, season):
    """Single legs by pool: hit vs expected (a combo of independent legs inherits the product of these ratios)."""
    pools = collections.defaultdict(lambda: [0, 0, 0.0, 0.0])
    for G in recs:
        if season != 'all' and G['s'] != season:
            continue
        t, f = fav(G)
        band = '65+' if f >= .65 else '60-65' if f >= .60 else '<60'
        L, _ = tipteam(G)
        for i, x in enumerate(L):
            for key in (f'game FB tip team #{i + 1}, tip {band}', f'game FB tip team top 2, tip {band}'):
                z = pools[key]; z[0] += 1; z[1] += x['hit']; z[2] += x['p']; z[3] += 1 / fd_dec(x['p'], 'g')
            pk = 'C' if x['pos'] == 'C' else 'G' if x['pos'] == 'G' else 'F'
            z = pools[f'game FB tip team top 2 ({pk}), tip 60%+' if f >= .6 else f'game FB tip team top 2 ({pk}), tip <60']
            z[0] += 1; z[1] += x['hit']; z[2] += x['p']; z[3] += 1 / fd_dec(x['p'], 'g')
        x = top1(G)
        z = pools['game FB #1 per game']; z[0] += 1; z[1] += x['hit']; z[2] += x['p']; z[3] += 1 / fd_dec(x['p'], 'g')
        if x['p'] >= .16:
            z = pools['game FB #1 at 16%+']; z[0] += 1; z[1] += x['hit']; z[2] += x['p']; z[3] += 1 / fd_dec(x['p'], 'g')
        for tm in (G['a'], G['h']):
            for i, y in enumerate(team1(G, tm, 2)):
                tipk = 'tip team' if tm == t else 'other team'
                for key in (f'team FB #{i + 1}', f'team FB #{i + 1} ({tipk})'):
                    z = pools[key]; z[0] += 1; z[1] += y['hit']; z[2] += y['p']; z[3] += 1 / fd_dec(y['p'], 't')
    return pools


def sgp_independence(recs, season):
    """Same game, team FB #1 A and #1 B: does the pair hit more or less than the product of each side's rate?"""
    n = ha = hb = hab = 0
    ea = eb = eab = 0.0
    for G in recs:
        if season != 'all' and G['s'] != season:
            continue
        x = team1(G, G['a'])[0]; y = team1(G, G['h'])[0]
        n += 1; ha += x['hit']; hb += y['hit']; hab += x['hit'] and y['hit']
        ea += x['p']; eb += y['p']; eab += x['p'] * y['p']
    return n, ha / n, hb / n, hab / n, (ha / n) * (hb / n), eab / n


def live_logs():
    """Real logged combos: combo_test_log.csv (graded rows) and props_track nba_fb_combo / nba_method_combo."""
    out = []
    r = [x for x in csv.DictReader(open(os.path.join(HERE, 'out', 'combo_test_log.csv'))) if x['result'] in ('W', 'L')]
    by = collections.defaultdict(lambda: [0, 0, 0.0])
    for x in r:
        z = by[(x['group'], x['size'])]; z[0] += 1; z[1] += x['result'] == 'W'; z[2] += float(x['combined_p'])
    out.append(('combo_test_log', dict(by)))
    r = [x for x in csv.DictReader(open(os.path.join(HERE, 'out', 'props_track.csv')))
         if x['model'] in ('nba_fb_combo', 'nba_method_combo') and x['result'] in ('W', 'L')]
    by = collections.defaultdict(lambda: [0, 0, 0.0])
    for x in r:
        z = by[(x['model'], x['market'].split()[-1])]; z[0] += 1; z[1] += x['result'] == 'W'; z[2] += float(x['model_p'] or 0)
    out.append(('props_track', dict(by)))
    r = [x for x in csv.DictReader(open(os.path.join(HERE, 'out', 'props_track.csv')))
         if x['model'] == 'nba_team_fb' and x['result'] in ('W', 'L')]
    tf = {}
    for src in ('live', 'backfill:tracker'):
        s = [x for x in r if x['source'] == src]
        pr = [x for x in s if x['book_price']]
        pnl = sum((1 / imp(x['book_price']) - 1) if x['result'] == 'W' else -1 for x in pr)
        tf[src] = (len(s), sum(x['result'] == 'W' for x in s), sum(float(x['model_p']) for x in s), len(pr),
                   sum(x['result'] == 'W' for x in pr), sum(imp(x['book_price']) for x in pr), pnl)
    out.append(('team_fb', tf))
    return out


def main():
    recs = build()
    seasons = ['2025-26', '2026-27']
    nn = {s: len({G['d'] for G in recs if G['s'] == s}) for s in seasons}
    print(f"games: " + ', '.join(f"{s} {sum(G['s'] == s for G in recs)} ({nn[s]} nights)" for s in seasons))
    print(f"FD price curve, game FB: implied = exp({GC[0]:.3f}) x p^{GC[1]:.3f} ({GC[2]} live prices); "
          f"team FB: exp({TC[0]:.3f}) x p^{TC[1]:.3f} ({TC[2]} prices)")
    for p in (.08, .12, .16, .20, .25, .30):
        print(f"  p {p:.2f}: game FB FD implied {1 / fd_dec(p, 'g'):.3f}   team FB FD implied {1 / fd_dec(p, 't'):.3f}")

    print('\n## Single legs (hit / expected / FD-like implied), by season')
    for s in seasons + ['all']:
        P = leg_table(recs, s)
        print(f"\n### {s}\n| Pool | Legs | Hit | Expected | FD implied | hit/exp | hit/FD |\n|---|---|---|---|---|---|---|")
        for k in sorted(P):
            n, h, e, fdi = P[k]
            if n < 30:
                continue
            se = math.sqrt(h / n * (1 - h / n) / n) if 0 < h < n else 0
            print(f"| {k} | {n} | {100 * h / n:.1f}% (SE {100 * se:.1f}) | {100 * e / n:.1f}% | {100 * fdi / n:.1f}% | "
                  f"{h / e:.2f} | {h / fdi:.2f} |")

    print('\n## Team FB same-game pair (#1 A + #1 B): independence check')
    for s in seasons + ['all']:
        n, ra, rb, rab, prod, eab = sgp_independence(recs, s)
        print(f"{s}: {n} games, A #1 hit {100 * ra:.1f}%, B #1 {100 * rb:.1f}%, both {100 * rab:.2f}% vs product of the "
              f"two rates {100 * prod:.2f}% (model {100 * eab:.2f}%)")

    print('\n## Pairing rules')
    res = {}
    for size in (2, 3):
        for s in seasons + ['all']:
            print(f"\n### {size}-leg, {s}\n| Rule | Combos | Nights with one | Per night | Hits | Hit % | Expected % | "
                  f"ROI at fair (SE) | Avg FD-like price | ROI at FD-like (SE) |\n|---|---|---|---|---|---|---|---|---|---|")
            for k, lab in RULES:
                z = evaluate(recs, k, size, s)
                res[(size, s, k)] = z
                if not z:
                    continue
                N = nn.get(s, sum(nn.values()))
                dec = z['dec']
                am = f"+{100 * (dec - 1):.0f}"
                print(f"| {k} {lab} | {z['n']} | {z['qn']} of {N} | {z['n'] / N:.1f} | {z['h']} | {100 * z['h'] / z['n']:.2f}% | "
                      f"{100 * z['e'] / z['n']:.2f}% | {100 * z['roi_fair']:+.0f}% ({100 * z['se_fair']:.0f}) | {am} | "
                      f"{100 * z['roi_fd']:+.0f}% ({100 * z['se_fd']:.0f}) |")

    print('\n## Live logs')
    for name, d in live_logs():
        print(name)
        for k, v in sorted(d.items()):
            print('  ', k, v)
    json.dump({f'{a}|{b}|{c}': v for (a, b, c), v in res.items() if v},
              open(os.path.join(HERE, 'out', 'fb_combo_research.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
