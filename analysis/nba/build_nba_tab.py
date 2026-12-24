#!/usr/bin/env python3
"""Build the NBA tab of Tim's Bet Tracker sheet (first basket, tip-off, points and threes).

Usage:
  python3 analysis/nba/build_nba_tab.py                  # slate = next game day from today (ET)
  python3 analysis/nba/build_nba_tab.py --date 2026-10-20
  python3 analysis/nba/build_nba_tab.py --fb-model fp    # the 11/5 model (first points + shot type, no chain)
  python3 analysis/nba/build_nba_tab.py --fb-model fg    # the 11/2 model (first made FG target, no shot type)

Slate rule: the first date on or after --date with NBA games. Before the regular season starts,
preseason dates are skipped and the slate is opening night (preseason starters are not real).

Data (all ESPN, free, no key):
  - site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates=YYYYMMDD (schedule)
  - .../summary?event=<id> (boxscore with starters, play-by-play with jump ball and every shot)
  - .../teams, .../teams/<id>/roster (current teams), .../injuries
  Parsed games are cached in data/games_<season>.json, so reruns only fetch new games.
  cdn.nba.com and stats.nba.com are blocked from here (403 / timeout) and are not used.

Output:
  out/sheet_values.json  {"NBA": [[...], ...], "meta": {...}}  ready for the Sheets connector
  out/nba_tab.csv        same grid as CSV
  out/shortlist.md       the slate's shortlist as text
"""
import argparse, csv, datetime as dt, json, os, re, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, 'data')
OUT = os.path.join(HERE, 'out')
ET = ZoneInfo('America/New_York')
B = 'https://site.api.espn.com/apis/site/v2/sports/basketball/nba'
LAST, CUR = '2025-26', '2026-27'
SEASONS = {LAST: (dt.date(2025, 10, 21), dt.date(2026, 4, 12)),
           CUR: (dt.date(2026, 10, 1), dt.date(2027, 4, 12))}
W_DEFAULT = 3       # one 2026-27 regular-season game counts as this many 2025-26 games
UA = {'User-Agent': 'Mozilla/5.0'}
PTS_LINES = (9.5, 14.5, 19.5, 24.5)
THREE_LINES = (0.5, 1.5, 2.5, 3.5)
POS = ('G', 'F', 'C')

# ---------- first-basket model v2 (10/21/26; see README "How numbers are computed") ----------
# Each knob was checked in backtest_fb.py (2025-26 walk-forward plus 10/20/26).
V2 = {'w_shot': 0.5,      # share = (1 - w) x first-FG share + w x first-shot share x (his FG% / league FG%)
      'fg_k': 150,        # FG% shrunk toward league with 150 pseudo attempts
      'def_k': 120,       # defense-by-position rate shrunk toward league with 120 pseudo games
      'def_cap': 0.15,    # defense multiplier kept within 0.85 to 1.15
      'norm': 1.0,        # 1 = the five starters' shares are rescaled to sum to the league starter rate (injury ripple)
      'starter_sum': 0.99,
      'ramp_n': 5,        # 26-27 weight ramps from 1x at 0 starts with his current team to the full B3 weight at 5
      'k_new': 10,        # extra pseudo starts for a player with few starts in the data (any team) ...
      'settle_n': 10,     # ... fading to 0 at 10 starts, both seasons (a team-only count hurt traded regulars)
      'w3': 0.5}          # 11/2/26: share = 0.5 x the above + 0.5 x first-3-FGA share (his share of his team's first 3
                          # FGA per start, shrunk toward 1 in 5 like the others). first3.py; backtest_fb.py --first3


# First points model (11/5/26, Tim approved the backtest; backtest_fix.py, README "Model change 11/5/26").
# FanDuel settles first basket on the first POINTS, free throws included. Default since 11/5 (--fb-model fp):
#  fit_fp   the first-score share counts his team's first POINTS (tp1) instead of its first made FG (t1), and the
#           tip-winner-scores-first rate is taken on first points
#  w_shot3  0.7 of the share comes from a shot-type term, normalized per team: early FGA share (0.5 first shot + 0.5
#           first 3 FGA) x [sum over rim / j2 / 3 of his FGA mix (shrunk to his position, k_mix attempts) x his make
#           rate there (shrunk to league, k_fg attempts) + FT trips per FGA (k_ftr FGA) x trip scoring rate (k_fts)]
# opening.py caches each game's team first points scorer and the shot-type box (data/opening_<season>.json).
FP = {'fit_fp': True, 'w_shot3': 0.7, 'k_mix': 30, 'k_fg': 40, 'k_ftr': 100, 'k_fts': 20}
FB_MODEL = {'name': 'chain'}   # 'fp' = the 11/5 model, 'fg' = the 11/2 model (set by --fb-model)
TEAM_FB = {'name': 'chain'}   # 12/24/26: team FB % source (main --team-fb)
JUMPER_RULE = {'name': 'costart'}   # 11/19/26 diagnostic: 'costart' (default) or 'old' (set by --jumper-rule)
# Chain model (11/5/26 evening, Tim's idea; chain_model.py, backtest_chain.py, README "Model change 11/5/26 (chain)"):
# the opening is played possession by possession (tip, shooter, make / FT trip, offensive rebound, putback,
# turnover) until someone scores. Default since 11/5. Needs data/chain_<season>.json (chain_data.py).
CHF = ('OR', 'PA', 'PM', 'trT', 'trS', 'cFGA')
BX = ('rA', 'rM', 'jA', 'jM', 'tA', 'tM', 'ftT', 'ftS')   # rim / j2 / 3 attempts and makes, FT trips, trips scored
CNT = ('gs', 't1', 'tp1', 'sh1', 'fgm', 'fga', 'f3', 'gs3') + BX


# Jumper fix (10/30/26, Tim approved; report analysis/reports/2026-10-30-picks-vs-startool.md): the tip jumper's share of
# his team's first FG x1.2 when his team wins the tip, x0.95 when it loses (the other four rescaled so the team total
# holds), priced pregame through our tip chance. Backtest: python3 analysis/nba/backtest_fb.py --jumper
JB = {'win': 1.2, 'lose': 0.95, 'cap': 0.9}
# Top-end shrink (10/30/26): starters' final chances in a game are raised to the power TOP['temp'] and rescaled to the
# same total, which pulls 15%+ chances in (they ran 1-3 points hot) and lifts the under-8% names. 0.8 is the 2025-26
# log-loss optimum (flat from 0.75 to 0.8; the report's guess was about 0.9). Set from the --jumper backtest.
TOP = {'temp': 0.8}
# Tip calibration (12/13/26, Tim approved; tip_calib.py, README "Tip calibration 12/13/26"). Our jumper-vs-jumper tip %
# ran hot: 70%+ favorites won 53 of 85 (62%) 11/4-12/12. logit(p) x b pulls it toward 50%; b 0.5 = fit out of sample
# (leave-one-date-out 0.41-0.50, fit before 11/29 0.50). 60% -> 55%, 70% -> 60%, 80% -> 67%, 90% -> 75%.
# Every tip % the build prints and every chance priced from it (chain, team first, fair, take-at) uses the calibrated tip.
# --tip-b 1 rebuilds with the old raw tip.
TIP_CAL = {'b': 0.5}


def tip_cal(p, b=None):
    """Calibrated chance the team wins the opening tip from the raw jumper-vs-jumper log5 chance."""
    b = TIP_CAL['b'] if b is None else b
    p = min(max(p, 1e-6), 1 - 1e-6)
    return 1 / (1 + ((1 - p) / p) ** b)


def jumper_split(sh, j, ptip, af, jb=JB):
    """sh: pid -> share of his team's first FG (sums to about 0.99). j: the team's tip jumper. ptip: chance the team
    wins the tip. af: chance the tip winner scores first. Returns pid -> chance he makes the game's first FG."""
    S = sum(sh.values())
    out = dict.fromkeys(sh, 0.0)
    for p_scen, b in ((ptip * af, jb['win']), ((1 - ptip) * (1 - af), jb['lose'])):
        s2 = sh
        if j in sh and S > sh[j]:
            sj = min(sh[j] * b, S * jb['cap'])
            k = (S - sj) / (S - sh[j])
            s2 = {p: (sj if p == j else v * k) for p, v in sh.items()}
        for p, v in s2.items():
            out[p] += p_scen * v
    return out


def shrink_top(probs, temp=None):
    """probs: pid -> first-FG chance for one game's starters. Power temp (< 1 flattens), same total."""
    t = TOP['temp'] if temp is None else temp
    if t == 1 or not probs:
        return dict(probs)
    tot = sum(probs.values())
    pw = {p: v ** t for p, v in probs.items()}
    f = tot / sum(pw.values())
    return {p: v * f for p, v in pw.items()}


def cur_weight(w, n_cur, prm=V2):
    """26-27 game weight for one player: full weight only after prm['ramp_n'] 26-27 starts with his current team."""
    return 1 + (w - 1) * min(n_cur, prm['ramp_n']) / prm['ramp_n']


def v1_share(t1, gs, k=10):
    return (t1 + k / 5) / (gs + k)   # shrink toward 1 in 5 with k pseudo starts (10 by default)


