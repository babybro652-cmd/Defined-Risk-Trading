"""Halftime live parlay builder (Tim approved 12/17/26). Only for games Tim has a bet in.

  python3 analysis/odds/live_parlay.py --games "NY@NO"                       # NBA, today ET, logs the suggestions
  python3 analysis/odds/live_parlay.py --games "NY@NO,LAL@MIN" --with-check  # also prints live_check.py per game
  python3 analysis/odds/live_parlay.py --sport nfl --games "NE@KC"
  python3 analysis/odds/live_parlay.py --games "SA@CLE" --date 2026-12-15 --replay   # historical dry run (finished game)
  python3 analysis/odds/live_parlay.py grade --date 2026-12-16                # next-morning grading (NBA and NFL)

Rules (strict on purpose: the scorecard shows parlays at -72% ROI):
  - Games: each one passed that is at halftime or in Q3 (NBA) / halftime or the 2nd half (NFL). Others are skipped.
  - Legs: FanDuel 2nd-half spread / total and full-game player props whose live price is at or past our take-at
    (fair profit x1.2 on our live projection, the live_check.py rule), never shorter than -300.
    2H total needs a 3+ pt gap and 2H spread a 2+ pt gap on top (live_check.py rule).
    NBA props: threes, rebounds, assists (Over or Under) and points UNDER only (never points overs in a parlay).
    NFL props: receptions, and anytime TD only for players with rushing attempts (RB / QB rule).
  - Parlays: 2 legs; 3 legs only if every leg is strong (EV 20%+ at FanDuel's price). Different games first.
    Same-game legs only if they do not pull against each other (no Over + Under, no side + opponent player overs,
    no total Under + player overs, no two legs on one player). Same-game = SGP: FanDuel reprices those, check the app.
  - Combined % = product of the legs, fair = 1/combined, take-at = fair decimal x1.2. Est price = product of FanDuel
    leg prices (non-SGP). $0.50 for a 2-leg, $0.25 for a 3-leg or SGP. Max 2 parlays per check.
  - Every suggestion is logged to out/live_parlays.csv and to model_track (nba_live_parlay / nfl_live_parlay in
    props_track.csv / nfl_track.csv) as a "Pick" row. --dry-run and --replay log nothing (unless --log-file).
"""
import argparse, csv, datetime, glob, gzip, itertools, json, math, os, re, subprocess, sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(A, 'reports'))
import unabated as U  # noqa: E402
import live_check as L  # noqa: E402
import model_track as MT  # noqa: E402

ET = ZoneInfo('America/New_York')
OUT = os.path.join(HERE, 'out', 'live_parlays.csv')
FIELDS = ['logged_at', 'date', 'sport', 'games', 'sgp', 'n_legs', 'legs', 'combined_p', 'fair', 'take_at', 'est_price',
          'stake', 'placed', 'result', 'leg_results', 'pnl_1', 'source', 'leg_json']
HALF_SD = {'nba': (12.5, 9.0), 'nfl': (10.0, 10.0)}      # sd of a full half: (total, margin)
NBA_KINDS = {73: 'points', 69: 'threes', 77: 'rebounds', 70: 'assists'}
NFL_KINDS = {15: 'receptions', 216: 'anytime td'}
STRONG_EV = 0.20
MIN_DEC = 1 + 100 / 300                                   # -300 rule


# ---------------------------------------------------------------- helpers
def ts(s):
    if not s:
        return None
    try:
        return datetime.datetime.fromisoformat(str(s)[:19]).replace(tzinfo=datetime.timezone.utc)
    except ValueError:
        return None


def take_dec(p):
    return 1 + (1 / p - 1) * 1.2


def am(dec):
    return f'+{round((dec - 1) * 100)}' if dec >= 2 else f'-{round(100 / (dec - 1))}'


def home_spread(summ, home_ab):
    """Pregame home spread from ESPN pickcenter ("SA -3.5" -> home +3.5)."""
    pc = (summ.get('pickcenter') or [{}])[0]
    det = (pc.get('details') or '').strip()
    m = re.match(r'([A-Z]+)\s+(-?\d+(?:\.\d+)?)', det)
    if not m:
        return 0.0
    n = abs(float(m.group(2)))
    return -n if m.group(1) == home_ab else n


