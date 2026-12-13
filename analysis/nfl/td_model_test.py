"""NFL TD model test (Tim 12/13/26: "We need to test our TD model as well").

Walk-forward test of the three TD models on every graded week (2025 Weeks 1-18 + 2026 through the last graded week):
  1. First TD chain model (first_td_model.walk): calibration, Brier / log loss vs simple baselines, #1 pick per game
     hit vs expected, either-pair (top-2 combo) hit, ROI at fair and at take-at (fair x1.2), and a component check:
     team-scores-first chance, player share of his team's first TD (by position and goal-line role).
  2. Anytime TD (td_model v2): calibration, Brier / log loss vs baselines, top pick per game, ROI at take-at, by position.
  3. 2+ TDs (Poisson from the anytime chance, x0.90 WR/TE only): calibration.
  4. Real FanDuel prices Tim logged in the Bet Tracker (analysis/reports/data/bets_snapshot.csv): flat $1 ROI and our
     chance vs the price.
  5. Holdout calibration (fit on 2025, test on 2026) for any piece that looks overconfident, like analysis/nba/tip_calib.py.

Writes out/td_model_test.txt and out/td_model_test.json. Read-only for the live picks: nothing in first_td_week.py,
build_tracker.py or the week outputs changes.

    python3 analysis/nfl/td_model_test.py
"""
import csv, json, math, os, sys, datetime
from collections import defaultdict
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import first_td_model as fm   # noqa: E402
import td_model as tm         # noqa: E402

OUT = os.path.join(HERE, 'out')
ROOT = os.path.dirname(os.path.dirname(HERE))
SNAP = os.path.join(ROOT, 'analysis', 'reports', 'data', 'bets_snapshot.csv')
TD2_MULT = 0.90
L = []
RES = {}


def say(s=''):
    L.append(s); print(s)


def ll(y, p, lo=0.002):
    y = np.asarray(y, float); p = np.clip(np.asarray(p, float), lo, 1 - lo)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def brier(y, p):
    return float(np.mean((np.asarray(p, float) - np.asarray(y, float)) ** 2))


def buckets(y, p, edges):
    y = np.asarray(y, float); p = np.asarray(p, float); out = []
    for a, b in zip(edges[:-1], edges[1:]):
        m = (p >= a) & (p < b)
        if m.sum():
            out.append((f'{a * 100:g}-{min(b, 1) * 100:g}%', int(m.sum()), float(p[m].mean()), float(y[m].mean())))
    return out


def ece(y, p, edges):
    b = buckets(y, p, edges); n = sum(x[1] for x in b)
    return sum(x[1] * abs(x[2] - x[3]) for x in b) / n if n else 0.0


def btable(title, y, p, edges):
    say(title)
    for b in buckets(y, p, edges):
        say(f'  {b[0]:>9} n={b[1]:5d}  pred {b[2] * 100:5.1f}%  actual {b[3] * 100:5.1f}%  ({(b[3] - b[2]) * 100:+.1f})')


def logit(p):
    p = np.clip(np.asarray(p, float), 1e-4, 1 - 1e-4)
    return np.log(p / (1 - p))


def platt(y, p, lam=0.5, iters=50):
    """Fit actual ~ sigmoid(a + b * logit(p)). Returns (a, b). b < 1 = model overconfident (spread too wide)."""
    x = logit(p); y = np.asarray(y, float); w = np.array([0.0, 1.0])
    X = np.column_stack([np.ones_like(x), x])
    for _ in range(iters):
        q = 1 / (1 + np.exp(-(X @ w)))
        g = X.T @ (q - y) + lam * (w - [0, 1])
        H = (X * (q * (1 - q))[:, None]).T @ X + lam * np.eye(2)
        s = np.linalg.solve(H, g); w -= s
        if np.abs(s).max() < 1e-9:
            break
    return float(w[0]), float(w[1])


def apply_platt(p, ab):
    return 1 / (1 + np.exp(-(ab[0] + ab[1] * logit(p))))


def roi(hits, probs, mult):
    """Flat $1 at price = (1/p) * mult (mult 1.0 = fair, 1.2 = take-at)."""
    r = [h * (mult / p) - 1 for h, p in zip(hits, probs)]
    return float(np.mean(r)) if r else 0.0


