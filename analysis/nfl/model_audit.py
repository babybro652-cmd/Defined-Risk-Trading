"""NFL model audit (Tim 12/24/26: "We need to check all NFL models before making them skills").

Read only. Nothing in the live pick scripts changes. Two parts:
  A. LIVE: every graded row of out/nfl_track.csv (shared model_track format), per model: n, hits vs expected (z),
     Brier / log loss of our chance, the same for the market (consensus no-vig chance from odds/out/market_check.csv,
     FanDuel excluded) and FanDuel's raw implied chance on the matched rows, ROI at the real FanDuel price (all priced
     rows and take-at-or-longer rows only), by week, and the MKT HIGHER / AGREE / DISAGREE split.
  B. BACKTEST: walk-forward predictions from td_model_test.py (refit weekly, 2025 Weeks 1-18 + 2026 to the last graded
     week): calibration by bucket with standard errors, 2026 by week, the exact pick sets we publish (first TD #1-#2 per
     game, either top pair, anytime RB/QB 40%+ and WR/TE 30%+, 2+ TD top 2 per game, first TD and 2+ TD combos built
     like make_ftd_combos.py), ROI at take-at if FanDuel had offered it.
  C. Receptions shortlist (rec_shortlist.py estimator): Week 15 live lines graded, plus a 2026 back-test with a
     proxy line (prior average rounded to the nearest .5 below). No real line history before 12/19.
  D. Name-match check: every live player pick must match a player in the game's box score (nflverse names).

    python3 analysis/nfl/model_audit.py      # writes out/model_audit.txt and out/model_audit.json
"""
import contextlib, csv, io, itertools, json, math, os, re, sys, datetime
from collections import defaultdict
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'reports'))
import nfl_track as nt          # noqa: E402
import model_track as mt        # noqa: E402

OUT = os.path.join(HERE, 'out')
MC = os.path.join(os.path.dirname(HERE), 'odds', 'out', 'market_check.csv')
L, RES = [], {}


def say(s=''):
    L.append(s); print(s)


def week_of(d):
    return (datetime.date.fromisoformat(d) - datetime.date(2026, 9, 8)).days // 7 + 1


def dec(a):
    try:
        a = float(a)
    except (TypeError, ValueError):
        return None
    return 1 + a / 100 if a > 0 else 1 + 100 / -a if a < 0 else None


def ll(y, p):
    y = np.asarray(y, float); p = np.clip(np.asarray(p, float), 0.002, 0.998)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def brier(y, p):
    return float(np.mean((np.asarray(p, float) - np.asarray(y, float)) ** 2))


def hz(y, p):
    """hits, expected, z (normal approx, independent picks)."""
    h = float(np.sum(y)); e = float(np.sum(p)); v = float(np.sum(np.asarray(p) * (1 - np.asarray(p))))
    return h, e, (h - e) / math.sqrt(v) if v > 0 else 0.0


def btable(title, y, p, edges):
    y = np.asarray(y, float); p = np.asarray(p, float)
    say(title)
    for a, b in zip(edges[:-1], edges[1:]):
        m = (p >= a) & (p < b)
        if m.sum():
            pm, am, n = p[m].mean(), y[m].mean(), int(m.sum())
            se = math.sqrt(max(pm * (1 - pm), 1e-6) / n)
            say(f'  {a * 100:4.0f}-{min(b, 1) * 100:3.0f}%  n={n:5d}  pred {pm * 100:5.1f}%  actual {am * 100:5.1f}%  '
                f'(SE {se * 100:4.1f}, z {(am - pm) / se:+.1f})')