def _periods(c):
    """[(period, points)] from an ESPN competitor (scoreboard has value/period, the summary header displayValue)."""
    out = []
    for i, x in enumerate(c.get('linescores') or [], 1):
        v = x.get('value', x.get('displayValue'))
        try:
            out.append((int(x.get('period', i)), float(v or 0)))
        except (TypeError, ValueError):
            pass
    return out


def h1_score(c):
    return sum(v for per, v in _periods(c) if per <= 2)


def h2_score(c):
    return sum(v for per, v in _periods(c) if per >= 3)          # 2nd half includes OT


# ---------------------------------------------------------------- game state
def game_state(sport, ev, summ):
    comp = ev['competitions'][0]['competitors']
    c = {x['homeAway']: x for x in comp}
    elapsed, detail = L.clock_state(sport, ev)
    st = ev['status']['type']
    s = dict(sport=sport, event_id=ev['id'], start=ts(ev['date']), detail=detail, elapsed=elapsed,
             gm=L.GAME_MIN[sport], home=c['home']['team']['abbreviation'], away=c['away']['team']['abbreviation'],
             hs=float(c['home'].get('score') or 0), as_=float(c['away'].get('score') or 0),
             h1h=h1_score(c['home']), h1a=h1_score(c['away']),
             tokens=[x['team'].get('shortDisplayName') or x['team'].get('name') for x in comp],
             box=L.box(sport, summ), state=st['state'], halftime=st.get('name') == 'STATUS_HALFTIME')
    s['game'] = f"{s['away']}@{s['home']}"
    s['pre_total'] = (summ.get('pickcenter') or [{}])[0].get('overUnder')
    s['home_spread'] = home_spread(summ, s['home'])
    per = ev['status'].get('period', 0)
    if sport == 'nba':
        s['eligible'] = st['state'] == 'in' and (s['halftime'] or per == 3 or (per == 2 and elapsed >= 24))
    else:
        s['eligible'] = st['state'] == 'in' and (s['halftime'] or per >= 3 or elapsed >= 30)
    return s


def clock_s(txt):
    m, _, sec = str(txt).partition(':')
    return float(m) * 60 + float(sec) if sec else float(m)


def replay_halftime(sport, ev, summ):
    """Rebuild the halftime state of a FINISHED NBA game from ESPN play-by-play (historical dry run)."""
    s = game_state(sport, ev, summ)
    s.update(elapsed=s['gm'] / 2, hs=s['h1h'], as_=s['h1a'], detail='Halftime (replay)', state='in', halftime=True,
             eligible=True)
    if sport != 'nba':
        s['box'] = {}           # NFL replay: score / 2H lines only
        return s
    final = s['box']
    by_id = {}
    for t in summ['boxscore']['players']:
        for a in t['statistics'][0]['athletes']:
            by_id[a['athlete']['id']] = (a['athlete']['displayName'], t['team']['abbreviation'], a.get('starter'))
    box = {U.name_key(nm): {'name': nm, 'team': tm, 'starter': stt, 'MIN': 0.0, 'PTS': 0.0, '3PT': 0.0, 'REB': 0.0,
                            'AST': 0.0, 'PF': 0.0} for nm, tm, stt in by_id.values()}
    on = {k for k, v in box.items() if v['starter']}
    last = {k: 720.0 for k in on}                         # clock (s) when he came on, in the current period
    cur_per = 1

    def rec(pid):
        v = by_id.get(pid)
        return U.name_key(v[0]) if v else None
    for p in summ.get('plays', []):
        per = p['period']['number']
        if per > 2:
            break
        if per != cur_per:                                 # close the old period
            for k in on:
                box[k]['MIN'] += last.get(k, 720.0) / 60
            last = {k: 720.0 for k in on}
            cur_per = per
        ids = [x['athlete']['id'] for x in p.get('participants', []) if x.get('athlete')]
        typ = p['type']['text'].lower()
        txt = p.get('text', '').lower()
        k0 = rec(ids[0]) if ids else None
        clk = clock_s(p['clock']['displayValue'])
        if 'substitution' in typ and len(ids) >= 2:
            kin, kout = rec(ids[0]), rec(ids[1])
            if kout in on:
                box[kout]['MIN'] += (last.get(kout, 720.0) - clk) / 60
                on.discard(kout)
            if kin:
                on.add(kin); last[kin] = clk
            continue
        if not k0:
            continue
        if p.get('scoringPlay'):
            box[k0]['PTS'] += p.get('scoreValue', 0)
            if p.get('scoreValue') == 3:
                box[k0]['3PT'] += 1
            if 'assists' in txt and len(ids) >= 2 and rec(ids[1]):
                box[rec(ids[1])]['AST'] += 1
        elif 'rebound' in typ:
            box[k0]['REB'] += 1
        elif 'foul' in typ and 'technical' not in typ:
            box[k0]['PF'] += 1
    for k in on:
        box[k]['MIN'] += last.get(k, 720.0) / 60
    s['box'] = box
    s['final_box'] = final
    return s


