"""First basket pattern check (Tim 12/26: day, tip time, home/away, tip strength, position, B2B). Read only.
Usage: python3 analysis/nba/fb_patterns.py > out.md"""
import json, csv, math, collections, datetime as dt, sys
from zoneinfo import ZoneInfo
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import tip_calib as T
B = __import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/'
ET = ZoneInfo('America/New_York')
SEAS = ['2023-24', '2024-25', '2025-26', '2026-27']
DOW = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']

def tbucket(h, m):
    t = h + m / 60
    if t < 18: return '1 before 6 PM'
    if t < 19.75: return '2 7 PM (6-7:44)'
    if t < 21.5: return '3 8-9 PM (7:45-9:29)'
    return '4 late (9:30+)'

games = []
for s in SEAS:
    G = json.load(open(B + f'data/games_{s}.json'))
    S = json.load(open(B + f'data/schedule_{s}.json'))
    utc = {g['id']: g['utc'] for day in S.values() for g in day}
    try: FM = json.load(open(B + f'data/fdmethod_{s}.json'))
    except Exception: FM = {}
    for g in G.values():
        if g.get('type') != 2 or not g.get('fp') or g['id'] not in utc: continue
        u = dt.datetime.strptime(utc[g['id']], '%Y-%m-%dT%H:%MZ').replace(tzinfo=dt.timezone.utc).astimezone(ET)
        pos = {p[0]: p[6] for p in g['pl']}
        st = {p[0]: p[2] for p in g['pl']}
        fpid, fteam = g['fp'][0], g['fp'][1]
        tw = g['tip']['w'] if g.get('tip') and g['tip'].get('w') else None
        games.append(dict(id=g['id'], s=s, d=u.date(), dow=DOW[u.weekday()], tb=tbucket(u.hour, u.minute),
                          away=g['away'], home=g['home'], fteam=fteam, fpid=fpid, fpos=pos.get(fpid, '?'),
                          fstart=st.get(fpid), fpts=g['fp'][2], tw=tw, g=g,
                          fdm=(FM.get(g['id'], {}).get('fp') or [None, None])[1]))
by_id = {x['id']: x for x in games}
# back-to-back: team played previous ET day
played = collections.defaultdict(set)
for x in games:
    played[x['away']].add(x['d']); played[x['home']].add(x['d'])
for x in games:
    x['b2b'] = {t: (x['d'] - dt.timedelta(1)) in played[t] for t in (x['away'], x['home'])}

def pct(k, n): return f"{k}/{n} = {100*k/n:.1f}%" if n else '0/0'
def se(p, n): return 100 * math.sqrt(p * (1 - p) / n) if n else 0

out = []
def P(*a): out.append(' '.join(str(z) for z in a))

P('## A. All regular-season games 2023-24 to 2026-27 (to 12/25)')
P('N games', len(games), collections.Counter(x['s'] for x in games))
def rate_table(title, key, cond, keyorder=None):
    c = collections.defaultdict(lambda: [0, 0])
    for x in games:
        k = key(x)
        if k is None: continue
        v = cond(x)
        if v is None: continue
        c[k][0] += v; c[k][1] += 1
    P(f'\n### {title}')
    P('| Group | Games | Rate | SE |'); P('|---|---|---|---|')
    for k in (keyorder or sorted(c)):
        if k not in c: continue
        a, n = c[k]; P(f'| {k} | {n} | {100*a/n:.1f}% | {se(a/n, n):.1f} |')
home_first = lambda x: int(x['fteam'] == x['home'])
twf = lambda x: None if not x['tw'] else int(x['fteam'] == x['tw'])
rate_table('Home team scores first, by season', lambda x: x['s'], home_first)
rate_table('Home team scores first, by day', lambda x: x['dow'], home_first, DOW)
rate_table('Home team scores first, by tip time ET', lambda x: x['tb'], home_first)
rate_table('Home team wins the tip, by season', lambda x: x['s'], lambda x: None if not x['tw'] else int(x['tw'] == x['home']))
rate_table('Tip winner scores first, by season', lambda x: x['s'], twf)
rate_table('Tip winner scores first, by day', lambda x: x['dow'], twf, DOW)
rate_table('Tip winner scores first, by tip time ET', lambda x: x['tb'], twf)
rate_table('Tip winner scores first, home vs away tip winner', lambda x: None if not x['tw'] else ('home won tip' if x['tw'] == x['home'] else 'away won tip'), twf)
def b2bk(x):
    a, h = x['b2b'][x['away']], x['b2b'][x['home']]
    return {(False, False): 'both rested', (True, False): 'away on B2B only', (False, True): 'home on B2B only', (True, True): 'both B2B'}[(a, h)]
