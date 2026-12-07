"""NBA double-double model (Tim 12/6: "lock in on the double double picks").

P(DD) per player = P(at least two of pts, reb, ast reach 10), from a correlated simulation:
  minutes  ~ Normal(projected, sd), with a small early-exit chance, shared by all three stats
  per-min rates: season (minute weighted) + last 10 (extra weight) + prior (last season or position mean)
  adjustments: game pace vs his team's pace, opponent pts / reb / ast allowed per possession,
               home / away, teammates out (vacated reb / ast / pts), blowout risk (spread trims minutes)
  each stat = Poisson(rate x minutes x g), g = correlated lognormal game multipliers (fitted on 2025-26)
  12/7: favorites' per-minute rates up (spread_rate), traded-in players cut teammates' shares (arrivals), favored-big
  logit bump, and a bet chance (model pulled halfway to his recent DD rate) that sets take-at (x1.1).

Commands
  python3 analysis/nba/dd_model.py backtest [--season 2026-27|2025-26|2024-25|both|all]  (both = 25-26 + 26-27, all = 24-25 too)
  python3 analysis/nba/dd_model.py picks --date 2026-12-07 [--per-game 2] [--log]
  python3 analysis/nba/dd_model.py grade --date 2026-12-06
Data: data/box_<season>.json (dd_data.py), data/games_<season>.json (ET dates), rosters.json,
injuries.json, lineups_<date>.json. Backtest write-up: analysis/nba/dd_backtest.md.
"""
import argparse, csv, json, math, os, sys
from collections import defaultdict
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, 'data')
OUT = os.path.join(HERE, 'out')
sys.path.insert(0, HERE)
import dd_data  # noqa: E402

# history seasons in order; the last one is the live season. 2023-24 is prior rates only (12/7), 2024-25 is
# the second out-of-sample test season (12/7). Seasons without a box cache are skipped.
ALL_SEASONS = ['2023-24', '2024-25', '2025-26', '2026-27']
SEASONS = [s for s in ALL_SEASONS if s == ALL_SEASONS[-1] or os.path.exists(os.path.join(DATA, f'box_{s}.json'))]
K_PRIOR = 400.0      # minutes of prior weight on per-minute rates (sweep 12/6: 250-600 about equal)
L10_W = 1.0          # extra weight on the last 10 games (they count twice)
TEAM_SHRINK = 20.0   # games of shrink on opponent / pace factors
HOME = {'pts': 1.012, 'reb': 1.01, 'ast': 1.02}
VAC_ALPHA = 0.55     # share of a missing regular's per-game stat that his teammates pick up (split by share)
BLOWOUT_B = 0.006    # starters lose this share of minutes per point of spread beyond BLOWOUT_T
BLOWOUT_T = 8.0
EXIT_P = 0.035       # chance of an early exit (injury, ejection): minutes ~ U(0, 0.6 x proj)
# game-level multiplier sd (log scale) and correlation pts/reb/ast, fitted on 2025-26 (fit command)
SIG = np.array([0.22, 0.24, 0.30])
CORR = np.array([[1.0, 0.05, 0.10], [0.05, 1.0, 0.0], [0.10, 0.0, 1.0]])
FIT_PATH = os.path.join(DATA, 'dd_fit.json')
if os.path.exists(FIT_PATH):
    _f = json.load(open(FIT_PATH))
    SIG = np.array(_f['sig']); CORR = np.array(_f['corr']); BLOWOUT_B = _f.get('blowout_b', BLOWOUT_B)
    EXIT_P = _f.get('exit_p', EXIT_P)
# final chance: logit(p) = CAL[0] + CAL[1] logit(sim) + CAL[2] logit(r), r = his DD rate this season in games with the
# same role (starter / bench), shrunk (dd + 0.9) / (n + 3); r = sim when he has under 5 such games (role change).
# Fitted on 2025-26 (logistic), tested out of sample on 2026-27 (12/6 backtest, dd_backtest.md).
CAL = (-0.0421, 0.4518, 0.6618)
SIG_SCALE = 1.5      # moment fit sd x1.5: best log loss on 2025-26 in the 12/6 sweep (projection error on top of game noise)
STATS = ('pts', 'reb', 'ast')
# experiment switches (12/7 improvement tests; dd_backtest.md "12/7 model tests"). Defaults = live model.
# KEPT 12/7: spread_rate 0.003 (fitted 2025-26: favorites' per-minute output runs higher), arrivals on.
# DROPPED 12/7 (no out-of-sample gain): fav_trim, trade (current-team minutes / rates), h2h, opponent center.
OPTS = dict(spread_rate=0.003, # per-minute rates x exp(-c x spread), spread from his team's view, clipped +-15
            fav_trim=1.0,      # blowout minutes trim multiplier for favored starters (1 = same as underdogs)
            trade=False,       # True: current-team minutes / role rate, old-team games half weight; 'min': minutes only
            arrivals=True,     # new arrivals (traded in, under 10 games) take a share of teammates' stats
            h2h=False)         # attach h2h / opponent-center features (calibration tests only)
FAV_BIG_BUMP = 0.198   # logit bump for bigs on 10+ point favorites (fitted 2025-26; 0.35-0.43 in the test seasons)
BET_SHRINK = 0.5       # bet chance: halfway (logit) from the model toward his recent DD rate (selection-bias fix, 12/7)
BET_CUSHION = 1.1      # take-at = bet-chance fair x1.1 (12/7; was model fair x1.2)