# ---------------------------------------------------------------- boards
def prior_map(league):
    """{(name_key, bet_type): pregame main line (median across books)} from the newest plan-time props snapshot."""
    out = {}
    snaps = sorted(glob.glob(os.path.join(HERE, 'cache', f'snap_market_{league}_props_odds_*.json.gz')), reverse=True)[:8]
    if not snaps:
        return out
    try:
        ppl = U.people(league, 'props')
    except Exception:
        return out
    names = {pid: U.name_key(f"{p.get('firstName', '')} {p.get('lastName', '')}") for pid, p in ppl.items()}
    acc = {}
    for sp in snaps:
        data = json.load(gzip.open(sp, 'rt'))['data']
        for l in U.iter_lines(data, phases=('pregame',)):
            if l['period'] == 1 and not l['alt'] and l['side_index'] == 0 and l['person_id'] in names:
                k = (names[l['person_id']], l['bet_type'])
                if l['points'] is not None:
                    acc.setdefault(k, []).append(l['points'])
                if l['bet_type'] == 216 and l['price'] is not None and (l['points'] in (None, 0.5)):
                    acc.setdefault((names[l['person_id']], 'td_p'), []).append(U.implied(l['price']) / 1.06)
    for k, v in acc.items():
        if (k[0], k[1]) not in out:
            v.sort(); out[k] = v[len(v) // 2]
    return out


def live_board(sport, states):
    """FanDuel lines for these games updated after tip: 2H spread / total (period 3) and full-game props."""
    fd = U.fanduel_id(sport, 'props')
    tm = {}
    try:
        tm = {i: L.ALIAS.get(t.get('abbreviation', '').upper(), t.get('abbreviation', '').upper())
              for i, t in U.teams(sport).items()}
    except Exception:
        pass
    lines, note = [], ''
    try:
        st = U.odds(sport, 'straight', fresh=True, ttl=0)
        for l in U.iter_lines(st):
            if l['book'] == fd and l['period'] == 3 and l['bet_type'] in (2, 3):
                l['team'] = tm.get(l['team_id'], '')
                lines.append(l)
    except Exception as e:                                # feed error / timeout: say so, keep going
        note += f'straight board error ({e}). '
    kinds = NBA_KINDS if sport == 'nba' else NFL_KINDS
    try:
        pr = U.odds(sport, 'props', list(kinds), fresh=True, ttl=0)
        ppl = U.people(sport, 'props')
        for l in U.iter_lines(pr):
            if l['book'] == fd and l['period'] == 1 and l['bet_type'] in kinds:
                p = ppl.get(l['person_id'], {})
                l['name'] = f"{p.get('firstName', '')} {p.get('lastName', '')}".strip()
                lines.append(l)
    except Exception as e:
        note += f'props board error ({e}). '
    out = {}
    for s in states:
        gl = [l for l in lines if all(t in (l['event'] or '') for t in s['tokens'])
              and (ts(l['modified']) or s['start']) >= s['start']]          # live-updated after tip only
        out[s['game']] = gl
    return out, note


def synth_board(s):
    """Replay only: a made-up FanDuel board (book doubles the first half, -115 both sides; 2H lines from the pregame
    numbers at -110) so the whole pipeline can be exercised on a finished game. Never logged as real."""
    link = 'https://www.gambly.com/deeplink/odds/2/SYNTHETIC/_'
    out = []
    if s['pre_total']:
        t = math.floor(float(s['pre_total']) / 2) + 0.5
        for i in (0, 1):
            out.append(dict(bet_type=3, period=3, side_index=i, points=t, price=-110, deeplink=link, team=''))
    hp = s['home_spread'] / 2
    hp = math.floor(hp) + 0.5 if hp == int(hp) else hp
    out.append(dict(bet_type=2, period=3, side_index=1, points=hp, price=-110, deeplink=link, team=s['home']))
    out.append(dict(bet_type=2, period=3, side_index=0, points=-hp, price=-110, deeplink=link, team=s['away']))
    lab = {'points': 'PTS', 'threes': '3PT', 'rebounds': 'REB', 'assists': 'AST'}
    for rec in s['box'].values():
        if rec.get('MIN', 0) < 10:
            continue
        for bt, kind in NBA_KINDS.items():
            cur = rec.get(lab[kind], 0)
            ln = math.floor(cur * 2) + 0.5
            for i in (0, 1):
                out.append(dict(bet_type=bt, period=1, side_index=i, points=ln, price=-115, deeplink=link,
                                name=rec['name'], alt=False))
    return out


# ---------------------------------------------------------------- legs
def leg_p_2h(s, l):
    """Model chance for a 2nd-half total / spread line."""
    gm, el = s['gm'], s['elapsed']
    rem = max(gm - el, 0)
    sd_t, sd_m = HALF_SD[s['sport']]
    frac = rem / (gm / 2)
    total = s['hs'] + s['as_']
    h2_so_far = total - (s['h1h'] + s['h1a'])
    if l['bet_type'] == 3:
        pace = total / el * gm if el else (s['pre_total'] or 0)
        w = el / gm
        proj = w * pace + (1 - w) * float(s['pre_total']) if s['pre_total'] else pace
        mu = h2_so_far + max(proj - total, 0)
        sd = max(sd_t * math.sqrt(max(frac, 0.05)), 1.0)
        p_over = L.norm_ge(float(l['points']), mu, sd)
        gap = mu - float(l['points'])
        return (p_over if l['side_index'] == 0 else 1 - p_over), gap, mu
    # spread: home 2H margin so far + pregame-implied margin for the time left
    m_so_far = (s['hs'] - s['h1h']) - (s['as_'] - s['h1a'])
    mu_home = m_so_far + (-s['home_spread']) * rem / gm
    sd = max(sd_m * math.sqrt(max(frac, 0.05)), 1.0)
    is_home = l.get('team') == s['home']
    mu = mu_home if is_home else -mu_home
    p = L.norm_ge(-float(l['points']), mu, sd)             # team margin + points > 0
    return p, mu + float(l['points']), mu


def candidate_legs(s, board, priors):
    legs, sp = [], s['sport']
    margin = s['hs'] - s['as_']
    for l in board:
        if l.get('price') is None or l.get('points') is None:
            continue
        dec = U.to_dec(l['price'])
        if dec < MIN_DEC:
            continue
        if l['bet_type'] in (2, 3) and l['period'] == 3:
            p, gap, mu = leg_p_2h(s, l)
            if l['bet_type'] == 3:
                if abs(gap) < 3 or (gap > 0) != (l['side_index'] == 0):
                    continue
                side = 'Over' if l['side_index'] == 0 else 'Under'
                label = f"{s['game']} 2H {side} {l['points']:g}"
                signs = {'pts': 1 if side == 'Over' else -1}
                key = (s['game'], 'tot')
            else:
                if gap < 2 or not l.get('team'):
                    continue
                opp = s['away'] if l['team'] == s['home'] else s['home']
                label = f"{l['team']} 2H {float(l['points']):+g}"
                signs = {l['team']: 1, opp: -1}
                key = (s['game'], 'spr')
            kind, name, team, line, side_txt = ('2H total' if l['bet_type'] == 3 else '2H spread'), '', l.get('team', ''), \
                float(l['points']), (side if l['bet_type'] == 3 else l['team'])
            note = f'proj {mu:.1f}'
        else:
            kinds = NBA_KINDS if sp == 'nba' else NFL_KINDS
            kind = kinds.get(l['bet_type'])
            rec = s['box'].get(U.name_key(l.get('name', '')))
            if not kind or not rec or l['side_index'] not in (0, 1):
                continue
            over = l['side_index'] == 0
            if sp == 'nba':
                if kind == 'points' and over:
                    continue                                  # never NBA points overs in a parlay
                lab = L.NBA_PROPS[kind][1]
                prior = priors.get((U.name_key(rec['name']), l['bet_type']))
                mean, _ = L.nba_player_proj(rec, lab, prior, s['elapsed'], margin)
                cur = rec.get(lab, 0.0)
            else:
                left = max(s['gm'] - s['elapsed'], 0) / s['gm']
                if kind == 'anytime td':
                    if not over or rec.get('TD', 0) > 0 or not rec.get('RUSH'):
                        continue                              # TD legs: rushers only, not already settled
                    p0 = priors.get((U.name_key(rec['name']), 'td_p')) or 0.0
                    if not p0:
                        continue
                    mean, cur = -math.log(max(1 - p0, 1e-6)) * left, 0.0
                else:
                    cur = rec.get('REC', 0.0)
                    prior = priors.get((U.name_key(rec['name']), 15))
                    rate = (cur + (prior or 3.5) * 0.5) / (s['elapsed'] / 60 + 0.5)    # 30-min prior at the line
                    mean = rate * left
            p_over = L.leg_prob(sp, kind, cur, mean, float(l['points']))
            if p_over >= 0.999 or p_over <= 0.001:
                continue                                      # already settled
            p = p_over if over else 1 - p_over
            name, team, line = rec['name'], rec['team'], float(l['points'])
            side_txt = 'Over' if over else 'Under'
            label = f"{name} {side_txt} {line:g} {kind}" if kind != 'anytime td' else f'{name} anytime TD'
            sg = 1 if over else -1
            signs = {team: sg, 'pts': sg, 'player:' + U.name_key(name): 1}
            key = (s['game'], 'pl', U.name_key(name), kind)
            note = f'now {cur:g}, proj {cur + mean:.1f}'
        if p <= 0 or p >= 1 or dec < take_dec(p):
            continue
        legs.append(dict(game=s['game'], event_id=s['event_id'], sport=sp, kind=kind, name=name, team=team,
                         side=side_txt, line=line, p=round(p, 4), price=int(l['price']), dec=dec,
                         take_at=am(take_dec(p)), ev=p * dec - 1, label=label, signs=signs, key=key, note=note,
                         link=U.tracked_link(l.get('deeplink'))))
    best = {}                                                 # one line per market (best EV)
    for lg in legs:
        if lg['key'] not in best or lg['ev'] > best[lg['key']]['ev']:
            best[lg['key']] = lg
    return sorted(best.values(), key=lambda x: -x['ev'])


def conflict(a, b):
    if a['game'] != b['game']:
        return False
    if a['key'][:2] == b['key'][:2] and a['key'][1] in ('tot', 'spr'):
        return True
    for k, v in a['signs'].items():
        if k in b['signs']:
            if k.startswith('player:'):
                return True
            if b['signs'][k] != v:
                return True
    return False


def build(legs):
    combos = []
    for n in (2, 3):
        for c in itertools.combinations(legs, n):
            if n == 3 and not all(x['ev'] >= STRONG_EV for x in c):
                continue
            if any(conflict(x, y) for x, y in itertools.combinations(c, 2)):
                continue
            sgp = len({x['game'] for x in c}) < n
            p = math.prod(x['p'] for x in c)
            dec = math.prod(x['dec'] for x in c)
            tk = (1 / p) * 1.2
            if not sgp and dec < tk:
                continue
            combos.append(dict(legs=list(c), sgp=sgp, p=p, fair=U.american(p), take_at=am(tk), take_dec=tk,
                               est=('' if sgp else am(dec)), ev=p * dec - 1, n=n,
                               stake=0.25 if (n == 3 or sgp) else 0.50))
    combos.sort(key=lambda c: (c['sgp'], c['n'] == 3, -c['ev']))
    picked = []
    for c in combos:                                          # best 2-leg, then a 3-leg if all strong, else next 2-leg
        if len(picked) == 2:
            break
        used = {x['label'] for p in picked for x in p['legs']}
        if any(x['label'] in used for x in c['legs']):
            continue
        picked.append(c)
    threes = [c for c in combos if c['n'] == 3 and not any(x['label'] in {y['label'] for y in picked[0]['legs']}
                                                           for x in c['legs'])] if picked else []
    if len(picked) == 2 and threes and picked[1]['n'] == 2:
        picked[1] = threes[0]
    return picked


# ---------------------------------------------------------------- logging
def read_csv(path):
    return list(csv.DictReader(open(path))) if os.path.exists(path) else []


def write_csv(path, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS, extrasaction='ignore')
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, '') for k in FIELDS})


