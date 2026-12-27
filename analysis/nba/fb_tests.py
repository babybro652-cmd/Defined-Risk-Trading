#!/usr/bin/env python3
"""Two first basket tests (Tim approved 12/26/26, ideas from fb-patterns-2026-12-26.md). Report only: no model change.

TEST 1  Back-to-back (B2B) rest term. A team on a B2B (played the previous ET day) against a RESTED opponent gets a
        lower chance to score the game's first points. Variants: -2 / -4 / -6 points on the team-first %, a multiplier on
        its tip conversion (x0.95 / x0.90 / x0.85), a tip cut, and a walk-forward fit (size learned from earlier seasons
        only). Compared with the current model on team-first log loss and Brier, every season separately.
          team    4 seasons, 2023-24 to 2026-27: walk-forward team-first model = calibrated tip (actual jumpers,
                  b 0.5) x running league tip conversion. Same structure as the live team-first term.
          chain   the live chain, walk-forward (backtest_chain.run, actual fives and jumpers, tip calibrated inside the
                  chain), 2025-26 from 12/1/25 and 2026-27 to date: the B2B shift moves the team total, players inside
                  a team keep their split. Scored on team-first and on first scorer log loss.
TEST 2  Play-list tip band: 60-65% vs 65%+ calibrated tip favorite. Favorite team scores first, the #1 pick's hit rate
        vs expected, the 12/13 rule (tip 60%+ AND #1 16%+) vs the same rule at 65%+: bets per night, hits, expected,
        ROI at our own fair (hit / expected - 1) and at real FanDuel prices where we have them.
          wf      chain walk-forward as above.
          live    published picks 11/4 onward (tip_calib_bt rescale before 12/13, top3_log as published after).

  python3 analysis/nba/fb_tests.py
"""
import collections, csv, datetime as dt, json, math, os, sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tip_calib as T  # noqa: E402

B = 0.5
ET = ZoneInfo('America/New_York')
SEAS = ['2023-24', '2024-25', '2025-26', '2026-27']
lgt = lambda p: math.log(p / (1 - p))
sig = lambda x: 1 / (1 + math.exp(-x))


def season_of(d):
    y, m = int(d[:4]), int(d[5:7])
    s = y if m >= 7 else y - 1
    return f'{s}-{str(s + 1)[2:]}'


# ---------- B2B flags (ET dates, regular season) ----------
def load_games():
    out = {}
    for s in SEAS:
        G = json.load(open(os.path.join(HERE, 'data', f'games_{s}.json')))
        S = json.load(open(os.path.join(HERE, 'data', f'schedule_{s}.json')))
        utc = {g['id']: g['utc'] for day in S.values() for g in day}
        for g in G.values():
            if g.get('type') != 2 or g['id'] not in utc:
                continue
            u = dt.datetime.strptime(utc[g['id']], '%Y-%m-%dT%H:%MZ').replace(tzinfo=dt.timezone.utc).astimezone(ET)
            out[g['id']] = dict(g=g, s=s, d=u.date())
    played = collections.defaultdict(set)
    for x in out.values():
        played[x['g']['away']].add(x['d']); played[x['g']['home']].add(x['d'])
    for x in out.values():
        g = x['g']
        x['b2b'] = {t: (x['d'] - dt.timedelta(1)) in played[t] for t in (g['away'], g['home'])}
        a, h = x['b2b'][g['away']], x['b2b'][g['home']]
        x['tired'] = g['away'] if a and not h else g['home'] if h and not a else None   # B2B team vs rested opponent
    return out


GM = load_games()


# ---------- TEST 1 variants: P(away first) -> adjusted ----------
def adjust(pa, q, c, tired, away, v, shift_fit=0.0):
    """pa = base P(away first), q = calibrated P(away wins tip), c = tip conversion; tired = B2B team vs rested opp."""
    if tired is None or v == 'base':
        return pa
    tA = tired == away
    pb = pa if tA else 1 - pa                     # B2B team's chance
    qb = q if tA else 1 - q
    if v.startswith('add'):
        pb = pb - int(v[3:]) / 100
    elif v.startswith('conv'):
        m = float(v[4:])
        pb = pb - qb * c * (1 - m)                # its tip wins convert at c x m
    elif v == 'tip-4':
        pb = pb - .04 * (2 * c - 1)
    elif v == 'tip-4+conv0.90':
        qb2 = qb - .04
        pb = pb - .04 * (2 * c - 1) - qb2 * c * .10
    elif v == 'wf-fit':
        pb = pb - shift_fit
    pb = min(max(pb, .02), .98)
    return pb if tA else 1 - pb