# ---------------------------------------------------------------- 1. first TD chain model
def first_td():
    G, dg, pgm = fm.load_tables()
    G = [g for g in G if g.get('first_td_kind')]           # graded games only
    rec = []                                                # stashed share-model inputs, in call order
    orig = fm.clogit_probs

    def spy(w, X):
        rec.append(X.copy())
        return orig(w, X)
    fm.clogit_probs = spy
    preds, *_ = fm.walk(G, dg, pgm)
    fm.clogit_probs = orig
    # attach inputs (exp of the logged shares) to each player in order of the walk loop
    i = 0
    for pr in preds:
        for t in (pr['game']['home'], pr['game']['away']):
            pl = [x for x in pr['players'] if x['team'] == t]
            if not pl:
                continue
            X = rec[i]; i += 1
            for x, row in zip(pl, X):
                for k in ('l_td', 'l_rz', 'l_gl'):
                    x[k] = math.exp(row[fm.PFEATS.index(k)]) - 0.01
    assert i == len(rec)

    # baseline: team = spread-implied split x (1 - league non-offense rate); share = running shrunk TD share of team TDs
    run = defaultdict(lambda: [0.0, 0.0])        # pid -> [player TDs, team TDs while on that team]
    posr = defaultdict(lambda: [0.0, 0.0])
    order = sorted(G, key=lambda g: (g['season'], g['week']))
    byweek = defaultdict(list)
    for g in order:
        byweek[(g['season'], g['week'])].append(g)
    base_share = {}
    for wk in sorted(byweek):
        for g in byweek[wk]:
            for t in (g['home'], g['away']):
                act = [p for p in pgm[g['game_id']] if p['team'] == t and p['pos'] in fm.SKILL and (p['snaps'] > 0 or p['car'] + p['tgt'] > 0)]
                raw = {}
                for p in act:
                    pr_ = posr[p['pos']]; prior = pr_[0] / pr_[1] if pr_[1] else 0.08
                    a, b = run[p['pid']]
                    raw[p['pid']] = (a + 3 * prior) / (b + 3)
                s = sum(raw.values()) or 1
                for k, v in raw.items():
                    base_share[(g['game_id'], k)] = 0.95 * v / s
        for g in byweek[wk]:
            for t in (g['home'], g['away']):
                pls = [p for p in pgm[g['game_id']] if p['team'] == t]
                ttd = sum(p['td'] for p in pls)
                for p in pls:
                    if p['pos'] in fm.SKILL:
                        run[p['pid']][0] += p['td']; run[p['pid']][1] += ttd
                        posr[p['pos']][0] += p['td']; posr[p['pos']][1] += ttd

    rows = []   # one row per player-game
    teams = []  # one row per team-game
    for pr in preds:
        g = pr['game']
        scorer = g['first_td_pid'] if g['first_td_kind'] in fm.OFF_KINDS else None
        ft = g['first_td_team'] if scorer else None
        ih, ia = pr['imp_home'] or 22, pr['imp_away'] or 22
        bt = {g['home']: 0.955 * ih / (ih + ia), g['away']: 0.955 * ia / (ih + ia)}
        mt = {g['home']: pr['p_home'], g['away']: pr['p_away']}
        for t in (g['home'], g['away']):
            teams.append(dict(season=g['season'], p=mt[t], base=bt[t], y=int(ft == t)))
        ranked = sorted(pr['players'], key=lambda x: -x['p'])
        for r, x in enumerate(ranked, 1):
            bs = base_share.get((g['game_id'], x['pid']), 0.0)
            rows.append(dict(season=g['season'], week=g['week'], gid=g['game_id'], pid=x['pid'], team=x['team'], pos=x['pos'],
                             rank=r, p=x['p'], share=x['share'], pteam=mt[x['team']], bteam=bt[x['team']], bshare=bs,
                             team_first=int(ft == x['team']), y=int(x['pid'] == scorer), l_gl=x['l_gl'], l_td=x['l_td']))
    w26 = max(r['week'] for r in rows if r['season'] == 2026)
    say(f'NFL TD model test, run {datetime.date.today()} (walk-forward, refit weekly on earlier games only)')
    say(f'Graded weeks: 2025 Weeks 1-18 + 2026 Weeks 1-{w26}. {len(preds)} games, {len(rows)} player-games.')
    say('')
    say('=' * 100)
    say('1. FIRST TD (chain model)')
    say('=' * 100)
    E = (0, .03, .06, .09, .12, .15, .20, 1.01)
    res = {}
    for lab, sel in (('All', lambda r: True), ('2025', lambda r: r['season'] == 2025), ('2026', lambda r: r['season'] == 2026)):
        sub = [r for r in rows if sel(r)]
        y = [r['y'] for r in sub]
        variants = {
            'model (chain team x share)': [r['p'] for r in sub],
            'baseline (spread team x TD share)': [r['bteam'] * r['bshare'] for r in sub],
            'model team x baseline share': [r['pteam'] * r['bshare'] for r in sub],
            'baseline team x model share': [r['bteam'] * r['share'] for r in sub],
        }
        say(f'-- {lab}: {len(sub)} player-games, {sum(y)} first TD scorers --')
        d = {}
        for k, p in variants.items():
            d[k] = dict(ll=ll(y, p), brier=brier(y, p), ece=ece(y, p, E))
            say(f'  {k:36s} log loss {d[k]["ll"]:.5f}  Brier {d[k]["brier"]:.6f}  calib err {d[k]["ece"] * 100:.2f} pts')
        res[lab] = d
        btable(f'  Calibration, model ({lab}):', y, variants['model (chain team x share)'], E)
    RES['first_td_scores'] = res

    # #1 pick per game, ROI at fair and take-at
    say('')
    say('#1 / #2 / #3 pick per game, hit vs expected, flat $1 ROI if every pick was bet at fair and at take-at (fair x1.2):')
    tops = {}
    for lab, sel in (('All', lambda r: True), ('2025', lambda r: r['season'] == 2025), ('2026', lambda r: r['season'] == 2026)):
        for rk in (1, 2, 3):
            sub = [r for r in rows if sel(r) and r['rank'] == rk]
            h = sum(r['y'] for r in sub); e = sum(r['p'] for r in sub)
            tops[f'{lab}_{rk}'] = dict(n=len(sub), hit=h, exp=e, roi_fair=roi([r['y'] for r in sub], [r['p'] for r in sub], 1.0),
                                       roi_take=roi([r['y'] for r in sub], [r['p'] for r in sub], 1.2))
            t = tops[f'{lab}_{rk}']
            say(f'  {lab:4s} #{rk}: {h}/{len(sub)} hit ({h / len(sub) * 100:.1f}%) vs expected {e:.1f} ({e / len(sub) * 100:.1f}%); '
                f'ROI at fair {t["roi_fair"] * 100:+.0f}%, at take-at {t["roi_take"] * 100:+.0f}%')
    RES['first_td_tops'] = tops
    say('  Read: ROI at take-at assumes FanDuel offered take-at; it shows what a 20% cushion is worth if our chances are right.')
    say('  Expected ROI at take-at for a perfectly calibrated model = +20%.')

    # either pair
    say('')
    say('Either Player (top-2 combo = our #1 + #2 in the game; P = pA + pB):')
    ep = {}
    for lab, yrs in (('All', (2025, 2026)), ('2025', (2025,)), ('2026', (2026,))):
        hits, ps = [], []
        for pr in preds:
            if pr['game']['season'] not in yrs:
                continue
            g = pr['game']; sc = g['first_td_pid'] if g['first_td_kind'] in fm.OFF_KINDS else None
            pairs, _ = fm.either_pairs(pr['players'])
            if pairs:
                ps.append(pairs[0]['p']); hits.append(int(sc in (pairs[0]['a']['pid'], pairs[0]['b']['pid'])))
        ep[lab] = dict(n=len(hits), hit=sum(hits), exp=float(np.sum(ps)), roi_take=roi(hits, ps, 1.2))
        say(f'  {lab:4s}: {sum(hits)}/{len(hits)} ({sum(hits) / len(hits) * 100:.1f}%) vs expected {np.mean(ps) * 100:.1f}%; '
            f'ROI at take-at {ep[lab]["roi_take"] * 100:+.0f}%')
    RES['either'] = ep

    # component check
    say('')
    say('COMPONENT CHECK (is one input overconfident, like the NBA tip %?)')
    TE = (0, .30, .36, .42, .48, .54, .60, 1.01)
    ty = [t['y'] for t in teams]
    btable('  A. Team scores the first offensive TD: model chance vs actual (all team-games)', ty, [t['p'] for t in teams], TE)
    say(f'     log loss model {ll(ty, [t["p"] for t in teams]):.5f} vs spread-only {ll(ty, [t["base"] for t in teams]):.5f}; '
        f'Brier {brier(ty, [t["p"] for t in teams]):.5f} vs {brier(ty, [t["base"] for t in teams]):.5f}')
    a25 = platt([t['y'] for t in teams if t['season'] == 2025], [t['p'] for t in teams if t['season'] == 2025])
    aall = platt(ty, [t['p'] for t in teams])
    say(f'     Platt slope (1.00 = calibrated, under 1 = overconfident): 2025 {a25[1]:.2f}, all {aall[1]:.2f}')
    comp = dict(team_slope_2025=a25[1], team_slope_all=aall[1])
    cond = [r for r in rows if r['team_first']]
    cy = [r['y'] for r in cond]
    SE = (0, .05, .10, .15, .20, .25, .30, .40, 1.01)
    btable('  B. Player share of his team\'s first TD, given his team scored it (model share vs actual):', cy, [r['share'] for r in cond], SE)
    s25 = platt([r['y'] for r in cond if r['season'] == 2025], [r['share'] for r in cond if r['season'] == 2025])
    sall = platt(cy, [r['share'] for r in cond])
    say(f'     Platt slope: 2025 {s25[1]:.2f}, all {sall[1]:.2f}. Log loss model share {ll(cy, [r["share"] for r in cond]):.5f} '
        f'vs baseline TD share {ll(cy, [r["bshare"] for r in cond]):.5f}')
    comp.update(share_slope_2025=s25[1], share_slope_all=sall[1])
    say('  C. Share by position (given team scored first): predicted sum vs actual first TDs')
    for pos in ('RB', 'WR', 'TE', 'QB'):
        sub = [r for r in cond if r['pos'] == pos]
        pe = sum(r['share'] for r in sub); h = sum(r['y'] for r in sub)
        top = [r for r in sub if r['share'] >= 0.25]
        say(f'     {pos}: expected {pe:6.1f}, actual {h:4d} ({h / pe:.2f}x); shares 25%+: n={len(top)} pred '
            f'{np.mean([r["share"] for r in top]) * 100 if top else 0:.1f}% actual {np.mean([r["y"] for r in top]) * 100 if top else 0:.1f}%')
        comp[f'pos_{pos}'] = dict(exp=pe, act=h)
    say('  D. Share by goal-line role (prior inside-5 share of team), given team scored first:')
    for lo_, hi_, nm in ((0, .10, 'GL share under 10%'), (.10, .25, 'GL 10-25%'), (.25, .40, 'GL 25-40%'), (.40, 2, 'GL 40%+')):
        sub = [r for r in cond if lo_ <= r['l_gl'] < hi_]
        if sub:
            pe = sum(r['share'] for r in sub); h = sum(r['y'] for r in sub)
            say(f'     {nm:20s} n={len(sub):5d} expected {pe:6.1f} actual {h:4d} ({h / pe:.2f}x)')
    say('  E. Player first TD chance by position (all player-games):')
    for pos in ('RB', 'WR', 'TE', 'QB'):
        sub = [r for r in rows if r['pos'] == pos]
        hi = [r for r in sub if r['p'] >= 0.12]
        say(f'     {pos}: pred {sum(r["p"] for r in sub):6.1f} vs actual {sum(r["y"] for r in sub):4d}; '
            f'12%+ picks n={len(hi)} pred {np.mean([r["p"] for r in hi]) * 100 if hi else 0:.1f}% actual {np.mean([r["y"] for r in hi]) * 100 if hi else 0:.1f}%')
    # holdout recalibration of the whole player chance (fit 2025, test 2026)
    say('')
    say('  F. Holdout check: Platt recalibration of the player chance, fit on 2025, tested on 2026:')
    r25 = [r for r in rows if r['season'] == 2025]; r26 = [r for r in rows if r['season'] == 2026]
    ab = platt([r['y'] for r in r25], [r['p'] for r in r25])
    y26 = [r['y'] for r in r26]; p26 = np.array([r['p'] for r in r26]); q26 = apply_platt(p26, ab)
    say(f'     fit a={ab[0]:+.3f} b={ab[1]:.3f}. 2026 log loss raw {ll(y26, p26):.5f} -> recal {ll(y26, q26):.5f}; '
        f'calib err {ece(y26, p26, E) * 100:.2f} -> {ece(y26, q26, E) * 100:.2f} pts')
    comp['player_platt_2025'] = ab
    comp['player_holdout'] = dict(ll_raw=ll(y26, p26), ll_recal=ll(y26, q26), ece_raw=ece(y26, p26, E), ece_recal=ece(y26, q26, E))
    # G. proposed fix: position share multipliers (fit 2025, test 2026), renormalized inside each team
    say('')
    say('  G. Proposed fix test: position multipliers on the share (actual / expected by position, fit on 2025 only),')
    say('     renormalized so each team\'s players keep the same total; team chance unchanged. Tested on 2026:')
    c25 = [r for r in cond if r['season'] == 2025]
    mult = {}
    for pos in ('RB', 'WR', 'TE', 'QB'):
        s = [r for r in c25 if r['pos'] == pos]
        e = sum(r['share'] for r in s); h = sum(r['y'] for r in s)
        mult[pos] = (h + 10) / (e + 10)       # light shrink toward 1
    say('     multipliers: ' + ', '.join(f'{k} x{v:.2f}' for k, v in mult.items()))
    adj = _pos_adjust(rows, mult)
    for lab, yr in (('2026 (holdout)', 2026), ('2025 (fit)', 2025)):
        sub = [r for r in rows if r['season'] == yr]
        yy = [r['y'] for r in sub]; p0 = [r['p'] for r in sub]; p1 = [adj[id(r)] for r in sub]
        h0 = _top1(sub, 'p'); h1 = _top1(sub, None, adj)
        say(f'     {lab}: log loss {ll(yy, p0):.5f} -> {ll(yy, p1):.5f}; Brier {brier(yy, p0):.6f} -> {brier(yy, p1):.6f}; '
            f'calib err {ece(yy, p0, E) * 100:.2f} -> {ece(yy, p1, E) * 100:.2f} pts; #1 pick hits {h0} -> {h1}')
    sub = [r for r in rows if r['season'] == 2026]
    btable('     2026 calibration after the fix:', [r['y'] for r in sub], [adj[id(r)] for r in sub], E)
    comp['pos_mult_2025'] = mult
    # H. team-first shrink (fit 2025 Platt on team chance, test 2026)
    t25 = [t for t in teams if t['season'] == 2025]; t26 = [t for t in teams if t['season'] == 2026]
    abt = platt([t['y'] for t in t25], [t['p'] for t in t25])
    yy = [t['y'] for t in t26]; p0 = np.array([t['p'] for t in t26]); p1 = apply_platt(p0, abt)
    say(f'  H. Team-first shrink (Platt fit 2025 b={abt[1]:.2f}), tested on 2026: log loss {ll(yy, p0):.5f} -> {ll(yy, p1):.5f}; '
        f'Brier {brier(yy, p0):.5f} -> {brier(yy, p1):.5f}')
    comp['team_platt_2025'] = abt
    comp['team_holdout'] = dict(ll_raw=ll(yy, p0), ll_recal=ll(yy, p1))
    RES['first_td_components'] = comp
    return rows, preds