def log(parlays, sport, date, path, source, track=True):
    rows = read_csv(path)
    now = datetime.datetime.now(ET).strftime('%Y-%m-%d %H:%M')
    keep = {(r['date'], r['legs']) for r in rows}
    mt_rows = []
    for i, c in enumerate(parlays, 1):
        legs_txt = ' + '.join(x['label'] for x in c['legs'])
        lj = json.dumps([{k: x[k] for k in ('game', 'event_id', 'kind', 'name', 'team', 'side', 'line', 'p', 'price')}
                         for x in c['legs']])
        if (date, legs_txt) not in keep:
            rows.append(dict(logged_at=now, date=date, sport=sport.upper(), games=' + '.join(sorted({x['game'] for x in c['legs']})),
                             sgp='SGP' if c['sgp'] else '', n_legs=c['n'], legs=legs_txt, combined_p=f"{c['p']:.4f}",
                             fair=c['fair'], take_at=c['take_at'], est_price=c['est'], stake=f"{c['stake']:.2f}",
                             placed='Pick', source=source, leg_json=lj))
        games = ' + '.join(sorted({x['game'].replace('@', ' @ ') for x in c['legs']}))
        mt_rows.append(MT.make_row(
            date=date, sport=sport.upper(), model=f'{sport}_live_parlay', game=games,
            market='Live SGP (2H)' if c['sgp'] else 'Live parlay (2H)', pick=legs_txt, rank=i, model_p=c['p'],
            take_at=c['take_at'], book_price=c['est'],
            inputs='; '.join(f"{x['label']}: p={x['p']:.3f} fd={U.fmt(x['price'])}" for x in c['legs'])
                   + ('; SGP' if c['sgp'] else ''), placed='Pick', source=source))
    write_csv(path, rows)
    if track and mt_rows:
        MT.upsert(sport.upper(), mt_rows)