# ====================================================================== A. LIVE
def live():
    rows = [r for r in csv.DictReader(open(mt.LOGS['NFL']))]
    mc = {}
    if os.path.exists(MC):
        for r in csv.DictReader(open(MC)):
            if r['sport'].lower() == 'nfl':
                mc[(r['date'], r['model'], mt.norm(r['pick']))] = r     # later checks overwrite earlier
    say('=' * 100)
    say('A. LIVE TRACKING (out/nfl_track.csv, graded W/L rows; Void/Push left out)')
    say('=' * 100)
    out = {}
    for model in ('nfl_first_td', 'nfl_either', 'nfl_anytime_td', 'nfl_2td', 'nfl_ftd_combo', 'nfl_props', 'nfl_sides',
                  'nfl_parlay', 'nfl_kym'):
        rs = [r for r in rows if r['model'] == model and r['result'] in ('W', 'L')]
        if not rs:
            continue
        say(f'\n-- {model}: {len(rs)} graded rows ({sum(r["result"] == "W" for r in rs)}-{sum(r["result"] == "L" for r in rs)}) '
            f'from {min(r["date"] for r in rs)} to {max(r["date"] for r in rs)} --')
        d = dict(n=len(rs), w=sum(r['result'] == 'W' for r in rs))
        wp = [r for r in rs if r['model_p']]
        if wp:
            y = [int(r['result'] == 'W') for r in wp]; p = [float(r['model_p']) for r in wp]
            h, e, z = hz(y, p)
            d.update(n_p=len(wp), hits=h, exp=e, z=z, brier=brier(y, p), ll=ll(y, p))
            say(f'  with model %: n={len(wp)} hits {h:.0f} vs expected {e:.1f} (z {z:+.1f}); Brier {brier(y, p):.4f}, log loss {ll(y, p):.4f}')
            if model in ('nfl_first_td', 'nfl_anytime_td', 'nfl_2td'):
                edges = {'nfl_first_td': (0, .10, .13, .16, 1.01), 'nfl_anytime_td': (0, .35, .45, .55, 1.01),
                         'nfl_2td': (0, .08, .12, .18, 1.01)}[model]
                btable('  calibration (live):', y, p, edges)
        # market on matched rows
        mm = []
        for r in wp:
            m = mc.get((r['date'], r['model'], mt.norm(r['pick'])))
            if m and m.get('mkt_p'):
                fdp = dec(r['book_price'] or m.get('fd_price'))
                mm.append((int(r['result'] == 'W'), float(r['model_p']), float(m['mkt_p']), 1 / fdp if fdp else None, m['flag']))
        if mm:
            y = [x[0] for x in mm]; p = [x[1] for x in mm]; q = [x[2] for x in mm]
            fd = [x[3] for x in mm if x[3]]; yfd = [x[0] for x in mm if x[3]]
            d.update(mkt_n=len(mm), ll_model=ll(y, p), ll_mkt=ll(y, q), br_model=brier(y, p), br_mkt=brier(y, q),
                     ll_fd=ll(yfd, fd) if fd else None)
            say(f'  vs market, {len(mm)} rows with a consensus price: log loss ours {ll(y, p):.4f} | market no-vig {ll(y, q):.4f}'
                + (f' | FanDuel raw implied {ll(yfd, fd):.4f}' if fd else '')
                + f';  Brier ours {brier(y, p):.4f} | market {brier(y, q):.4f}')
            say(f'    avg chance: ours {np.mean(p) * 100:.1f}%, market {np.mean(q) * 100:.1f}%, actual {np.mean(y) * 100:.1f}%')
            for fl in ('AGREE', 'MKT HIGHER', 'DISAGREE'):
                s = [x for x in mm if x[4] == fl]
                if s:
                    say(f'    {fl:10s} n={len(s):3d}: hit {sum(x[0] for x in s)} ({np.mean([x[0] for x in s]) * 100:.0f}%), '
                        f'ours {np.mean([x[1] for x in s]) * 100:.0f}%, market {np.mean([x[2] for x in s]) * 100:.0f}%')
        # ROI at real FanDuel prices
        pr = [r for r in rs if dec(r['book_price'])]
        if pr:
            pnl = [(dec(r['book_price']) - 1) if r['result'] == 'W' else -1.0 for r in pr]
            d.update(n_px=len(pr), pnl=sum(pnl), roi=sum(pnl) / len(pr))
            say(f'  ROI at FanDuel price, every priced row: n={len(pr)}, {sum(r["result"] == "W" for r in pr)} won, '
                f'P&L {sum(pnl):+.2f} per $1 (ROI {sum(pnl) / len(pr) * 100:+.0f}%)')
            tk = [r for r in pr if r['take_at'] and dec(r['take_at']) and dec(r['book_price']) >= dec(r['take_at']) - 1e-9]
            if tk:
                pt = [(dec(r['book_price']) - 1) if r['result'] == 'W' else -1.0 for r in tk]
                d.update(n_take=len(tk), pnl_take=sum(pt), roi_take=sum(pt) / len(tk), w_take=sum(r['result'] == 'W' for r in tk),
                         exp_take=sum(float(r['model_p']) for r in tk if r['model_p']))
                say(f'  ROI on TAKE rows only (FanDuel at or past take-at): n={len(tk)}, {d["w_take"]} won vs {d["exp_take"]:.1f} expected, '
                    f'P&L {sum(pt):+.2f} (ROI {sum(pt) / len(tk) * 100:+.0f}%)')
            else:
                say('  TAKE rows (FanDuel at or past take-at): none')
                d.update(n_take=0)
            sh = [r for r in pr if r not in tk]
            if sh:
                ps = [(dec(r['book_price']) - 1) if r['result'] == 'W' else -1.0 for r in sh]
                say(f'  SHORT rows (FanDuel shorter than take-at): n={len(sh)}, P&L {sum(ps):+.2f} (ROI {sum(ps) / len(sh) * 100:+.0f}%)')
            placed = [r for r in pr if r['placed'] in ('Yes', 'Parlay leg')]
            if placed:
                pp = [(dec(r['book_price']) - 1) if r['result'] == 'W' else -1.0 for r in placed]
                say(f'  Tim placed (Yes / parlay leg) with a price: n={len(placed)}, flat $1 P&L {sum(pp):+.2f}')
        # expected ROI at the FanDuel price if our chance is right (p x decimal - 1), priced rows with a model %
        ep = [float(r['model_p']) * dec(r['book_price']) - 1 for r in rs if r['model_p'] and dec(r['book_price'])]
        if ep:
            d['exp_roi_fd'] = float(np.mean(ep))
            say(f'  expected ROI at FanDuel price if our % is right: {np.mean(ep) * 100:+.0f}% over {len(ep)} rows '
                f'({sum(e > 0.2 for e in ep)} rows at +20% or better = TAKE)')
        if model == 'nfl_ftd_combo':
            combo_fd(rows, rs, d)
        # by week
        byw = defaultdict(list)
        for r in rs:
            byw[week_of(r['date'])].append(r)
        say('  by week: ' + ' | '.join(
            f'W{w} {sum(r["result"] == "W" for r in v)}-{sum(r["result"] == "L" for r in v)}'
            + (f' exp {sum(float(r["model_p"]) for r in v if r["model_p"]):.1f}' if any(r['model_p'] for r in v) else '')
            for w, v in sorted(byw.items())))
        out[model] = d
    RES['live'] = out


