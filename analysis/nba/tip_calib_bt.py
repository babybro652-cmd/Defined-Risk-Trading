"""Back-test of the 12/13/26 tip calibration on our published picks (out/top3_log.csv, 11/4 onward).

Each published pick's chance is rescaled from the published tip % to the calibrated tip %:
  the chain gives P(team scores first) = m + (q - 0.5) x d with q = team tip %, d = 0.31 (tip winner scores first about
  65.5%), so m = published team-first - (q - 0.5) x d, and the calibrated team-first = m + (q_cal - 0.5) x d;
  the player's chance moves with his team's (his share of the team's first points held fixed).
Paper ROI at take-at: every bet paid at take-at (decimal 1.2 / p), so it assumes the book offered exactly take-at.

Usage: python3 analysis/nba/tip_calib_bt.py [--b 0.5] [--since 2026-11-04]
"""
import csv, os, sys, collections, datetime as dt
import tip_calib as T

HERE = os.path.dirname(os.path.abspath(__file__))
D = 0.31


def picks(b, since):
    live = {(r[2], r[3]): r for r in T.live_rows(since)}
    out = []
    for x in csv.DictReader(open(os.path.join(HERE, 'out', 'top3_log.csv'))):
        if x['date'] < since or x['date'] >= '2026-12-13' or x['result'] not in ('W', 'L'):   # published raw tip era
            continue
        r = live.get((x['date'], x['game']))
        if not r:
            continue
        q, pf, g = r[0], r[6], r[7]
        a, h = x['game'].split(' @ ')
        tm = None
        for pid, t, *_ in g['pl']:
            if g.get('nm', {}).get(pid, '').lower() == x['player'].lower():
                tm = t
        if tm is None:   # name not in the box (bench or spelling): leave at the published % (tiny effect)
            tm = '?'
        qt, pft = (q, pf) if tm == a else (1 - q, 1 - pf)
        qc = T.cal(qt, b) if tm != '?' else qt
        m = pft - (qt - .5) * D
        pc = float(x['p']) * (m + (qc - .5) * D) / pft
        fav_raw = max(q, 1 - q)
        fav_cal = max(T.cal(q, b), 1 - T.cal(q, b))
        out.append(dict(date=x['date'], game=x['game'], rank=int(x['rank']), player=x['player'], tm=tm, p=float(x['p']), pc=pc,
                        hit=x['result'] == 'W', fav_raw=fav_raw, fav_cal=fav_cal,
                        on_fav=(tm == (a if q >= .5 else h))))
    # rerank within the published top 3 by the calibrated chance
    by = collections.defaultdict(list)
    for p in out:
        by[(p['date'], p['game'])].append(p)
    for v in by.values():
        for i, p in enumerate(sorted(v, key=lambda p: -p['pc'])):
            p['rank_c'] = i + 1
    return out


def line(name, rows, key):
    n = len(rows)
    if not n:
        return f'| {name} | 0 | | | |'
    h = sum(r['hit'] for r in rows)
    e = sum(r[key] for r in rows)
    roi = sum(1.2 / r[key] for r in rows if r['hit']) / n - 1
    return f'| {name} | {n} | {h} ({100 * h / n:.1f}%) | {e:.1f} ({100 * e / n:.1f}%) | {100 * roi:+.0f}% |'


def main():
    a = sys.argv[1:]
    b = float(a[a.index('--b') + 1]) if '--b' in a else 0.5
    since = a[a.index('--since') + 1] if '--since' in a else '2026-11-04'
    P = picks(b, since)
    last = max(p['date'] for p in P)
    cut = (dt.date.fromisoformat(last) - dt.timedelta(13)).isoformat()
    print(f'{len(P)} graded top-3 picks, {len({(p["date"], p["game"]) for p in P})} games, {since} to {last}; b = {b}')
    print('\n| Rule | Bets | Hit | Expected | Paper ROI at take-at |\n|---|---|---|---|---|')
    r1 = [p for p in P if p['rank'] == 1]
    print(line('BEFORE: #1 pick, all games (published %)', r1, 'p'))
    print(line('AFTER: same #1 picks, calibrated %', r1, 'pc'))
    print(line('AFTER: #1 by calibrated % (rerank in top 3)', [p for p in P if p['rank_c'] == 1], 'pc'))
    pl = [p for p in r1 if p['fav_raw'] >= .70]
    print(line('BEFORE: play list straight (#1, raw tip 70%+)', pl, 'p'))
    print(line('AFTER: same games, calibrated %', pl, 'pc'))
    print(line('BEFORE: play list top 3 (raw tip 70%+)', [p for p in P if p['fav_raw'] >= .70], 'p'))
    print(line('AFTER: same, calibrated %', [p for p in P if p['fav_raw'] >= .70], 'pc'))
    print(line('#1 pick, raw tip under 70%', [p for p in r1 if p['fav_raw'] < .70], 'p'))
    print(line('  calibrated', [p for p in r1 if p['fav_raw'] < .70], 'pc'))
    for x in (.55, .58, .60, .62, .65):
        s = [p for p in P if p['rank_c'] == 1 and p['fav_cal'] >= x]
        print(line(f'AFTER: #1 (calibrated), cal tip {round(100 * x)}%+', s, 'pc'))
    for x in (.55, .60):
        s = [p for p in P if p['rank_c'] == 1 and p['fav_cal'] >= x and p['on_fav']]
        print(line(f'AFTER: #1 on the tip favorite, cal tip {round(100 * x)}%+', s, 'pc'))
    for x in (.14, .16, .18):
        s = [p for p in P if p['rank_c'] == 1 and p['pc'] >= x]
        print(line(f'AFTER: #1 with calibrated chance {round(100 * x)}%+', s, 'pc'))
    print('\nBy calibrated tip bucket (#1 pick, calibrated %):')
    print('| Cal fav tip | Bets | Hit | Expected | Paper ROI at take-at |\n|---|---|---|---|---|')
    for lo, hi in ((.5, .55), (.55, .60), (.60, .65), (.65, 1.01)):
        print(line(f'{round(100 * lo)}-{round(100 * hi) if hi < 1 else ""}', [p for p in P if p['rank_c'] == 1 and lo <= p['fav_cal'] < hi], 'pc'))
    print(f'\nLast 14 days ({cut} to {last}):')
    print('| Rule | Bets | Hit | Expected | Paper ROI at take-at |\n|---|---|---|---|---|')
    r14 = [p for p in r1 if p['date'] >= cut]
    print(line('#1 all games, published', r14, 'p'))
    print(line('#1 all games, calibrated', r14, 'pc'))
    print(line('play list (raw 70%+) #1, published', [p for p in r14 if p['fav_raw'] >= .7], 'p'))
    print(line('  same, calibrated', [p for p in r14 if p['fav_raw'] >= .7], 'pc'))
    print(line('#2-#3, published', [p for p in P if p['rank'] > 1], 'p'))
    print(line('#2-#3, calibrated', [p for p in P if p['rank'] > 1], 'pc'))
    print('\nUnmatched player names (left at published %):', sorted({p['player'] for p in P if p['tm'] == '?'}))


if __name__ == '__main__':
    main()
