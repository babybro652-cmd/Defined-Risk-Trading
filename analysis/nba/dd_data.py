"""Box score cache for the double-double model.

Pulls ESPN summary box scores (pts / reb / ast / oreb / min, team FGA / FTA / TOV for pace)
plus the closing spread and total (pickcenter) for every regular-season game in
data/games_<season>.json. Cache: data/box_<season>.json; only missing games are fetched.

    python3 analysis/nba/dd_data.py              # both seasons
    python3 analysis/nba/dd_data.py --season 2026-27
"""
import argparse, json, os, sys, urllib.request, concurrent.futures as cf

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, 'data')
URL = 'https://site.api.espn.com/apis/site/v2/sports/basketball/nba/summary?event={}'
SCORE = 'https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates={}'


def get(u):
    req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'})
    return json.load(urllib.request.urlopen(req, timeout=30))


def _int(x):
    try:
        return int(x)
    except Exception:
        return 0


def _ma(x):
    try:
        a, b = x.split('-'); return int(a), int(b)
    except Exception:
        return 0, 0


def parse(s):
    hdr = s['header']['competitions'][0]
    comp = {c['homeAway']: c for c in hdr['competitors']}
    out = {'date': hdr.get('date', '')[:10], 'final': hdr.get('status', {}).get('type', {}).get('completed', False),
           'away': comp['away']['team']['abbreviation'], 'home': comp['home']['team']['abbreviation'],
           'as': _int(comp['away'].get('score')), 'hs': _int(comp['home'].get('score')),
           'spread': None, 'total': None, 'pl': []}
    for pc in s.get('pickcenter', []) or []:
        # spread is from the home team's view in ESPN pickcenter
        if out['spread'] is None and pc.get('spread') is not None:
            try:
                out['spread'] = float(pc['spread'])
            except Exception:
                pass
        if out['total'] is None and pc.get('overUnder') is not None:
            try:
                out['total'] = float(pc['overUnder'])
            except Exception:
                pass
    for tb in s['boxscore'].get('players', []):
        t = tb['team']['abbreviation']
        st = tb['statistics'][0]; keys = st['keys']
        for a in st['athletes']:
            if not a.get('stats') or a.get('didNotPlay'):
                continue
            r = dict(zip(keys, a['stats']))
            fgm, fga = _ma(r.get('fieldGoalsMade-fieldGoalsAttempted', '0-0'))
            ftm, fta = _ma(r.get('freeThrowsMade-freeThrowsAttempted', '0-0'))
            ath = a['athlete']
            out['pl'].append([ath['id'], ath.get('displayName', ''), t, bool(a.get('starter')),
                              _int(r.get('minutes')), _int(r.get('points')), _int(r.get('rebounds')),
                              _int(r.get('assists')), _int(r.get('offensiveRebounds')), fga, fta,
                              _int(r.get('turnovers')), (ath.get('position') or {}).get('abbreviation', '')])
    return out


PL_KEYS = ['id', 'name', 'team', 'starter', 'min', 'pts', 'reb', 'ast', 'oreb', 'fga', 'fta', 'tov', 'pos']


def load(season):
    p = os.path.join(DATA, f'box_{season}.json')
    return json.load(open(p)) if os.path.exists(p) else {}


def update(season, workers=16):
    games = json.load(open(os.path.join(DATA, f'games_{season}.json')))
    box = load(season)
    todo = [gid for gid, g in games.items() if g.get('type') == 2 and gid not in box]

    def one(gid):
        try:
            return gid, parse(get(URL.format(gid)))
        except Exception as e:
            return gid, None
    n = 0
    with cf.ThreadPoolExecutor(workers) as ex:
        for gid, g in ex.map(one, todo):
            if g and g['final'] and g['pl']:
                box[gid] = g; n += 1
    json.dump(box, open(os.path.join(DATA, f'box_{season}.json'), 'w'), separators=(',', ':'))
    print(f'{season}: +{n} games, {len(box)} cached')
    return box


CORE_ODDS = 'https://sports.core.api.espn.com/v2/sports/basketball/leagues/nba/events/{0}/competitions/{0}/odds'


def fill_odds(season, workers=16):
    """Older seasons (2024-25) have an empty summary pickcenter: take the closing spread / total from the
    ESPN core odds feed (first provider; spread from the home team's view, same as pickcenter)."""
    box = load(season)
    todo = [gid for gid, g in box.items() if g.get('spread') is None]

    def one(gid):
        try:
            for it in get(CORE_ODDS.format(gid)).get('items', []):
                if it.get('spread') is not None:
                    return gid, float(it['spread']), it.get('overUnder')
        except Exception:
            pass
        return gid, None, None
    n = 0
    with cf.ThreadPoolExecutor(workers) as ex:
        for gid, sp, tot in ex.map(one, todo):
            if sp is not None:
                box[gid]['spread'] = sp; box[gid]['total'] = float(tot) if tot is not None else None; n += 1
    json.dump(box, open(os.path.join(DATA, f'box_{season}.json'), 'w'), separators=(',', ':'))
    print(f'{season}: odds filled for {n} of {len(todo)} games without a spread')


def fetch_ids_for_date(date8):
    """Event ids on a date (YYYYMMDD), used by grading when games_<season>.json is stale."""
    s = get(SCORE.format(date8))
    return [e['id'] for e in s.get('events', [])]


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--season', default=None)
    a = ap.parse_args()
    for s in ([a.season] if a.season else ['2025-26', '2026-27']):
        update(s)
        if s in ('2023-24', '2024-25'):
            fill_odds(s)
