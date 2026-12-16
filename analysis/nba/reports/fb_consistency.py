"""First basket consistency check (read only; changes no model).

Where do our first basket picks hit at or above what the model expected?
Inputs: out/top3_log.csv (#1-#3 per game since 11/4), data/games_2026-27.json (tip, first points,
first shot per team, positions), data/box_2026-27.json (closing spread), data/fdmethod_2026-27.json
(first points method), out/method_longshots_<date>.json, out/props_track.csv (team first basket,
Tim's placed first basket bets), out/guard_track.csv, first_events/log.csv.

Paper ROI at take-at: a win pays decimal 1.2/p (take-at = fair x1.2), so ROI = sum(W x 1.2/p)/n - 1.
Usage: python3 analysis/nba/reports/fb_consistency.py > out.md
"""
import collections
import glob
import json
import os
import re

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.dirname(ROOT)


def load():
    t = pd.read_csv(f'{ROOT}/out/top3_log.csv')
    t = t[t.result.isin(['W', 'L'])].copy()
    t['w'] = (t.result == 'W').astype(int)
    games = json.load(open(f'{ROOT}/data/games_2026-27.json'))
    box = json.load(open(f'{ROOT}/data/box_2026-27.json'))
    gi = {}
    for gid, g in games.items():
        if g.get('type') != 2:
            continue
        gi[(g['date'], g['away'], g['home'])] = gid
    return t, games, box, gi


def summ(df, p='p'):
    n = len(df)
    if n == 0:
        return dict(n=0, hits=0, hit=0.0, exp=0.0, ratio=0.0, roi=0.0)
    hits = int(df.w.sum())
    exp = float(df[p].sum())
    roi = float((df.w * 1.2 / df[p]).sum() / n - 1)
    return dict(n=n, hits=hits, hit=hits / n * 100, exp=exp / n * 100, ratio=hits / exp if exp else 0, roi=roi * 100)


def table(rows, cols, title, note=''):
    out = [f'### {title}', '']
    if note:
        out += [note, '']
    out.append('| ' + ' | '.join(cols) + ' |')
    out.append('|' + '---|' * len(cols))
    for r in rows:
        out.append('| ' + ' | '.join(str(x) for x in r) + ' |')
    out.append('')
    return '\n'.join(out)


def fmt(key, s, minn=None):
    flag = ' (small)' if minn and s['n'] < minn else ''
    return [f'{key}{flag}', s['n'], s['hits'], f"{s['hit']:.1f}%", f"{s['exp']:.1f}%", f"{s['ratio']:.2f}", f"{s['roi']:+.0f}%"]


COLS = ['Group', 'n', 'Hits', 'Hit %', 'Exp %', 'Hit/Exp', 'ROI take-at']