def _pos_adjust(rows, mult):
    """share x position multiplier, renormalized inside each team-game to the same total. Returns {id(row): new p}."""
    grp = defaultdict(list)
    for r in rows:
        grp[(r['gid'], r['team'])].append(r)
    out = {}
    for rs in grp.values():
        tot = sum(r['share'] for r in rs)
        raw = [r['share'] * mult.get(r['pos'], 1.0) for r in rs]
        s = sum(raw) or 1
        for r, v in zip(rs, raw):
            out[id(r)] = r['pteam'] * v * tot / s
    return out


def _top1(rows, key, alt=None):
    g = defaultdict(list)
    for r in rows:
        g[r['gid']].append(r)
    val = (lambda r: r[key]) if alt is None else (lambda r: alt[id(r)])
    return sum(max(v, key=val)['y'] for v in g.values())


# ---------------------------------------------------------------- 2. anytime + 2+ TD
def anytime():
    games = tm.load_games()
    pos = json.load(open(os.path.join(tm.DATA, 'pos.json')))
    hist, st = tm.build_history(games, pos)
    # actual TD counts for 2+ TD
    tds = {}
    for g in games.values():
        for r in g['rows']:
            tds[(g.get('gid'), r['id'], g['season'], g['week'])] = r['rectd'] + r['rushtd']
    keys = sorted({r['key'] for r in hist if (r['key'][0] == 2025 and r['key'][1] >= 7) or (r['key'][0] == 2026 and r['key'][1] >= 2)})
    pf = tm.fit_predict(hist, keys, tm.FEATS)
    ps = tm.fit_predict(hist, keys, ['logit_sh', 'QB', 'WR', 'TE'])
    rows = [r for r in hist if id(r) in pf]
    # base rate by position (running, prior seasons + earlier weeks) as the simplest baseline
    posr = defaultdict(lambda: [0, 0]); base = {}
    for k in sorted({r['key'] for r in hist}):
        wk = [r for r in hist if r['key'] == k]
        for r in wk:
            a, b = posr[r['pos']]; base[id(r)] = (a + 2) / (b + 10)
        for r in wk:
            posr[r['pos']][0] += r['y']; posr[r['pos']][1] += 1
    y = np.array([r['y'] for r in rows], float)
    p = np.array([pf[id(r)] for r in rows])
    say('')
    say('=' * 100)
    say('2. ANYTIME TD (TD model v2)')
    say('=' * 100)
    w26 = max(r['key'][1] for r in rows if r['key'][0] == 2026)
    say(f'Player-games with 3+ prior games: 2025 Weeks 7-18 + 2026 Weeks 2-{w26}, n={len(rows)}, base TD rate {y.mean() * 100:.1f}%')
    E = (0, .1, .2, .3, .4, .5, .6, 1.01)
    res = {}
    for lab, sel in (('All', lambda r: True), ('2025', lambda r: r['key'][0] == 2025), ('2026', lambda r: r['key'][0] == 2026)):
        idx = [i for i, r in enumerate(rows) if sel(r)]
        yy = y[idx]; d = {}
        for nm, pp in (('model v2', p[idx]), ('baseline: shrunk hit rate only', np.array([ps[id(rows[i])] for i in idx])),
                       ('baseline: position rate', np.array([base[id(rows[i])] for i in idx]))):
            d[nm] = dict(ll=ll(yy, pp), brier=brier(yy, pp), ece=ece(yy, pp, E))
        res[lab] = d
        say(f'-- {lab} (n={len(idx)}) --')
        for nm, v in d.items():
            say(f'  {nm:32s} log loss {v["ll"]:.5f}  Brier {v["brier"]:.5f}  calib err {v["ece"] * 100:.2f} pts')
        btable(f'  Calibration, model ({lab}):', yy, p[idx], E)
    RES['anytime_scores'] = res
    say('  By position (pred vs actual TD rate; 40%+ picks):')
    bypos = {}
    for g_ in ('RB', 'QB', 'WR', 'TE'):
        idx = [i for i, r in enumerate(rows) if r['pos'] == g_]
        hi = [i for i in idx if p[i] >= 0.40]
        bypos[g_] = dict(n=len(idx), pred=float(p[idx].mean()), act=float(y[idx].mean()), n40=len(hi),
                         pred40=float(p[hi].mean()) if hi else 0, act40=float(y[hi].mean()) if hi else 0)
        b = bypos[g_]
        say(f'    {g_}: n={b["n"]:5d} pred {b["pred"] * 100:4.1f}% actual {b["act"] * 100:4.1f}%;  40%+: n={b["n40"]:4d} pred '
            f'{b["pred40"] * 100:4.1f}% actual {b["act40"] * 100:4.1f}%')
    RES['anytime_pos'] = bypos
    # top pick per game, ROI at take-at
    say('  Top anytime pick per game (highest chance), and every 40%+ RB/QB (Tim\'s rule), hit vs expected and ROI:')
    bygame = defaultdict(list)
    for i, r in enumerate(rows):
        bygame[(r['key'], r.get('gid') or (r['team'] + r['opp']))].append(i)
    tops = {}
    for lab, yr in (('All', None), ('2025', 2025), ('2026', 2026)):
        t1 = [max(v, key=lambda i: p[i]) for k, v in bygame.items() if yr is None or k[0][0] == yr]
        rq = [i for i, r in enumerate(rows) if r['pos'] in ('RB', 'QB') and p[i] >= 0.40 and (yr is None or r['key'][0] == yr)]
        for nm, ii in (('top pick', t1), ('RB/QB 40%+', rq)):
            hh = [int(y[i]) for i in ii]; pp = [p[i] for i in ii]
            tops[f'{lab}_{nm}'] = dict(n=len(ii), hit=sum(hh), exp=float(sum(pp)), roi_fair=roi(hh, pp, 1.0), roi_take=_roi_take_any(hh, pp))
            t = tops[f'{lab}_{nm}']
            say(f'    {lab:4s} {nm:11s}: {t["hit"]}/{t["n"]} ({t["hit"] / t["n"] * 100:.1f}%) vs expected {t["exp"] / t["n"] * 100:.1f}%; '
                f'ROI at fair {t["roi_fair"] * 100:+.0f}%, at take-at {t["roi_take"] * 100:+.0f}%')
    RES['anytime_tops'] = tops
    # holdout recal
    i25 = [i for i, r in enumerate(rows) if r['key'][0] == 2025]; i26 = [i for i, r in enumerate(rows) if r['key'][0] == 2026]
    ab = platt(y[i25], p[i25]); q = apply_platt(p[i26], ab)
    say(f'  Holdout Platt (fit 2025, test 2026): b={ab[1]:.3f}; 2026 log loss {ll(y[i26], p[i26]):.5f} -> {ll(y[i26], q):.5f}, '
        f'calib err {ece(y[i26], p[i26], E) * 100:.2f} -> {ece(y[i26], q, E) * 100:.2f} pts')
    RES['anytime_holdout'] = dict(ab=ab, ll_raw=ll(y[i26], p[i26]), ll_recal=ll(y[i26], q))

    # 2+ TDs
    say('')
    say('=' * 100)
    say('3. 2+ TDs (Poisson from the anytime chance, x0.90 WR/TE only since 12/13; make_ftd_cards.py)')
    say('=' * 100)
    lam = -np.log(1 - np.clip(p, 1e-4, 0.95))
    m2 = np.array([TD2_MULT if r['pos'] in ('WR', 'TE') else 1.0 for r in rows])
    p2 = m2 * (1 - np.exp(-lam) * (1 + lam))
    y2 = np.array([int(tds.get((r.get('gid'), r['id'], r['key'][0], r['key'][1]), 0) >= 2) for r in rows], float)
    E2 = (0, .02, .04, .06, .08, .10, .14, 1.01)
    btable(f'  Calibration (n={len(y2)}, {int(y2.sum())} games with 2+ TDs):', y2, p2, E2)
    for g_ in (('RB', 'QB'), ('WR', 'TE')):
        idx = [i for i, r in enumerate(rows) if r['pos'] in g_]
        hi = [i for i in idx if p2[i] >= 0.08]
        say(f'  {"/".join(g_)}: pred {p2[idx].mean() * 100:.1f}% actual {y2[idx].mean() * 100:.1f}%; 8%+ candidates n={len(hi)} pred '
            f'{p2[hi].mean() * 100 if hi else 0:.1f}% actual {y2[hi].mean() * 100 if hi else 0:.1f}%')
    hi = [i for i in range(len(rows)) if p2[i] >= 0.10]
    say(f'  2+ TD picks at 10%+ (the card candidates): {int(y2[hi].sum())}/{len(hi)} ({y2[hi].mean() * 100:.1f}%) vs pred {p2[hi].mean() * 100:.1f}%; '
        f'ROI at take-at {roi(list(y2[hi]), list(p2[hi]), 1.2) * 100:+.0f}%')
    ab2 = platt(y2[i25], p2[i25])
    say(f'  Holdout Platt (fit 2025, test 2026): b={ab2[1]:.3f}; 2026 log loss {ll(y2[i26], p2[i26]):.5f} -> '
        f'{ll(y2[i26], apply_platt(p2[i26], ab2)):.5f}')
    RES['td2'] = dict(n=len(y2), hits=int(y2.sum()), pred=float(p2.mean()), act=float(y2.mean()),
                      calib=buckets(y2, p2, E2), n10=len(hi), act10=float(y2[hi].mean()) if hi else 0, pred10=float(p2[hi].mean()) if hi else 0)
    return rows, p