VARS = ['base', 'add2', 'add4', 'add6', 'conv0.95', 'conv0.90', 'conv0.85', 'tip-4', 'tip-4+conv0.90', 'wf-fit']


def team_model():
    """Walk-forward team-first model, 4 seasons. Rows: (season, id, pa_base, q, c, tired, away, y_away_first)."""
    rows, prev = [], None
    lgn, lgw = 100.0, 65.5                         # running league tip conversion, prior 65.5% (100 pseudo games)
    for s in SEAS:
        gs = sorted((x for x in GM.values() if x['s'] == s and x['g'].get('fp') and x['g'].get('tip')
                     and x['g']['tip'].get('w') and len(x['g']['tip'].get('j', [])) == 2), key=lambda x: (x['d'], x['g']['id']))
        cur = collections.defaultdict(lambda: [0, 0])
        bd = collections.defaultdict(list)
        for x in gs:
            bd[x['d']].append(x)
        for d in sorted(bd):
            c = lgw / lgn
            for x in bd[d]:
                g = x['g']; r = {}
                for pid, tm in g['tip']['j']:
                    cc, l = cur[pid], (prev or {}).get(pid, [0, 0])
                    r[tm] = (3 * cc[1] + l[1] + 3) / (3 * cc[0] + l[0] + 6)
                ra, rh = r.get(g['away'], .5), r.get(g['home'], .5)
                q = T.cal(ra * (1 - rh) / (ra * (1 - rh) + rh * (1 - ra)), B)
                pa = q * c + (1 - q) * (1 - c)
                rows.append((s, g['id'], pa, q, c, x['tired'], g['away'], g['fp'][1] == g['away'], d))
            for x in bd[d]:
                g = x['g']
                for pid, tm in g['tip']['j']:
                    cur[pid][0] += 1; cur[pid][1] += g['tip']['w'] == tm
                lgn += 1; lgw += g['tip']['w'] == g['fp'][1]
        prev = dict(cur)
    return rows


def fit_shift(hist):
    """B2B team: mean(predicted - actual) on earlier games, shrunk with 300 pseudo games. hist = [(pb, yb)]."""
    if not hist:
        return 0.0
    n = len(hist)
    d = sum(p - y for p, y in hist) / n
    return d * n / (n + 300)


def score(rows, v, getp):
    ll = br = 0.0; per = []
    for r in rows:
        p, y = getp(r, v), r['y']
        x = -math.log(p if y else 1 - p); ll += x; br += (p - y) ** 2; per.append(x)
    return ll / len(rows), br / len(rows), per


def paired(a, b):
    d = [x - y for x, y in zip(a, b)]
    m = sum(d) / len(d)
    se = math.sqrt(sum((x - m) ** 2 for x in d) / (len(d) - 1) / len(d))
    return m, se