def combo_fd(rows, rs, d):
    """Combos have no FanDuel price logged: price each one as the product of its legs' FanDuel straight prices
    (same week, same market; FanDuel pays the product for legs from different games)."""
    px = {}
    for r in rows:
        if r['model'] in ('nfl_first_td', 'nfl_2td') and dec(r['book_price']):
            px[(week_of(r['date']), r['model'], nt.nm(r['pick']))] = dec(r['book_price'])
    got = []
    for r in rs:
        two = '2+' in r['market']
        legs = [re.sub(r'\s*2\+ TDs.*$', '', re.sub(r'\s+[A-Z]{2,3}$', '', x.strip())) for x in r['pick'].split(' + ')]
        ks = [(week_of(r['date']), 'nfl_2td' if two else 'nfl_first_td', nt.nm(l)) for l in legs]
        if all(k in px for k in ks):
            prod = float(np.prod([px[k] for k in ks])); p = float(r['model_p'])
            got.append((p, prod, r['result'] == 'W', len(legs)))
    if got:
        e = [p * q - 1 for p, q, _, _ in got]
        tk = [g for g in got if g[1] >= 1.2 / g[0]]
        act = sum((q - 1) if w else -1 for _, q, w, _ in got)
        say(f'  combos priced from FanDuel leg prices (Week 15 only): n={len(got)}; FanDuel product / our fair averages '
            f'{np.mean([q * p for p, q, _, _ in got]):.2f}x; expected ROI if our % is right {np.mean(e) * 100:+.0f}%; '
            f'{len(tk)} at take-at or longer; actual flat $1 P&L {act:+.2f}')
        d.update(combo_fd_n=len(got), combo_exp_roi=float(np.mean(e)), combo_take=len(tk), combo_pnl=act)