def american(p):
    p = min(max(p, 1e-4), 1 - 1e-4)
    return round(-100 * p / (1 - p)) if p >= 0.5 else round(100 * (1 - p) / p)


def am_str(a):
    return f'+{a}' if a > 0 else str(a)


def take_at(p, cushion=1.2):
    dec = cushion / p
    return round(100 * (dec - 1)) if dec >= 2 else round(-100 / (dec - 1))


# ---------------------------------------------------------------- history

def load_games():
    """Chronological list of games: dict(gid, season, date (ET), away, home, spread, total, rows)."""
    out = []
    for s in SEASONS:
        meta = json.load(open(os.path.join(DATA, f'games_{s}.json')))
        box = dd_data.load(s)
        for gid, g in box.items():
            d = meta.get(gid, {}).get('date') or g['date']
            rows = [dict(zip(dd_data.PL_KEYS, r)) for r in g['pl']]
            out.append(dict(gid=gid, season=s, date=d, away=g['away'], home=g['home'], spread=g['spread'],
                            total=g['total'], rows=rows, as_=g['as'], hs=g['hs']))
    out.sort(key=lambda x: (x['date'], x['gid']))
    return out


def poss(t):
    return t['fga'] + 0.44 * t['fta'] - t['oreb'] + t['tov']


class State:
    """Everything known before a given game."""

    def __init__(self):
        self.pl = defaultdict(list)      # pid -> list of logs
        self.tm = defaultdict(list)      # (season, team) -> list of team-game dicts
        self.lg = defaultdict(float)     # (season, key) -> sums
        self.pos_rates = {}

    def add(self, g):
        s = g['season']
        tot = {}
        for side in (g['away'], g['home']):
            rs = [r for r in g['rows'] if r['team'] == side]
            tot[side] = {k: sum(r[k] for r in rs) for k in ('pts', 'reb', 'ast', 'oreb', 'fga', 'fta', 'tov')}
        for side, opp in ((g['away'], g['home']), (g['home'], g['away'])):
            a, b = tot[side], tot.get(opp)
            if not b:
                continue
            p = (poss(a) + poss(b)) / 2
            self.tm[(s, side)].append(dict(date=g['date'], poss=p, pts=a['pts'], reb=a['reb'], ast=a['ast'],
                                           opts=b['pts'], oreb=b['reb'], oast=b['ast'],
                                           players=[r['id'] for r in g['rows'] if r['team'] == side and r['min'] > 0],
                                           starters=[r['id'] for r in g['rows'] if r['team'] == side and r['starter']]))
            self.lg[(s, 'n')] += 1; self.lg[(s, 'poss')] += p
            for k in STATS:
                self.lg[(s, k)] += a[k]
        for r in g['rows']:
            if r['min'] <= 0:
                continue
            dd = sum(r[k] >= 10 for k in STATS) >= 2
            self.pl[r['id']].append(dict(season=s, date=g['date'], team=r['team'], starter=r['starter'],
                                         opp=g['home'] if r['team'] == g['away'] else g['away'],
                                         min=r['min'], pts=r['pts'], reb=r['reb'], ast=r['ast'], dd=dd,
                                         pos=r['pos'], name=r['name']))

    def league(self, s):
        n = self.lg[(s, 'n')]
        if n < 30:   # early season: fall back to last season
            prev = SEASONS[SEASONS.index(s) - 1] if SEASONS.index(s) > 0 else None
            if prev and self.lg[(prev, 'n')] > 30:
                s = prev; n = self.lg[(s, 'n')]
        if n == 0:
            return dict(poss=99.0, pts=114.0, reb=44.0, ast=26.0)
        return {k: self.lg[(s, k)] / n for k in ('poss',) + STATS}

    def team_factors(self, s, team):
        """pace, and per-possession allowed factors (pts / reb / ast) vs league, shrunk."""
        L = self.league(s)
        gs = self.tm.get((s, team), [])
        n = len(gs)
        if n == 0:
            return dict(pace=L['poss'], pts=1.0, reb=1.0, ast=1.0, rpts=1.0, rreb=1.0, rast=1.0)
        w = n / (n + TEAM_SHRINK)
        pace = sum(x['poss'] for x in gs) / n
        P = sum(x['poss'] for x in gs)
        f = {'pace': L['poss'] + (pace - L['poss']) * w}
        for k, ok in (('pts', 'opts'), ('reb', 'oreb'), ('ast', 'oast')):
            allowed = sum(x[ok] for x in gs) / P / (L[k] / L['poss'])
            own = sum(x[k] for x in gs) / P / (L[k] / L['poss'])
            f[k] = 1 + (allowed - 1) * w
            f['r' + k] = own   # raw own per-possession output (for vacated shares)
        f['team_pg'] = {k: sum(x[k] for x in gs) / n for k in STATS}
        return f

    def regulars(self, s, team, date):
        """Players who have been regulars for team lately: avg min 22+ over their last 10 with team, 3+ of team's last 6 games."""
        gs = self.tm.get((s, team), [])[-6:]
        seen = defaultdict(int)
        for x in gs:
            for pid in x['players']:
                seen[pid] += 1
        out = []
        for pid, c in seen.items():
            if c < 3:
                continue
            logs = [l for l in self.pl[pid] if l['season'] == s and l['team'] == team][-10:]
            if logs and sum(l['min'] for l in logs) / len(logs) >= 22:
                out.append(pid)
        return out

    def arrivals(self, s, team, ids):
        """(pid, fade) for players in ids who joined team this season by trade and have under 10 games with it."""
        out = []
        for pid in ids:
            cur = [l for l in self.pl.get(pid, []) if l['season'] == s]
            if not cur or all(l['team'] == team for l in cur):
                continue
            n = sum(l['team'] == team for l in cur)
            if n < 10:
                out.append((pid, (10 - n) / 10))
        return out

    def pos_mean(self, pos):
        """League per-minute means by position (first season fallback)."""
        if pos not in self.pos_rates:
            return {'G': (0.48, 0.13, 0.17), 'F': (0.46, 0.20, 0.09), 'C': (0.45, 0.30, 0.08)}.get(pos, (0.46, 0.18, 0.11))
        return self.pos_rates[pos]

    def refresh_pos(self):
        acc = defaultdict(lambda: np.zeros(4))
        for pid, logs in self.pl.items():
            for l in logs[-40:]:
                acc[l['pos']] += np.array([l['min'], l['pts'], l['reb'], l['ast']])
        self.pos_rates = {p: tuple(v[1:] / v[0]) for p, v in acc.items() if v[0] > 500}