# ---------------------------------------------------------------- grading
def grade_leg(lg, summ, ev):
    comp = {x['homeAway']: x for x in ev['competitions'][0]['competitors']}
    if lg['kind'] in ('2H total', '2H spread'):
        h2 = {c['team']['abbreviation']: h2_score(c) for c in comp.values()}
        if lg['kind'] == '2H total':
            t = sum(h2.values())
            diff = t - lg['line'] if lg['side'] == 'Over' else lg['line'] - t
            return ('P' if diff == 0 else 'W' if diff > 0 else 'L'), f'2H {t:g}'
        opp = [k for k in h2 if k != lg['team']]
        diff = h2.get(lg['team'], 0) - (h2[opp[0]] if opp else 0) + lg['line']
        return ('P' if diff == 0 else 'W' if diff > 0 else 'L'), f"2H {lg['team']} {h2.get(lg['team'], 0):g}-{h2[opp[0]]:g}"
    B = L.box(ev['_sport'], summ)
    rec = B.get(U.name_key(lg['name']))
    if not rec or (ev['_sport'] == 'nba' and not rec.get('MIN')):
        return 'V', 'DNP'
    lab = {'points': 'PTS', 'threes': '3PT', 'rebounds': 'REB', 'assists': 'AST', 'receptions': 'REC',
           'anytime td': 'TD'}[lg['kind']]
    v = rec.get(lab, 0.0)
    line = lg['line'] if lg['kind'] != 'anytime td' else 0.5
    hit = v > line if lg['side'] == 'Over' else v < line
    return ('W' if hit else 'L'), f"{lg['name']} {v:g} {lab}"