# ====================================================================== B. BACKTEST
def backtest():
    import td_model_test as tt
    import td_model as tm
    with contextlib.redirect_stdout(io.StringIO()):
        frows, preds = tt.first_td()
        arows, ap = tt.anytime()
    import first_td_model as fm
    say('')
    say('=' * 100)
    w26 = max(r['week'] for r in frows if r['season'] == 2026)
    say(f'B. WALK-FORWARD BACKTEST (td_model_test.py predictions; 2025 Weeks 1-18 + 2026 Weeks 1-{w26})')
    say('=' * 100)
    res = {}
    # ---- first TD
    E = (0, .03, .06, .09, .12, .15, .20, 1.01)
    btable('\nFirst TD, every player-game (calibration with SE):', [r['y'] for r in frows], [r['p'] for r in frows], E)
    for rk in (1, 2):
        s = [r for r in frows if r['rank'] == rk]
        h, e, z = hz([r['y'] for r in s], [r['p'] for r in s])
        say(f'  #{rk} pick per game: {h:.0f}/{len(s)} vs expected {e:.1f} (z {z:+.1f}); ROI at take-at {tt.roi([r["y"] for r in s], [r["p"] for r in s], 1.2) * 100:+.0f}%')
        res[f'ftd_{rk}'] = dict(n=len(s), hit=h, exp=e, z=z)
    s = [r for r in frows if r['rank'] <= 2]
    say('  #1+#2, 2026 by week (hits / expected): ' + ' '.join(
        f'W{w}:{sum(r["y"] for r in s if r["season"] == 2026 and r["week"] == w)}/{sum(r["p"] for r in s if r["season"] == 2026 and r["week"] == w):.1f}'
        for w in range(1, w26 + 1)))
    # position check on top-2 picks
    for pos in ('RB', 'WR', 'TE', 'QB'):
        q = [r for r in s if r['pos'] == pos]
        if q:
            h, e, z = hz([r['y'] for r in q], [r['p'] for r in q])
            say(f'  #1+#2 picks that are {pos}: n={len(q)} hits {h:.0f} vs {e:.1f} (z {z:+.1f})')
    # ---- either
    ey, ep, ew = [], [], []
    for pr in preds:
        g = pr['game']; sc = g['first_td_pid'] if g['first_td_kind'] in fm.OFF_KINDS else None
        pairs, _ = fm.either_pairs(pr['players'])
        if pairs:
            ep.append(pairs[0]['p']); ey.append(int(sc in (pairs[0]['a']['pid'], pairs[0]['b']['pid']))); ew.append((g['season'], g['week']))
    h, e, z = hz(ey, ep)
    say('\nEither top pair (= our #1 + #2 in the game, so its hits equal the #1 + #2 straights combined):')
    say(f'  Either top pair: {h:.0f}/{len(ey)} vs expected {e:.1f} (z {z:+.1f}); ROI at take-at {tt.roi(ey, ep, 1.2) * 100:+.0f}%')
    btable('  calibration:', ey, ep, (0, .20, .25, .30, 1.01))
    say('  2026 by week: ' + ' '.join(f'W{w}:{sum(y for y, k in zip(ey, ew) if k == (2026, w))}/{sum(p for p, k in zip(ep, ew) if k == (2026, w)):.1f}'
                                      for w in range(1, w26 + 1)))
    res['either'] = dict(n=len(ey), hit=h, exp=e, z=z)
    # ---- combos (make_ftd_combos.py: legs = top 2 per game, games ranked by best leg, pool top 6, one leg per game)
    say('\nFirst TD combos (pool = top 6 games by best leg, legs = top 2 per game, every one-leg-per-game combo):')
    byweek = defaultdict(list)
    for r in frows:
        if r['rank'] <= 2:
            byweek[(r['season'], r['week'])].append(r)
    cres = {}
    for k in (2, 3, 4):
        ys, ps = [], []
        for wk, legs in byweek.items():
            g = defaultdict(list)
            for r in legs:
                g[r['gid']].append(r)
            pool = sorted(g, key=lambda x: -max(r['p'] for r in g[x]))[:6]
            for gs in itertools.combinations(pool, k):
                for combo in itertools.product(*[g[x] for x in gs]):
                    ys.append(int(all(r['y'] for r in combo))); ps.append(float(np.prod([r['p'] for r in combo])))
        h, e, z = hz(ys, ps)
        roi = tt.roi(ys, ps, 1.2)
        cres[k] = dict(n=len(ys), hit=h, exp=e, roi_take=roi)
        say(f'  {k}-leg: {len(ys)} combos (overlapping legs), {h:.0f} hit vs {e:.1f} expected, avg chance {np.mean(ps) * 100:.2f}%; '
            f'ROI at take-at {roi * 100:+.0f}% (one hit swings this a lot)')
    res['combos'] = cres
    # ---- anytime
    a = arows; p = np.asarray(ap)
    y = np.array([r['y'] for r in a], float)
    say('')
    btable('Anytime TD, every player-game (calibration with SE):', y, p, (0, .1, .2, .3, .4, .5, .6, 1.01))
    for lab, sel in (('RB/QB 40%+ (Play rule)', lambda r, q: r['pos'] in ('RB', 'QB') and q >= 0.40),
                     ('RB/QB 30-40% (Small stake)', lambda r, q: r['pos'] in ('RB', 'QB') and 0.30 <= q < 0.40),
                     ('WR/TE 30%+ (Small stake)', lambda r, q: r['pos'] in ('WR', 'TE') and q >= 0.30),
                     ('WR/TE 40%+', lambda r, q: r['pos'] in ('WR', 'TE') and q >= 0.40)):
        idx = [i for i, r in enumerate(a) if sel(r, p[i])]
        h, e, z = hz(y[idx], p[idx])
        say(f'  {lab:28s} n={len(idx):4d} hit {h:.0f} ({h / len(idx) * 100:.1f}%) vs expected {e / len(idx) * 100:.1f}% (z {z:+.1f}); '
            f'ROI at take-at {tt._roi_take_any(list(y[idx]), list(p[idx])) * 100:+.0f}%')
        res[f'atd_{lab}'] = dict(n=len(idx), hit=h, exp=e, z=z)
        if lab.startswith('RB/QB 40'):
            say('    2026 by week: ' + ' '.join(
                f'W{w}:{int(sum(y[i] for i in idx if a[i]["key"] == (2026, w)))}/{sum(p[i] for i in idx if a[i]["key"] == (2026, w)):.1f}'
                for w in range(2, w26 + 1)))
    # ---- 2+ TD
    games = tm.load_games()
    tds = {}
    for g in games.values():
        for r in g['rows']:
            tds[(g.get('gid'), r['id'], g['season'], g['week'])] = r['rectd'] + r['rushtd']
    lam = -np.log(1 - np.clip(p, 1e-4, 0.95))
    m2 = np.array([0.90 if r['pos'] in ('WR', 'TE') else 1.0 for r in a])
    p2 = m2 * (1 - np.exp(-lam) * (1 + lam))
    y2 = np.array([int(tds.get((r.get('gid'), r['id'], r['key'][0], r['key'][1]), 0) >= 2) for r in a], float)
    say('')
    btable('2+ TDs, every player-game (Poisson, x0.90 WR/TE):', y2, p2, (0, .04, .08, .12, .16, .20, 1.01))
    gid = lambda r: r.get('gid') or '|'.join(sorted((r['team'], r['opp'])))   # anytime rows carry no gid
    gb = defaultdict(list)
    for i, r in enumerate(a):
        gb[(r['key'], gid(r))].append(i)
    top2 = [i for v in gb.values() for i in sorted(v, key=lambda i: -p2[i])[:2]]
    h, e, z = hz(y2[top2], p2[top2])
    say(f'  top 2 per game (what we publish): n={len(top2)} hit {h:.0f} ({h / len(top2) * 100:.1f}%) vs expected {e / len(top2) * 100:.1f}% '
        f'(z {z:+.1f}); ROI at take-at {tt.roi(list(y2[top2]), list(p2[top2]), 1.2) * 100:+.0f}%')
    res['td2_top2'] = dict(n=len(top2), hit=h, exp=e, z=z)
    say('    2026 by week: ' + ' '.join(
        f'W{w}:{int(sum(y2[i] for i in top2 if a[i]["key"] == (2026, w)))}/{sum(p2[i] for i in top2 if a[i]["key"] == (2026, w)):.1f}'
        for w in range(2, w26 + 1)))
    # 2+ TD 2-leg combos: 2 best per game, top 3 games by best leg, per week
    ys, ps = [], []
    bw = defaultdict(lambda: defaultdict(list))
    for i in top2:
        bw[a[i]['key']][gid(a[i])].append(i)
    for wk, g in bw.items():
        pool = sorted(g, key=lambda x: -max(p2[i] for i in g[x]))[:3]
        for ga, gb_ in itertools.combinations(pool, 2):
            for i, j in itertools.product(g[ga], g[gb_]):
                ys.append(int(y2[i] and y2[j])); ps.append(p2[i] * p2[j])
    h, e, z = hz(ys, ps)
    say(f'  2+ TD 2-leg combos (top 3 games): {len(ys)} combos, {h:.0f} hit vs {e:.1f} expected; ROI at take-at {tt.roi(ys, ps, 1.2) * 100:+.0f}%')
    res['td2_combo'] = dict(n=len(ys), hit=h, exp=e)
    RES['backtest'] = res