# ---------------------------------------------------------------- features

def project(st, pid, s, team, opp, home, spread, starter, missing, blowout=True, arrivals=()):
    """Projection dict for one player-game, or None if there is not enough history."""
    logs = st.pl.get(pid, [])
    cur = [l for l in logs if l['season'] == s]
    cur_all = cur
    traded = OPTS['trade'] and any(l['team'] != team for l in cur)
    here = cur
    if traded:
        here = [l for l in cur if l['team'] == team]
        if len(here) < 3:
            here = cur
        elif OPTS['trade'] != 'min':
            cur = here   # minutes, role rate and recent form from his current team only
    prev = [l for l in logs if l['season'] != s]
    if len(cur) < 3 and len(prev) < 10:
        return None
    pos = (cur or prev)[-1]['pos']
    # per-minute rates
    pm = st.pos_mean(pos)
    if prev:
        pv = prev[-60:]
        pmin = sum(l['min'] for l in pv)
        prior = [(sum(l[k] for l in pv) + 300 * pm[i]) / (pmin + 300) for i, k in enumerate(STATS)]
    else:
        prior = list(pm)
    l10 = cur[-10:]
    # per-minute rates: with the trade switch, old-team games this season count half
    rl = cur_all if traded else cur
    wt = [1.0 if (not traded or OPTS['trade'] == 'min' or l['team'] == team) else 0.5 for l in rl]
    smin = sum(w * l['min'] for w, l in zip(wt, rl)); lmin = sum(l['min'] for l in l10)
    rates = {}
    for i, k in enumerate(STATS):
        num = sum(w * l[k] for w, l in zip(wt, rl)) + L10_W * sum(l[k] for l in l10) + K_PRIOR * prior[i]
        den = smin + L10_W * lmin + K_PRIOR
        rates[k] = num / den
    # minutes: same-status games (starter / bench) this season, last 10 weighted
    same = [l for l in here if l['starter'] == starter] or [l for l in prev if l['starter'] == starter][-15:]
    if len(same) >= 2:
        last = same[-10:]
        mu = 0.6 * np.mean([l['min'] for l in last]) + 0.4 * np.mean([l['min'] for l in same])
        sd = float(np.std([l['min'] for l in last])) if len(last) >= 4 else 6.0
    else:
        base = cur or prev
        mu = np.mean([l['min'] for l in base[-10:]]) + (5.0 if starter else -5.0)
        sd = 6.5
    sd = float(min(max(0.5 * sd + 0.5 * 5.5, 4.0), 8.5))
    # teammates out: vacated minutes and stats, shared by this player's share of team output
    tf_self = st.team_factors(s, team)
    vac = {k: 0.0 for k in STATS}; vmin = 0.0
    tpg = tf_self.get('team_pg', {k: 1.0 for k in STATS})
    for m in missing:
        ml = [l for l in st.pl.get(m, []) if l['season'] == s][-10:]
        if not ml:
            continue
        vmin += np.mean([l['min'] for l in ml])
        for k in STATS:
            vac[k] += np.mean([l[k] for l in ml])
    # new arrivals (traded in, under 10 games here): their output comes out of teammates' shares, fading over 10 games
    if OPTS['arrivals']:
        for m, fade in arrivals:
            if m == pid:
                continue
            ml = [l for l in st.pl.get(m, []) if l['season'] == s][-10:]
            if not ml:
                continue
            vmin -= fade * np.mean([l['min'] for l in ml])
            for k in STATS:
                vac[k] -= fade * np.mean([l[k] for l in ml])
    mu = mu + max(-4.0, min(4.0, 0.08 * vmin))
    boost = {}
    for k in STATS:
        if tpg.get(k, 0) > 0 and vac[k] != 0:
            # his share of what is left, applied to VAC_ALPHA of the vacated stat
            share = rates[k] * mu / max(tpg[k] - vac[k], 1.0)
            boost[k] = max(0.7, 1 + VAC_ALPHA * share * vac[k] / max(rates[k] * mu, 0.5))
        else:
            boost[k] = 1.0
    # blowout: spread from his team's view; both sides lose starter minutes
    if blowout and spread is not None and starter:
        b = BLOWOUT_B * (OPTS['fav_trim'] if spread < 0 else 1.0)
        mu *= 1 - b * max(0.0, abs(spread) - BLOWOUT_T)
    mu = float(min(max(mu, 4.0), 42.0))
    # opponent and pace
    tf_opp = st.team_factors(s, opp)
    game_pace = (tf_self['pace'] + tf_opp['pace']) / 2
    pace_adj = game_pace / tf_self['pace']
    lam = {}
    sp_adj = math.exp(-OPTS['spread_rate'] * max(-15.0, min(15.0, spread))) if spread is not None else 1.0
    for k in STATS:
        lam[k] = rates[k] * pace_adj * tf_opp[k] * (HOME[k] if home else 1 / HOME[k]) * boost[k] * sp_adj
    n_cur = len(cur)
    dd_cur = sum(l['dd'] for l in cur)
    l10dd = sum(l['dd'] for l in l10)
    big = bool(lam['reb'] >= lam['ast'])
    same_cur = [l for l in cur if l['starter'] == starter]
    role_rate = ((sum(l['dd'] for l in same_cur) + 0.9) / (len(same_cur) + 3)) if len(same_cur) >= 5 else None
    extra = h2h_feats(st, pid, s, opp, logs) if OPTS['h2h'] else {}
    return dict(mu=mu, sd=sd, lam=lam, n=n_cur, base=(dd_cur / n_cur) if n_cur else None, traded=traded, spread=spread,
                **extra,
                l10=(l10dd / len(l10)) if l10 else None, dd_cur=dd_cur, big=big, pos=pos, role_rate=role_rate,
                proj={k: lam[k] * mu for k in STATS})


