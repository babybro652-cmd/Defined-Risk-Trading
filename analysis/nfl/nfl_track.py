"""NFL TD model tracking (Tim 12/13/26), same idea as analysis/nba/top3_track.py: every published pick is one row in
out/nfl_track.csv (shared format: analysis/reports/model_track.py) with the inputs that matter, model %, fair, take-at,
the real FanDuel price when Tim sends it, the result and $1 P&L at the real price.

Models logged by `plan` (from the week's run outputs; read only, never changes them):
  nfl_first_td   top 2 first TD picks per game (first_td_wk<N>.json): inputs team_first, share, pos, spread, total
  nfl_either     top-2 combo pair per game (json "either"): P = pA + pB
  nfl_anytime_td every Play / Small stake row of week_shortlist.csv (TD model v2): inputs shrunk hit, implied total,
                 goal-line share, RZ share, RZ target share, QB flag
  nfl_2td        2 best 2+ TD candidates per game (td2_wk<N>.csv, Poisson, x0.90 WR/TE only)
  nfl_ftd_combo  the $0.10 combos (ftd_combos_wk<N>.csv), P = product of legs

  python3 analysis/nfl/nfl_track.py plan --week 14          # after first_td_week.py + build_tracker + make_ftd_cards/combos
  python3 analysis/nfl/nfl_track.py grade --week 13         # Tuesday, after first_td_data.py --download
  python3 analysis/reports/model_track.py odds --sport NFL --date 2026-12-14 "Kyren Williams=+450"   # Tim's board
  python3 analysis/reports/model_track.py report --sport NFL
Rerunning `plan` replaces that week's ungraded rows (prices kept). Graded rows are never touched.
"""
import argparse, csv, json, os, re, sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'reports'))
import model_track as mt   # noqa: E402

OUT = os.path.join(HERE, 'out')
DATA = os.path.join(HERE, 'data')
ALIAS = {'LAR': 'LA', 'JAC': 'JAX', 'WSH': 'WAS', 'LVR': 'LV', 'OAK': 'LV', 'SD': 'LAC'}


def nm(s):
    s = re.sub(r'\[[^\]]*\]', '', str(s))          # "[Tim parlay leg]" tags (fixed 12/16)
    s = re.sub(r'\((?:Q|D|O|P)\)', '', s)
    s = re.sub(r'\b(jr|sr|ii|iii|iv)\.?$', '', s.strip().lower().replace('.', ''))
    return re.sub(r'[^a-z]', '', s)


def pct(s):
    s = str(s).strip().rstrip('%')
    try:
        return float(s) / 100
    except ValueError:
        return None