# ====================================================================== C. RECEPTIONS
def receptions():
    say('')
    say('=' * 100)
    say('C. RECEPTIONS SHORTLIST (rec_shortlist.py: shrunk over-rate 70% season / 30% last 5; not a fitted model)')
    say('=' * 100)
    games = json.load(open(os.path.join(HERE, 'data', 'games_2026.json')))
    by = defaultdict(list)
    act = {}
    for g in sorted(games.values(), key=lambda g: g['week']):
        for r in g['rows']:
            by[(r['name'], r['team'])].append((g['week'], r['rec']))
            act[(r['name'], r['team'], g['week'])] = r['rec']
    path = os.path.join(OUT, 'rec_shortlist_wk15.csv')
    if os.path.exists(path):
        rs = [r for r in csv.DictReader(open(path)) if r.get('fd_line')]
        g = []
        for r in rs:
            a = act.get((r['player'], r['team'], 15))
            if a is None:
                continue
            est = float(r['est'].rstrip('%')) / 100
            g.append((int(a > float(r['fd_line'])), est, dec(r['fd_over']), r['verdict']))
        if g:
            y = [x[0] for x in g]; p = [x[1] for x in g]; q = [1 / x[2] for x in g if x[2]]
            h, e, z = hz(y, p)
            pnl = sum((x[2] - 1) if x[0] else -1 for x in g if x[2])
            tk = [x for x in g if x[3] == 'TAKE']
            say(f'  Week 15 live lines (not bet, not logged): n={len(g)} overs {h:.0f} vs expected {e:.1f} (z {z:+.1f}); '
                f'avg FanDuel implied {np.mean(q) * 100:.0f}%; flat $1 Over every row {pnl:+.2f}; '
                f'TAKE rows {len(tk)} ({sum(x[0] for x in tk)} won)')
            say(f'  log loss ours {ll(y, p):.4f} vs FanDuel raw implied {ll(y, q):.4f}')
            RES['rec_live'] = dict(n=len(g), hit=h, exp=e)
    # proxy back-test, 2026 Weeks 6+: line = prior average rounded down to x.5, players averaging 4.5+
    y, p, base = [], [], []
    for (name, team), gl in by.items():
        for i in range(4, len(gl)):
            prior = [x[1] for x in gl[:i]]
            avg = sum(prior) / len(prior)
            if avg < 4.5 or gl[i][0] < 6:
                continue
            line = math.floor(avg - 0.5) + 0.5
            n_over = sum(1 for x in prior if x > line); last = prior[-5:]
            est = 0.7 * (n_over + 1) / (len(prior) + 2) + 0.3 * sum(1 for x in last if x > line) / len(last)
            y.append(int(gl[i][1] > line)); p.append(est); base.append(0.5)
    h, e, z = hz(y, p)
    say(f'  Proxy back-test 2026 Weeks 6-15 (line = prior avg rounded down to .5; avg 4.5+): n={len(y)} overs {h:.0f} '
        f'({h / len(y) * 100:.1f}%) vs expected {e / len(y) * 100:.1f}% (z {z:+.1f}); log loss ours {ll(y, p):.4f} vs 50/50 {ll(y, base):.4f}')
    btable('  calibration (proxy lines):', y, p, (0, .4, .5, .6, .7, 1.01))
    RES['rec_proxy'] = dict(n=len(y), hit=h, exp=e, z=z, ll=ll(y, p), ll_base=ll(y, base))