def v2_shares(players, allow, allow_n, lg, prm=V2):
    """players: list of dicts with weighted counts gs, t1, sh1, fgm, fga and pos ('G'/'F'/'C').
    allow / allow_n: the opponent's first FGs allowed by position and games counted. lg: {'fg': league FG%,
    'pos': {pos: league share of team first FGs}}. Returns (shares, defense multipliers, raw v1 shares).
    First points model (prm has FP's keys, 11/5/26): lg also needs 'kfg' (league make rate rim / j2 / 3), 'pmix'
    ({pos: FGA mix rim / j2 / 3}), 'ftr' (FT trips per FGA) and 'fts' (share of trips that score)."""
    w, out, mults, raw, shot = prm['w_shot'], [], [], [], []
    for p in players:
        kp = 10   # few starts in the data (new starter): shrink harder toward 1 in 5
        if 'n_starts' in p and prm.get('k_new'):
            kp += prm['k_new'] * max(0, 1 - p['n_starts'] / prm['settle_n'])
        p = {k: p.get(k, 0) for k in CNT} | {'pos': p.get('pos', '')}
        s1 = v1_share(p['tp1' if prm.get('fit_fp') else 't1'], p['gs'], kp)
        s2 = v1_share(p['sh1'], p['gs'], kp)
        fg = (p['fgm'] + prm['fg_k'] * lg['fg']) / (p['fga'] + prm['fg_k'])
        a = (1 - w) * s1 + w * s2 * fg / lg['fg']
        if prm.get('w3'):   # first-3-FGA share test (11/2/26, backtest_fb.py --first3)
            s3 = v1_share(p['f3'] / 3, p['gs3'], kp)
            a = (1 - prm['w3']) * a + prm['w3'] * s3 * (fg / lg['fg'] if prm.get('f3_fg') else 1)
        if prm.get('w_shot3'):   # shot-type term (11/5/26)
            s3 = v1_share(p['f3'] / 3, p['gs3'], kp)
            ps = p['pos'] if p['pos'] in POS else 'F'
            A, M = (p['rA'], p['jA'], p['tA']), (p['rM'], p['jM'], p['tM'])
            km, kf = prm['k_mix'], prm['k_fg']
            mix = [(A[i] + km * lg['pmix'][ps][i]) / (sum(A) + km) for i in range(3)]
            mk = [(M[i] + kf * lg['kfg'][i]) / (A[i] + kf) for i in range(3)]
            ftr = (p['ftT'] + prm['k_ftr'] * lg['ftr']) / (sum(A) + prm['k_ftr'])
            fts = (p['ftS'] + prm['k_fts'] * lg['fts']) / (p['ftT'] + prm['k_fts'])
            shot.append((0.5 * s2 + 0.5 * s3) * (sum(x * y for x, y in zip(mix, mk)) + ftr * fts))
        r = lg['pos'].get(p['pos'])
        m = 1.0
        if r and prm['def_k'] is not None:
            m = ((allow.get(p['pos'], 0) + prm['def_k'] * r) / (allow_n + prm['def_k'])) / r
            m = min(1 + prm['def_cap'], max(1 - prm['def_cap'], m))
        raw.append(s1); mults.append(m); out.append(a)
    if shot:
        sa, sw = sum(out), sum(shot)
        out = [(1 - prm['w_shot3']) * a + prm['w_shot3'] * x / sw * sa for a, x in zip(out, shot)]
    out = [a * m for a, m in zip(out, mults)]
    tot = sum(out)
    if tot and prm['norm']:
        f = (prm['starter_sum'] / tot) ** prm['norm']
        if prm.get('up_only'):
            f = max(f, 1.0)
        out = [x * f for x in out]
    return out, mults, raw


def get(url, tries=5):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code in (400, 404):
                return None
            time.sleep(1.5 * (i + 1))
        except Exception:
            time.sleep(1.5 * (i + 1))
    raise RuntimeError('failed: ' + url)


def load(p, d):
    try:
        return json.load(open(p))
    except Exception:
        return d


def save(p, o):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(o, open(p, 'w'), separators=(',', ':'))


def et(iso):
    return dt.datetime.fromisoformat(iso.replace('Z', '+00:00')).astimezone(ET)


def is_ft(play):
    return 'free throw' in play['type']['text'].lower()


# ---------- schedule ----------
def scoreboard(d):
    j = get(f'{B}/scoreboard?dates={d:%Y%m%d}') or {}
    out = []
    for e in j.get('events', []):
        c = e['competitions'][0]
        tm = {t['homeAway']: t['team']['abbreviation'] for t in c['competitors']}
        out.append({'id': e['id'], 'utc': e['date'], 'type': e['season'].get('type'), 'away': tm['away'],
                    'home': tm['home'], 'final': e['status']['type'].get('completed', False),
                    'state': e['status']['type']['name']})
    return out


def schedule(season, upto, log):
    """Every game of a season up to `upto` (inclusive). Past days of the last season are cached."""
    path = os.path.join(DATA, f'schedule_{season}.json')
    cache = load(path, {})
    a, b = SEASONS[season]
    days = [a + dt.timedelta(i) for i in range((min(b, upto) - a).days + 1)]
    todo = [d for d in days if d.isoformat() not in cache
            or (season == CUR and any(not e['final'] for e in cache[d.isoformat()]))]
    with ThreadPoolExecutor(10) as ex:
        for d, evs in zip(todo, ex.map(scoreboard, todo)):
            cache[d.isoformat()] = evs
    save(path, cache)
    log(f'{season}: schedule {len(days)} days ({len(todo)} fetched)')
    return cache


# ---------- one game ----------
def parse_game(ev):
    s = get(f"{B}/summary?event={ev['id']}")
    if not s:
        return None
    st = s['header']['competitions'][0]['status']['type']
    if not st.get('completed'):
        return None
    tm_by_id, team_of, nm, pl = {}, {}, {}, []
    for t in s['boxscore'].get('players', []):
        ab = t['team']['abbreviation']; tm_by_id[t['team']['id']] = ab
        stt = t['statistics'][0]; names = stt['names']
        for a in stt['athletes']:
            if not a.get('athlete', {}).get('id'):
                continue
            pid = a['athlete']['id']; team_of[pid] = ab; nm[pid] = a['athlete']['displayName']
            if a.get('didNotPlay') or not a.get('stats'):
                continue
            x = dict(zip(names, a['stats']))
            try:
                mins = int(x.get('MIN') or 0); pts = int(x.get('PTS') or 0)
                tpm = int((x.get('3PT') or '0-0').split('-')[0])
                fgm, fga = (int(v) for v in (x.get('FG') or '0-0').split('-'))
            except ValueError:
                continue
            pl.append([pid, ab, bool(a.get('starter')), mins, pts, tpm,
                       (a['athlete'].get('position') or {}).get('abbreviation', ''), fgm, fga])
    plays = s.get('plays', [])
    tip = None
    for p in plays:
        if p['period']['number'] == 1 and p['type']['text'].lower().startswith('jump'):
            parts = [q['athlete']['id'] for q in p.get('participants', [])]
            win = tm_by_id.get((p.get('team') or {}).get('id'))
            if len(parts) >= 2 and win:
                tip = {'j': [[parts[0], team_of.get(parts[0])], [parts[1], team_of.get(parts[1])]], 'w': win}
            break
    fb = fp = None; tfirst, tshot, tsm, tfd = {}, {}, {}, {}
    for p in plays:
        tid = tm_by_id.get((p.get('team') or {}).get('id'))
        parts = [q['athlete']['id'] for q in p.get('participants', [])]
        if not tid or not parts:
            continue
        if p.get('scoringPlay') and fp is None:
            fp = [parts[0], tid, p.get('scoreValue')]
        if p.get('shootingPlay') and not is_ft(p):
            if tid not in tshot:
                tshot[tid] = parts[0]; tsm[tid] = bool(p.get('scoringPlay'))
            if p.get('scoringPlay'):
                if tid not in tfirst:
                    tfirst[tid] = parts[0]
                    m = re.search(r'(\d+)-foot', p.get('text', ''))
                    tfd[tid] = int(m.group(1)) if m else 0   # shot distance in feet (0 = dunk / at the rim)
                if fb is None:
                    fb = [parts[0], tid, p.get('scoreValue')]
        if len(tfirst) == 2 and len(tshot) == 2 and fp:
            break
    hc = s['header']['competitions'][0]['competitors']
    sc = {c['homeAway']: (c['team']['abbreviation'], int(c.get('score') or 0)) for c in hc}
    return {'id': ev['id'], 'date': et(ev['utc']).date().isoformat(), 'type': ev['type'],
            'away': sc['away'][0], 'home': sc['home'][0], 'as': sc['away'][1], 'hs': sc['home'][1],
            'tip': tip, 'fb': fb, 'fp': fp, 'tf': tfirst, 'ts': tshot, 'tsm': tsm, 'tfd': tfd, 'pl': pl, 'v': 2,
            'nm': {p[0]: nm[p[0]] for p in pl} | ({j[0]: nm.get(j[0], '?') for j in tip['j']} if tip else {})}