def test1_team():
    raw = team_model()
    # walk-forward fit: shift learned from all earlier seasons' B2B-vs-rested games (base model's error)
    hist = collections.defaultdict(list)
    for s, gid, pa, q, c, tired, away, y, d in raw:
        if tired:
            hist[s].append((pa if tired == away else 1 - pa, y if tired == away else not y))
    fits = {}
    for i, s in enumerate(SEAS):
        fits[s] = fit_shift([h for t in SEAS[:i] for h in hist[t]])
    rows = [dict(s=s, pa=pa, q=q, c=c, tired=tired, away=away, y=y) for s, gid, pa, q, c, tired, away, y, d in raw]
    getp = lambda r, v: adjust(r['pa'], r['q'], r['c'], r['tired'], r['away'], v, fits[r['s']])
    out = {}
    for s in SEAS + ['all']:
        rs = [r for r in rows if s == 'all' or r['s'] == s]
        sub = [r for r in rs if r['tired']]
        base = score(rs, 'base', getp); bsub = score(sub, 'base', getp)
        # observed vs predicted for the B2B team
        pred = sum(getp(r, 'base') if r['tired'] == r['away'] else 1 - getp(r, 'base') for r in sub) / len(sub)
        act = sum(r['y'] if r['tired'] == r['away'] else not r['y'] for r in sub) / len(sub)
        out[s] = dict(n=len(rs), nb=len(sub), pred=pred, act=act, fit=fits.get(s), v={})
        for v in VARS:
            a = score(rs, v, getp); asub = score(sub, v, getp)
            m, se = paired(a[2], base[2])
            out[s]['v'][v] = dict(ll=a[0], br=a[1], dll=m, se=se, llb=asub[0], dllb=asub[0] - bsub[0])
    return out


def chain_recs():
    import backtest_chain as bc
    cm = bc.cm
    orig = cm.game_probs
    cm.game_probs = lambda teams, pa, c=cm.CH: orig(teams, T.cal(pa, B), c)
    bc.KEEP_BENCH = True
    out = []
    for r in bc.run({'chain': {}}):
        g = r['g']
        pr = r['probs']['chain']
        pos = {p[0]: ('G' if p[6] in ('G', 'PG') else p[6]) for p in g['pl'] if p[2]}
        out.append(dict(d=r['d'], g=g, probs=pr, tmof=r['tmof'], pos=pos, qa=T.cal(r['pt'], B), win=r['win'],
                        a=g['away'], h=g['home'], s=season_of(r['d'])))
    cm.game_probs = orig
    return out


def test1_chain(recs):
    out = {}
    # league tip conversion for the conv variants: the chain's own average (about 0.655); fit from earlier seasons
    hist = collections.defaultdict(list)
    for r in recs:
        x = GM.get(r['g']['id']); r['tired'] = x['tired'] if x else None
        pr = r['probs']; tot = sum(pr.values())
        r['pa'] = sum(v for p, v in pr.items() if r['tmof'].get(p) == r['a']) / tot
        r['y'] = r['g']['fp'][1] == r['a']
    team = team_model()
    fitsrc = collections.defaultdict(list)
    for s, gid, pa, q, c, tired, away, y, d in team:
        if tired:
            fitsrc[s].append((pa if tired == away else 1 - pa, y if tired == away else not y))
    fits = {'2025-26': fit_shift(fitsrc['2023-24'] + fitsrc['2024-25']),
            '2026-27': fit_shift(fitsrc['2023-24'] + fitsrc['2024-25'] + fitsrc['2025-26'])}
    for s in ('2025-26', '2026-27'):
        rs = [r for r in recs if r['s'] == s]
        res = {}
        for v in VARS:
            tl, pl, tper, pper = 0.0, 0.0, [], []
            br = 0.0
            for r in rs:
                pa2 = adjust(r['pa'], r['qa'], .655, r['tired'], r['a'], v, fits[s])
                y = r['y']
                x = -math.log(pa2 if y else 1 - pa2); tl += x; tper.append(x); br += (pa2 - y) ** 2
                pr = r['probs']; tot = sum(pr.values())
                ta, tb = r['pa'], 1 - r['pa']
                w = r['win']
                pw = pr.get(w, 0) / tot
                if pw <= 0:
                    pw = 1e-3
                else:
                    pw = pw * (pa2 / ta if r['tmof'].get(w) == r['a'] else (1 - pa2) / tb)
                xp = -math.log(pw); pl += xp; pper.append(xp)
            res[v] = dict(tll=tl / len(rs), br=br / len(rs), pll=pl / len(rs), tper=tper, pper=pper)
        for v in VARS:
            res[v]['dt'] = paired(res[v]['tper'], res['base']['tper'])
            res[v]['dp'] = paired(res[v]['pper'], res['base']['pper'])
        sub = [r for r in rs if r['tired']]
        pred = sum(r['pa'] if r['tired'] == r['a'] else 1 - r['pa'] for r in sub) / len(sub)
        act = sum(r['y'] if r['tired'] == r['a'] else not r['y'] for r in sub) / len(sub)
        out[s] = dict(n=len(rs), nb=len(sub), pred=pred, act=act, fit=fits[s], v=res)
    return out


