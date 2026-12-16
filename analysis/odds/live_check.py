"""Live in-game check (Tim approved 12/16/26): halftime / on-demand look at one game.

  python3 analysis/odds/live_check.py --game "NYK@NO"                       # NBA (default), today ET
  python3 analysis/odds/live_check.py --sport nfl --game "NE@KC"
  python3 analysis/odds/live_check.py --game "NYK@NO" --leg "Jalen Brunson 25+ points" --leg "Towns 3+ threes"

What it does:
  1. Live score / clock / box score from ESPN (site.api.espn.com summary).
  2. Live odds from Unabated: the free feed returns a "live" section (15 s+ delay). If it is empty for this game the
     report says so and works from ESPN only. Skips fast in-play markets (next score, next possession): only full-game
     and SECOND-HALF lines (period 3) and full-game player props.
  3. Re-projects the rest of the game: player per-minute rate (box score blended with the pregame market line from the
     plan-time snapshot), remaining minutes (pace of minutes so far, cut for foul trouble and blowouts), team pace for
     the game and 2nd-half total.
  4. Lists any 2nd-half line or prop where FanDuel's live price beats our take-at (props: fair profit x1.2; totals /
     spreads: 3+ pt gap on a total, 2+ on a spread). Tracking first: no new money rules come from this until tested.
  5. Tim's open legs in this game (placed = Yes, ungraded, in props_track / nfl_track, plus any --leg): ON TRACK /
     AT RISK / LOSING, and "hedge worth it" only when the opposite side at FanDuel's live price is +EV on our live
     chance by 5%+ (a hedge at a fair-or-worse price only pays vig).
"""
import argparse, csv, datetime, glob, gzip, json, math, os, re, ssl, sys, urllib.request
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import unabated as U  # noqa: E402

ET = ZoneInfo('America/New_York')
CTX = ssl.create_default_context(cafile='/root/.ccr/ca-bundle.crt') if os.path.exists('/root/.ccr/ca-bundle.crt') else None
ESPN = {'nba': 'https://site.api.espn.com/apis/site/v2/sports/basketball/nba',
        'nfl': 'https://site.api.espn.com/apis/site/v2/sports/football/nfl'}
ALIAS = {'NYK': 'NY', 'NOP': 'NO', 'GSW': 'GS', 'SAS': 'SA', 'UTA': 'UTAH', 'WAS': 'WSH', 'PHO': 'PHX', 'BRK': 'BKN',
         'JAC': 'JAX', 'LA': 'LAR', 'WAS_NFL': 'WSH'}
GAME_MIN = {'nba': 48.0, 'nfl': 60.0}
# NBA prop markets: (Unabated betType, ESPN box label(s), league-average per-minute rate for the prior)
NBA_PROPS = {'points': (73, 'PTS', 0.50), 'threes': (69, '3PT', 0.06), 'rebounds': (77, 'REB', 0.20),
             'assists': (70, 'AST', 0.12)}
NFL_PROPS = {'receptions': (15, 'REC'), 'anytime td': (216, 'TD')}


def espn(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=30, context=CTX) as r:
        return json.load(r)


def find_game(sport, game, date):
    toks = [ALIAS.get(t.strip().upper(), t.strip().upper()) for t in re.split(r'@|\bat\b|vs', game) if t.strip()]
    sb = espn(f"{ESPN[sport]}/scoreboard?dates={date.replace('-', '')}")
    for ev in sb.get('events', []):
        ab = [c['team']['abbreviation'].upper() for c in ev['competitions'][0]['competitors']]
        if all(t in ab for t in toks):
            return ev
    sys.exit(f'no ESPN {sport} game matching {game} on {date}; games: ' +
             ', '.join(e['shortName'] for e in sb.get('events', [])))


