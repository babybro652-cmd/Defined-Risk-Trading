"""Tip % calibration (Tim approved 12/13/26). Fits how far our jumper-vs-jumper tip % should be pulled toward 50%.

Calibration: logit(p_cal) = b x logit(p_model), one slope b (b < 1 pulls toward 50%, symmetric for home and away).

Two samples:
  live  the tip % we actually published: the last committed out/shortlist.md for each slate date ("## Tip-off" lines,
        git history), joined to the real tip winner in data/games_2026-27.json. Includes projected-jumper errors,
        which is what the play list sees.
  wf    walk-forward with the ACTUAL jumpers, build_nba_tab.jump_rate formula (cur season x W + last season, 3 of 6
        pseudo tips), no lookahead, seasons 2024-25 to 2026-27. Shows whether the rate model itself is overconfident.

Checks: leave-one-date-out (b refit without the date's games, scored on them), and a time holdout (fit before the
last 14 days, score the last 14 days). Prints bucket tables (model % vs actual) before and after.

Usage: python3 analysis/nba/tip_calib.py [--since 2026-11-04] [--json out/tip_calib.json]
"""
import json, math, os, re, subprocess, sys, collections, datetime as dt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SL = 'analysis/nba/out/shortlist.md'
TIP_RE = re.compile(r'^- (\S+) @ (\S+) .*?: (.+?) vs (.+?); away wins tip (\d+)%, away scores first (\d+)%')


def lg(p):
    p = min(max(p, 1e-4), 1 - 1e-4)
    return math.log(p / (1 - p))


def sig(x):
    return 1 / (1 + math.exp(-x))


def cal(p, b):
    return sig(b * lg(p))


def ll(rows, b):
    return -sum(math.log(cal(p, b) if y else 1 - cal(p, b)) for p, y, *_ in rows) / len(rows)


def fit_b(rows):
    lo, hi = 0.05, 1.5   # log loss is convex in b; golden-section search
    for _ in range(80):
        m1, m2 = lo + (hi - lo) * .382, lo + (hi - lo) * .618
        if ll(rows, m1) < ll(rows, m2):
            hi = m2
        else:
            lo = m1
    return (lo + hi) / 2


def live_rows(since):
    """[(p_away_tip, away_won, date, game, jumpers_published, jumpers_actual, p_away_first, game_record)] from the shortlist git history."""
    G = json.load(open(os.path.join(HERE, 'data', 'games_2026-27.json')))
    R = json.load(open(os.path.join(HERE, 'data', 'rosters.json'))) if os.path.exists(os.path.join(HERE, 'data', 'rosters.json')) else {}
    res = {(g['date'], g['away'], g['home']): g for g in G.values() if g.get('tip') and g['tip'].get('w')}
    by_teams = collections.defaultdict(list)
    for (d, a, h), g in res.items():
        by_teams[(a, h)].append(d)
    shas = subprocess.run(['git', '-C', ROOT, 'log', '--format=%H', '--', SL], capture_output=True, text=True).stdout.split()
    seen, out = set(), []
    for sha in shas:   # newest first: the last published version of each slate wins
        txt = subprocess.run(['git', '-C', ROOT, 'show', f'{sha}:{SL}'], capture_output=True, text=True).stdout
        m = re.search(r'# NBA shortlist (\d{4}-\d{2}-\d{2})', txt)
        if not m or m.group(1) in seen or m.group(1) < since:
            continue
        d = m.group(1)
        seen.add(d)
        part = txt.split('## Tip-off', 1)[-1] if '## Tip-off' in txt else ''
        for line in part.splitlines():
            t = TIP_RE.match(line.strip())
            if not t:
                continue
            a, h, ja, jh, pa = t.group(1), t.group(2), t.group(3), t.group(4), int(t.group(5)) / 100
            raw = re.search(r'raw tip (\d+)%', line)   # since 12/13 the printed tip is calibrated; refit on the raw one
            if raw:
                pa = int(raw.group(1)) / 100
            # ESPN game date can be the UTC date for late games: allow the next day
            g = res.get((d, a, h)) or res.get(((dt.date.fromisoformat(d) + dt.timedelta(1)).isoformat(), a, h))
            if not g:
                continue
            act = ' vs '.join(g.get('nm', {}).get(pid, pid) for pid, _ in g['tip']['j'])
            out.append((pa, g['tip']['w'] == a, d, f'{a} @ {h}', f'{ja} vs {jh}', act, int(t.group(6)) / 100, g))
    return sorted(out, key=lambda r: r[2])


def wf_rows(seasons=('2024-25', '2025-26', '2026-27'), W=3):
    """Walk-forward with the actual jumpers: rate = (W x cur wins + last wins + 3) / (W x cur tips + last tips + 6)."""
    out = []
    prev = None
    for s in seasons:
        G = json.load(open(os.path.join(HERE, 'data', f'games_{s}.json')))
        games = sorted((g for g in G.values() if g.get('type') == 2 and g.get('tip') and g['tip'].get('w')
                        and len(g['tip'].get('j', [])) == 2), key=lambda g: (g['date'], g['id']))
        cur = collections.defaultdict(lambda: [0, 0])
        by_date = collections.defaultdict(list)
        for g in games:
            by_date[g['date']].append(g)
        for d in sorted(by_date):
            for g in by_date[d]:
                r = {}
                for pid, tm in g['tip']['j']:
                    c, l = cur[pid], (prev or {}).get(pid, [0, 0])
                    r[tm] = (W * c[1] + l[1] + 3) / (W * c[0] + l[0] + 6)
                ra, rh = r.get(g['away'], .5), r.get(g['home'], .5)
                pa = ra * (1 - rh) / (ra * (1 - rh) + rh * (1 - ra))
                out.append((pa, g['tip']['w'] == g['away'], d, s))
            for g in by_date[d]:   # update after the whole date (no same-day lookahead)
                for pid, tm in g['tip']['j']:
                    cur[pid][0] += 1; cur[pid][1] += g['tip']['w'] == tm
        prev = dict(cur)
    return out