rate_table('Home team scores first, by back-to-back', b2bk, home_first)
def b2b_side(x):
    a, h = x['b2b'][x['away']], x['b2b'][x['home']]
    if a == h: return None
    return 'B2B team'
rate_table('In games with exactly one team on a B2B: B2B team scores first', b2b_side, lambda x: int(x['b2b'][x['fteam']]))
rate_table('Same, B2B team wins the tip', b2b_side, lambda x: None if not x['tw'] else int(x['b2b'][x['tw']]))
rate_table('Same, tip winner scores first', b2b_side, twf)
P('\n### Games per tip time bucket and day', collections.Counter(x['tb'] for x in games), collections.Counter(x['dow'] for x in games))
# first scorer position / method
rate_table('First scorer position (share), by season: C', lambda x: x['s'], lambda x: int(x['fpos'] == 'C'))
rate_table('First scorer position (share), by season: G', lambda x: x['s'], lambda x: int(x['fpos'] == 'G'))
rate_table('First scorer position (share), by season: F', lambda x: x['s'], lambda x: int(x['fpos'] == 'F'))
rate_table('First scorer was a starter', lambda x: x['s'], lambda x: None if x['fstart'] is None else int(bool(x['fstart'])))
for m in ['layup', 'dunk', '3', 'ft', 'other']:
    rate_table(f'FanDuel method of first points = {m}, by season', lambda x: x['s'] if x['fdm'] else None, lambda x, m=m: int(x['fdm'] == m))
P('\nfdm values', collections.Counter(x['fdm'] for x in games if x['fdm']))
rate_table('First points is a 3, by tip time', lambda x: x['tb'] if x['fdm'] else None, lambda x: int(x['fdm'] == '3'))
rate_table('First points by a C, by tip time', lambda x: x['tb'], lambda x: int(x['fpos'] == 'C'))
rate_table('First points by a C, by day', lambda x: x['dow'], lambda x: int(x['fpos'] == 'C'), DOW)
rate_table('First points 3PT by position', lambda x: x['fpos'] if x['fdm'] else None, lambda x: int(x['fdm'] == '3'))

# B. tip favourite strength: walk-forward actual jumpers
P('\n## B. Tip favorite strength (walk-forward, actual jumpers, calibrated b 0.5), 2024-25 to 2026-27')
def wf():
    rows = []
    prev = None
    for s in ('2024-25', '2025-26', '2026-27'):
        G = json.load(open(B + f'data/games_{s}.json'))
        gs = sorted((g for g in G.values() if g.get('type') == 2 and g.get('tip') and g['tip'].get('w') and len(g['tip'].get('j', [])) == 2), key=lambda g: (g['date'], g['id']))
        cur = collections.defaultdict(lambda: [0, 0]); bd = collections.defaultdict(list)
        for g in gs: bd[g['date']].append(g)
        for d in sorted(bd):
            for g in bd[d]:
                r = {}
                for pid, tm in g['tip']['j']:
                    c, l = cur[pid], (prev or {}).get(pid, [0, 0])
                    r[tm] = (3 * c[1] + l[1] + 3) / (3 * c[0] + l[0] + 6)
                ra, rh = r.get(g['away'], .5), r.get(g['home'], .5)
                pa = ra * (1 - rh) / (ra * (1 - rh) + rh * (1 - ra))
                rows.append((pa, g))
            for g in bd[d]:
                for pid, tm in g['tip']['j']:
                    cur[pid][0] += 1; cur[pid][1] += g['tip']['w'] == tm
        prev = dict(cur)
    return rows
def strength_table(rows, title):
    c = collections.defaultdict(lambda: [0, 0, 0, 0, 0.0])  # n, fav won tip, fav scored first, tipwinner scored first, sum p
    for q, g in rows:
        fav = g['away'] if q >= .5 else g['home']; pf = max(q, 1 - q)
        b = '50-55' if pf < .55 else '55-60' if pf < .6 else '60-65' if pf < .65 else '65%+'
        x = c[b]; x[0] += 1; x[1] += g['tip']['w'] == fav; x[2] += g['fp'][1] == fav; x[3] += g['fp'][1] == g['tip']['w']; x[4] += pf
    P(f'\n### {title}')
    P('| Tip fav % | Games | Priced | Fav won tip | Fav team scored first (SE) | Tip winner scored first |'); P('|---|---|---|---|---|---|')
    for b in ['50-55', '55-60', '60-65', '65%+']:
        n, w, f, t, sp = c[b]
        if n: P(f'| {b} | {n} | {100*sp/n:.1f}% | {100*w/n:.1f}% | {100*f/n:.1f}% ({se(f/n,n):.1f}) | {100*t/n:.1f}% |')