def settle(c_legs, results):
    live = [(lg, r) for lg, r in zip(c_legs, results) if r not in ('P', 'V')]
    if not live:
        return 'Void', 0.0
    if any(r == 'L' for _, r in live):
        return 'L', -1.0
    return 'W', math.prod(U.to_dec(lg['price']) for lg, _ in live) - 1


def grade(date, path, sport_filter=None):
    rows = read_csv(path)
    cache, n = {}, 0
    for r in rows:
        if r['date'] != date or r['result'] or (sport_filter and r['sport'].lower() != sport_filter):
            continue
        sp = r['sport'].lower()
        legs = json.loads(r['leg_json'])
        res, acts = [], []
        for lg in legs:
            if lg['event_id'] not in cache:
                summ = L.espn(f"{L.ESPN[sp]}/summary?event={lg['event_id']}")
                hdr = summ['header']['competitions'][0]
                ev = {'id': lg['event_id'], 'competitions': [{'competitors': hdr['competitors']}],
                      'status': hdr['status'], '_sport': sp}
                cache[lg['event_id']] = (summ, ev)
            summ, ev = cache[lg['event_id']]
            if ev['status']['type']['state'] != 'post':
                res.append(None); continue
            g, act = grade_leg(lg, summ, ev)
            res.append(g); acts.append(act)
        if None in res:
            print(f"{r['legs']}: game not final yet"); continue
        result, prof = settle(legs, res)
        r['result'] = result
        r['leg_results'] = ' '.join(res)
        r['pnl_1'] = f'{prof:.2f}'
        n += 1
        print(f"{result} | {r['legs']} | legs {r['leg_results']} | {'; '.join(acts)}")
        if path == OUT and r.get('source') != 'replay':
            mt = MT.LOGS[r['sport'].upper()]
            mrows = MT.read(mt)
            for m in mrows:
                if m['date'] == date and m['model'] == f'{sp}_live_parlay' and m['pick'] == r['legs'] and not m['result']:
                    m['result'] = result
                    m['actual'] = f"legs {r['leg_results']}: {'; '.join(acts)}"[:200]
                    if 'P' in res or 'V' in res:
                        m['book_price'] = am(prof + 1) if result == 'W' else m['book_price']
                    m['pnl_1'] = MT.pnl(m['result'], m['book_price'])
            MT.write(mt, mrows)
    write_csv(path, rows)
    print(f'graded {n} live parlays for {date}' if n else f'no ungraded live parlays for {date}')