def h2h_feats(st, pid, s, opp, logs):
    """Test features (12/7): his DD record vs this opponent over this and last season, and the opponent's
    starting-center rebounding (reb per 36 of their most-used starting C / big over their last 10 games)."""
    i = SEASONS.index(s)
    ss = set(SEASONS[max(0, i - 1):i + 1])
    vs = [l for l in logs if l['season'] in ss and l.get('opp') == opp]
    oc = 0.0
    gs = st.tm.get((s, opp), [])[-10:]
    cnt = defaultdict(int)
    for x in gs:
        for q in x.get('starters', []):
            cnt[q] += 1
    best = None
    for q, c in cnt.items():
        ql = [l for l in st.pl.get(q, []) if l['season'] == s and l['team'] == opp][-10:]
        if not ql or ql[-1]['pos'] != 'C':
            continue
        m = sum(l['min'] for l in ql)
        if m > 0 and (best is None or c > best[0]):
            best = (c, 36 * sum(l['reb'] for l in ql) / m)
    if best:
        oc = best[1]
    return dict(h2h_n=len(vs), h2h_dd=sum(l['dd'] for l in vs), opp_c_reb36=oc)


def _lg(x):
    x = min(max(x, 1e-3), 1 - 1e-3)
    return math.log(x / (1 - x))


def final_p(sim, proj):
    """Calibrated mix of the simulation and his own same-role DD rate (CAL above), plus the favored-big bump."""
    rr = proj.get('role_rate')
    rr = sim if rr is None else rr
    z = CAL[0] + CAL[1] * _lg(sim) + CAL[2] * _lg(rr)
    sp = proj.get('spread')
    if proj.get('big') and sp is not None and sp <= -10:
        z += FAV_BIG_BUMP
    return 1 / (1 + math.exp(-z))


def recent_rate(base, l10, n):
    """His recent DD rate (60% season, 40% last 10, shrunk 4 games toward 35%); also the backtest's book proxy."""
    if not n:
        return 0.35
    q = (0.6 * base * n + 0.4 * l10 * min(n, 10) + 4 * 0.35) / (0.6 * n + 0.4 * min(n, 10) + 4)
    return min(max(q, 0.03), 0.97)


def bet_chance(p, base, l10, n):
    """Chance to use for betting (12/7): the model's DD % pulled halfway (logit) toward his recent rate. Picks with
    a big edge over his own rate hit well below the model in all three seasons (model 49% vs 38% on rule bets);
    this fixes it (bet chance 40% vs 39% hit). The shown DD % stays the calibrated model chance."""
    z = _lg(p) - BET_SHRINK * (_lg(p) - _lg(recent_rate(base, l10, n)))
    return 1 / (1 + math.exp(-z))


def sim_pdd(projs, n=4000, seed=7):
    """P(DD) for a list of projections, vectorized. Correlated lognormal multipliers + shared minutes."""
    rng = np.random.default_rng(seed)
    L = np.linalg.cholesky(CORR)
    out = []
    for p in projs:
        z = rng.standard_normal((n, 3)) @ L.T
        sg = SIG * SIG_SCALE
        g = np.exp(z * sg - sg ** 2 / 2)
        m = rng.normal(p['mu'], p['sd'], n)
        ex = rng.random(n) < EXIT_P
        m[ex] = rng.uniform(0, 0.6 * p['mu'], ex.sum())
        m = np.clip(m, 0, 48)
        hits = np.zeros(n)
        for i, k in enumerate(STATS):
            x = rng.poisson(p['lam'][k] * m * g[:, i])
            hits += x >= 10
        out.append(float((hits >= 2).mean()))
    return out