wr = [(T.cal(pa, .5), g) for pa, g in wf()]
strength_table(wr, 'Walk-forward calibrated (b 0.5)')
# C. live published picks
P('\n## C. Live published picks, top3_log 11/4 onward')
rows = [r for r in csv.DictReader(open(B + 'out/top3_log.csv'))]
gk = {}
for x in games:
    if x['s'] == '2026-27':
        gk[(x['g']['date'], x['away'], x['home'])] = x
        gk[(x['d'].isoformat(), x['away'], x['home'])] = x
def findg(d, game):
    a, h = [t.strip() for t in game.split('@')]
    return gk.get((d, a, h)) or gk.get(((dt.date.fromisoformat(d) + dt.timedelta(1)).isoformat(), a, h))
lv = []
for r in rows:
    if r['result'] not in ('W', 'L'): continue
    x = findg(r['date'], r['game'])
    lv.append((r, x))
P('graded rows', len(lv), 'unmatched', sum(1 for r, x in lv if x is None))
def hit_table(title, sel, key, order=None):
    c = collections.defaultdict(lambda: [0, 0, 0.0, 0.0])
    for r, x in lv:
        if not sel(r, x): continue
        k = key(r, x)
        if k is None: continue
        p = float(r['p_cal']) if r.get('p_cal') else float(r['p'])
        z = c[k]; z[0] += 1; z[1] += r['result'] == 'W'; z[2] += p; z[3] += p * (1 - p)
    P(f'\n### {title}')
    P('| Group | Picks | Hit | Expected | Diff (SE) |'); P('|---|---|---|---|---|')
    tot = [0, 0, 0, 0]
    for k in (order or sorted(c)):
        if k not in c: continue
        n, w, e, v = c[k]
        for i, val in enumerate(c[k]): tot[i] += val
        P(f'| {k} | {n} | {w} ({100*w/n:.1f}%) | {100*e/n:.1f}% | {100*(w-e)/n:+.1f} ({100*math.sqrt(v)/n:.1f}) |')
    n, w, e, v = tot
    if n: P(f'| All | {n} | {w} ({100*w/n:.1f}%) | {100*e/n:.1f}% | {100*(w-e)/n:+.1f} ({100*math.sqrt(v)/n:.1f}) |')
r1 = lambda r, x: r['rank'] == '1' and x is not None
hit_table('#1 pick by season part (expected = published p)', r1, lambda r, x: 'before 12/13 (raw tip era)' if r['date'] < '2026-12-13' else 'since 12/13')
hit_table('#1 pick by day', r1, lambda r, x: x['dow'], DOW)
hit_table('#1 pick by tip time ET', r1, lambda r, x: x['tb'])
hit_table('#1 pick home vs away', r1, lambda r, x: 'home' if r['team'] == x['home'] else 'away' if r['team'] == x['away'] else None)
hit_table('#1 pick position', r1, lambda r, x: next((p[6] for p in x['g']['pl'] if x['g']['nm'].get(p[0], '').lower() == r['player'].lower()), '?'))
hit_table('#1 pick on tip-favored team?', r1, lambda r, x: None if not r['tip_cal'] else ('on tip fav' if float(r['tip_cal']) >= .5 else 'on tip dog'))
hit_table('#1 pick by own team calibrated tip', r1, lambda r, x: None if not r['tip_cal'] else ('<50' if float(r['tip_cal']) < .5 else '50-55' if float(r['tip_cal']) < .55 else '55-60' if float(r['tip_cal']) < .6 else '60-65' if float(r['tip_cal']) < .65 else '65+'))
hit_table('#1 pick rule_pass', r1, lambda r, x: r['rule_pass'] or None)
hit_table('#1 pick by B2B of his team', r1, lambda r, x: None if r['team'] not in x['b2b'] else ('team on B2B' if x['b2b'][r['team']] else 'rested'))
hit_table('All top 3 by tip time', lambda r, x: x is not None, lambda r, x: x['tb'])
hit_table('All top 3 by day', lambda r, x: x is not None, lambda r, x: x['dow'], DOW)
hit_table('All top 3 by rank', lambda r, x: x is not None, lambda r, x: r['rank'])
# live tip favourite strength from top3_log (one per game)
P('\n### Live tip favorite (calibrated, as published / backfilled), one row per game')
seen = {}
for r, x in lv:
    if not r['tip_cal'] or x is None or not x['tw']: continue
    seen[(r['date'], r['game'])] = (float(r['tip_cal']), r['team'], x)
c = collections.defaultdict(lambda: [0, 0, 0, 0, 0.0])
for (d, gm), (q, team, x) in seen.items():
    other = x['home'] if team == x['away'] else x['away']
    fav, pf = (team, q) if q >= .5 else (other, 1 - q)
    b = '50-55' if pf < .55 else '55-60' if pf < .6 else '60-65' if pf < .65 else '65%+'
    z = c[b]; z[0] += 1; z[1] += x['tw'] == fav; z[2] += x['fteam'] == fav; z[3] += x['fteam'] == x['tw']; z[4] += pf