def safe_parse_game(ev):
    try:
        return parse_game(ev)
    except Exception as e:
        print(f"  {ev['id']} parse error: {e!r}", file=sys.stderr)
        return None


def refresh(season, sched, today, log):
    path = os.path.join(DATA, f'games_{season}.json')
    games = load(path, {})
    evs = [e for d, es in sched.items() if d < today.isoformat() for e in es
           if e['type'] in (1, 2) and e['final'] and (e['id'] not in games or games[e['id']].get('v') != 2)]
    if season == LAST:
        evs = [e for e in evs if e['type'] == 2]
    log(f'{season}: {len(games)} cached, {len(evs)} to fetch')
    with ThreadPoolExecutor(10) as ex:
        for e, rec in zip(evs, ex.map(safe_parse_game, evs)):
            if rec:
                games[e['id']] = rec
            else:
                log(f"  {e['id']} not final or no summary, skipped")
    save(path, games)
    return games


# ---------- aggregates ----------
def zero():
    return {'gp': 0, 'gs': 0, 'fb': 0, 'fp': 0, 't1': 0, 'tp1': 0, **dict.fromkeys(BX, 0), 'sh1': 0, 'sh1m': 0, 'tips': 0, 'tipw': 0, 'pts': 0, 'tpm': 0,
            'min': 0, 'fgm': 0, 'fga': 0, 'f3': 0, 'gs3': 0, 'log': [], 'gs_by': {}, **dict.fromkeys(CHF, 0)}


def player_stats(games, f3=None, op=None, ch=None):
    """f3: optional first3.py cache (game id -> {team: first 3 FGA shooters}) for the first-3-FGA counts.
    op: optional opening.py cache (team first points scorer, shot-type box) for the first points model."""
    P, f3, op, ch = {}, f3 or {}, op or {}, ch or {}
    for g in sorted(games.values(), key=lambda x: (x['date'], x['id'])):
        for pid, tm, st, mins, pts, tpm, pos, fgm, fga in g['pl']:
            s = P.setdefault(pid, zero() | {'tm': tm, 'pos': pos, 'nm': g['nm'].get(pid, '?')})
            s['gp'] += 1; s['pts'] += pts; s['tpm'] += tpm; s['min'] += mins; s['tm'] = tm; s['pos'] = pos or s['pos']
            s['fgm'] += fgm; s['fga'] += fga
            s['log'].append((g['date'], pts, tpm, st))
            o = op.get(g['id'], {})
            for f, v in zip(BX, o.get('bx', {}).get(pid, ())):
                s[f] += v
            cb = ch.get(g['id'], {}).get('pb', {}).get(pid)
            if cb and mins:   # chain model counts (chain_data.py)
                s['cmin'] = s.get('cmin', 0) + mins
                for f, i in zip(CHF, (0, 3, 4, 5, 6, 7)):
                    s[f] += cb[i]
            if st:
                s['gs'] += 1; s['gs_by'][tm] = s['gs_by'].get(tm, 0) + 1
                s['fb'] += bool(g['fb'] and g['fb'][0] == pid)
                s['fp'] += bool(g['fp'] and g['fp'][0] == pid)
                s['t1'] += g['tf'].get(tm) == pid
                s['tp1'] += o.get('tp', {}).get(tm) == pid
                s['sh1'] += g['ts'].get(tm) == pid
                s['sh1m'] += g['ts'].get(tm) == pid and bool(g.get('tsm', {}).get(tm))
                x3 = f3.get(g['id'], {}).get(tm)
                if x3 is not None:
                    s['gs3'] += 1; s['f3'] += x3.count(pid)
        if g['tip']:
            for pid, tm in g['tip']['j']:
                s = P.setdefault(pid, zero() | {'tm': tm, 'pos': '', 'nm': g['nm'].get(pid, '?')})
                s['tips'] += 1; s['tipw'] += g['tip']['w'] == tm
    return P


def team_stats(games):
    T = {}
    for g in games.values():
        first = g['fb'][1] if g['fb'] else None
        posof = {p[0]: p[6] for p in g['pl']}
        for tm, opp in ((g['away'], g['home']), (g['home'], g['away'])):
            t = T.setdefault(tm, {'gp': 0, 'tips': 0, 'tipw': 0, 'first': 0, 'w_first': 0, 'jumpers': {}, 'last': '',
                                  'allow': {}, 'allow_n': 0})
            ps = posof.get(g['tf'].get(opp))   # position of the opponent who scored their first FG against tm
            if ps in POS:
                t['allow'][ps] = t['allow'].get(ps, 0) + 1; t['allow_n'] += 1
            t['gp'] += 1; t['first'] += first == tm; t['last'] = max(t['last'], g['date'])
            if g['tip']:
                t['tips'] += 1
                won = g['tip']['w'] == tm
                t['tipw'] += won; t['w_first'] += won and first == tm
                for pid, jt in g['tip']['j']:
                    if jt == tm:
                        t['jumpers'][pid] = t['jumpers'].get(pid, 0) + 1
    return T


def blend(hc, gc, hl, gl, w):
    den = w * gc + gl
    return (w * hc + hl) / den if den else None


def pct(x):
    return None if x is None else round(x, 3)


def american(p):
    if not p or p <= 0 or p >= 1:
        return '-'
    return f'+{round((1 - p) / p * 100)}' if p < 0.5 else f'-{round(p / (1 - p) * 100)}'


