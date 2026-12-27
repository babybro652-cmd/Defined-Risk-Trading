"""First shot / first score per game, NBA and NHL, for grading.

Usage: python3 analysis/first_events.py 2026-10-22 [nba|nhl|both] [--live]
       python3 analysis/first_events.py --backfill-shots
--live also logs in-progress games (rerun after finals to refresh). Since 11/2/26 NBA rows also
carry first_shot_method (rim/j2/3 of the first FGA, made or missed) and fga_to_first_make
(FGAs by both teams up to and including the first made FG; 1 = first shot went in).

Pulls finished games for the date (ET) and appends one row per game to
analysis/first_events/log.csv (re-running a date replaces that date's rows):

NBA (ESPN play-by-play): first field goal attempt of the game (shooter, made or
missed), each team's first FGA, first basket (first made FG, how books grade it)
and first points (any score, free throws count), plus the METHOD of each (since 10/29/26):
rim (dunk/layup/tip/putback), j2 (other 2: jumpers, floaters, hooks), 3, ft. Same classes as
analysis/nba/fb_method.py. `--backfill-methods` fills the method columns for old NBA rows.
NHL (NHL API play-by-play): first shot on goal of the game, each team's first
SOG, first shot attempt of any kind (missed and blocked count), first goal.
"""
import csv
import json
import os
import sys
import urllib.request

LIVE = '--live' in sys.argv  # also include in-progress games (first events are already set)
if LIVE:
    sys.argv.remove('--live')
HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, 'first_events', 'log.csv')
COLS = ['date', 'sport', 'game', 'first_shot', 'first_shot_result', 'away_first_shot',
        'home_first_shot', 'first_attempt_any', 'first_score', 'first_points_any', 'note',
        'first_basket_method', 'first_points_method', 'first_shot_method', 'fga_to_first_make',
        'tip_jumpers', 'tip_winner', 'tip_winner_scored_first']
sys.path.insert(0, os.path.join(HERE, 'nba'))


sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'nba'))
import fb_overrides  # noqa: E402


def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def nba(date):
    ymd = date.replace('-', '')
    sb = get(f'https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates={ymd}')
    rows = []
    for ev in sb.get('events', []):
        st = ev['status']['type']
        if st['name'] != 'STATUS_FINAL' and not (LIVE and st.get('state') == 'in'):
            continue
        g = get(f"https://site.api.espn.com/apis/site/v2/sports/basketball/nba/summary?event={ev['id']}")
        comp = ev['competitions'][0]['competitors']
        team_abbr = {c['team']['id']: c['team']['abbreviation'] for c in comp}
        home = next(c['team']['id'] for c in comp if c['homeAway'] == 'home')
        away = next(c['team']['id'] for c in comp if c['homeAway'] == 'away')
        names = {}
        for t in g.get('boxscore', {}).get('players', []):
            for st in t.get('statistics', []):
                for a in st.get('athletes', []):
                    names[a['athlete']['id']] = a['athlete']['displayName']

        def who(p):
            parts = p.get('participants') or []
            pid = parts[0]['athlete']['id'] if parts else None
            return f"{names.get(pid, p['text'].split(' makes')[0].split(' misses')[0])} ({team_abbr.get(p['team']['id'], '?')})"

        fga = [p for p in g.get('plays', []) if p.get('shootingPlay') and 'Free Throw' not in p['type']['text']]
        pts = [p for p in g.get('plays', []) if p.get('scoringPlay')]
        first = fga[0] if fga else None
        team_first = {tid: next((p for p in fga if p['team']['id'] == tid), None) for tid in (away, home)}
        made = next((p for p in fga if p.get('scoringPlay')), None)
        from fb_method import classify
        # opening jump ball: jumpers, winning team, and whether that team scored the game's first points (FT counts)
        jb = next((p for p in g.get('plays', []) if p['period']['number'] == 1 and p['type']['text'].lower().startswith('jump')), None)
        tipj = tipw = tipsf = ''
        if jb:
            jp = [names.get(q['athlete']['id'], '?') for q in (jb.get('participants') or [])[:2]]
            tipj = ' vs '.join(jp)
            wt = (jb.get('team') or {}).get('id')
            if wt:
                tipw = team_abbr.get(wt, '')
                if pts:
                    tipsf = 'yes' if pts[0]['team']['id'] == wt else 'no'
        rows.append({
            'tip_jumpers': tipj, 'tip_winner': tipw, 'tip_winner_scored_first': tipsf,
            'date': date, 'sport': 'NBA', 'game': ev['shortName'],
            'first_shot': who(first) if first else '',
            'first_shot_result': ('made' if first.get('scoringPlay') else 'missed') if first else '',
            'away_first_shot': who(team_first[away]) + (' made' if team_first[away].get('scoringPlay') else ' missed') if team_first[away] else '',
            'home_first_shot': who(team_first[home]) + (' made' if team_first[home].get('scoringPlay') else ' missed') if team_first[home] else '',
            'first_attempt_any': '',
            'first_score': who(made) if made else '',
            'first_points_any': who(pts[0]) if pts else '',
            'note': 'first_score = first made FG (first basket)',
            'first_basket_method': classify(made) if made else '',
            'first_points_method': classify(pts[0]) if pts else '',
            # first FGA shot type (rim/j2/3) and how many FGAs (both teams) up to and including the first make
            'first_shot_method': classify(first) if first else '',
            'fga_to_first_make': (fga.index(made) + 1) if made else '',
        })
        # FanDuel settlement override (analysis/nba/fb_overrides.py): grade on FanDuel's winner
        ov = fb_overrides.load().get((date, ev['shortName']))
        if ov:
            r = rows[-1]
            r['first_points_any'] = f"{ov['name']} ({ov['team']})"
            r['first_score'] = f"{ov['name']} ({ov['team']})"
            r['note'] += f"; FD OVERRIDE: ESPN had {ov['espn']}, FanDuel settled {ov['name']}"
    return rows