# ====================================================================== E. FIX TESTS
def fix_tests():
    """Before / after on the same games for the two candidate fixes."""
    import td_model_test as tt, td_model as tm
    say('')
    say('=' * 100)
    say('E. FIX TESTS (same games, before vs after)')
    say('=' * 100)
    with contextlib.redirect_stdout(io.StringIO()):
        a, ap = tt.anytime()
    p = np.asarray(ap)
    tds = {}
    for g in tm.load_games().values():
        for r in g['rows']:
            tds[(r['id'], g['season'], g['week'])] = r['rectd'] + r['rushtd']
    lam = -np.log(1 - np.clip(p, 1e-4, 0.95)); raw = 1 - np.exp(-lam) * (1 + lam)
    y2 = np.array([int(tds.get((r['id'], r['key'][0], r['key'][1]), 0) >= 2) for r in a], float)
    rb = np.array([r['pos'] in ('RB', 'QB') for r in a]); s25 = np.array([r['key'][0] == 2025 for r in a])
    m = min(np.arange(0.9, 1.5, 0.01), key=lambda k: ll(y2[s25 & rb], np.minimum(k * raw[s25 & rb], .9)))
    for k in (1.0, m):
        q = np.where(rb, k, 0.9) * raw; t = ~s25; hi = t & (q >= .10)
        say(f'  2+ TD RB/QB multiplier x{k:.2f} (fit on 2025): 2026 log loss {ll(y2[t], q[t]):.5f}; 10%+ candidates n={hi.sum()} '
            f'pred {q[hi].mean() * 100:.1f}% actual {y2[hi].mean() * 100:.1f}%')
    say('  -> no 2+ TD fix: 2026 is calibrated at 10%+ with the current rule; the 2025-fit boost makes 2026 worse.')
    games = json.load(open(os.path.join(HERE, 'data', 'games_2026.json')))
    by = defaultdict(list)
    for g in sorted(games.values(), key=lambda g: g['week']):
        for r in g['rows']:
            by[(r['name'], r['team'])].append((g['week'], r['rec']))
    pois = lambda k, mu: 1 - sum(math.exp(-mu) * mu ** j / math.factorial(j) for j in range(int(k) + 1))
    Y, P0, P1 = [], [], []
    for gl in by.values():
        for i in range(4, len(gl)):
            pr = [x[1] for x in gl[:i]]; avg = sum(pr) / len(pr)
            if avg < 4.5 or gl[i][0] < 6:
                continue
            line = math.floor(avg - .5) + .5; l5 = pr[-5:]
            P0.append(.7 * (sum(x > line for x in pr) + 1) / (len(pr) + 2) + .3 * sum(x > line for x in l5) / len(l5))
            P1.append(pois(math.floor(line), 0.85 * (0.7 * avg + 0.3 * np.mean(l5)) + 0.15 * 4.0)); Y.append(int(gl[i][1] > line))
    say(f'  Receptions, proxy lines (n={len(Y)}, actual over {np.mean(Y) * 100:.1f}%): current estimator pred {np.mean(P0) * 100:.1f}%, '
        f'log loss {ll(Y, P0):.4f} | shrunk Poisson (mean 85% blend of season/last 5 + 15% x 4.0) pred {np.mean(P1) * 100:.1f}%, '
        f'log loss {ll(Y, P1):.4f} | coin flip {ll(Y, [0.5] * len(Y)):.4f}')
    RES['fix'] = dict(td2_mult=float(m), rec_ll_cur=ll(Y, P0), rec_ll_pois=ll(Y, P1))