# ---------------------------------------------------------------- main
def show(c, i):
    tag = 'SGP, same game: FanDuel reprices it, check the app price' if c['sgp'] else 'different games'
    print(f"Parlay {i} ({c['n']} legs, {tag}): {100 * c['p']:.1f}% | fair {c['fair']} | take-at {c['take_at']}"
          + (f" | FD est {c['est']}" if c['est'] else '') + f" | ${c['stake']:.2f}")
    for x in c['legs']:
        print(f"  - {x['label']} at FD {U.fmt(x['price'])} (our {100 * x['p']:.0f}%, take-at {x['take_at']}; {x['note']}) "
              f"{x['link']}")


def run(a):
    sp = a.sport
    states, skipped = [], []
    for g in [x.strip() for x in a.games.split(',') if x.strip()]:
        try:
            ev = L.find_game(sp, g, a.date)
        except SystemExit as e:
            skipped.append(str(e)); continue
        summ = L.espn(f"{L.ESPN[sp]}/summary?event={ev['id']}")
        if a.replay:
            if ev['status']['type']['state'] != 'post':
                skipped.append(f"{g} (replay needs a finished game)"); continue
            s = replay_halftime(sp, ev, summ)
        else:
            s = game_state(sp, ev, summ)
        if a.with_check and not a.replay:
            subprocess.run([sys.executable, os.path.join(HERE, 'live_check.py'), '--sport', sp, '--game', g,
                            '--date', a.date] + [x for lg in a.leg for x in ('--leg', lg)])
            print()
        if not s['eligible']:
            skipped.append(f"{s['game']} ({s['detail']})"); continue
        states.append(s)
        print(f"{s['away']} {int(s['as_'])} @ {s['home']} {int(s['hs'])} | {s['detail']}")
    if skipped:
        print('Skipped (not at halftime / 2nd half):', ', '.join(skipped))
    if not states:
        print('No live parlay: no game at halftime or in the 2nd half'); return
    if a.replay and a.replay_board == 'synthetic':
        boards, note = {s['game']: synth_board(s) for s in states}, 'REPLAY: synthetic FanDuel board, test only'
        priors = {}
    else:
        boards, note = live_board(sp, states)
        priors = prior_map(sp)
    if note:
        print(note.strip())
    legs = []
    for s in states:
        legs += candidate_legs(s, boards.get(s['game'], []), priors)
    legs.sort(key=lambda x: -x['ev'])
    if not legs:
        print('No live parlay: nothing past take-at'); return
    print(f'Legs past take-at: {len(legs)}')
    parlays = build(legs[:12])
    if not parlays:
        print('No live parlay: only ' + ('1 leg' if len(legs) == 1 else 'legs that pull against each other')
              + ' past take-at (' + '; '.join(f"{x['label']} at {U.fmt(x['price'])}" for x in legs[:3]) + ')')
        return
    for i, c in enumerate(parlays, 1):
        show(c, i)
    if a.replay:
        for c in parlays:
            res = []
            for x in c['legs']:
                s = next(s for s in states if s['game'] == x['game'])
                summ = L.espn(f"{L.ESPN[sp]}/summary?event={s['event_id']}")
                ev = L.find_game(sp, x['game'], a.date); ev['_sport'] = sp
                res.append(grade_leg(x, summ, ev))
            print(f"  replay result: {settle(c['legs'], [r for r, _ in res])[0]} ({'; '.join(f'{r} {t}' for r, t in res)})")
    if a.log_file or not (a.dry_run or a.replay):
        path = a.log_file or OUT
        log(parlays, sp, a.date, path, 'replay' if a.replay else 'live', track=not (a.replay or a.log_file))
        print('logged to', os.path.relpath(path, os.path.dirname(A)))