def buckets(rows, b=None, edges=(50, 55, 60, 65, 70, 75, 80, 101)):
    """Favorite-side table. b=None: raw model %; else calibrated."""
    T = collections.OrderedDict(((lo, hi), [0, 0, 0.0]) for lo, hi in zip(edges, edges[1:]))
    for p, y, *_ in rows:
        q = p if b is None else cal(p, b)
        fav, won = (q, y) if q >= .5 else (1 - q, not y)
        for (lo, hi), v in T.items():
            if lo <= 100 * fav < hi:
                v[0] += 1; v[1] += won; v[2] += fav
    return [(lo, hi, n, w, e) for (lo, hi), (n, w, e) in T.items() if n]


def show(title, rows, b=None):
    print(f'\n{title}')
    print('| Bucket (fav tip %) | Games | Model says | Won tip |')
    print('|---|---|---|---|')
    for lo, hi, n, w, e in buckets(rows, b):
        hi_s = '+' if hi > 100 else f'-{hi}'
        print(f'| {lo}{hi_s} | {n} | {100 * e / n:.0f}% | {w} ({100 * w / n:.0f}%) |')


def lodo(rows, key=2):
    """Leave-one-date-out: (log loss raw, log loss calibrated, mean b)."""
    dates = sorted({r[key] for r in rows})
    tot_raw = tot_cal = 0.0
    bs = []
    for d in dates:
        tr = [r for r in rows if r[key] != d]
        te = [r for r in rows if r[key] == d]
        b = fit_b(tr)
        bs.append(b)
        tot_raw += ll(te, 1.0) * len(te); tot_cal += ll(te, b) * len(te)
    return tot_raw / len(rows), tot_cal / len(rows), sum(bs) / len(bs), min(bs), max(bs)


def main():
    a = sys.argv[1:]
    since = a[a.index('--since') + 1] if '--since' in a else '2026-11-04'
    live = live_rows(since)
    wf = wf_rows()
    last = max(r[2] for r in live)
    cut = (dt.date.fromisoformat(last) - dt.timedelta(13)).isoformat()
    print(f'live sample: {len(live)} games {live[0][2]} to {last}; walk-forward (actual jumpers): {len(wf)} games')
    b_live, b_wf = fit_b(live), fit_b(wf)
    b_wf26 = fit_b([r for r in wf if r[3] == '2026-27'])
    print(f'b live = {b_live:.3f}   b walk-forward all = {b_wf:.3f}   b walk-forward 2026-27 = {b_wf26:.3f}')
    r0, r1, bm, bl, bh = lodo(live)
    print(f'live leave-one-date-out log loss: raw {r0:.4f}  calibrated {r1:.4f}  (coin flip .6931); b range {bl:.2f}-{bh:.2f}')
    tr, te = [r for r in live if r[2] < cut], [r for r in live if r[2] >= cut]
    bt = fit_b(tr)
    print(f'time holdout: fit {len(tr)} games before {cut} (b {bt:.3f}), test {len(te)} games {cut} to {last}: '
          f'raw {ll(te, 1):.4f}  calibrated {ll(te, bt):.4f}')
    wr0, wr1, *_ = lodo(wf, key=3)
    print(f'walk-forward leave-one-season-out: raw {wr0:.4f}  calibrated {wr1:.4f}')
    wrong = [r for r in live if set(r[4].split(' vs ')) != set(r[5].split(' vs '))]
    print(f'published jumper pair differed from the actual pair in {len(wrong)} of {len(live)} games')
    for p in (.6, .7, .8, .9):
        print(f'  {round(100 * p)}% -> live b {100 * cal(p, b_live):.1f}%   wf b {100 * cal(p, b_wf):.1f}%')
    show(f'Live since {since}, raw', live)
    show(f'Live since {since}, calibrated b={b_live:.2f} (in-sample)', live, b_live)
    show(f'Last 14 days ({cut} to {last}), raw', te)
    show(f'Last 14 days, calibrated with b fit on earlier games only ({bt:.2f})', te, bt)
    show(f'Last 14 days, calibrated b={b_live:.2f}', te, b_live)
    show('Walk-forward 2024-25 to 2026-27 (actual jumpers), raw', wf)
    show(f'Walk-forward, calibrated b={b_wf:.2f}', wf, b_wf)
    if '--json' in a:
        json.dump({'b_live': b_live, 'b_wf': b_wf, 'n_live': len(live), 'n_wf': len(wf), 'live': [r[:7] for r in live]},
                  open(a[a.index('--json') + 1], 'w'), indent=0)


if __name__ == '__main__':
    main()