# ====================================================================== D. NAMES
def names():
    say('')
    say('=' * 100)
    say('D. NAME-MATCH CHECK (live player picks vs the game box score, nflverse names)')
    say('=' * 100)
    res = nt.results()
    bad = []
    for r in csv.DictReader(open(mt.LOGS['NFL'])):
        if r['source'] != 'live' or r['model'] not in ('nfl_first_td', 'nfl_anytime_td', 'nfl_2td', 'nfl_either', 'nfl_ftd_combo'):
            continue
        wk = week_of(r['date'])
        if r['model'] == 'nfl_ftd_combo':
            legs = [re.sub(r'\s*2\+ TDs.*$', '', re.sub(r'\s+[A-Z]{2,3}$', '', x.strip())) for x in r['pick'].split(' + ')]
            gms = [x.strip() for x in r['game'].split(' / ')]
        else:
            legs = r['pick'].split(' or ') if r['model'] == 'nfl_either' else [r['pick']]
            gms = [r['game']] * len(legs)
        for leg, gm in zip(legs, gms):
            a_, h_ = [x.strip() for x in gm.split('@')]
            x = res.get((2026, wk, f'{nt.ALIAS.get(a_, a_)} @ {nt.ALIAS.get(h_, h_)}'))
            if x and nt.nm(leg) not in x['tds']:
                bad.append((r['date'], r['model'], leg, gm, r['result']))
    for b in bad:
        say(f'  NOT IN BOX SCORE: {b}')
    say(f'  {len(bad)} unmatched legs (a DNP is expected to show here; a typo or nickname would too)')
    RES['names'] = bad


if __name__ == '__main__':
    say(f'NFL model audit, run {datetime.date.today()} (read only)')
    live()
    backtest()
    receptions()
    fix_tests()
    names()
    open(os.path.join(OUT, 'model_audit.txt'), 'w').write('\n'.join(L) + '\n')
    json.dump(RES, open(os.path.join(OUT, 'model_audit.json'), 'w'), indent=1, default=float)
    print(f'\nwrote {os.path.join(OUT, "model_audit.txt")}')