P('| Tip fav % | Games | Priced | Fav won tip | Fav team scored first (SE) | Tip winner scored first |'); P('|---|---|---|---|---|---|')
for b in ['50-55', '55-60', '60-65', '65%+']:
    n, w, f, t, sp = c[b]
    if n: P(f'| {b} | {n} | {100*sp/n:.1f}% | {100*w/n:.1f}% | {100*f/n:.1f}% ({se(f/n,n):.1f}) | {100*t/n:.1f}% |')
# D. FanDuel favourite among priced players
P('\n## D. FanDuel shortest price among the players we have prices for')
def am2p(o):
    o = float(o); return 100 / (o + 100) if o > 0 else -o / (-o + 100)
prices = collections.defaultdict(dict)  # (date, game) -> name -> odds
for r in rows:
    o = r['fd_odds'] or r['odds']
    if o:
        try: prices[(r['date'], r['game'].replace(' ', ''))][r['player']] = float(o)
        except ValueError: pass
for r in csv.DictReader(open(B + 'out/guard_track.csv')):
    if r['fd_price'] and r['scope'] == 'game':
        prices[(r['date'], r['game'].replace(' ', ''))].setdefault(r['player'], float(r['fd_price'].replace('+', '')))
for r in csv.DictReader(open(B + '../odds/out/market_check.csv')):
    if r['sport'] == 'NBA' and r['market'] == 'fb' and r['fd_price']:
        try: prices[(r['date'], r['game'].replace(' ', ''))].setdefault(r['pick'], float(r['fd_price'].replace('+', '')))
        except ValueError: pass
fav_rows = []
our1 = {(r['date'], r['game'].replace(' ', '')): r for r in rows if r['rank'] == '1'}
for (d, gm), pr in prices.items():
    if len(pr) < 2: continue
    x = findg(d, gm.replace('@', ' @ '))
    if x is None or x['d'] > dt.date(2026, 12, 25): continue
    nm, o = min(pr.items(), key=lambda kv: kv[1])
    fs = x['g']['nm'].get(x['fpid'], '')
    hit = fs.lower() == nm.lower()
    o1 = our1.get((d, gm))
    fav_rows.append((d, gm, nm, o, am2p(o), hit, len(pr), o1['player'] if o1 else None, x))
n = len(fav_rows); w = sum(f[5] for f in fav_rows); e = sum(f[4] for f in fav_rows)
P(f'FD favorite (shortest among {sum(f[6] for f in fav_rows)/max(n,1):.1f} priced players per game): {n} games, hit {w} ({100*w/max(n,1):.1f}%), implied {100*e/max(n,1):.1f}% (vig in), SE {se(w/max(n,1), max(n,1)):.1f}')
same = [f for f in fav_rows if f[7] and f[7].lower() == f[2].lower()]
P(f'FD fav = our #1: {len(same)} games, hit {sum(f[5] for f in same)}; FD fav differs: {n-len(same)} games, FD fav hit {sum(f[5] for f in fav_rows)-sum(f[5] for f in same)}')
# our #1 in those games
oth = [f for f in fav_rows if f[7] and f[7].lower() != f[2].lower()]
w1 = 0
for f in oth:
    fs = f[8]['g']['nm'].get(f[8]['fpid'], '')
    w1 += fs.lower() == f[7].lower()
P(f'  in the differ games our #1 hit {w1}/{len(oth)}')
pnl = sum((f[3] / 100 if f[3] > 0 else 100 / -f[3]) if f[5] else -1 for f in fav_rows)
P(f'  $1 on every FD fav: {pnl:+.2f} over {n}')
c = collections.defaultdict(lambda: [0, 0, 0.0])
for f in fav_rows:
    for k in (f[8]['dow'], f[8]['tb'], 'home' if any(f[2].lower() == f[8]['g']['nm'].get(p[0], '').lower() and p[1] == f[8]['home'] for p in f[8]['g']['pl']) else 'away'):
        c[k][0] += 1; c[k][1] += f[5]; c[k][2] += f[4]
P('| Group | Games | FD fav hit | Implied |'); P('|---|---|---|---|')
for k in DOW + sorted(set(x['tb'] for x in games)) + ['home', 'away']:
    if k in c: n_, w_, e_ = c[k]; P(f'| {k} | {n_} | {w_} ({100*w_/n_:.1f}%) | {100*e_/n_:.1f}% |')
P('date range of priced games', min(f[0] for f in fav_rows), max(f[0] for f in fav_rows))
print('\n'.join(out))