def plan(week, season=2026):
    rows = []
    js = json.load(open(os.path.join(OUT, f'first_td_wk{week}.json')))
    team_game = {}
    for g in js['games']:
        date = g['kickoff'].split()[1]
        away, home = [t.strip() for t in g['game'].split('@')]
        for t in (away, home):
            team_game[t] = (g['game'], date)
        tf = {home: g['p_home'], away: g['p_away']}
        base = f"spread={g.get('spread_line')}; total={g.get('total_line')}; p_home_recv={g.get('p_home_recv', 0):.3f}"
        for rk, x in enumerate(g['top'][:2], 1):
            rows.append(mt.make_row(date=date, sport='NFL', model='nfl_first_td', game=g['game'], market='First TD',
                                    pick=x['name'], rank=rk, model_p=x['p'], source='live',
                                    inputs=f"team={x['team']}; pos={x['pos']}; team_first={tf.get(x['team'], 0):.3f}; "
                                           f"share={x['share']:.3f}; status={x.get('status', '')}; {base}"))
        e = (g.get('either') or {}).get('top_pairs') or []
        if e:
            q = e[0]
            rows.append(mt.make_row(date=date, sport='NFL', model='nfl_either', game=g['game'], market='Either first TD',
                                    pick=q['pair'], rank=1, model_p=q['p'], source='live', inputs=f"teams={q['teams']}; {base}"))
    sl = os.path.join(OUT, 'week_shortlist.csv')
    if os.path.exists(sl):
        for r in csv.DictReader(open(sl)):
            wk = [k for k in r if k.startswith('Week ') and k.endswith(' game')]
            if not wk or wk[0] != f'Week {week} game' or r.get('Verdict') not in ('Play', 'Small stake'):
                continue
            t = ALIAS.get(r['Team'], r['Team'])
            if t not in team_game:
                continue
            game, date = team_game[t]
            p = pct(r['New TD chance'])
            rows.append(mt.make_row(date=date, sport='NFL', model='nfl_anytime_td', game=game, market='Anytime TD', pick=r['Player'],
                                    model_p=p, source='live',
                                    inputs=f"team={t}; pos={r['Pos']}; verdict={r['Verdict']}; shrunk_hit={r['Shrunk hit %']}; "
                                           f"team_implied={r['Team implied total']}; gl_share={r['Goal-line share (inside 5)']}; "
                                           f"rz_share={r['RZ share']}; rz_tgt_share={r['RZ target share (WR/TE)']}; "
                                           f"qb_flag={r['QB flag']}; status={r['Injury status']}"))
    t2 = os.path.join(OUT, f'td2_wk{week}.csv')
    if os.path.exists(t2):
        per = defaultdict(int)
        for r in csv.DictReader(open(t2)):
            t = ALIAS.get(r['Team'], r['Team'])
            if t not in team_game or per[r['Game']] >= 2:
                continue
            per[r['Game']] += 1
            game, date = team_game[t]
            rows.append(mt.make_row(date=date, sport='NFL', model='nfl_2td', game=game, market='2+ TDs', pick=r['Player'],
                                    rank=per[r['Game']], model_p=pct(r['2+ TD chance']), source='live',
                                    inputs=f"team={t}; pos={r['Pos']}; anytime={r['Anytime TD chance']}; mult={'0.90' if r['Pos'] in ('WR', 'TE') else '1.00'}; status={r['Status']}"))
    cb = os.path.join(OUT, f'ftd_combos_wk{week}.csv')
    if os.path.exists(cb):
        for r in csv.DictReader(open(cb)):
            dates = sorted(team_game.get(ALIAS.get(x.split('@')[1], x.split('@')[1]), ('', ''))[1] for x in r['Games'].split(' / '))
            rows.append(mt.make_row(date=dates[0] if dates else '', sport='NFL', model='nfl_ftd_combo', game=r['Games'],
                                    market=f"{r['Type']} combo {r['Legs']}-leg", pick=r['Combo'], model_p=pct(r['Hit']),
                                    stake='', source='live', inputs=f"legs={r['Legs']}; type={r['Type']}"))
    # replace this week's ungraded live rows for these games, then upsert
    dates = {d for _, d in team_game.values()}
    path = mt.LOGS['NFL']
    keep = [r for r in mt.read(path) if r['result'] or r['source'] != 'live' or r['date'] not in dates
            or r['model'] not in ('nfl_first_td', 'nfl_either', 'nfl_anytime_td', 'nfl_2td', 'nfl_ftd_combo')]
    old = {(r['date'], r['model'], mt.norm(r['pick'])): r for r in mt.read(path)}
    for r in rows:
        o = old.get((r['date'], r['model'], mt.norm(r['pick'])))
        if o and not o['result']:
            for f in ('book_price', 'stake', 'placed'):
                r[f] = r[f] or o[f]
        r['placed'] = r['placed'] or 'Pick'
    mt.write(path, keep)
    n = mt.upsert('NFL', rows)
    print(f'NFL week {week}: {len(rows)} plan rows ({n} new) -> {path}')


def results():
    """(season, week, game 'AWAY @ HOME') -> dict(first=name key or None, tds={name key: n}, scorer_name)."""
    games = {r['game_id']: r for r in csv.DictReader(open(os.path.join(DATA, 'ftd_games.csv')))}
    pls = defaultdict(list)
    for r in csv.DictReader(open(os.path.join(DATA, 'ftd_player_games.csv'))):
        pls[r['game_id']].append(r)
    out = {}
    for gid, g in games.items():
        tds = {nm(p['name']): int(p['td']) for p in pls[gid]}
        first = next((p['name'] for p in pls[gid] if p['game_first_td'] == '1'), None)
        key = (int(g['season']), int(g['week']), f"{g['away']} @ {g['home']}")
        out[key] = dict(first=nm(first) if first else None, first_name=first or f"{g['first_td_kind']} ({g['first_td_team']})",
                        tds=tds, names={nm(p['name']): p['name'] for p in pls[gid]})
    return out