# ---------------------------------------------------------------- fit (2025-26 variance structure)

def fit():
    games = load_games()
    st = State(); rows = []; mins = []
    for i, g in enumerate(games):
        if i % 200 == 0:
            st.refresh_pos()
        for side, opp, home in ((g['away'], g['home'], False), (g['home'], g['away'], True)):
            spread = None if g['spread'] is None else (g['spread'] if home else -g['spread'])
            for r in g['rows']:
                if r['team'] != side or g['season'] != '2025-26':
                    continue
                p = project(st, r['id'], g['season'], side, opp, home, spread, r['starter'], [], blowout=False)
                if not p or p['n'] < 10:
                    continue
                if r['starter'] and spread is not None:
                    mins.append((p['mu'], r['min'], abs(spread)))
                if r['min'] < 20:
                    continue
                rows.append([r[k] / max(p['lam'][k] * r['min'], 0.3) for k in STATS] + [p['lam'][k] * r['min'] for k in STATS])
        st.add(g)
    a = np.array(rows)
    ratio, lam = a[:, :3], a[:, 3:]
    var = ratio.var(axis=0) - (1 / lam).mean(axis=0)
    sig = np.sqrt(np.log1p(np.maximum(var, 0.01)))
    resid = ratio - ratio.mean(axis=0)
    cov = np.cov(resid.T)
    cov[np.diag_indices(3)] = np.maximum(var, 0.01)
    d = np.sqrt(np.diag(cov))
    corr = np.clip(cov / np.outer(d, d), -0.9, 0.9)
    np.fill_diagonal(corr, 1.0)
    # blowout slope (minutes ratio vs spread, already includes current guess) and early exits
    mm = np.array(mins)
    ratio_m = mm[:, 1] / mm[:, 0]
    exit_p = float((ratio_m < 0.6).mean())
    close = ratio_m[mm[:, 2] < BLOWOUT_T].mean()
    xs = mm[:, 2] >= BLOWOUT_T
    # slope of the minutes ratio (vs close games) per point of spread beyond BLOWOUT_T
    dx = mm[xs, 2] - BLOWOUT_T
    blowout_b = float(max(0.0, -np.sum(dx * (ratio_m[xs] / close - 1)) / np.sum(dx * dx)))
    print(f'starter minutes ratio close {close:.3f}, {BLOWOUT_T}+ spread {ratio_m[xs].mean():.3f}; n {len(mm)}')
    # starters minutes in all (counts 0 if DNP not in box; real exits only)
    res = dict(sig=[round(float(x), 3) for x in sig], corr=[[round(float(x), 3) for x in r] for r in corr],
               blowout_b=round(blowout_b, 4), exit_p=round(min(exit_p, 0.06), 3), n=len(rows))
    print(json.dumps(res))
    json.dump(res, open(FIT_PATH, 'w'), indent=1)


# ---------------------------------------------------------------- backtest

BUCKETS = [(0.15, 0.2), (0.2, 0.3), (0.3, 0.4), (0.4, 0.5), (0.5, 0.6), (0.6, 0.7), (0.7, 1.01)]


def run_backtest(season_sel):
    games = load_games()
    st = State(); recs = []
    for i, g in enumerate(games):
        if i % 100 == 0:
            st.refresh_pos()
        if g['season'] == season_sel or (season_sel == 'both' and g['season'] in ('2025-26', '2026-27')):
            batch = []
            played = {r['id'] for r in g['rows'] if r['min'] > 0}
            for side, opp, home in ((g['away'], g['home'], False), (g['home'], g['away'], True)):
                spread = None if g['spread'] is None else (g['spread'] if home else -g['spread'])
                missing = [pid for pid in st.regulars(g['season'], side, g['date']) if pid not in played]
                arr = st.arrivals(g['season'], side, [r['id'] for r in g['rows'] if r['team'] == side and r['min'] > 0])
                for r in g['rows']:
                    if r['team'] != side or r['min'] <= 0:
                        continue
                    p = project(st, r['id'], g['season'], side, opp, home, spread, r['starter'], missing, arrivals=arr)
                    if not p or p['n'] < 5 or p['base'] < 0.15:
                        continue
                    y = sum(r[k] >= 10 for k in STATS) >= 2
                    batch.append((p, dict(season=g['season'], date=g['date'], gid=g['gid'], name=r['name'],
                                          team=side, y=int(y), base=p['base'], l10=p['l10'], big=p['big'],
                                          starter=r['starter'], pos=p['pos'], n=p['n'], spread=spread)))
            if batch:
                ps = sim_pdd([b[0] for b in batch], n=3000, seed=i)
                for (p, rec), q in zip(batch, ps):
                    rec['sim'] = q; rec['p'] = final_p(q, p)
                    rec['pb'] = bet_chance(rec['p'], p['base'], p['l10'], p['n']); recs.append(rec)
        st.add(g)
    return recs