def main():
    t, games, box, gi = load()
    # attach game facts
    rows = []
    for _, r in t.iterrows():
        away, home = [x.strip() for x in r.game.split('@')]
        gid = gi.get((r.date, away, home))
        g = games.get(gid) if gid else None
        d = r.to_dict()
        d['gid'] = gid
        d['home_side'] = 'Home' if r.team == home else 'Away'
        if g:
            nm = g.get('nm', {})
            name2id = {v: k for k, v in nm.items()}
            pid = name2id.get(r.player)
            pos = {pl[0]: pl[6] for pl in g.get('pl', [])}
            d['pos'] = pos.get(pid, '?')
            ts = g.get('ts', {})
            d['is_shot_taker'] = 'Yes' if pid and ts.get(r.team) == pid else 'No'
            d['team_first_shot_made'] = g.get('tsm', {}).get(r.team)
            jumpers = {tm: j for j, tm in g['tip']['j']} if g.get('tip') else {}
            d['is_jumper'] = 'Yes' if pid and jumpers.get(r.team) == pid else 'No'
            fpt = g.get('fp', [None, None])[1]
            d['team_scored_first'] = fpt == r.team
        b = box.get(gid, {}) if gid else {}
        sp = b.get('spread')
        if sp is not None:
            team_sp = sp if r.team == home else -sp
            d['team_spread'] = team_sp
        rows.append(d)
    df = pd.DataFrame(rows)
    df['fav_tip'] = df.tip_cal > 0.5
    df['won_tip'] = df.tip_winner == df.team

    md = []
    md.append('# NBA first basket consistency check, 12/16/26')
    md.append('')
    md.append(f"Read only. Data: top3_log.csv {df.date.min()} to {df.date.max()}, {len(df)} graded picks "
              f"({df.gid.nunique()} games; 11 voids dropped). Expected = model chance (p) at pick time. "
              "ROI = paper ROI at take-at (fair x1.2; win pays 1.2/p). Real FanDuel odds exist on only 3 top-3 rows, "
              "so real-price ROI comes from Tim's placed first basket bets (props_track nba_fb_placed). "
              "'(small)' = fewer than 20 picks: treat as noise. Hit/Exp 1.00 = model exactly right.")
    md.append('')
    allS = summ(df)
    md.append(table([fmt('All #1-#3', allS)], COLS, 'Overall'))

    # 4. rank
    md.append(table([fmt(f'#{k}', summ(df[df['rank'] == k])) for k in (1, 2, 3)], COLS, 'By rank'))
    # rank by month
    df['half'] = df.date.apply(lambda x: '11/04-11/30' if x < '2026-12-01' else '12/01-12/13')
    md.append(table([fmt(f'#{k} {h}', summ(df[(df['rank'] == k) & (df.half == h)]), 20)
                     for k in (1, 2, 3) for h in ('11/04-11/30', '12/01-12/13')], COLS, 'Rank by period'))

    # 1. players
    pr = []
    for pl, g in df.groupby('player'):
        if len(g) >= 6:
            s = summ(g)
            pr.append((s['hits'] - s['exp'] * s['n'] / 100, pl, s, g.team.iloc[-1]))
    pr.sort(key=lambda x: -x[0])
    md.append(table([fmt(f'{pl} ({tm})', s, 20) + [f'{d:+.1f}'] for d, pl, s, tm in pr[:15]], COLS + ['Hits over exp'],
                    'Players picked 6+ times: best vs expected'))
    md.append(table([fmt(f'{pl} ({tm})', s, 20) + [f'{d:+.1f}'] for d, pl, s, tm in pr[-12:][::-1]], COLS + ['Hits over exp'],
                    'Players picked 6+ times: worst vs expected'))

    # blind spot: first scorers not in our top 3
    gm = df.groupby('gid')
    miss = collections.Counter()
    caught = collections.Counter()
    team_of = {}
    for gid, g in gm:
        if gid is None:
            continue
        fs = g.first_scorer.iloc[0]
        if fs in set(g.player):
            caught[fs] += 1
        else:
            miss[fs] += 1
        gg = games[gid]
        team_of[fs] = gg.get('fp', [None, None])[1]
    picked_n = df.groupby('player').size()
    br = []
    for pl, c in miss.most_common(15):
        br.append([f'{pl} ({team_of.get(pl)})', c, caught.get(pl, 0), int(picked_n.get(pl, 0))])
    md.append(table(br, ['Player', 'Scored first, NOT in our top 3', 'Scored first, in our top 3', 'Times we picked him'],
                    'Blind spot: who keeps scoring first without us', f"Our top 3 covered {sum(caught.values())} of "
                    f"{sum(caught.values()) + sum(miss.values())} games."))

    # 2. teams
    tr = []
    for tm, g in df.groupby('team'):
        s = summ(g)
        tr.append((s['ratio'], tm, s))
    tr.sort(key=lambda x: -x[0])
    md.append(table([fmt(tm, s, 20) for _, tm, s in tr], COLS, 'By team of the pick (#1-#3)'))

    # team first basket (props_track nba_team_fb)
    p = pd.read_csv(f'{ROOT}/out/props_track.csv')
    tf = p[(p.model == 'nba_team_fb') & p.result.isin(['W', 'L'])].copy()
    tf['tm'] = tf.pick.str.extract(r'\(([A-Z]{2,4})\)')[0]
    tf = tf[tf.tm.notna() & tf.model_p.notna()]
    tf['w'] = (tf.result == 'W').astype(int)
    tf['p'] = tf.model_p
    trows = [fmt('All team FB top 2', summ(tf))]
    tt = []
    for tm, g in tf.groupby('tm'):
        s = summ(g)
        tt.append((s['ratio'], tm, s))
    tt.sort(key=lambda x: -x[0])
    trows += [fmt(tm, s, 10) for _, tm, s in tt]
    md.append(table(trows, COLS, 'Team first basket top 2 by team (10/20-11/22, the only logged span)',
                    '(small) here = fewer than 10 picks.'))

    # 3. situations
    bands = [(0, .45, 'under 45%'), (.45, .5, '45-50%'), (.5, .55, '50-55%'), (.55, .6, '55-60%'), (.6, 1.01, '60%+')]
    md.append(table([fmt(f'Team tip {lab}', summ(df[(df.tip_cal >= lo) & (df.tip_cal < hi)]), 20) for lo, hi, lab in bands],
                    COLS, 'Calibrated tip % of the pick\'s team'))
    md.append(table([fmt(k, summ(df[df.home_side == k])) for k in ('Home', 'Away')], COLS, 'Home vs away'))
    fav = df[df.fav_tip]
    dog = df[~df.fav_tip]
    md.append(table([
        fmt('Pick on tip favorite, team WON tip', summ(fav[fav.won_tip])),
        fmt('Pick on tip favorite, team LOST tip', summ(fav[~fav.won_tip])),
        fmt('Pick on tip underdog, team WON tip', summ(dog[dog.won_tip])),
        fmt('Pick on tip underdog, team LOST tip', summ(dog[~dog.won_tip])),
    ], COLS, 'Tip outcome', 'Hit % depends almost entirely on the tip. Our tip favorite won '
              f"{(df.drop_duplicates('gid').pipe(lambda x: ((x.tip_cal > .5) == x.won_tip).mean()) * 100):.0f}% of tips "
              f"(games in the log, side of the #1 pick)."))

    # tip favorite accuracy by band (game level from #1 rows, compute favored team)
    gl = []
    for gid, g in df.groupby('gid'):
        r = g.sort_values('tip_cal', ascending=False).iloc[0]
        gl.append(dict(gid=gid, fav=r.team, cal=r.tip_cal, won=r.tip_winner == r.team,
                       ts_first=games[gid].get('fp', [None, None])[1] == r.tip_winner))
    gl = pd.DataFrame(gl)
    brow = []
    for lo, hi, lab in [(.5, .55, '50-55%'), (.55, .6, '55-60%'), (.6, .65, '60-65%'), (.65, 1.01, '65%+')]:
        x = gl[(gl.cal >= lo) & (gl.cal < hi)]
        if len(x):
            brow.append([lab, len(x), f"{x.won.mean() * 100:.0f}%", f"{x.cal.mean() * 100:.0f}%"])
    md.append(table(brow, ['Calibrated fav band', 'Games', 'Fav won tip', 'Priced'], 'Tip favorite accuracy (calibrated)'))

    # tip winner scored first by team (all NBA games in first_events log)
    fe = pd.read_csv(f'{A}/first_events/log.csv')
    fe = fe[(fe.sport == 'NBA') & fe.tip_winner_scored_first.isin(['yes', 'no'])]
    tws = fe.groupby('tip_winner').tip_winner_scored_first.apply(lambda s: ((s == 'yes').sum(), len(s)))
    twr = sorted([(a / b, tm, a, b) for tm, (a, b) in tws.items()], reverse=True)
    lg = (fe.tip_winner_scored_first == 'yes').mean() * 100
    md.append(table([[tm, b, a, f'{r * 100:.0f}%'] for r, tm, a, b in twr],
                    ['Team (won tip)', 'Tips won', 'Then scored first', 'Rate'],
                    'Tip winner scored first, by team (all games 10/20-12/15)', f'League: {lg:.0f}% of {len(fe)} games.'))

    # position
    md.append(table([fmt(k, summ(df[df.pos == k]), 20) for k in ('C', 'F', 'G', '?')], COLS, 'By position'))
    # jumper / shot taker
    md.append(table([fmt('Pick is his team\'s tip jumper', summ(df[df.is_jumper == 'Yes'])),
                     fmt('Pick is not the jumper', summ(df[df.is_jumper == 'No'])),
                     fmt('Pick took his team\'s 1st shot', summ(df[df.is_shot_taker == 'Yes'])),
                     fmt('Pick did not take 1st shot', summ(df[df.is_shot_taker == 'No']))], COLS,
                    'Jumper and first shot', 'Shot taker rows are after the fact (explains hits, not a pre-game filter).'))
    # first shot made vs missed (game level, from first_events)
    fe2 = pd.read_csv(f'{A}/first_events/log.csv')
    fe2 = fe2[(fe2.sport == 'NBA') & (fe2.date >= '2026-11-04')]
    fsm = fe2.first_shot_result.value_counts()
    cover = df.groupby(['date', 'game']).w.max().reset_index()
    fe2['game_n'] = fe2.game.str.replace(' ', '')
    cover['game_n'] = cover.game.str.replace(' ', '')
    mm = cover.merge(fe2[['date', 'game_n', 'first_shot_result']], on=['date', 'game_n'], how='left')
    md.append(table([[k, int((mm.first_shot_result == k).sum()), int(mm[mm.first_shot_result == k].w.sum()),
                      f"{mm[mm.first_shot_result == k].w.mean() * 100:.0f}%"] for k in ('made', 'missed')],
                    ['Game first shot', 'Games', 'Top 3 covered', 'Coverage'], 'Top 3 coverage when the game\'s first shot is made vs missed',
                    f"First shot of the game went in {fsm.get('made', 0)} of {fsm.sum()} games since 11/4."))

    # first shot taker by team (all regular season games)
    st = collections.defaultdict(collections.Counter)
    stm = collections.defaultdict(collections.Counter)
    ng = collections.Counter()
    for gid, g in games.items():
        if g.get('type') != 2 or 'ts' not in g:
            continue
        for tm, pid in g['ts'].items():
            nm = g.get('nm', {}).get(pid, pid)
            st[tm][nm] += 1
            ng[tm] += 1
            if g.get('tsm', {}).get(tm):
                stm[tm][nm] += 1
    srows = []
    for tm in sorted(st, key=lambda x: -st[x].most_common(1)[0][1] / ng[x]):
        nm, c = st[tm].most_common(1)[0]
        srows.append([tm, ng[tm], nm, c, f'{c / ng[tm] * 100:.0f}%', f'{stm[tm][nm]}/{c}', int(picked_n.get(nm, 0))])
    md.append(table(srows, ['Team', 'Games', 'Top 1st-shot taker', 'Times', 'Share', 'Made', 'We picked him (top 3)'],
                    '1st-shot taker by team (season so far)'))

    # back to back
    tdates = collections.defaultdict(set)
    for g in games.values():
        if g.get('type') == 2:
            tdates[g['away']].add(g['date'])
            tdates[g['home']].add(g['date'])

    def b2b(r):
        prev = (pd.Timestamp(r.date) - pd.Timedelta(days=1)).strftime('%Y-%m-%d')
        return prev in tdates[r.team]
    df['b2b'] = df.apply(b2b, axis=1)
    md.append(table([fmt('Pick\'s team on a back-to-back', summ(df[df.b2b]), 20), fmt('Rested', summ(df[~df.b2b]))], COLS, 'Back-to-backs'))

    # spread
    sp = df[df.team_spread.notna()]
    md.append(table([fmt('Team favored by 6+', summ(sp[sp.team_spread <= -6]), 20),
                     fmt('Team favored 0.5-5.5', summ(sp[(sp.team_spread < 0) & (sp.team_spread > -6)]), 20),
                     fmt('Team underdog 0.5-5.5', summ(sp[(sp.team_spread > 0) & (sp.team_spread < 6)]), 20),
                     fmt('Team underdog 6+', summ(sp[sp.team_spread >= 6]), 20)], COLS, 'Favorite vs underdog (closing spread)'))

    # combos of interest
    r1 = df[df['rank'] == 1]
    rule = df[(df['rank'] == 1) & (df.tip_cal >= .6) & (df.p >= .16)]
    md.append(table([fmt('#1 with 60%+ cal tip and 16%+ (play list rule)', summ(rule), 20),
                     fmt('#1 C on tip-favored team', summ(r1[(r1.pos == 'C') & r1.fav_tip]), 20),
                     fmt('#1-#3 C on tip-favored team', summ(df[(df.pos == 'C') & df.fav_tip]), 20),
                     fmt('#1-#3 jumper on tip-favored team', summ(df[(df.is_jumper == 'Yes') & df.fav_tip]), 20),
                     fmt('#1-#3 G on tip-underdog team', summ(df[(df.pos == 'G') & ~df.fav_tip]), 20),
                     fmt('#1-#3 on tip-underdog team, tip under 45%', summ(df[df.tip_cal < .45]), 20),
                     fmt('G on tip-favored team', summ(df[(df.pos == 'G') & df.fav_tip]), 20),
                     fmt('G, team tip 60%+', summ(df[(df.pos == 'G') & (df.tip_cal >= .6)]), 20),
                     fmt('C, team tip 60%+', summ(df[(df.pos == 'C') & (df.tip_cal >= .6)]), 20),
                     fmt('Non-C, team tip 60%+', summ(df[(df.pos != 'C') & (df.tip_cal >= .6)]), 20),
                     fmt('#2-#3 G', summ(df[(df['rank'] > 1) & (df.pos == 'G')]), 20),
                     fmt('#1 G', summ(df[(df['rank'] == 1) & (df.pos == 'G')]), 20),
                     fmt('#1 C', summ(df[(df['rank'] == 1) & (df.pos == 'C')]), 20),
                     fmt('G, Nov', summ(df[(df.pos == 'G') & (df.date < '2026-12-01')]), 20),
                     fmt('G, Dec', summ(df[(df.pos == 'G') & (df.date >= '2026-12-01')]), 20),
                     fmt('Fade set: team dog 6+ OR team tip under 45%', summ(df[(df.team_spread >= 6) | (df.tip_cal < .45)]), 20),
                     ], COLS, 'Combined filters'))

    # method: grade method_longshots by type
    fdm = json.load(open(f'{ROOT}/data/fdmethod_2026-27.json'))
    mrows = []
    for f in sorted(glob.glob(f'{ROOT}/out/method_longshots_2026-*.json')):
        d = json.load(open(f))
        date = d['date']
        for gm_ in d.get('games', []):
            if 'players' not in gm_:
                continue
            away, home = [x.strip() for x in gm_['game'].split('@')]
            gid = gi.get((date, away, home))
            if not gid or gid not in fdm or not fdm[gid].get('fp'):
                continue
            ftm, fmeth, fpid = fdm[gid]['fp']
            fname = games[gid].get('nm', {}).get(fpid)
            cands = []
            for pl in gm_['players']:
                for m, pv in pl['p'].items():
                    cands.append((pv, pl['player'], m, int(pl['player'] == fname and m == fmeth)))
            cands.sort(reverse=True)
            used = set()
            k = 0
            for pv, pl, m, w in cands:
                if pl in used:
                    continue
                used.add(pl)
                k += 1
                mrows.append(dict(date=date, player=pl, method=m, p=pv, w=w, top2=k <= 2))
                if k >= 2:
                    break
    mdf = pd.DataFrame(mrows)
    if len(mdf):
        mr = [fmt('All (top 2 per game)', summ(mdf))]
        for m in ('3', 'dunk', 'layup', 'other', 'ft'):
            x = mdf[mdf.method == m]
            if len(x):
                mr.append(fmt({'3': '3PT', 'ft': 'Free throw'}.get(m, m.title()), summ(x), 20))
        md.append(table(mr, COLS, 'Method of first basket: our 2 best per game, by method (11/18-12/13)',
                        'Rebuilt from method_longshots files (best player + method per player, 2 players a game), graded on FanDuel first points method.'))

    # real money: Tim's placed FB
    pl_ = p[(p.model == 'nba_fb_placed') & p.result.isin(['W', 'L'])].copy()
    pl_['dec'] = pl_.book_price.apply(lambda o: 1 + o / 100 if o > 0 else 1 + 100 / -o)
    pl_['w'] = (pl_.result == 'W').astype(int)
    roi = (pl_.w * pl_.dec).sum() / len(pl_) - 1
    imp = (1 / pl_.dec).mean() * 100
    md.append(table([['Tim placed first basket straights', len(pl_), int(pl_.w.sum()), f'{pl_.w.mean() * 100:.1f}%',
                      f'{imp:.1f}% (FD implied)', f'{roi * 100:+.0f}% at real prices']],
                    ['Group', 'n', 'Hits', 'Hit %', 'Break-even', 'ROI'], 'Real money (props_track nba_fb_placed, 10/20-12/13)'))

    g_ = pd.read_csv(f'{ROOT}/out/guard_track.csv')
    g_ = g_[g_.result.isin(['W', 'L'])]
    md.append(f"Top guard tracking (12/11-12/13): {int((g_.result == 'W').sum())} of {len(g_)} "
              f"(expected {g_.model_pct.sum() / 100:.1f}). Too small to read.\n")

    df.to_csv(os.path.join(os.environ.get('FBC_OUT', '/tmp'), 'fb_consistency_rows.csv'), index=False)
    print('\n'.join(md))


if __name__ == '__main__':
    main()
