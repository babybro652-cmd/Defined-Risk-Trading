"""Receptions shortlist for the rest of a week (12/19/26).

Run after build_tracker.py (needs out/week_shortlist.csv, out/defense.csv, data/games_<season>.json).
For each WR / TE / RB in a remaining game: 2026 catches per game, floor, last 5, opponent rank vs his position
(#1 = allows the most catches, softest), and the FanDuel receptions line (Unabated free feed) with our hit
estimate at that line.

Estimator (changed 12/24/26, Tim approved the audit fix; analysis/nfl/model-audit-2026-12-24.md):
  shrunk Poisson. mean = 0.85 x (0.7 x season catches/game + 0.3 x last-5 catches/game) + 0.15 x 4.0;
  est = P(catches > line). Audit back-test (294 proxy lines): log loss 0.690 vs 0.741 for the old over-rate counter
  (coin flip 0.693). Better, still no edge over FanDuel: TRACK ONLY, not a parlay leg category.
  Old estimator (70/30 shrunk over-rate) kept in the CSV as est_old.
Fair = 1 / est, take-at = fair profit x1.2.

Every priced row is logged to out/nfl_track.csv as model nfl_props (market "Receptions", placed "Pick"); reruns
replace ungraded rows. Graded by `nfl_track.py grade --week N` from data/games_<season>.json catches.

  python3 analysis/nfl/rec_shortlist.py --week 15 [--min-avg 4.5] [--no-odds] [--no-log]
Writes out/rec_shortlist_wk<N>.csv and prints the table.
"""
import argparse, csv, datetime, json, math, os, re, sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')
ODDS_ABBR = {'LAR': 'LA', 'WSH': 'WAS'}
BAD = ('Out', 'Doubtful', 'IR', 'PUP', 'Suspended', 'Suspension', 'Reserve', 'NFI')


def american(p):
    if p <= 0 or p >= 1:
        return ''
    return f'+{round(100 * (1 - p) / p)}' if p < 0.5 else f'{-round(100 * p / (1 - p))}'


def pois_over(line, mu):
    """P(X > line) for Poisson(mu); line like 4.5 -> P(X >= 5)."""
    k = math.floor(line)
    return 1 - sum(math.exp(-mu) * mu ** j / math.factorial(j) for j in range(int(k) + 1))


def rec_mean(recs):
    """Shrunk Poisson mean (12/24 audit fix)."""
    avg = sum(recs) / len(recs)
    l5 = recs[-5:]
    return 0.85 * (0.7 * avg + 0.3 * sum(l5) / len(l5)) + 0.15 * 4.0


def take_at(p):
    dec = 1 + (1 / p - 1) * 1.2
    return f'+{round((dec - 1) * 100)}' if dec >= 2 else f'{-round(100 / (dec - 1))}'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--week', type=int, required=True)
    ap.add_argument('--season', type=int, default=2026)
    ap.add_argument('--min-avg', type=float, default=4.5)
    ap.add_argument('--no-odds', action='store_true')
    ap.add_argument('--no-log', action='store_true', help='skip logging to out/nfl_track.csv')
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
            est_old = 0.7 * (n_over + 1) / (len(r['recs']) + 2) + 0.3 * sum(1 for x in last if x > line) / len(last)
            mu = rec_mean(r['recs'])
            est = min(max(pois_over(line, mu), 0.01), 0.99)
            r.update(mu=round(mu, 2), est_p=est, est_old=f'{est_old:.0%}', fd_line=line, fd_over=U.fmt(l['price']), over_rate=f'{n_over}/{len(r["recs"])}',
                     est=f'{est:.0%}', fair=american(est), take=take_at(est),
                     verdict=('TAKE' if U.to_dec(l['price']) >= 1 + (1 / est - 1) * 1.2 else 'SHORT'),
                     link=U.tracked_link(l['deeplink']))

    rows.sort(key=lambda r: (r['game'], -r['avg']))
    cols = ['player', 'team', 'pos', 'game', 'opp', 'opp_rank', 'games', 'avg', 'floor', 'last5', 'status',
            'fd_line', 'fd_over', 'over_rate', 'mu', 'est', 'est_old', 'fair', 'take', 'verdict', 'link']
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
    if not a.no_log:
        log_rows(rows, a.week)


def log_rows(rows, week):
    """Log every priced row to out/nfl_track.csv as nfl_props (track only)."""
    sys.path.insert(0, os.path.join(HERE, '..', 'reports'))
    import model_track as mt
    alias = {'LAR': 'LA', 'WSH': 'WAS', 'JAC': 'JAX', 'LVR': 'LV'}
    dates = {}
    fj = os.path.join(OUT, f'first_td_wk{week}.json')
    if os.path.exists(fj):
        for g in json.load(open(fj))['games']:
            for t in g['game'].split('@'):
                dates[t.strip()] = g['kickoff'].split()[1]
    today = datetime.date.today().isoformat()
    new = []
    for r in rows:
        if 'est_p' not in r:
            continue
        aw, h = [alias.get(t.strip(), t.strip()) for t in r['game'].split(' (')[0].split(' @ ')]
        date = dates.get(alias.get(r['team'], r['team'])) or dates.get(h)
        if not date:
            print(f"WARNING: no date for {r['player']} ({aw} @ {h}); first_td_wk{week}.json missing that game, used {today}")
            date = today
        new.append(mt.make_row(date=date, sport='NFL', model='nfl_props', game=f'{aw} @ {h}', market='Receptions',
                               pick=f"{r['player']} Over {r['fd_line']} receptions", line=r['fd_line'], model_p=r['est_p'],
                               book_price=r['fd_over'], placed='Pick', source='live',
                               inputs=f"week={week}; team={r['team']}; pos={r['pos']}; mu={r['mu']}; avg={r['avg']}; "
                                      f"last5={r['last5']}; over_rate={r['over_rate']}; est_old={r['est_old']}; "
                                      f"opp_rank={r['opp_rank']}; status={r['status']}"))
    if new:
        n = mt.upsert('NFL', new)
        print(f'logged {len(new)} receptions rows to nfl_track ({n} new)')


if __name__ == '__main__':
    main()