def build(start, log, lineups=None):
    """lineups: optional {TEAM: {'five': [names], 'jumper': name}} from confirmed lineups (overrides the estimate)."""
    lineups = lineups or {}
    os.makedirs(DATA, exist_ok=True)
    sched_cur = schedule(CUR, start + dt.timedelta(14), log)
    sched_last = schedule(LAST, SEASONS[LAST][1], log)
    reg_dates = sorted(d for d, es in sched_cur.items() if any(e['type'] == 2 for e in es))
    reg_started = bool(reg_dates) and reg_dates[0] <= start.isoformat()
    slate_day = None
    for d in sorted(sched_cur):
        if d >= start.isoformat() and any(e['type'] == 2 or (reg_started and e['type'] in (1, 2)) for e in sched_cur[d]):
            slate_day = d; break
    if not slate_day:
        slate_day = next((d for d in sorted(sched_cur) if d >= start.isoformat() and sched_cur[d]), start.isoformat())
    slate = dt.date.fromisoformat(slate_day)
    today = (dt.datetime.now(ET)).date()

    g_last = refresh(LAST, sched_last, today, log)
    g_cur_all = refresh(CUR, sched_cur, today, log)
    g_cur = {k: v for k, v in g_cur_all.items() if v['type'] == 2}
    g_pre = {k: v for k, v in g_cur_all.items() if v['type'] == 1}
    import first3, opening, chain_data, chain_model as CM
    CHL, CHC = chain_data.cache(LAST, list(g_last), log), chain_data.cache(CUR, list(g_cur), log)
    PL = player_stats(g_last, first3.cache(LAST, list(g_last), log), opening.cache(LAST, list(g_last), log), CHL)
    PC = player_stats(g_cur, first3.cache(CUR, list(g_cur), log), opening.cache(CUR, list(g_cur), log), CHC)
    PP = player_stats(g_pre)
    CHAIN = FB_MODEL['name'] == 'chain'
    FPM = FB_MODEL['name'] in ('fp', 'chain')
    PRM = V2 | FP if FPM else V2
    TL, TC, TP = team_stats(g_last), team_stats(g_cur), team_stats(g_pre)
    W = W_DEFAULT

    # current rosters and injuries
    teams = {t['team']['id']: t['team']['abbreviation'] for t in
             get(f'{B}/teams')['sports'][0]['leagues'][0]['teams']}
    roster = {}
    with ThreadPoolExecutor(8) as ex:
        for tid, r in zip(teams, ex.map(lambda i: get(f'{B}/teams/{i}/roster'), teams)):
            for a in (r or {}).get('athletes', []):
                roster[a['id']] = {'name': a['displayName'], 'tm': teams[tid],
                                   'pos': (a.get('position') or {}).get('abbreviation', '')}
    save(os.path.join(DATA, 'rosters.json'), roster)
    inj = {}
    for t in (get(f'{B}/injuries') or {}).get('injuries', []):
        for i in t.get('injuries', []):
            m = re.search(r'/id/(\d+)/', json.dumps(i['athlete'].get('links', [])))
            if m:
                inj[m.group(1)] = {'status': i.get('status', ''), 'note': i.get('shortComment', '')}
    save(os.path.join(DATA, 'injuries.json'), inj)

    def S(src, pid):
        return src.get(pid) or zero()

    # probable starters: regular-season starts this season (last 5 games) once it begins,
    # otherwise preseason starts plus each player's 2025-26 starter share
    def starter_score(pid):
        c, p, l = S(PC, pid), S(PP, pid), S(PL, pid)
        rc = sum(1 for x in c['log'][-5:] if x[3])
        return rc * 10 + sum(1 for x in p['log'] if x[3]) * 1.0 + (l['gs'] / max(l['gp'], 1)) * 3 + l['min'] / max(l['gp'], 1) / 12
    starters, healthy5 = {}, {}
    for pid, r in roster.items():
        healthy5.setdefault(r['tm'], []).append(pid)
        if (inj.get(pid) or {}).get('status', '').lower() in ('out', 'doubtful'):
            continue
        starters.setdefault(r['tm'], []).append(pid)
    for tm in starters:
        starters[tm] = sorted(starters[tm], key=lambda p: -starter_score(p))[:5]
    for tm in healthy5:   # who would start if everyone were healthy (for the injury ripple note)
        healthy5[tm] = sorted(healthy5[tm], key=lambda p: -starter_score(p))[:5]
    all_starters = [p for tm in sorted(starters) for p in starters[tm]]
    # players hurt (Out) who started a lot last season, listed but not in the probable five
    hurt = [pid for pid, r in roster.items() if (inj.get(pid) or {}).get('status', '').lower() == 'out'
            and S(PL, pid)['gs'] >= 30]

    # league rates
    fk, t1k = ('fp', 'tp1') if FPM else ('fb', 't1')   # 11/5: tip winner scores the first POINTS (the FanDuel rule)
    tips = [g for g in g_last.values() if g['tip'] and g[fk]]
    a_first = sum(g['tip']['w'] == g[fk][1] for g in tips) / len(tips)

    def jump_rate(pid):
        c, l = S(PC, pid), S(PL, pid)
        # shrink toward 50% with 6 pseudo tips
        return (W * c['tipw'] + l['tipw'] + 3) / (W * c['tips'] + l['tips'] + 6)

    by_name = {(r['tm'], r['name']): pid for pid, r in roster.items()}

    def lineup_pid(tm, name):
        pid = by_name.get((tm, name))
        if not pid:
            raise SystemExit(f'lineups: {name} not on the {tm} roster')
        return pid

    for tm, lu in lineups.items():   # confirmed starters replace the estimate
        if lu.get('five'):
            starters[tm] = [lineup_pid(tm, n) for n in lu['five']]

    def costart_jumper(tm):
        """11/19/26 rule (analysis/nba/reports/jumper_test.py, walk-forward 2026-27: 94% vs 81% for the old rule given
        the five): only players in the projected five; same recency weights; games where every in-five player who has
        jumped this season also started count x4 (Mara jumps when he starts next to Hartenstein)."""
        five = set(starters.get(tm, []))
        mine = sorted((g for g in g_cur_all.values() if g['tip'] and tm in (g['away'], g['home'])),
                      key=lambda g: g['date'], reverse=True)
        hist = []
        for g in mine:
            f5 = {p[0] for p in g['pl'] if p[1] == tm and p[2]}
            hist += [(g, pid, f5) for pid, jt in g['tip']['j'] if jt == tm]
        rivals = {pid for _, pid, _ in hist if pid in five}
        cands = {}
        for i, (g, pid, f5) in enumerate(hist):
            if pid not in five:
                continue
            wt = ((3, 2, 1.5)[i] if i < 3 else 1) * (2 if g['type'] == 2 else 1)
            if len(rivals) > 1 and rivals <= f5:
                wt *= 4
            cands[pid] = cands.get(pid, 0) + wt
        for pid in five:
            if S(PL, pid)['tips']:
                cands[pid] = cands.get(pid, 0) + 0.05 * S(PL, pid)['tips']
        return max(cands, key=cands.get) if cands else None

    def main_jumper(tm):
        if lineups.get(tm, {}).get('jumper'):
            j = lineup_pid(tm, lineups[tm]['jumper'])
            c = costart_jumper(tm) if lineups[tm].get('five') else None
            if c and c != j:
                log(f"jumper check {tm}: lineup file says {roster[j]['name']}, co-start history says {roster[c]['name']}")
            return j
        if JUMPER_RULE['name'] == 'costart' and lineups.get(tm, {}).get('five'):
            c = costart_jumper(tm)
            if c:
                return c
        # this season's games (preseason and regular) newest first: weights 3, 2, 1.5, then 1; regular season x2.
        # Last season's tips count 0.05 each for any team, so traded bigs carry over but current roles win.
        ok = lambda pid: (roster.get(pid, {}).get('tm') == tm
                          and (inj.get(pid) or {}).get('status', '').lower() not in ('out', 'doubtful'))
        cands = {}
        mine = sorted((g for g in g_cur_all.values() if g['tip'] and tm in (g['away'], g['home'])),
                      key=lambda g: g['date'], reverse=True)
        for i, g in enumerate(mine):
            for pid, jt in g['tip']['j']:
                if jt == tm and ok(pid):
                    wt = (3, 2, 1.5)[i] if i < 3 else 1
                    cands[pid] = cands.get(pid, 0) + wt * (2 if g['type'] == 2 else 1)
        for pid, r in roster.items():
            if r['tm'] == tm and ok(pid) and S(PL, pid)['tips']:
                cands[pid] = cands.get(pid, 0) + 0.05 * S(PL, pid)['tips']
        if not cands:   # tallest proxy: a starting center
            cs = [p for p in starters.get(tm, []) if roster[p]['pos'] == 'C'] or starters.get(tm, [])[:1]
            return cs[0] if cs else None
        return max(cands, key=cands.get)

    # the main jumper is almost always a starter: if the estimate left him out, he replaces the 5th man
    for tm in list(starters):
        j = main_jumper(tm)
        if j and j not in starters[tm]:
            starters[tm] = starters[tm][:4] + [j]
    all_starters = [p for tm in sorted(starters) for p in starters[tm]]

    def share(pid):   # v1 (old model): shrunk share of team first FGs
        c, l = S(PC, pid), S(PL, pid)
        return v1_share(W * c['t1'] + l['t1'], W * c['gs'] + l['gs'])

    def wcounts(pid):   # 26-27 weight ramps up with his starts for his current team (10/23 fix)
        c, l, tm = S(PC, pid), S(PL, pid), roster[pid]['tm']
        w = cur_weight(W, c['gs_by'].get(tm, 0))
        return ({k: w * c[k] + l[k] for k in CNT}
                | {'pos': roster[pid]['pos'], 'n_starts': c['gs'] + l['gs']})

    lg_fgm = sum(x['fgm'] for x in PL.values()) + W * sum(x['fgm'] for x in PC.values())
    lg_fga = sum(x['fga'] for x in PL.values()) + W * sum(x['fga'] for x in PC.values())
    pos_n = {p: sum(t['allow'].get(p, 0) for t in TL.values()) + W * sum(t['allow'].get(p, 0) for t in TC.values())
             for p in POS}
    LG = {'fg': lg_fgm / lg_fga, 'pos': {p: pos_n[p] / sum(pos_n.values()) for p in POS}}
    bxs = {f: sum(x[f] for x in PL.values()) + W * sum(x[f] for x in PC.values()) for f in BX}
    pmix = {}
    for ps in POS:
        v = [sum(x[f] for x in PL.values() if x['pos'] == ps) + W * sum(x[f] for x in PC.values() if x['pos'] == ps)
             for f in ('rA', 'jA', 'tA')]
        pmix[ps] = [y / max(1, sum(v)) for y in v]
    fga3 = bxs['rA'] + bxs['jA'] + bxs['tA']
    LG |= {'kfg': [bxs['rM'] / bxs['rA'], bxs['jM'] / bxs['jA'], bxs['tM'] / bxs['tA']], 'pmix': pmix,
           'ftr': bxs['ftT'] / fga3, 'fts': bxs['ftS'] / bxs['ftT']}

    def allow(tm):
        a, b = TL.get(tm, {}), TC.get(tm, {})
        return ({p: a.get('allow', {}).get(p, 0) + W * b.get('allow', {}).get(p, 0) for p in POS},
                a.get('allow_n', 0) + W * b.get('allow_n', 0))

    def fgpct(pid):
        x = wcounts(pid)
        return (x['fgm'] + V2['fg_k'] * LG['fg']) / (x['fga'] + V2['fg_k'])

    def team_v2(tm, opp):
        """v2 shares for tm's probable five against opp (opp=None: no defense term). pid -> (share, def mult)."""
        five = starters.get(tm, [])
        al, an = allow(opp) if opp else ({}, 0)
        sh, mu, _ = v2_shares([wcounts(p) for p in five], al, an, LG, PRM if opp else dict(PRM, def_k=None))
        return {p: (a, m) for p, a, m in zip(five, sh, mu)}

    def ripple_note(tm):
        gone = [p for p in healthy5.get(tm, []) if p not in starters.get(tm, []) and share(p) >= 0.25
                and (inj.get(p) or {}).get('status', '').lower() in ('out', 'doubtful')
                and S(PL, p)['gs'] + S(PC, p)['gs'] >= 20]
        return ', '.join(f"{nm(p)} out ({round(100 * share(p))}% share spread to the rest)" for p in gone)

    # ---------- slate ----------
    slate_games = []
    for e in sched_cur.get(slate_day, []):
        if not reg_started and e['type'] != 2:
            continue
        ja, jh = main_jumper(e['away']), main_jumper(e['home'])
        ra, rh = (jump_rate(ja) if ja else .5), (jump_rate(jh) if jh else .5)
        p_raw = ra * (1 - rh) / (ra * (1 - rh) + rh * (1 - ra))
        p = tip_cal(p_raw)   # 12/13/26 tip calibration
        pf = p * a_first + (1 - p) * (1 - a_first)
        slate_games.append({**e, 'time': et(e['utc']).strftime('%-I:%M'), 'ja': ja, 'jh': jh, 'ptip': p, 'pfirst': pf,
                            'ptip_raw': p_raw})
    side = {}
    for g in slate_games:
        side[g['away']] = (g, '@', g['home'], g['pfirst'])
        side[g['home']] = (g, 'vs', g['away'], 1 - g['pfirst'])

    def nm(pid):
        return (roster.get(pid) or {}).get('name') or S(PL, pid).get('nm') or S(PP, pid).get('nm') or pid

    # ---------- chain model (11/5/26 evening; chain_model.py) ----------
    def chain_team_counts(chs, games):
        out = {}
        for gid, ch in chs.items():
            g = games.get(gid)
            if not g:
                continue
            tmof = {p[0]: p[1] for p in g['pl']}
            for tm, (mf, orb, to) in ch['tm'].items():
                opp = g['home'] if tm == g['away'] else g['away']
                seg = to + sum(v[7] + v[5] for pid, v in ch['pb'].items() if tmof.get(pid) == tm)
                for f, v in (('to', to), ('seg', seg), ('mf', mf), ('orb', orb)):
                    out.setdefault(tm, {}).setdefault(f, 0); out[tm][f] += v
                    out.setdefault(opp, {}).setdefault('d' + f, 0); out[opp]['d' + f] += v
        return out
    CTL, CTC = chain_team_counts(CHL, g_last), chain_team_counts(CHC, g_cur)
    ctot = lambda f: sum(t.get(f, 0) for t in CTL.values()) + W * sum(t.get(f, 0) for t in CTC.values())
    psum = lambda f, ps: (sum(x.get(f, 0) for x in PL.values() if x['pos'] == ps)
                          + W * sum(x.get(f, 0) for x in PC.values() if x['pos'] == ps))
    LC = {'upm': {ps: (psum('cFGA', ps) + psum('trT', ps)) / psum('cmin', ps) for ps in POS},
          'orpm': {ps: psum('OR', ps) / psum('cmin', ps) for ps in POS},
          'pa': {ps: psum('PA', ps) / psum('OR', ps) for ps in POS}, 'pm': {ps: psum('PM', ps) / psum('PA', ps) for ps in POS},
          'tr': sum(psum('trT', ps) for ps in POS) / sum(psum('cFGA', ps) + psum('trT', ps) for ps in POS),
          'trs': sum(psum('trS', ps) for ps in POS) / sum(psum('trT', ps) for ps in POS),
          'to': ctot('to') / ctot('seg'), 'ob': ctot('orb') / ctot('mf')}
    LC['cred'] = min(0.95, sum(psum('OR', ps) for ps in POS) / ctot('orb'))
    LCH = dict(LG, **LC)

    def chain_rates(tm, opp, c=CM.CH):
        get_ = lambda t, f: W * CTC.get(t, {}).get(f, 0) + CTL.get(t, {}).get(f, 0)
        lto, lob = LC['to'], LC['ob']
        o_to = (get_(tm, 'to') + c['k_to'] * lto) / (get_(tm, 'seg') + c['k_to'])
        d_to = (get_(opp, 'dto') + c['k_to'] * lto) / (get_(opp, 'dseg') + c['k_to'])
        o_ob = (get_(tm, 'orb') + c['k_ob'] * lob) / (get_(tm, 'mf') + c['k_ob'])
        d_ob = (get_(opp, 'dorb') + c['k_ob'] * lob) / (get_(opp, 'dmf') + c['k_ob'])
        return lto * (o_to / lto) * (d_to / lto), min(0.6, max(0.1, o_ob + d_ob - lob))

    def chain_team(tm, opp):
        five = starters.get(tm, [])
        Pp = []
        for pid in five:
            c, l, w = S(PC, pid), S(PL, pid), cur_weight(W, S(PC, pid)['gs_by'].get(tm, 0))
            x = wcounts(pid) | {f: w * c.get(f, 0) + l.get(f, 0) for f in CHF}
            x['mins'] = w * c.get('cmin', 0) + l.get('cmin', 0)
            Pp.append(CM.player_params(x | {'pid': pid}, LCH))
        j = main_jumper(tm)
        to, ob = chain_rates(tm, opp)
        return CM.Team(Pp, to, ob, LC['cred'], five.index(j) if j in five else None)

    for g in slate_games:
        if not CHAIN:
            break
        TT = [chain_team(g['away'], g['home']), chain_team(g['home'], g['away'])]
        gp = CM.game_probs(TT, g['ptip'])
        g['chain'] = {x['pid']: v for t in (0, 1) for x, v in zip(TT[t].P, gp[t])}
        gpr = CM.game_probs(TT, g['ptip_raw'])   # 12/13 tracking: the same chain on the uncalibrated tip (top3_log p_raw)
        g['chain_raw'] = {x['pid']: v for t in (0, 1) for x, v in zip(TT[t].P, gpr[t])}
        g['pfirst'] = sum(gp[0])
        side[g['away']] = (g, '@', g['home'], g['pfirst'])
        side[g['home']] = (g, 'vs', g['away'], 1 - g['pfirst'])
        g['slots'] = {}
        for t, tm in enumerate((g['away'], g['home'])):
            s1, s2, tf, fe, sec = CM.two_slot(TT[t])
            g['slots'][tm] = [(TT[t].P[i]['pid'], tf[i], fe[i], sec[i]) for i in (s1, s2)]
            _z = sum(tf) or 1.0   # 12/24 team FB recheck (TRACKING ONLY): team_first chain share, shrunk 0.1 to 1/5
            g.setdefault('tfm', {}).update({TT[t].P[i]['pid']: 0.9 * tf[i] / _z + 0.02 for i in range(len(tf))})

    cands = []
    for tm, (g, at, opp, pteam) in side.items():
        tv = team_v2(tm, opp)
        j = main_jumper(tm)
        ptip = g['ptip'] if tm == g['away'] else 1 - g['ptip']
        if CHAIN:
            pj = {p: g['chain'][p] for p in starters.get(tm, [])}
        else:
            pj = jumper_split({p: tv[p][0] for p in starters.get(tm, [])}, j, ptip, a_first)   # 10/30 jumper fix
        for pid in starters.get(tm, []):
            st = (inj.get(pid) or {}).get('status', '')
            sh, mu = tv[pid]
            cands.append({'pid': pid, 'tm': tm, 'at': at, 'opp': opp, 'pteam': pteam, 'share': pj[pid] / pteam,
                          'p': pj[pid], 'p_raw': pteam * sh, 'jumper': pid == j,
                          'p1': pteam * share(pid), 'mult': mu, 'gid': g['id'], 'inj': st, 'rip': ripple_note(tm),
                          'time': g['time'], 'ptip': ptip,
                          'ptip_raw': g['ptip_raw'] if tm == g['away'] else 1 - g['ptip_raw'],
                          'p_tipraw': g['chain_raw'][pid] if CHAIN else None,
                          'share_tf': g.get('tfm', {}).get(pid)})
    for c in cands:   # 12/24/26 team FB switch (Tim approved): team chain share, shrink 0.1 to 1/5; old % kept for tracking
        c['share_old'] = c['share']
        if TEAM_FB['name'] == 'chain' and c.get('share_tf') is not None:
            c['share'] = c['share_tf']
    for gid in ({c['gid'] for c in cands} if not CHAIN else ()):   # 10/30 top-end shrink (not with the chain)
        cg = [c for c in cands if c['gid'] == gid]
        adj = shrink_top({c['pid']: c['p'] for c in cg})
        for c in cg:
            c['p'] = adj[c['pid']]
    for c in cands:   # non-chain models: move the player's chance with his team's first-points chance (tip_calib_bt.py map)
        if c['p_tipraw'] is None:
            pf_raw = c['pteam'] + (c['ptip_raw'] - c['ptip']) * (2 * a_first - 1)
            c['p_tipraw'] = c['p'] * pf_raw / c['pteam'] if c['pteam'] else c['p']
    json.dump([{'player': nm(c['pid']), 'tm': c['tm'], 'opp': c['opp'], 'time': c['time'], 'p_v2': round(c['p'], 4), 'p_before_10_30_fix': round(c['p_raw'], 4), 'tip_jumper': c['jumper'],
                'p_v1': round(c['p1'], 4), 'fair_v2': american(c['p']), 'fair_v1': american(c['p1']),
                'def_mult': round(c['mult'], 3), 'ripple': c['rip'], 'inj': c['inj'], 'team_share': round(c['share'], 4), 'p_team_first': round(c['pteam'], 4),
                'team_share_tf': (round(c['share_tf'], 4) if c.get('share_tf') is not None else None),
                'team_share_old': round(c['share_old'], 4),
                'p_tip_team': round(c['ptip'], 4), 'p_tip_team_raw': round(c['ptip_raw'], 4),
                'p_v2_tipraw': round(c['p_tipraw'], 4), 'at': c['at']}
               for c in sorted(cands, key=lambda c: (c['time'], c['gid'], -c['p']))],
              open(os.path.join(OUT, 'fb_candidates.json'), 'w'), indent=0)
    picks = []
    per_game = {}
    for c in sorted(cands, key=lambda c: -c['p']):
        if len([p for p in picks if p[0] == 'First basket']) >= 8:
            break
        if per_game.get(c['gid'], 0) >= 2:
            continue
        per_game[c['gid']] = per_game.get(c['gid'], 0) + 1
        l, cu = S(PL, c['pid']), S(PC, c['pid'])
        pos = roster[c['pid']]['pos']
        picks.append(['First basket', nm(c['pid']), f"{c['tm']} {c['at']} {c['opp']} {c['time']}",
                      f"Est {round(100 * c['p'])}% (fair {american(c['p'])}; old model {round(100 * c['p1'])}%"
                      + ("; tip jumper x1.2 if his team wins the tip" if c['jumper'] else '')
                      + ("; chain model" if CHAIN else '') + "): "
                      f"{c['tm']} scores first {round(100 * c['pteam'])}%; {'first pts' if FPM else 'first FG'} {l[t1k]}/{l['gs']} and "
                      f"first shot {l['sh1']}/{l['gs']} starts 25-26" + (f", {cu[t1k]}/{cu['gs']} 26-27" if cu['gs'] else '')
                      + f", first 3 FGA {(l['f3'] + cu['f3']) / max(1, l['gs3'] + cu['gs3']):.2f} per start"
                      + f", FG {round(100 * fgpct(c['pid']))}%; {c['opp']} vs {pos} x{c['mult']:.2f}"
                      + (f"; {c['rip']}" if c['rip'] else '') + (f"; {c['inj']}" if c['inj'] else ''),
                      f"Better than {american(c['p'])}"])
    for c in sorted(cands, key=lambda c: -c['share'])[:4]:
        l = S(PL, c['pid'])
        picks.append(['Team first basket', nm(c['pid']), f"{c['tm']} {c['at']} {c['opp']}",
                      f"Model share of {c['tm']}'s {'first points' if FPM else 'first FG'} {round(100 * c['share'])}% "
                      f"(old {round(100 * share(c['pid']))}%); raw 25-26 {l[t1k]}/{l['gs']}, first shot {l['sh1']}/{l['gs']}, FG {round(100 * fgpct(c['pid']))}%"
                      + (f"; {c['rip']}" if c['rip'] else ''), f"Better than {american(c['share'])}"])

    # ---------- first basket method (10/29; fb_method.py) ----------
    import fb_method as FM
    MM = FM.Model([(LAST, g_last, FM.cache(LAST, list(g_last), log), 1), (CUR, g_cur, FM.cache(CUR, list(g_cur), log), W)])
    msplit = {}
    for g in slate_games:
        g['m_pts'] = MM.game_split(g['away'], g['home'], g['pfirst'])
        g['m_fg'] = MM.game_split(g['away'], g['home'], g['pfirst'], fg_only=True)
    for c in cands:
        post, n_f, n_mix, _ = MM.player_split(c['pid'], roster[c['pid']]['pos'])
        c['msplit'], c['m_n'], c['m_mix'] = post, n_f, n_mix
    mbets = sorted(((c['p'] * c['msplit'][m], m, c) for c in cands for m in FM.METHODS), key=lambda x: -x[0])
    mpicks, mper = [], {}
    for pm, m, c in mbets:
        if len(mpicks) >= 8:
            break
        if mper.get(c['gid'], 0) >= 3:
            continue
        mper[c['gid']] = mper.get(c['gid'], 0) + 1
        mpicks.append((pm, m, c))

    def over_rate(pid, idx, k):
        lg = [x[idx] for x in S(PL, pid)['log'] if x[3]]
        cg = [x[idx] for x in S(PC, pid)['log'] if x[3]]
        return blend(sum(v > k for v in cg), len(cg), sum(v > k for v in lg), len(lg), W), len(lg) + len(cg)
    props = []
    for c in cands:
        for lab, idx, lines in (('points', 1, PTS_LINES), ('threes', 2, THREE_LINES)):
            for k in reversed(lines):
                r, n = over_rate(c['pid'], idx, k)
                if r and n >= 20 and r >= 0.70:
                    props.append((k / (5 if lab == 'points' else 0.4), r, lab, k, c)); break
    props.sort(key=lambda x: (-x[0], -x[1]))
    seen = set()
    for _, r, lab, k, c in props:
        if c['pid'] in seen or len(seen) >= 6:
            continue
        seen.add(c['pid'])
        lg = [x for x in S(PL, c['pid'])['log'] if x[3]][-5:]
        up = ''
        if r > 0.75:   # -300 rule (10/29): a fair price shorter than -300 means take the next line up
            lines = PTS_LINES if lab == 'points' else THREE_LINES
            if k != lines[-1]:
                k2 = lines[lines.index(k) + 1]
                r2, _ = over_rate(c['pid'], 1 if lab == 'points' else 2, k2)
                up = (f"; fair {american(r)} is shorter than -300, so take over {k2} instead "
                      f"({round(100 * r2)}%, fair {american(r2)})")
        picks.append([f'Over {k} {lab}', nm(c['pid']), f"{c['tm']} {c['at']} {c['opp']}",
                      f"Over {k} in {round(100 * r)}% of starts (blend); last 5 starts 25-26: "
                      f"{' '.join(str(x[1 if lab == 'points' else 2]) for x in reversed(lg))}{up}"
                      + ('; singles only, never in a parlay' if lab == 'points' else ''), f'Over {k}'])

    # ---------- parlay legs (10/30; analysis/parlays.py): NBA 3+ threes only, never points ----------
    sys.path.insert(0, os.path.dirname(HERE))
    import parlays as PAR
    legs = []
    for c in cands:
        if c['inj'] and c['inj'] != 'Day-To-Day':
            continue
        r, n = over_rate(c['pid'], 2, 2.5)
        if r and n >= 20:
            g = side[c['tm']][0]
            legs.append({'player': nm(c['pid']), 'team': c['tm'], 'game': f"{g['away']} @ {g['home']}",
                         'market': '3+ threes', 'p': round(r, 3), 'note': f'{n} starts'})
    PAR.write_legs('nba', slate_day, 'NBA', legs)

    # ---------- StarTool agree flag (10/30; no blend) ----------
    st_flags = []
    for g in slate_games:
        cg = [c for c in cands if c['gid'] == g['id']]
        if cg:
            top = max(cg, key=lambda c: c['p'])
            fl = PAR.agree_flag('nba', slate_day, g['away'], g['home'], nm(top['pid']))
            if fl:
                st_flags.append(f"- {g['away']} @ {g['home']}: our top {nm(top['pid'])} ({round(100 * top['p'])}%): {fl}")

    # ---------- grid ----------
    rows = []
    R = lambda *a: rows.append(list(a))
    nl, nc, npre = len(g_last), len(g_cur), len(g_pre)
    R(f'NBA props: first basket, tip-off, points, threes (as of {today.strftime("%-m/%-d")})')
    R('Legend', '26 = 2026-27 regular season so far, 25 = 2025-26 regular season, Pre = 2026-27 preseason (shown, not '
      'in the blend). First basket (FB) = first points of the game, free throws included (FanDuel rule, confirmed 11/4). '
      "Team 1st = scored his team's first FG. 1st shot = took his team's first FG attempt. Blend = each 26-27 game counts "
      'as many 25-26 games as the weight in B3. '
      + (f'Regular season starts {dt.date.fromisoformat(reg_dates[0]).strftime("%-m/%-d")}: until then this is 2025-26 data '
         f'plus {npre} preseason games, and players on new teams carry last season\'s numbers.' if not reg_started else
         f'{nc} 2026-27 games so far.') + ' Nothing here is guaranteed. Small stakes.')
    R('26-27 game weight', W, 'Input. Change it and the Blend columns update.')
    R()
    hdr_short = len(rows) + 1
    lab = 'Opening night' if (reg_dates and slate_day == reg_dates[0]) else 'Slate'
    R(f'{lab} {slate.strftime("%a %-m/%-d")}: shortlist (not guaranteed)')
    R('Bet', 'Player', 'Game', 'Why', 'Look for')
    for p in picks:
        R(*p)
    R('How picked', f'First basket = P(team scores first) x player share (model v2, 10/21). P(team scores first) comes from the '
      f'two main jumpers\' tip-win rates (log5, pulled toward 50% by the 12/13 tip calibration) and the 25-26 league rate that the tip winner scores first ({round(100 * a_first)}%). '
      'Share = half his share of team first FGs + half his share of team first shots x (his FG% / league FG%), each shrunk '
      'toward 1 in 5; then x the opponent\'s rate of allowing the first FG to his position (G/F/C, shrunk hard, 0.85 to 1.15); '
      'then the probable five are rescaled to sum to 99%, so an Out starter\'s share goes to the rest in proportion. '
      + ('Since 11/5 (FanDuel settles on first points incl FT): shares count team first POINTS, and 70% of the share is '
         'shot type = early FGA share x (rim / 2pt / 3pt mix x his make rates + FT trips x trip scoring rate). '
         'Backtest on first points: log loss 2.2705 to 2.2679 (25-26), 2.2486 to 2.2294 (26-27). ' if FPM else '')
      + 
      'Backtest (936 games, Dec 25 to 10/20/26): log loss 2.283 vs 2.293 old, top pick 14.0% vs 13.9%; small but better. '
      'Fair odds are the break-even price; '
      'only bet when the book pays more. Points / threes = highest line with a 70%+ blended hit rate as a starter. '
      'Recheck starting lineups 30 minutes before tip. '
      'Opening night 10/20: the value longer shots hit (Collins +1000, Vassell +800) while the book favorites '
      '(Wembanyama, Embiid) missed, and Queta did not start. Lean to role starters priced well past fair, '
      'skip favorites priced under fair, and only bet a player once his start is confirmed.')
    R()
    R('Slate: tip-off matchups and injuries (ESPN)')
    R('Game (ET)', 'Away jumper (tip win%)', 'Home jumper (tip win%)', 'Away wins tip', 'Away scores first', 'Out / doubtful')
    for g in slate_games:
        def jt(pid):
            return f'{nm(pid)} ({round(100 * jump_rate(pid))}%)' if pid else '?'
        outs = []
        for tm in (g['away'], g['home']):
            ns = [nm(p) for p, r in roster.items() if r['tm'] == tm and (inj.get(p) or {}).get('status', '').lower() in ('out', 'doubtful')
                  and S(PL, p)['gp'] >= 30]
            if ns:
                outs.append(f"{tm}: {', '.join(ns[:4])}")
        R(f"{g['away']} @ {g['home']} {g['time']}", jt(g['ja']), jt(g['jh']), pct(g['ptip']), pct(g['pfirst']),
          '; '.join(outs) or 'none of note')
    tip_rng = (len(rows) - len(slate_games) + 1, len(rows))
    R()
    R('First basket method: game level (first points incl FT, and first basket = first made FG)')
    R('Game (ET)', 'Away scores first', 'Pts: dunk/layup', 'Pts: 2pt jumper', 'Pts: 3-pointer', 'Pts: free throw',
      'FG: dunk/layup', 'FG: 2pt jumper', 'FG: 3-pointer', 'Fair odds, first points (rim / jumper / 3 / FT)',
      'Fair odds, first basket (rim / jumper / 3)')
    for g in slate_games:
        a, b = g['m_pts'], g['m_fg']
        R(f"{g['away']} @ {g['home']} {g['time']}", pct(g['pfirst']), *[pct(a[m]) for m in FM.METHODS_FT],
          *[pct(b[m]) for m in FM.METHODS], ' / '.join(american(a[m]) for m in FM.METHODS_FT),
          ' / '.join(american(b[m]) for m in FM.METHODS))
    mg_rng = (len(rows) - len(slate_games) + 1, len(rows))
    R()
    R('First basket method: player props (P first basket x P method if he scores first; fair = break-even)')
    R('Player', 'Tm', 'Game', 'P first basket', 'Fair FB', 'Dunk/layup if first', '2pt jumper if first', '3PT if first',
      'P FB dunk/layup', 'Fair dunk/layup', 'P FB 2pt jumper', 'Fair 2pt jumper', 'P FB 3PT', 'Fair 3PT',
      'Team first FGs in data (method sample)', 'Made FGs in data (mix sample)')
    for c in sorted(cands, key=lambda c: -c['p'])[:24]:
        sp = c['msplit']
        R(nm(c['pid']), c['tm'], f"{c['tm']} {c['at']} {c['opp']} {c['time']}", pct(c['p']), american(c['p']),
          *[pct(sp[m]) for m in FM.METHODS], pct(c['p'] * sp['rim']), american(c['p'] * sp['rim']),
          pct(c['p'] * sp['j2']), american(c['p'] * sp['j2']), pct(c['p'] * sp['3']), american(c['p'] * sp['3']),
          round(c['m_n'], 1), round(c['m_mix'], 1))
    mp_rng = (len(rows) - min(24, len(cands)) + 1, len(rows))
    R()

    def onhdr(title, cols):
        R(title); R(*cols); return len(rows) + 1

    # A: first basket, probable starters
    s = onhdr('First basket: probable starters, all 30 teams (estimate from recent starts)',
              ['Player', 'Tm', 'Pos', 'GS 26', 'FB 26', 'Team 1st 26', '1st shot 26', 'GS 25', 'FB 25', 'Team 1st 25',
               '1st shot 25', 'Blend FB%', 'Blend team 1st%', 'Blend 1st shot%', 'Pre 26 (GS / FB / T1 / S1)',
               'First pts incl FT 25', 'Injury', 'FG% (blend, shrunk)', 'Model share v2 (no opp)'])
    rowsA = sorted(all_starters + hurt, key=lambda p: -share(p) * (TL.get(roster[p]['tm'], {}).get('first', 0) + 1))
    e = s + len(rowsA) - 1

    def arr(num):   # one ARRAYFORMULA per blend column, in the first data row (reads B3)
        return (f'=ARRAYFORMULA(IF($B$3*D{s}:D{e}+H{s}:H{e}=0,"-",($B$3*{num[0]}{s}:{num[0]}{e}+{num[1]}{s}:{num[1]}{e})'
                f'/($B$3*D{s}:D{e}+H{s}:H{e})))')
    v2_all = {}
    for tm in starters:
        v2_all.update({k: v[0] for k, v in team_v2(tm, None).items()})
    for i, pid in enumerate(rowsA):
        c, l, p = S(PC, pid), S(PL, pid), S(PP, pid)
        first = i == 0
        R(nm(pid), roster[pid]['tm'], roster[pid]['pos'], c['gs'], c['fb'], c['t1'], c['sh1'], l['gs'], l['fb'], l['t1'], l['sh1'],
          arr('EI') if first else None, arr('FJ') if first else None, arr('GK') if first else None,
          f"'{p['gs']} / {p['fb']} / {p['t1']} / {p['sh1']}", l['fp'], (inj.get(pid) or {}).get('status', ''),
          pct(fgpct(pid)), pct(v2_all.get(pid)) if pid in v2_all else '-')
    a_rng = (s, s + len(rowsA) - 1)
    R()
    # B: tip-off by team
    s = onhdr('Tip-off by team (opening jump ball only)',
              ['Team', 'Main jumper now', 'Jumper tips 26', 'Won 26', 'Jumper tips 25', 'Won 25', 'Jumper blend win%',
               'Team tips 25', 'Team won 25', 'Team tip% 25', 'Team scores 1st% 25', '1st when won tip 25',
               'Pre 26 tips won', 'Next game'])
    nxt = {}
    for d in sorted(sched_cur):
        if d >= slate_day:
            for e in sched_cur[d]:
                for tm, o, at in ((e['away'], e['home'], '@'), (e['home'], e['away'], 'vs')):
                    nxt.setdefault(tm, f"{dt.date.fromisoformat(d).strftime('%-m/%-d')} {at} {o}")
    trows = []
    for tm in sorted(set(teams.values())):
        j = main_jumper(tm); jc, jl = S(PC, j), S(PL, j)
        t, tp = TL.get(tm, {'tips': 0, 'tipw': 0, 'gp': 0, 'first': 0, 'w_first': 0}), TP.get(tm, {'tips': 0, 'tipw': 0})
        trows.append([tm, nm(j) if j else '?', jc['tips'], jc['tipw'], jl['tips'], jl['tipw'], None, t['tips'], t['tipw'],
                      pct(t['tipw'] / t['tips']) if t['tips'] else '-', pct(t['first'] / t['gp']) if t['gp'] else '-',
                      pct(t['w_first'] / t['tipw']) if t['tipw'] else '-', f"'{tp['tipw']} of {tp['tips']}", nxt.get(tm, '')])
    trows.sort(key=lambda x: -(x[9] if isinstance(x[9], float) else 0))
    e = s + len(trows) - 1
    for i, t in enumerate(trows):
        t[6] = (f'=ARRAYFORMULA(IF($B$3*C{s}:C{e}+E{s}:E{e}=0,"-",($B$3*D{s}:D{e}+F{s}:F{e})/($B$3*C{s}:C{e}+E{s}:E{e})))'
                if i == 0 else None)
        R(*t)
    b_rng = (s, s + len(trows) - 1)
    R()
    # C: points and threes
    s = onhdr('Points and threes as a starter (share of starts over each line, blended)',
              ['Player', 'Tm', 'PPG 26', 'PPG 25', 'Over 9.5', 'Over 14.5', 'Over 19.5', 'Over 24.5', '3PM/G 25',
               '3PM 1+', '3PM 2+', '3PM 3+', '3PM 4+', 'Last 5 pts (newest first)', 'Last 5 3PM', 'Injury'])
    crow = []
    for pid in all_starters:
        l, c = S(PL, pid), S(PC, pid)
        lg = [x for x in (l['log'] + c['log']) if x[3]]
        if len([x for x in l['log'] if x[3]]) + len([x for x in c['log'] if x[3]]) < 10:
            continue
        lg5 = sorted(lg, reverse=True)[:5]
        crow.append([nm(pid), roster[pid]['tm'], round(c['pts'] / c['gp'], 1) if c['gp'] else '-',
                     round(l['pts'] / l['gp'], 1) if l['gp'] else '-',
                     *[pct(over_rate(pid, 1, k)[0]) for k in PTS_LINES],
                     round(l['tpm'] / l['gp'], 1) if l['gp'] else '-',
                     *[pct(over_rate(pid, 2, k)[0]) for k in THREE_LINES],
                     "'" + ' '.join(str(x[1]) for x in lg5), "'" + ' '.join(str(x[2]) for x in lg5),
                     (inj.get(pid) or {}).get('status', '')])
    crow.sort(key=lambda x: -(x[3] if isinstance(x[3], float) else 0))
    for x in crow:
        R(*x)
    c_rng = (s, len(rows))
    R()
    # D: next games
    s = onhdr('Next NBA games (7 days from the slate)', ['Date', 'Time (ET)', 'Game', 'Type', 'Jumpers', 'Away wins tip (est)'])
    for d in sorted(sched_cur):
        if slate_day <= d <= (slate + dt.timedelta(6)).isoformat():
            for e in sched_cur[d]:
                ja, jh = main_jumper(e['away']), main_jumper(e['home'])
                ra, rh = (jump_rate(ja) if ja else .5), (jump_rate(jh) if jh else .5)
                R(dt.date.fromisoformat(d).strftime('%a %-m/%-d'), et(e['utc']).strftime('%-I:%M %p'),
                  f"{e['away']} @ {e['home']}", 'Regular' if e['type'] == 2 else 'Preseason',
                  f'{nm(ja) if ja else "?"} vs {nm(jh) if jh else "?"}', pct(tip_cal(ra * (1 - rh) / (ra * (1 - rh) + rh * (1 - ra)))))
    d_rng = (s, len(rows))
    R()
    R('Sources', f'ESPN NBA scoreboard, game summaries (boxscore starters and play-by-play) for {nl} 2025-26 regular-season '
      f'games, {npre} 2026-27 preseason and {nc} 2026-27 regular-season games; ESPN rosters and injuries. '
      f'Pulled {dt.datetime.now(ET).strftime("%-m/%-d %-I:%M %p")} ET. Probable starters are an estimate from recent '
      'starts, not official lineups; the main jumper (most recent opening tips this season, weighted to the newest) is '
      'always put in the probable five. Rebuilt by analysis/nba/build_nba_tab.py; model check in analysis/nba/backtest_fb.py.')

    width = max(len(r) for r in rows)
    rows = [[('' if v is None else v) for v in r] + [''] * (width - len(r)) for r in rows]
    meta = {'short': hdr_short, 'n_picks': len(picks), 'tips': tip_rng, 'mg': mg_rng, 'mp': mp_rng, 'a': a_rng, 'b': b_rng, 'c': c_rng, 'd': d_rng,
            'width': width, 'rows': len(rows), 'slate': slate_day}
    os.makedirs(OUT, exist_ok=True)
    json.dump({'NBA': rows, 'meta': meta}, open(os.path.join(OUT, 'sheet_values.json'), 'w'))
    with open(os.path.join(OUT, 'nba_tab.csv'), 'w', newline='') as f:
        csv.writer(f).writerows(rows)
    with open(os.path.join(OUT, 'shortlist.md'), 'w') as f:
        f.write(f'# NBA shortlist {slate_day} (not guaranteed)\n\nTip winner scores first {round(100 * a_first)}% (25-26).\n\n')
        for p in picks:
            f.write(f'- **{p[0]}: {p[1]}** ({p[2]}). {p[3]}\n')
        if CHAIN:   # two-slot report (Tim 11/5): 1st-shot pick and 2nd-chance pick per team
            f.write('\n## First basket two-slot picks (chain model)\n\n'
                    "1st-shot pick = most likely to take and make (or draw FTs on) his team's first shot. 2nd-chance pick = "
                    "most likely to score his team's first points after a miss (rebound, putback, FTs). Fair = his chance "
                    "to score the GAME's first points (FanDuel first basket, FT included).\n\n")
            for g in slate_games:
                fav = g['away'] if g['ptip'] >= 0.5 else g['home']
                pt = max(g['ptip'], 1 - g['ptip'])
                f.write(f"- {g['away']} @ {g['home']} {g['time']}: tip {fav} {round(100 * pt)}% "
                        f"({nm(g['ja'])} vs {nm(g['jh'])}); {g['away']} scores first {round(100 * g['pfirst'])}%\n")
                for tm in (fav, g['home'] if fav == g['away'] else g['away']):   # tip favorite first
                    (a1, tf1, fe1, _), (a2, tf2, _, sc2) = g['slots'][tm]
                    f.write(f"  - {tm}: 1st-shot pick {nm(a1)} {round(100 * g['chain'][a1])}% (fair {american(g['chain'][a1])}; "
                            f"scores on {tm}'s first shot {round(100 * fe1)}%); 2nd-chance pick {nm(a2)} "
                            f"{round(100 * g['chain'][a2])}% (fair {american(g['chain'][a2])}; after a miss {round(100 * sc2)}%)\n")
                top = max(g['chain'], key=g['chain'].get)
                if top not in [x[0] for t in g['slots'].values() for x in t]:
                    f.write(f"  - overall top: {nm(top)} {round(100 * g['chain'][top])}% (fair {american(g['chain'][top])})\n")
        f.write('\n## First basket method\n\n'
                'Dunk/layup includes tip-ins and putbacks; 2pt jumper includes floaters and hooks (book rules vary). '
                'First points counts free throws; first basket is the first made FG (FanDuel). Sample: '
                f"{MM.raw[LAST]['n']} games 25-26, {MM.raw[CUR]['n']} games 26-27.\n\n")
        for g in slate_games:
            a, b = g['m_pts'], g['m_fg']
            f.write(f"- {g['away']} @ {g['home']} {g['time']}: first points " +
                    ', '.join(f"{FM.SHORT[m]} {round(100 * a[m])}% ({american(a[m])})" for m in FM.METHODS_FT) +
                    '; first basket ' + ', '.join(f"{FM.SHORT[m]} {round(100 * b[m])}% ({american(b[m])})" for m in FM.METHODS) + '\n')
        f.write('\nBest player + method (fair price; bet only if the book pays more):\n\n')
        for pm, m, c in mpicks:
            sp = c['msplit']
            f.write(f"- **{nm(c['pid'])} first basket: {FM.SHORT[m]}** ({c['tm']} {c['at']} {c['opp']} {c['time']}). "
                    f"Est {100 * pm:.1f}% (fair {american(pm)}) = FB {round(100 * c['p'])}% x {round(100 * sp[m])}% "
                    f"if he scores first; his first-FG sample {round(c['m_n'])}, made FGs {round(c['m_mix'])}\n")
        f.write('\n## StarTool check (side by side, no blend)\n\n'
                + ('\n'.join(st_flags) if st_flags else
                   '- No StarTool cards saved for this slate yet. Add lines to out/startool/star_bomb.txt '
                   '(date|AWAY @ HOME|star,star|bomb,bomb) and rerun.') + '\n')
        f.write('\n## Tip-off\n\n')
        for g in slate_games:
            f.write(f"- {g['away']} @ {g['home']} {g['time']} ET: {nm(g['ja'])} vs {nm(g['jh'])}; away wins tip "
                    f"{round(100 * g['ptip'])}%, away scores first {round(100 * g['pfirst'])}%; "
                    f"raw tip {round(100 * g['ptip_raw'])}% (before the 12/13 calibration)\n")
    PAR.write_sections(slate_day)
    log(f'wrote {len(rows)} rows x {width} cols; picks {len(picks)}; meta {meta}')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--date', help='start looking for the slate on this date, YYYY-MM-DD (default today ET)')
    ap.add_argument('--fb-model', choices=('chain', 'fp', 'fg'), default='chain',
                    help='chain (default since 11/5/26 evening): possession chain; fp: first points incl FT + shot type '
                         '(11/5 morning); fg: the 11/2 first made FG model')
    ap.add_argument('--lineups', help='JSON file of confirmed lineups: {"WSH": {"five": [names], "jumper": name}}')
    ap.add_argument('--jumper-rule', choices=('costart', 'old'), default='costart',
                    help='costart (default since 11/19/26): with a lineup five and no jumper named, pick the jumper from '
                         'the five by co-start tip history; old: this season tip history for any player on the team')
    ap.add_argument('--tip-b', type=float, default=TIP_CAL['b'],
                    help='tip calibration slope (default 0.5 since 12/13/26; 1 = the old raw jumper-vs-jumper tip %%)')
    ap.add_argument('--team-fb', choices=('chain', 'old'), default='chain',
                    help="team first basket %%: chain (default since 12/24/26, Tim approved) = team_first chain share shrunk 0.1 "
                         "to 1/5; old = game first chance / team scores-first chance (logged as team_share_old either way)")
    a = ap.parse_args()
    FB_MODEL['name'] = a.fb_model
    TEAM_FB['name'] = a.team_fb
    JUMPER_RULE['name'] = a.jumper_rule
    TIP_CAL['b'] = a.tip_b
    lu = json.load(open(a.lineups)) if a.lineups else None
    d = dt.date.fromisoformat(a.date) if a.date else dt.datetime.now(ET).date()
    build(d, lambda m: print(m, file=sys.stderr), lu)


if __name__ == '__main__':
    main()