# ---------- TEST 2 ----------
def am_dec(a):
    a = float(a)
    return 1 + a / 100 if a > 0 else 1 + 100 / -a


def band(f):
    return '50-55' if f < .55 else '55-60' if f < .6 else '60-65' if f < .65 else '65+'


def test2_wf(recs):
    out = {}
    for s in ('2025-26', '2026-27'):
        rs = [r for r in recs if r['s'] == s]
        nights = len({r['d'] for r in rs})
        B_ = collections.defaultdict(lambda: dict(n=0, ft=0, ftp=0.0, n1=0, h1=0, e1=0.0, v1=0.0))
        rules = {k: dict(n=0, h=0, e=0.0, v=0.0) for k in ('60+ & 16%', '60-65 & 16%', '65+ & 16%')}
        for r in rs:
            pr = r['probs']; tot = sum(pr.values())
            fav, f = (r['a'], r['qa']) if r['qa'] >= .5 else (r['h'], 1 - r['qa'])
            pf = sum(v for p, v in pr.items() if r['tmof'].get(p) == fav) / tot
            top = max(pr, key=pr.get); p1 = pr[top] / tot
            hit = top == r['win']
            b = B_[band(f)]
            b['n'] += 1; b['ft'] += r['g']['fp'][1] == fav; b['ftp'] += pf
            b['n1'] += 1; b['h1'] += hit; b['e1'] += p1; b['v1'] += p1 * (1 - p1)
            if p1 >= .16 and f >= .6:
                for k, ok in (('60+ & 16%', True), ('60-65 & 16%', f < .65), ('65+ & 16%', f >= .65)):
                    if ok:
                        z = rules[k]; z['n'] += 1; z['h'] += hit; z['e'] += p1; z['v'] += p1 * (1 - p1)
        out[s] = dict(nights=nights, games=len(rs), bands=dict(B_), rules=rules)
    return out


def test2_live():
    import tip_calib_bt as TB
    import guard_switch_bt as GS
    P = GS.prices()
    G = json.load(open(os.path.join(HERE, 'data', 'games_2026-27.json')))
    gk = {}
    for g in G.values():
        if g.get('type') == 2 and g.get('fp'):
            gk[(g['date'], g['away'], g['home'])] = g

    def findg(d, game):
        a, h = [t.strip() for t in game.split('@')]
        return gk.get((d, a, h)) or gk.get(((dt.date.fromisoformat(d) + dt.timedelta(1)).isoformat(), a, h))

    games = {}   # (date, game) -> dict(fav_cal, fav team, #1 pc, hit, price)
    for p in TB.picks(B, '2026-11-04'):           # before 12/13, rescaled to the calibrated tip
        if p['rank_c'] != 1:
            continue
        a, h = p['game'].split(' @ ')
        g = findg(p['date'], p['game'])
        if not g:
            continue
        favteam = (p['tm'] if p['on_fav'] else (h if p['tm'] == a else a)) if p['tm'] != '?' else None
        games[(p['date'], p['game'])] = dict(f=p['fav_cal'], fav=favteam, p1=p['pc'], hit=p['hit'], g=g,
                                             price=P.get((p['date'], GS.norm(p['player']))), d=p['date'])
    for r in csv.DictReader(open(os.path.join(HERE, 'out', 'top3_log.csv'))):
        if r['date'] < '2026-12-13' or r['rank'] != '1' or r['result'] not in ('W', 'L') or not r['tip_cal']:
            continue
        g = findg(r['date'], r['game'])
        if not g:
            continue
        a, h = r['game'].split(' @ ')
        q = float(r['tip_cal'])
        fav = r['team'] if q >= .5 else (h if r['team'] == a else a)
        price = r['fd_odds'] or None
        price = float(price) if price else P.get((r['date'], GS.norm(r['player'])))
        games[(r['date'], r['game'])] = dict(f=max(q, 1 - q), fav=fav, p1=float(r['p']), hit=r['result'] == 'W', g=g,
                                             price=price, d=r['date'])
    nights = len({k[0] for k in games})
    B_ = collections.defaultdict(lambda: dict(n=0, ft=0, h1=0, e1=0.0, v1=0.0, np=0, pnl=0.0))
    rules = {k: dict(n=0, h=0, e=0.0, v=0.0, np=0, pnl=0.0, hp=0) for k in ('60+ & 16%', '60-65 & 16%', '65+ & 16%')}
    for k, x in games.items():
        b = B_[band(x['f'])]
        b['n'] += 1; b['ft'] += x['g']['fp'][1] == x['fav']; b['h1'] += x['hit']; b['e1'] += x['p1']
        b['v1'] += x['p1'] * (1 - x['p1'])
        if x['price']:
            b['np'] += 1; b['pnl'] += (am_dec(x['price']) - 1) if x['hit'] else -1
        if x['f'] >= .6 and x['p1'] >= .16:
            for kk, ok in (('60+ & 16%', True), ('60-65 & 16%', x['f'] < .65), ('65+ & 16%', x['f'] >= .65)):
                if ok:
                    z = rules[kk]; z['n'] += 1; z['h'] += x['hit']; z['e'] += x['p1']; z['v'] += x['p1'] * (1 - x['p1'])
                    if x['price']:
                        z['np'] += 1; z['hp'] += x['hit']; z['pnl'] += (am_dec(x['price']) - 1) if x['hit'] else -1
    last14 = (dt.date.fromisoformat(max(k[0] for k in games)) - dt.timedelta(13)).isoformat()
    return dict(nights=nights, games=len(games), bands=dict(B_), rules=rules, first=min(k[0] for k in games),
                last=max(k[0] for k in games))