def grade(week, season=2026):
    res = results()
    path = mt.LOGS['NFL']
    rows = mt.read(path)
    js = json.load(open(os.path.join(OUT, f'first_td_wk{week}.json')))
    dates = {g['kickoff'].split()[1] for g in js['games']}
    n = 0
    for r in rows:
        if r['result'] or r['date'] not in dates or r['model'] not in ('nfl_first_td', 'nfl_either', 'nfl_anytime_td', 'nfl_2td', 'nfl_ftd_combo'):
            continue
        if r['model'] == 'nfl_ftd_combo':
            # 12/24 fix: 2+ TD legs read "Name 2+ TDs (Q)"; nm() kept "tds" so no 2+ leg ever matched (no result changed)
            legs = [re.sub(r'\s*2\+ TDs.*$', '', re.sub(r'\s+[A-Z]{2,3}$', '', x.strip())) for x in r['pick'].split(' + ')]
            gs = [x.strip() for x in r['game'].split(' / ')]
            outs = []
            for leg, gm in zip(legs, gs):
                a, h = gm.split('@')
                k = (season, week, f"{ALIAS.get(a, a)} @ {ALIAS.get(h, h)}")
                if k not in res:
                    outs = None; break
                if '2+' in r['market']:
                    outs.append(res[k]['tds'].get(nm(leg), 0) >= 2)
                else:
                    outs.append(res[k]['first'] == nm(leg))
            if outs is None:
                continue
            r['result'] = 'W' if all(outs) else 'L'; r['actual'] = f"{sum(outs)}/{len(outs)} legs"
        else:
            k = (season, week, r['game'])
            if k not in res:
                continue
            x = res[k]
            if r['model'] == 'nfl_first_td':
                ok = x['first'] == nm(r['pick']); r['actual'] = x['first_name']
                if nm(r['pick']) not in x['tds']:
                    r['result'] = 'Void'
            elif r['model'] == 'nfl_either':
                ok = x['first'] in [nm(p) for p in r['pick'].split(' or ')]; r['actual'] = x['first_name']
            else:
                tdn = x['tds'].get(nm(r['pick']))
                if tdn is None:
                    r['result'] = 'Void'; r['actual'] = 'did not play'; r['pnl_1'] = mt.pnl('Void', r['book_price']); n += 1
                    continue
                ok = tdn >= (2 if r['model'] == 'nfl_2td' else 1); r['actual'] = f'{tdn} TD'
            if not r['result']:
                r['result'] = 'W' if ok else 'L'
        r['pnl_1'] = mt.pnl(r['result'], r['book_price'])
        n += 1
    n += grade_props(rows, week, season)
    mt.write(path, rows)
    print(f'graded {n} NFL rows for week {week}')


def grade_props(rows, week, season=2026):
    """Receptions rows (model nfl_props, from rec_shortlist.py since 12/24) graded from data/games_<season>.json catches."""
    gp = os.path.join(DATA, f'games_{season}.json')
    if not os.path.exists(gp):
        return 0
    esp = {'LAR': 'LA', 'WSH': 'WAS'}
    box = {}
    for g in json.load(open(gp)).values():
        if g['week'] != week:
            continue
        for r in g['rows']:
            box[(esp.get(r['team'], r['team']), nm(r['name']))] = r['rec']
    played = {t for t, _ in box}
    n = 0
    for r in rows:
        if r['result'] or r['model'] != 'nfl_props' or f'week={week};' not in r['inputs'] or r['market'] != 'Receptions':
            continue
        team = re.search(r'team=([A-Z]+)', r['inputs']).group(1)
        team = esp.get(team, team)
        if team not in played:
            continue
        name = re.sub(r'\s+Over\s+[\d.]+\s+receptions$', '', r['pick'])
        rec = box.get((team, nm(name)))
        if rec is None:
            r['result'], r['actual'] = 'Void', 'did not play'
        else:
            r['result'] = 'W' if rec > float(r['line']) else 'L'; r['actual'] = f'{rec} rec'
        r['pnl_1'] = mt.pnl(r['result'], r['book_price'])
        n += 1
    return n


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['plan', 'grade'])
    ap.add_argument('--week', type=int, required=True)
    a = ap.parse_args()
    plan(a.week) if a.cmd == 'plan' else grade(a.week)