def report(recs, label):
    y = np.array([r['y'] for r in recs]); p = np.array([r['p'] for r in recs]); b = np.array([r['base'] for r in recs])
    lines = [f'### {label}: {len(recs)} player-games (season DD rate 15%+, 5+ games played)', '',
             f'- DD hit rate {y.mean():.1%}; model mean {p.mean():.1%}; baseline mean {b.mean():.1%}',
             f'- Brier: model {np.mean((p - y) ** 2):.4f}, season-rate baseline {np.mean((b - y) ** 2):.4f}, '
             f'constant {np.mean((y.mean() - y) ** 2):.4f}',
             f'- Log loss: model {logloss(p, y):.4f}, baseline {logloss(b, y):.4f}', '',
             '| Model bucket | n | Model avg | Hit rate | Baseline avg (same rows) |', '|---|---|---|---|---|']
    for lo, hi in BUCKETS:
        m = (p >= lo) & (p < hi)
        if m.sum():
            lines.append(f'| {int(lo*100)}-{min(int(hi*100),100)}% | {m.sum()} | {p[m].mean():.1%} | {y[m].mean():.1%} | {b[m].mean():.1%} |')
    lines += ['', '| Baseline bucket | n | Baseline avg | Hit rate | Model avg (same rows) |', '|---|---|---|---|---|']
    for lo, hi in BUCKETS:
        m = (b >= lo) & (b < hi)
        if m.sum():
            lines.append(f'| {int(lo*100)}-{min(int(hi*100),100)}% | {m.sum()} | {b[m].mean():.1%} | {y[m].mean():.1%} | {p[m].mean():.1%} |')
    return lines


def logloss(p, y):
    p = np.clip(p, 0.01, 0.99)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def book_price(r, vig):
    """Estimated FanDuel Yes price (decimal). No historical DD odds on hand: assume the book's no-vig
    chance is the player's recent DD rate (60% season, 40% last 10, shrunk 4 games toward 35%),
    and the Yes side carries `vig` of margin."""
    q = recent_rate(r['base'], r['l10'], r['n'])
    return 1 / min(q * (1 + vig), 0.985)


def bet_sim(recs, vig=0.05, cushion=None, filt=None, key='pb'):
    """Bets where (chance) x price >= cushion. Default since 12/7: bet chance ('pb') with BET_CUSHION;
    key='p', cushion=1.2 is the old rule (model chance, fair x1.2)."""
    cushion = BET_CUSHION if cushion is None else cushion
    res = []
    for r in recs:
        if filt and not filt(r):
            continue
        dec = book_price(r, vig)
        if dec <= 1 / 0.75:   # -300 rule: skip anything shorter than -300
            continue
        if r[key] * dec >= cushion:
            res.append((dec, r['y'], r))
    if not res:
        return dict(n=0, w=0, roi=0.0, units=0.0)
    w = sum(y for _, y, _ in res)
    units = sum((d - 1) if y else -1 for d, y, _ in res)
    return dict(n=len(res), w=w, roi=units / len(res), units=units)


def RULE(r):
    """Current betting rule (dd_backtest.md): bigs, starters, model 35%+, spread under 10."""
    return r['big'] and r['starter'] and r['p'] >= 0.35 and (r['spread'] is None or abs(r['spread']) < 10)


TYPE_GROUPS = {'Bigs (reb path)': lambda r: r['big'], 'Guards/wings (ast path)': lambda r: not r['big'],
               'Starters': lambda r: r['starter'], 'Bench': lambda r: not r['starter'],
               'Spread 10+': lambda r: r['spread'] is not None and abs(r['spread']) >= 10,
               'Spread under 10': lambda r: r['spread'] is not None and abs(r['spread']) < 10,
               'Bigs, spread 10+': lambda r: r['big'] and r['spread'] is not None and abs(r['spread']) >= 10}


def type_rows(rr0):
    out = []
    for nm, f in TYPE_GROUPS.items():
        rr = [r for r in rr0 if f(r)]
        if not rr:
            continue
        y = np.array([r['y'] for r in rr]); p = np.array([r['p'] for r in rr]); b = np.array([r['base'] for r in rr])
        out.append(f'| {nm} | {len(rr)} | {p.mean():.1%} | {y.mean():.1%} | {np.mean((p-y)**2):.4f} | {np.mean((b-y)**2):.4f} |')
    return out