def nhl(date):
    sb = get(f'https://api-web.nhle.com/v1/score/{date}')
    rows = []
    for gm in sb.get('games', []):
        if gm.get('gameState') not in ('OFF', 'FINAL'):
            continue
        d = get(f"https://api-web.nhle.com/v1/gamecenter/{gm['id']}/play-by-play")
        abbr = {d['awayTeam']['id']: d['awayTeam']['abbrev'], d['homeTeam']['id']: d['homeTeam']['abbrev']}
        ppl = {r['playerId']: (f"{r['firstName']['default']} {r['lastName']['default']}", r['teamId'])
               for r in d.get('rosterSpots', [])}

        def who(pid):
            n, t = ppl.get(pid, (str(pid), None))
            return f'{n} ({abbr.get(t, "?")})'

        def shooter(p):
            x = p.get('details', {})
            return x.get('shootingPlayerId') or x.get('scoringPlayerId')

        def when(p):
            return f"P{p['periodDescriptor']['number']} {p.get('timeInPeriod', '')}"

        plays = [p for p in d['plays'] if p.get('periodDescriptor', {}).get('periodType') != 'SO']
        sog = [p for p in plays if p['typeDescKey'] in ('shot-on-goal', 'goal')]
        att = [p for p in plays if p['typeDescKey'] in ('shot-on-goal', 'goal', 'missed-shot', 'blocked-shot')]
        goals = [p for p in plays if p['typeDescKey'] == 'goal']

        def team_first(tid):
            p = next((p for p in sog if ppl.get(shooter(p), (0, None))[1] == tid), None)
            return f'{who(shooter(p))} {when(p)}' if p else ''

        f = sog[0] if sog else None
        rows.append({
            'date': date, 'sport': 'NHL', 'game': f"{abbr[d['awayTeam']['id']]} @ {abbr[d['homeTeam']['id']]}",
            'first_shot': f'{who(shooter(f))} {when(f)}' if f else '',
            'first_shot_result': ('goal' if f['typeDescKey'] == 'goal' else 'saved') if f else '',
            'away_first_shot': team_first(d['awayTeam']['id']),
            'home_first_shot': team_first(d['homeTeam']['id']),
            'first_attempt_any': f"{who(shooter(att[0]))} {when(att[0])} ({att[0]['typeDescKey']})" if att else '',
            'first_score': f'{who(shooter(goals[0]))} {when(goals[0])}' if goals else 'no goal',
            'first_points_any': '',
            'note': 'first_shot = first shot on goal; shootout excluded',
        })
    return rows


def backfill_methods():
    """Fill method columns of old NBA rows from the cached ESPN parse (analysis/nba/data/methods_*.json)."""
    nd = os.path.join(HERE, 'nba', 'data')
    idx = {}
    for season in ('2025-26', '2026-27'):
        try:
            games = json.load(open(os.path.join(nd, f'games_{season}.json')))
            meth = json.load(open(os.path.join(nd, f'methods_{season}.json')))
        except FileNotFoundError:
            continue
        for gid, g in games.items():
            if gid in meth:
                idx[(g['date'], f"{g['away']} @ {g['home']}")] = meth[gid]
    with open(LOG) as fh:
        rows = list(csv.DictReader(fh))
    n = 0
    for r in rows:
        x = idx.get((r['date'], r['game']))
        if r['sport'] == 'NBA' and x and not r.get('first_basket_method'):
            r['first_basket_method'], r['first_points_method'] = x['fbm'] or '', x['fpm'] or ''; n += 1
    with open(LOG, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=COLS)
        w.writeheader()
        w.writerows([{k: r.get(k, '') or '' for k in COLS} for r in rows])
    print(f'backfilled methods on {n} NBA rows; {sum(1 for r in rows if r["sport"] == "NBA" and not r.get("first_basket_method"))} NBA rows still blank')