def _roi_take_any(hits, probs):
    """td_model take_at: profit stretched 20% (works for minus prices too)."""
    out = []
    for h, q in zip(hits, probs):
        prof = (1 / min(max(q, 0.01), 0.99) - 1) * 1.2
        out.append(h * prof - (1 - h))
    return float(np.mean(out)) if out else 0.0


# ---------------------------------------------------------------- 4. real FanDuel prices from the Bet Tracker
def real_prices(any_rows, any_p):
    say('')
    say('=' * 100)
    say('4. REAL FANDUEL PRICES (Bet Tracker rows, NFL TD markets with a logged price and a result)')
    say('=' * 100)
    if not os.path.exists(SNAP):
        say('  no Bet Tracker snapshot; skip'); return
    by_name = defaultdict(list)
    for r, q in zip(any_rows, any_p):
        if r['key'][0] == 2026:
            by_name[(r['name'].lower(), r['key'][1])].append(q)
    out = {}
    for bt in ('Anytime TD', 'First TD', '2+ TDs'):
        rs = []
        for r in csv.reader(open(SNAP)):
            if len(r) < 9 or r[1] != 'NFL' or r[3] != bt or r[8] not in ('W', 'L') or not r[5].strip():
                continue
            try:
                o = float(r[5]); d = datetime.datetime.strptime(r[0], '%m/%d/%y').date()
            except ValueError:
                continue
            dec = 1 + o / 100 if o > 0 else 1 + 100 / -o
            wk = (d - datetime.date(2026, 9, 8)).days // 7 + 1
            nm = r[4].split(' anytime')[0].split(' first')[0].split(' 2+')[0].strip().lower()
            mp = by_name.get((nm, wk))
            rs.append(dict(date=r[0], name=nm, wk=wk, dec=dec, win=r[8] == 'W', placed=r[7], model=mp[0] if mp else None))
        if not rs:
            continue
        n = len(rs); w = sum(x['win'] for x in rs); pnl = sum((x['dec'] - 1) if x['win'] else -1 for x in rs)
        imp = np.mean([1 / x['dec'] for x in rs])
        say(f'  {bt}: {n} priced rows, {w}-{n - w}, flat $1 P&L {pnl:+.2f} (ROI {pnl / n * 100:+.0f}%), avg implied {imp * 100:.0f}%')
        m = [x for x in rs if x['model'] is not None]
        if m and bt == 'Anytime TD':
            above = [x for x in m if x['model'] * x['dec'] >= 1.0]
            below = [x for x in m if x['model'] * x['dec'] < 1.0]
            for lab, s in (('price at or above our fair', above), ('price shorter than our fair', below)):
                if s:
                    pl = sum((x['dec'] - 1) if x['win'] else -1 for x in s)
                    say(f'    {lab}: {len(s)} rows, {sum(x["win"] for x in s)} won, P&L {pl:+.2f}; our avg chance {np.mean([x["model"] for x in s]) * 100:.0f}% '
                        f'vs implied {np.mean([1 / x["dec"] for x in s]) * 100:.0f}%')
        out[bt] = dict(n=n, wins=w, pnl=pnl, implied=float(imp), matched=len(m))
    say('  Read: tiny samples (Tim logs few NFL prices). From here every NFL TD pick logs the FanDuel price (nfl_td_log.csv).')
    RES['real'] = out


if __name__ == '__main__':
    first_td()
    ar, ap = anytime()
    real_prices(ar, ap)
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, 'td_model_test.txt'), 'w').write('\n'.join(L) + '\n')
    json.dump(RES, open(os.path.join(OUT, 'td_model_test.json'), 'w'), indent=1, default=float)
    print(f'\nwrote {os.path.join(OUT, "td_model_test.txt")}')