def team_bands():
    """4-season walk-forward team model: favorite team scores first by band (calibrated tip)."""
    rows = team_model()
    out = {}
    for s in SEAS:
        c = collections.defaultdict(lambda: [0, 0, 0.0])
        for ss, gid, pa, q, cc, tired, away, y, d in rows:
            if ss != s:
                continue
            f = max(q, 1 - q); fa = q >= .5
            z = c[band(f)]; z[0] += 1; z[1] += (y if fa else not y); z[2] += pa if fa else 1 - pa
        out[s] = dict(c)
    return out


def main():
    print('# TEST 1: back-to-back term\n')
    t = test1_team()
    print('## Team model, 4 seasons (walk-forward). dLL x1000 vs current (SE); Brier x1000; B2B-games-only dLL x1000')
    for s in SEAS + ['all']:
        o = t[s]
        fit = '' if o['fit'] is None else f", wf-fit shift {100 * o['fit']:.1f} pts"
        print(f"\n### {s}: {o['n']} games, {o['nb']} B2B-vs-rested; B2B team predicted {100 * o['pred']:.1f}%, "
              f"scored first {100 * o['act']:.1f}%{fit}")
        print('| Variant | LL | dLL (SE) | Brier | dBrier | B2B games dLL |\n|---|---|---|---|---|---|')
        b = o['v']['base']
        for v in VARS:
            x = o['v'][v]
            print(f"| {v} | {x['ll']:.4f} | {1000 * x['dll']:+.2f} ({1000 * x['se']:.2f}) | {1000 * x['br']:.2f} | "
                  f"{1000 * (x['br'] - b['br']):+.2f} | {1000 * x['dllb']:+.1f} |")
    recs = chain_recs()
    c = test1_chain(recs)
    print('\n## Live chain (walk-forward, calibrated tip). Team-first and first-scorer LL, dLL x1000 (SE)')
    for s, o in c.items():
        print(f"\n### {s}: {o['n']} games, {o['nb']} B2B-vs-rested; B2B team chain {100 * o['pred']:.1f}%, "
              f"scored first {100 * o['act']:.1f}%, wf-fit shift {100 * o['fit']:.1f} pts")
        print('| Variant | Team LL | dLL (SE) | Brier x1000 | Scorer LL | dLL (SE) |\n|---|---|---|---|---|---|')
        for v in VARS:
            x = o['v'][v]
            print(f"| {v} | {x['tll']:.4f} | {1000 * x['dt'][0]:+.2f} ({1000 * x['dt'][1]:.2f}) | {1000 * x['br']:.2f} | "
                  f"{x['pll']:.4f} | {1000 * x['dp'][0]:+.2f} ({1000 * x['dp'][1]:.2f}) |")

    print('\n# TEST 2: play-list tip band\n')
    tb = team_bands()
    print('## Favorite team scores first by calibrated tip band (team model, walk-forward)')
    print('| Season | 50-55 | 55-60 | 60-65 | 65+ |\n|---|---|---|---|---|')
    for s in SEAS:
        print(f'| {s} | ' + ' | '.join(
            (lambda z: f"{z[0]}: {100 * z[1] / z[0]:.1f}% (pred {100 * z[2] / z[0]:.1f})")(tb[s][b]) if b in tb[s] else '-'
            for b in ('50-55', '55-60', '60-65', '65+')) + ' |')
    w = test2_wf(recs)
    for s, o in w.items():
        print(f"\n## Chain walk-forward {s}: {o['games']} games, {o['nights']} nights")
        print('| Band | Games | Fav scored first (chain pred) | #1 hit | #1 expected | ROI at our fair |\n|---|---|---|---|---|---|')
        for bk in ('50-55', '55-60', '60-65', '65+'):
            z = o['bands'].get(bk)
            if not z:
                continue
            print(f"| {bk} | {z['n']} | {100 * z['ft'] / z['n']:.1f}% ({100 * z['ftp'] / z['n']:.1f}) | {z['h1']} ({100 * z['h1'] / z['n']:.1f}%) "
                  f"| {100 * z['e1'] / z['n']:.1f}% | {100 * (z['h1'] / z['e1'] - 1):+.0f}% (SE {100 * math.sqrt(z['v1']) / z['e1']:.0f}) |")
        print('| Rule | Bets | Per night | Hit | Expected | ROI at our fair (SE) |\n|---|---|---|---|---|---|')
        for k, z in o['rules'].items():
            if z['n']:
                print(f"| {k} | {z['n']} | {z['n'] / o['nights']:.2f} | {z['h']} ({100 * z['h'] / z['n']:.1f}%) | {100 * z['e'] / z['n']:.1f}% | "
                      f"{100 * (z['h'] / z['e'] - 1):+.0f}% ({100 * math.sqrt(z['v']) / z['e']:.0f}) |")
    L = test2_live()
    print(f"\n## Live published picks {L['first']} to {L['last']}: {L['games']} games, {L['nights']} nights")
    print('| Band | Games | Fav scored first | #1 hit | #1 expected | FD-priced: n, $1 P&L |\n|---|---|---|---|---|---|')
    for bk in ('50-55', '55-60', '60-65', '65+'):
        z = L['bands'].get(bk)
        if z:
            print(f"| {bk} | {z['n']} | {100 * z['ft'] / z['n']:.1f}% | {z['h1']} ({100 * z['h1'] / z['n']:.1f}%) | {100 * z['e1'] / z['n']:.1f}% | "
                  f"{z['np']}, {z['pnl']:+.2f} |")
    print('| Rule | Bets | Per night | Hit | Expected | ROI at our fair | FD-priced: n, hits, $1 P&L, ROI |\n|---|---|---|---|---|---|---|')
    for k, z in L['rules'].items():
        if z['n']:
            roi = f"{100 * z['pnl'] / z['np']:+.0f}%" if z['np'] else '-'
            print(f"| {k} | {z['n']} | {z['n'] / L['nights']:.2f} | {z['h']} ({100 * z['h'] / z['n']:.1f}%) | {100 * z['e'] / z['n']:.1f}% | "
                  f"{100 * (z['h'] / z['e'] - 1):+.0f}% | {z['np']}, {z['hp']}, {z['pnl']:+.2f}, {roi} |")


if __name__ == '__main__':
    main()