def backfill_shots():
    """Fill first_shot_method and fga_to_first_make on old NBA rows by refetching ESPN play-by-play."""
    with open(LOG) as fh:
        rows = list(csv.DictReader(fh))
    dates = sorted({r['date'] for r in rows if r['sport'] == 'NBA' and not r.get('fga_to_first_make')})
    got = {}
    for d in dates:
        for r in nba(d):
            got[(d, r['game'])] = r
    n = 0
    for r in rows:
        x = got.get((r['date'], r['game']))
        if r['sport'] == 'NBA' and x:
            r['first_shot_method'], r['fga_to_first_make'] = x['first_shot_method'], x['fga_to_first_make']; n += 1
    with open(LOG, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=COLS)
        w.writeheader()
        w.writerows([{k: r.get(k, '') or '' for k in COLS} for r in rows])
    print(f'backfilled first-shot method / FGA-to-first-make on {n} NBA rows over {len(dates)} dates')


def backfill_tips():
    """Fill tip_jumpers / tip_winner / tip_winner_scored_first on old NBA rows from the model's game files
    (analysis/nba/data/games_*.json, built from the same ESPN play-by-play); no network needed."""
    ddir = os.path.join(HERE, 'nba', 'data')
    names = {k: v['name'] for k, v in json.load(open(os.path.join(ddir, 'rosters.json'))).items()}
    games = {}
    for fn in sorted(os.listdir(ddir)):
        if fn.startswith('games_') and fn.endswith('.json'):
            d = json.load(open(os.path.join(ddir, fn)))
            for x in (d.values() if isinstance(d, dict) else d):
                if isinstance(x, dict) and x.get('tip'):
                    games[(x['date'], x['away'], x['home'])] = x
    for x in games.values():
        for pr in x.get('pl', []):
            names.setdefault(pr[0], pr[0])
    with open(LOG) as fh:
        rows = list(csv.DictReader(fh))
    n = 0
    for r in rows:
        if r['sport'] != 'NBA' or r.get('tip_winner'):
            continue
        try:
            a, h = [t.strip() for t in r['game'].split('@')]
        except ValueError:
            continue
        x = games.get((r['date'], a, h))
        if not x:
            continue
        t = x['tip']
        r['tip_jumpers'] = ' vs '.join(names.get(j[0], j[0]) for j in t['j'])
        r['tip_winner'] = t['w']
        if x.get('fp'):
            r['tip_winner_scored_first'] = 'yes' if x['fp'][1] == t['w'] else 'no'
        n += 1
    with open(LOG, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=COLS)
        w.writeheader()
        w.writerows([{k: r.get(k, '') or '' for k in COLS} for r in rows])
    print(f'backfilled tip columns on {n} NBA rows')


def main():
    if sys.argv[1] == '--backfill-tips':
        return backfill_tips()
    if sys.argv[1] == '--backfill-methods':
        return backfill_methods()
    if sys.argv[1] == '--backfill-shots':
        return backfill_shots()
    date = sys.argv[1]
    which = sys.argv[2] if len(sys.argv) > 2 else 'both'
    new = []
    if which in ('nba', 'both'):
        new += nba(date)
    if which in ('nhl', 'both'):
        new += nhl(date)
    sports = {r['sport'] for r in new}
    old = []
    if os.path.exists(LOG):
        with open(LOG) as fh:
            old = [r for r in csv.DictReader(fh) if not (r['date'] == date and r['sport'] in sports)]
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=COLS)
        w.writeheader()
        w.writerows([{k: r.get(k, '') or '' for k in COLS} for r in sorted(old + new, key=lambda r: (r['date'], r['sport'], r['game']))])
    for r in new:
        print(f"{r['sport']} {r['game']}: first shot {r['first_shot']} {r['first_shot_result']} | "
              f"{r['away_first_shot']} / {r['home_first_shot']} | first score {r['first_score']}"
              + (f" ({r['first_basket_method']}; first points {r['first_points_method']})" if r['sport'] == 'NBA' else ''))


if __name__ == '__main__':
    main()