def clock_state(sport, ev):
    st = ev['status']
    per, clk = st.get('period', 0), st.get('displayClock', '0:00')
    m, _, s = clk.partition(':')
    left_in_q = (float(m or 0) + float(s or 0) / 60) if st['type']['state'] == 'in' else 0
    qlen = 12.0 if sport == 'nba' else 15.0
    if st['type']['state'] == 'pre':
        return 0.0, st['type']['shortDetail']
    if st['type']['state'] == 'post':
        return GAME_MIN[sport], 'Final'
    elapsed = min((per - 1) * qlen + (qlen - left_in_q), GAME_MIN[sport]) if per <= 4 else GAME_MIN[sport]
    return elapsed, st['type']['shortDetail']


def box(sport, summ):
    """{name_key: {'name', 'team', stats...}} from the ESPN summary box score."""
    out = {}
    for t in summ.get('boxscore', {}).get('players', []):
        ab = t['team']['abbreviation']
        for st in t.get('statistics', []):
            labels = st.get('labels') or st.get('names') or []
            cat = st.get('name', '')
            for a in st.get('athletes', []):
                nm = a['athlete']['displayName']
                rec = out.setdefault(U.name_key(nm), {'name': nm, 'team': ab, 'starter': a.get('starter')})
                for lab, val in zip(labels, a.get('stats', [])):
                    if sport == 'nba':
                        if lab == '3PT':
                            rec['3PT'] = float(val.split('-')[0] or 0)
                        elif lab in ('MIN', 'PTS', 'REB', 'AST', 'PF'):
                            try:
                                rec[lab] = float(val)
                            except ValueError:
                                rec[lab] = 0.0
                    else:
                        try:
                            v = float(val)
                        except ValueError:
                            continue
                        if cat == 'receiving' and lab == 'REC':
                            rec['REC'] = v
                        if cat == 'rushing' and lab == 'CAR':
                            rec['RUSH'] = v          # rushing attempts (live_parlay.py: TD legs for rushers only)
                        if lab == 'TD' and cat in ('rushing', 'receiving'):
                            rec['TD'] = rec.get('TD', 0) + v
    return out