def main():
    if len(sys.argv) > 1 and sys.argv[1] == 'grade':
        g = argparse.ArgumentParser()
        g.add_argument('cmd'); g.add_argument('--date', required=True)
        g.add_argument('--sport', choices=['nba', 'nfl']); g.add_argument('--log-file', default=OUT)
        x = g.parse_args()
        grade(x.date, x.log_file, x.sport)
        return
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--games', required=True, help='"A@B,C@D": games Tim has a bet in')
    ap.add_argument('--sport', default='nba', choices=['nba', 'nfl'])
    ap.add_argument('--date', default=datetime.datetime.now(ET).date().isoformat())
    ap.add_argument('--with-check', action='store_true', help='also print live_check.py for each game')
    ap.add_argument('--leg', action='append', default=[], help='extra open leg for --with-check (live_check.py --leg)')
    ap.add_argument('--dry-run', action='store_true', help='print only, log nothing')
    ap.add_argument('--replay', action='store_true', help='historical dry run on a finished game (synthetic board)')
    ap.add_argument('--replay-board', default='synthetic', choices=['synthetic', 'live'],
                    help='replay: synthetic board, or the real Unabated feed (a finished game has no lines: tests the '
                         'no-leg path)')
    ap.add_argument('--log-file', help='log here instead (tests); skips model_track')
    run(ap.parse_args())


if __name__ == '__main__':
    main()