def cmd_backtest(a):
    out = []
    sets = {}
    sel = {'both': ['2026-27', '2025-26'], 'all': ['2026-27', '2025-26', '2024-25']}.get(a.season, [a.season])
    for s in sel:
        recs = run_backtest(s)
        sets[s] = recs
        out += report(recs, s) + ['']
        json.dump(recs, open(os.path.join(OUT, f'dd_backtest_{s}.json'), 'w'))
    allr = [r for v in sets.values() for r in v]
    if len(sets) > 1:
        out += report(allr, 'All tested seasons') + ['']
    # by type
    for s, rr0 in list(sets.items()) + ([('all tested', allr)] if len(sets) > 1 else []):
        out += [f'### By type ({s})', '', '| Group | n | Model avg | Hit | Brier model | Brier base |', '|---|---|---|---|---|---|']
        out += type_rows(rr0) + ['']
    out += ['### Bucket x type (all tested)', '', '| Group | Bucket | n | Model avg | Hit |', '|---|---|---|---|---|']
    for nm, f in (('Bigs', lambda r: r['big']), ('Guards/wings', lambda r: not r['big'])):
        rr = [r for r in allr if f(r)]
        for lo, hi in BUCKETS:
            m = [r for r in rr if lo <= r['p'] < hi]
            if m:
                out.append(f"| {nm} | {int(lo*100)}-{min(int(hi*100),100)}% | {len(m)} | {np.mean([r['p'] for r in m]):.1%} | {np.mean([r['y'] for r in m]):.1%} |")
    out += ['']
    out += ['### Betting sim (ESTIMATED prices; see note)', '',
            '| Filter | Vig | Bets | Won | Hit | ROI per $1 |', '|---|---|---|---|---|---|']
    filts = {'All at take-at': None, 'Bigs only': lambda r: r['big'], 'Guards only': lambda r: not r['big'],
             'Model 40%+': lambda r: r['p'] >= 0.4, 'Bigs, model 40%+': lambda r: r['big'] and r['p'] >= 0.4,
             'Model 20-40%': lambda r: 0.2 <= r['p'] < 0.4,
             'RULE: bigs, starters, 35%+, spread <10': RULE,
             'Rule but guards/wings': lambda r: (not r['big']) and r['starter'] and r['p'] >= 0.35
             and (r['spread'] is None or abs(r['spread']) < 10)}
    for nm, f in filts.items():
        for vig in (0.04, 0.07):
            for s, rr in list(sets.items()) + ([('all tested', allr)] if len(sets) > 1 else []):
                b = bet_sim(rr, vig=vig, filt=f)
                if b['n']:
                    out.append(f'| {nm} ({s}) | {int(vig*100)}% | {b["n"]} | {b["w"]} | {b["w"]/b["n"]:.0%} | {b["roi"]:+.1%} |')
    # calibration of the bets we would pick: shown model chance and bet chance vs hit (12/7)
    out += ['', '### Rule bets: chance vs hit (4% margin)', '',
            '| Set | Take-at basis | Bets | Model avg | Bet chance avg | Hit | ROI |', '|---|---|---|---|---|---|---|']
    for s, rr in list(sets.items()) + ([('all tested', allr)] if len(sets) > 1 else []):
        for basis, kw in (('bet chance x1.1 (12/7)', {}), ('model x1.2 (old)', dict(key='p', cushion=1.2))):
            sel = [r for r in rr if RULE(r) and book_price(r, 0.04) > 1 / 0.75
                   and r[kw.get('key', 'pb')] * book_price(r, 0.04) >= kw.get('cushion', BET_CUSHION)]
            if sel:
                u = sum((book_price(r, 0.04) - 1) if r['y'] else -1 for r in sel)
                out.append(f"| {s} | {basis} | {len(sel)} | {np.mean([r['p'] for r in sel]):.1%} | "
                           f"{np.mean([r['pb'] for r in sel]):.1%} | {np.mean([r['y'] for r in sel]):.1%} | {u / len(sel):+.1%} |")
    print('\n'.join(out))
    open(os.path.join(OUT, 'dd_backtest_tables.md'), 'w').write('\n'.join(out) + '\n')


# ---------------------------------------------------------------- live picks

