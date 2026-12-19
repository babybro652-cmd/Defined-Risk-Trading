"""Receptions shortlist for the rest of a week (12/19/26).

Run after build_tracker.py (needs out/week_shortlist.csv, out/defense.csv, data/games_<season>.json).
For each WR / TE / RB in a remaining game: 2026 catches per game, floor, last 5, opponent rank vs his position
(#1 = allows the most catches, softest), and the FanDuel receptions line (Unabated free feed) with our hit
estimate at that line: (2026 games over the line + 2 x 50%) / (games + 4), blended 70/30 with the last 5.
Fair = 1 / est, take-at = fair profit x1.2. Read-only estimate, not a fitted model.

  python3 analysis/nfl/rec_shortlist.py --week 15 [--min-avg 4.5] [--no-odds]
Writes out/rec_shortlist_wk<N>.csv and prints the table.
"""
import argparse, csv, datetime, json, os, re, sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')
ODDS_ABBR = {'LAR': 'LA', 'WSH': 'WAS'}
BAD = ('Out', 'Doubtful', 'IR', 'PUP', 'Suspended', 'Suspension', 'Reserve', 'NFI')


def american(p):
    if p <= 0 or p >= 1:
        return ''
    return f'+{round(100 * (1 - p) / p)}' if p < 0.5 else f'{-round(100 * p / (1 - p))}'


def take_at(p):
    dec = 1 + (1 / p - 1) * 1.2
    return f'+{round((dec - 1) * 100)}' if dec >= 2 else f'{-round(100 / (dec - 1))}'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--week', type=int, required=True)
    ap.add_argument('--season', type=int, default=2026)
    ap.add_argument('--min-avg', type=float, default=4.5)
    ap.add_argument('--no-odds', action='store_true')
    a = ap.parse_args()

    sl = list(csv.DictReader(open(os.path.join(OUT, 'week_shortlist.csv'))))
    gcol = [c for c in sl[0] if c.startswith(f'Week {a.week} game')][0]
    team_game, status, started = {}, {}, set()
    for r in sl:
        team_game[r['Team']] = r[gcol]
        if r.get('Why') == 'Game already played':
            started.add(r['Team'])
        status[(r['Player'], r['Team'])] = r['Injury status']
    inj = {(r['Player'], r['Team']): r['Status'] for r in csv.DictReader(open(os.path.join(OUT, 'injuries.csv')))}
    pos = {(r['Player'], r['Team']): r['Pos'] for r in csv.DictReader(open(os.path.join(OUT, 'scorers.csv')))}
    dfn = {r['Team']: r for r in csv.DictReader(open(os.path.join(OUT, 'defense.csv')))}

    games = json.load(open(os.path.join(HERE, 'data', f'games_{a.season}.json')))
    by = defaultdict(list)
    for g in sorted(games.values(), key=lambda g: g['week']):
        if g['week'] > a.week:
            continue
        for r in g['rows']:
            by[(r['name'], r['team'])].append((g['week'], r['rec'], r.get('tgt', 0)))

    rows = []
    for (name, team), gl in by.items():
        p = pos.get((name, team))
        if p not in ('WR', 'TE', 'RB') or team not in team_game or team in started or len(gl) < 4:
            continue
        st = inj.get((name, team)) or status.get((name, team)) or 'Active'
        if any(b in st for b in BAD):
            continue
        recs = [x[1] for x in gl]
        avg = sum(recs) / len(recs)
        if avg < a.min_avg:
            continue
        game = team_game[team].split(' (')[0]
        h, aw = game.split(' @ ')[1], game.split(' @ ')[0]
        opp = aw if team == h else h
        rank = dfn.get(opp, {}).get(f'{p} rec rank', '')
        rows.append(dict(player=name, team=team, pos=p, game=team_game[team], opp=opp, opp_rank=rank,
                         games=len(recs), avg=round(avg, 1), floor=min(recs), last5=' '.join(map(str, recs[-5:])),
                         status=st, recs=recs))

    if not a.no_odds and rows:
        sys.path.insert(0, os.path.join(HERE, '..', 'odds'))
        import log_prices as LP, unabated as U
        b = LP.Board('nfl', ['rec'])
        for r in rows:
            g = r['game'].split(' (')[0]
            g2 = ' @ '.join(ODDS_ABBR.get(t, t) for t in g.split(' @ '))
            cand = [l for l in b.lines if l['bet_type'] == LP.BT['rec'] and l['key'] == U.name_key(r['player'])
                    and l['side_index'] == 0 and l['book'] == b.fd and not l['alt']]
            cand = LP.game_filter(cand, g2)
            if not cand:
                continue
            l = cand[0]
            line = float(l['points'])
            n_over = sum(1 for x in r['recs'] if x > line)
            last = r['recs'][-5:]
            est = 0.7 * (n_over + 1) / (len(r['recs']) + 2) + 0.3 * sum(1 for x in last if x > line) / len(last)
            r.update(fd_line=line, fd_over=U.fmt(l['price']), over_rate=f'{n_over}/{len(r["recs"])}',
                     est=f'{est:.0%}', fair=american(est), take=take_at(est),
                     verdict=('TAKE' if U.to_dec(l['price']) >= 1 + (1 / est - 1) * 1.2 else 'SHORT'),
                     link=U.tracked_link(l['deeplink']))

    rows.sort(key=lambda r: (r['game'], -r['avg']))
    cols = ['player', 'team', 'pos', 'game', 'opp', 'opp_rank', 'games', 'avg', 'floor', 'last5', 'status',
            'fd_line', 'fd_over', 'over_rate', 'est', 'fair', 'take', 'verdict', 'link']
    path = os.path.join(OUT, f'rec_shortlist_wk{a.week}.csv')
    with open(path, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(f"{r['game'][:28]:28} {r['player'][:22]:22} {r['pos']} opp#{r['opp_rank']:>2} avg {r['avg']} floor {r['floor']}"
              f" L5 {r['last5']:14} | FD o{r.get('fd_line', '-')} {r.get('fd_over', '')} hit {r.get('over_rate', '')}"
              f" est {r.get('est', '')} fair {r.get('fair', '')} take {r.get('take', '')} {r.get('verdict', '')}")
    print(path)


if __name__ == '__main__':
    main()