def pregame_line(league, person_key, bet_type):
    """Pregame main line (median across books) from the newest plan-time snapshots in cache/."""
    snaps = sorted(glob.glob(os.path.join(HERE, 'cache', f'snap_market_{league}_props_odds_*.json.gz')), reverse=True)[:8]
    if not snaps:
        return None
    ppl = U.people(league, 'props')
    names = {pid: U.name_key(f"{p.get('firstName', '')} {p.get('lastName', '')}") for pid, p in ppl.items()}
    for sp in snaps:
        data = json.load(gzip.open(sp, 'rt'))['data']
        pts = [l['points'] for l in U.iter_lines(data, phases=('pregame',)) if l['bet_type'] == bet_type
               and l['period'] == 1 and not l['alt'] and l['side_index'] == 0 and l['points'] is not None
               and names.get(l['person_id']) == person_key]
        if pts:
            pts.sort()
            return pts[len(pts) // 2]
    return None


# ---------------------------------------------------------------- projection
def pois_ge(k, lam):
    """P(X >= k), X ~ Poisson(lam)."""
    if k <= 0:
        return 1.0
    if lam <= 0:
        return 0.0
    s, term = 0.0, math.exp(-lam)
    for i in range(int(k)):
        s += term
        term *= lam / (i + 1)
    return max(0.0, 1 - s)


def norm_ge(x, mu, sd):
    return 0.5 * math.erfc((x - mu) / (sd * math.sqrt(2))) if sd > 0 else float(mu >= x)


def nba_player_proj(rec, label, prior_line, elapsed, margin):
    """Mean of the stat over the rest of the game, and remaining minutes."""
    mins = rec.get('MIN', 0.0)
    frac = elapsed / 48.0
    exp_total = 32.0 if rec.get('starter') else 20.0
    if frac > 0.15 and mins > 0:
        exp_total = frac * (mins / frac) + (1 - frac) * exp_total if frac < 1 else mins
        exp_total = min(max(exp_total, mins), 44)
    rem = max(exp_total - mins, 0) * (1 - 0) if frac < 1 else 0
    pf = rec.get('PF', 0)
    if (elapsed <= 24 and pf >= 3) or (elapsed <= 36 and pf >= 4):
        rem *= 0.75
    if pf >= 5:
        rem *= 0.5
    if elapsed >= 30 and abs(margin) >= 20:
        rem *= 0.7          # blowout: starters sit
    base = NBA_PROPS[[k for k, v in NBA_PROPS.items() if v[1] == label][0]][2]
    prior_rate = (prior_line / exp_total) if prior_line else base
    k = 10.0                # prior weight in minutes
    rate = (rec.get(label, 0.0) + prior_rate * k) / (mins + k)
    return rate * rem, rem


def leg_prob(sport, kind, cur, mean_rem, line):
    need = line - cur          # line is x.5
    if need <= 0:
        return 1.0
    if sport == 'nba' and kind == 'points':
        return norm_ge(need, mean_rem, math.sqrt(max(2.2 * mean_rem, 1)))
    return pois_ge(math.ceil(need), mean_rem)


# ---------------------------------------------------------------- legs
LEG_RE = re.compile(r'(?P<name>[A-Z][\w.\'-]+(?: [A-Z][\w.\'-]+)*)\s+(?P<n>\d+)\+\s*(?P<kind>points|pts|threes|3s|'
                    r'rebounds|reb|assists|ast|receptions|rec)', re.I)
KIND = {'pts': 'points', '3s': 'threes', 'reb': 'rebounds', 'ast': 'assists', 'rec': 'receptions'}


def parse_leg(text, model=''):
    m = LEG_RE.search(text)
    if m:
        k = m.group('kind').lower()
        return dict(name=m.group('name'), kind=KIND.get(k, k), line=int(m.group('n')) - 0.5, text=text)
    if 'anytime' in model or 'anytime td' in text.lower():
        nm = re.sub(r'\(.*?\)|anytime td', '', text, flags=re.I).strip()
        return dict(name=nm, kind='anytime td', line=0.5, text=text)
    return None


def open_legs(sport, date, teams):
    path = os.path.join(A, 'nba' if sport == 'nba' else 'nfl', 'out', 'props_track.csv' if sport == 'nba' else 'nfl_track.csv')
    legs = []
    if not os.path.exists(path):
        return legs
    for r in csv.DictReader(open(path)):
        if r['date'] != date or r['result'] or r.get('placed') not in ('Yes', 'Parlay leg'):
            continue
        g = r['game'].upper()
        if not any(t in g for t in teams):
            continue
        lg = parse_leg(r['pick'], r['model'])
        if lg:
            lg['placed'] = r['placed']; lg['p0'] = r['model_p']
            legs.append(lg)
    return legs


# ---------------------------------------------------------------- live odds
def live_lines(league, event_teams):
    """FanDuel live lines for this game from Unabated: full-game / 2nd-half straight + full-game props."""
    out = {'straight': [], 'props': [], 'note': ''}
    toks = event_teams
    try:
        st = U.odds(league, 'straight', fresh=True, ttl=0)
        out['straight'] = [l for l in U.iter_lines(st, phases=('live',)) if l['book'] == U.fanduel_id(league, 'props')
                           and l['period'] in (1, 3) and all(t in (l['event'] or '') for t in toks)]
    except Exception as e:                  # feed error or timeout: report it, keep the ESPN part
        out['note'] += f'straight board error ({e}). '
    bts = [v[0] for v in (NBA_PROPS if league == 'nba' else NFL_PROPS).values()]
    try:
        pr = U.odds(league, 'props', bts, fresh=True, ttl=0)
        ppl = U.people(league, 'props')
        for l in U.iter_lines(pr, phases=('live',)):
            if l['period'] == 1 and all(t in (l['event'] or '') for t in toks):
                p = ppl.get(l['person_id'], {})
                l['name'] = f"{p.get('firstName', '')} {p.get('lastName', '')}".strip()
                out['props'].append(l)
    except Exception as e:                  # feed error or timeout: report it, keep the ESPN part
        out['note'] += f'props board error ({e}). '
    if not out['straight'] and not out['props']:
        out['note'] += 'No live lines for this game in the free feed right now.'
    return out


def take_at_profit(p):
    """Props rule: fair profit x1.2 (model_track.take_at)."""
    if p <= 0 or p >= 1:
        return None
    prof = (1 / p - 1) * 1.2
    return 1 + prof


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--game', required=True)
    ap.add_argument('--sport', default='nba', choices=['nba', 'nfl'])
    ap.add_argument('--date', default=datetime.datetime.now(ET).date().isoformat())
    ap.add_argument('--leg', action='append', default=[], help='extra open leg, e.g. "Jalen Brunson 25+ points"')
    ap.add_argument('--no-odds', action='store_true', help='skip Unabated (ESPN only)')
    a = ap.parse_args()
    sp = a.sport
    ev = find_game(sp, a.game, a.date)
    summ = espn(f"{ESPN[sp]}/summary?event={ev['id']}")
    comp = ev['competitions'][0]['competitors']
    sc = {c['homeAway']: (c['team']['abbreviation'], float(c.get('score') or 0)) for c in comp}
    elapsed, detail = clock_state(sp, ev)
    margin = sc['home'][1] - sc['away'][1]
    total = sc['home'][1] + sc['away'][1]
    gm = GAME_MIN[sp]
    print(f"{sc['away'][0]} {int(sc['away'][1])} @ {sc['home'][0]} {int(sc['home'][1])} | {detail} | "
          f"elapsed {elapsed:.1f} of {gm:.0f} min")
    pc = (summ.get('pickcenter') or [{}])[0]
    pre_total, pre_spread = pc.get('overUnder'), pc.get('spread')
    if elapsed > 0 and elapsed < gm:
        pace_total = total / elapsed * gm
        w = elapsed / gm
        proj_total = w * pace_total + (1 - w) * pre_total if pre_total else pace_total
        h2_total = proj_total - total if elapsed >= gm / 2 else None
        print(f"Pace: on pace for {pace_total:.0f}; pregame total {pre_total}; projected final total {proj_total:.1f}"
              + (f"; projected rest-of-game points {h2_total:.1f}" if h2_total is not None else ''))
    B = box(sp, summ)
    teams = [sc['away'][0], sc['home'][0]]
    # team nickname tokens for the Unabated eventName match (eventName holds abbreviations like NOP, NYK)
    un_toks = []
    for c in comp:
        nm = c['team'].get('shortDisplayName') or c['team'].get('name')
        un_toks.append(nm)
    live = {'straight': [], 'props': [], 'note': 'skipped (--no-odds)'} if a.no_odds else \
        live_lines(sp, un_toks)
    print('Live odds:', 'FanDuel live lines found' if (live['straight'] or live['props']) else '', live['note'].strip())

    # spots: 2nd-half total / spread vs FanDuel live, props vs take-at
    spots = []
    if elapsed > 0 and elapsed < gm:
        for l in live['straight']:
            if l['period'] == 3 and l['bet_type'] == 3 and l['points'] is not None and elapsed >= gm / 2:
                rest = proj_total - total
                gap = rest - float(l['points'])
                side = 0 if gap > 0 else 1
                if abs(gap) >= 3 and l['side_index'] == side:
                    spots.append(f"2H total {'Over' if side == 0 else 'Under'} {l['points']} at FD {U.fmt(l['price'])} "
                                 f"(our 2H {rest:.1f}, gap {gap:+.1f}) {U.tracked_link(l['deeplink'])}")
        for l in live['props']:
            if sp != 'nba' or l['side_index'] not in (0, 1) or l['points'] is None:
                continue
            kind = next((k for k, v in NBA_PROPS.items() if v[0] == l['bet_type']), None)
            rec = B.get(U.name_key(l['name']))
            if not kind or not rec:
                continue
            lab = NBA_PROPS[kind][1]
            mean, _ = nba_player_proj(rec, lab, None, elapsed, margin)
            p_over = leg_prob(sp, kind, rec.get(lab, 0), mean, float(l['points']))
            p = p_over if l['side_index'] == 0 else 1 - p_over
            t = take_at_profit(p)
            if t and U.to_dec(l['price']) >= t and U.to_dec(l['price']) >= 1.33:   # -300 rule
                spots.append(f"{l['name']} {'Over' if l['side_index'] == 0 else 'Under'} {l['points']} {kind} at FD "
                             f"{U.fmt(l['price'])} (our {100 * p:.0f}%, fair {U.american(p)}) {U.tracked_link(l['deeplink'])}")
    print('Lines off by our take-at rule:' if spots else 'Lines off by our take-at rule: none')
    for s in spots[:8]:
        print('  -', s)

    # open legs
    legs = open_legs(sp, a.date, teams) + [dict(parse_leg(x) or {}, placed='manual') for x in a.leg]
    legs = [l for l in legs if l.get('name')]
    print('Open legs:' if legs else 'Open legs: none logged for this game (pass --leg to add one)')
    for lg in legs:
        rec = B.get(U.name_key(lg['name']))
        if not rec:
            print(f"  - {lg['text']}: player not in the box score (DNP or name mismatch)")
            continue
        if sp == 'nba':
            lab = NBA_PROPS.get(lg['kind'], (None, None))[1]
            if not lab:
                continue
            prior = pregame_line('nba', U.name_key(lg['name']), NBA_PROPS[lg['kind']][0])
            mean, rem = nba_player_proj(rec, lab, prior, elapsed, margin)
            cur = rec.get(lab, 0.0)
        else:
            lab = 'REC' if lg['kind'] == 'receptions' else 'TD'
            cur = rec.get(lab, 0.0)
            left = max(gm - elapsed, 0) / gm
            if lab == 'TD':
                p0 = float(lg.get('p0') or 0.35)
                lam0 = -math.log(max(1 - p0, 1e-6))
                mean, rem = lam0 * left, left
            else:
                mean, rem = (cur / max(elapsed, 1) * gm if elapsed > 5 else 4.0) * left, left
        p = leg_prob(sp, lg['kind'], cur, mean, lg['line'])
        state = 'WON' if p >= 0.999 else 'LOST' if (p <= 0.001 and elapsed >= gm) else ('ON TRACK' if p >= 0.65 else 'AT RISK' if p >= 0.35 else 'LOSING')
        hedge = 'no hedge'
        if 0.001 < p < 0.999:
            opp = [l for l in live['props'] if U.name_key(l.get('name', '')) == U.name_key(lg['name'])
                   and l['points'] is not None and abs(float(l['points']) - lg['line']) < 1e-6 and l['side_index'] == 1]
            if opp:
                d = U.to_dec(opp[0]['price'])
                if (1 - p) * d >= 1.05:
                    hedge = f"HEDGE WORTH IT: Under {lg['line']} at FD {U.fmt(opp[0]['price'])} (our {100 * (1 - p):.0f}%)"
                else:
                    hedge = f"no hedge (Under at FD {U.fmt(opp[0]['price'])} is not +EV on our {100 * (1 - p):.0f}%)"
            else:
                hedge = 'no hedge (no live FanDuel price for the other side)'
        print(f"  - {lg['text'][:50]} [{lg['placed']}]: now {cur:g}, projected {cur + mean:.1f} vs {lg['line']} | "
              f"{100 * p:.0f}% | {state} | {hedge}")


if __name__ == '__main__':
    main()