def cmd_picks(a):
    import datetime as dt
    date = a.date
    st = State()
    for i, g in enumerate(load_games()):
        if g['date'] >= date:
            break
        st.add(g)
    st.refresh_pos()
    season = SEASONS[-1]
    rosters = json.load(open(os.path.join(DATA, 'rosters.json')))
    inj = json.load(open(os.path.join(DATA, 'injuries.json')))
    lp = os.path.join(DATA, f'lineups_{date}.json')
    lineups = json.load(open(lp)) if os.path.exists(lp) else {}
    sb = dd_data.get(dd_data.SCORE.format(date.replace('-', '')))
    rows_out = []
    for ev in sb.get('events', []):
        c = ev['competitions'][0]
        comp = {x['homeAway']: x['team']['abbreviation'] for x in c['competitors']}
        spread = None
        for o in c.get('odds', []) or []:
            if o.get('spread') is not None:
                try:
                    spread = float(o['spread'])
                except Exception:
                    pass
                break
        game = f"{comp['away']} @ {comp['home']}"
        cands = []
        out_ids = {pid for pid, v in inj.items() if v.get('status') in ('Out',) or 'ruled out' in v.get('note', '').lower()}
        for side, opp, home in ((comp['away'], comp['home'], False), (comp['home'], comp['away'], True)):
            sp = None if spread is None else (spread if home else -spread)
            five = set(lineups.get(side, {}).get('five', []))
            team_ids = [pid for pid, r in rosters.items() if r.get('tm') == side]
            missing = [pid for pid in st.regulars(season, side, date) if pid in out_ids or pid not in team_ids]
            arr = st.arrivals(season, side, [pid for pid in team_ids if pid not in out_ids])
            for pid in team_ids:
                if pid in out_ids:
                    continue
                logs = [l for l in st.pl.get(pid, []) if l['season'] == season]
                if five:
                    starter = rosters[pid]['name'] in five
                else:
                    starter = bool(logs) and sum(l['starter'] for l in logs[-5:]) >= 3
                p = project(st, pid, season, side, opp, home, sp, starter, missing, arrivals=arr)
                if not p:
                    continue
                q = inj.get(pid, {}).get('status', '')
                cands.append((p, dict(date=date, game=game, player=rosters[pid]['name'], team=side, starter=starter,
                                      status=q, spread=sp)))
        if not cands:
            continue
        ps = sim_pdd([x[0] for x in cands], n=8000)
        ps = [final_p(q, x[0]) for q, x in zip(ps, cands)]
        ranked = sorted(zip(ps, cands), key=lambda t: -t[0])
        for q, (p, meta) in ranked[:a.per_game]:
            fair = american(q)
            pb = bet_chance(q, p['base'], p['l10'], p['n'])
            ta = take_at(pb, BET_CUSHION)   # 12/7: bet chance fair x1.1 (selection-bias fix)
            note = []
            if fair < -300:
                note.append('shorter than -300: skip')
            if meta['status']:
                note.append(meta['status'])
            sp = meta['spread']
            ok = p['big'] and meta['starter'] and q >= 0.35 and (sp is None or abs(sp) < 10) and fair >= -300
            note.insert(0, 'BET-ELIGIBLE at take-at or longer' if ok else 'tracking')
            note.append('big' if p['big'] else 'guard/wing')
            note.append('starter' if meta['starter'] else 'bench')
            note.append(f"season DD {p['dd_cur']}/{p['n']}" if p['n'] else 'no games this season')
            note.append(f"bet chance {100 * pb:.0f}% (fair {am_str(american(pb))})")
            rows_out.append(dict(date=date, game=game, player=meta['player'], team=meta['team'], dd_pct=round(100 * q),
                                 fair=am_str(fair), take_at=am_str(ta),
                                 proj_pts_reb_ast='/'.join(f"{p['proj'][k]:.1f}" for k in STATS),
                                 note='; '.join(note) + f"; min {p['mu']:.0f}", result=''))
    for r in rows_out:
        print(f"{r['game']}: {r['player']} {r['dd_pct']}% fair {r['fair']} take {r['take_at']} ({r['proj_pts_reb_ast']}; {r['note']})")
    path = os.path.join(OUT, f'dd_picks_{date}.csv')
    with open(path, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows_out[0].keys()) if rows_out else ['date'], lineterminator='\n')
        w.writeheader(); w.writerows(rows_out)
    print('wrote', path)
    if a.log and rows_out:
        # replace this date's ungraded rows (STEP 2 rerun overwrites STEP 1), keep graded and other dates
        lp = os.path.join(OUT, 'dd_log.csv')
        fields = ['date', 'game', 'player', 'team', 'dd_pct', 'fair', 'take_at', 'proj_pts_reb_ast', 'note', 'result']
        old = list(csv.DictReader(open(lp))) if os.path.exists(lp) else []
        keep = [r for r in old if r['date'] != date or r['result']]
        graded = {r['player'] for r in keep if r['date'] == date}
        with open(lp, 'w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=fields, lineterminator='\n')
            w.writeheader(); w.writerows(keep)
            w.writerows(r for r in rows_out if r['player'] not in graded)
        print('logged to', lp)


# ---------------------------------------------------------------- grading

def _norm(s):
    import unicodedata
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return ''.join(ch for ch in s if ch.isalnum())


def cmd_grade(a):
    date = a.date
    import datetime as dt
    d0 = dt.date.fromisoformat(date)
    lines = {}
    for d in (d0,):
        for eid in dd_data.fetch_ids_for_date(d.strftime('%Y%m%d')):
            g = dd_data.parse(dd_data.get(dd_data.URL.format(eid)))
            for r in g['pl']:
                lines[_norm(r[1])] = dict(final=g['final'], pts=r[5], reb=r[6], ast=r[7], min=r[4])
            g_names = {_norm(r[1]) for r in g['pl']}
    lp = os.path.join(OUT, 'dd_log.csv')
    rows = list(csv.DictReader(open(lp)))
    for r in rows:
        if r['date'] != date or r['result']:
            continue
        x = lines.get(_norm(r['player']))
        if not x:
            r['result'] = 'Void (DNP)' if a.final else ''
            continue
        if not x['final']:
            continue
        dd = sum(x[k] >= 10 for k in STATS) >= 2
        r['result'] = f"{'W' if dd else 'L'} ({x['pts']}/{x['reb']}/{x['ast']})"
    with open(lp, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator='\n')
        w.writeheader(); w.writerows(rows)
    for r in rows:
        if r['date'] == date:
            print(f"{r['player']}: {r['dd_pct']}% -> {r['result'] or 'pending'}")


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest='cmd', required=True)
    sp.add_parser('fit')
    b = sp.add_parser('backtest'); b.add_argument('--season', default='both')
    p = sp.add_parser('picks'); p.add_argument('--date', required=True); p.add_argument('--per-game', type=int, default=2)
    p.add_argument('--log', action='store_true')
    g = sp.add_parser('grade'); g.add_argument('--date', required=True); g.add_argument('--final', action='store_true')
    a = ap.parse_args()
    {'fit': lambda a: fit(), 'backtest': cmd_backtest, 'picks': cmd_picks, 'grade': cmd_grade}[a.cmd](a)
