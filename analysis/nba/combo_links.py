"""FB combo links + the combo test log (Tim 12/24: Main vs Tip 60%+ vs Lower-tip, tracked separately).

  python3 analysis/nba/combo_links.py links DATE [--out OUT] [--dry-run]   # --dry-run: print only, write nothing. After make_combo_chart.py (STEP 1 and STEP 2)
      reads out/combos_<OUT>.json (sections main / tip60 / lowtip), prices each leg on the FanDuel first basket board
      (Unabated feed), builds ONE Gambly parlay link per combo (unabated.parlay_link, tagged ?utm_campaign=timwilliams),
      writes out/combo_links_<DATE>.json and replaces that date's ungraded rows in out/combo_test_log.csv.
      Prints the play-list lines per group. Every link is shown, TAKE or SHORT (Tim 12/23).
  python3 analysis/nba/combo_links.py placed DATE --group main [--legs "A + B" ...]   # no --legs = every combo in the group
  python3 analysis/nba/combo_links.py grade DATE [--void "Name" ...]   # from analysis/first_events/log.csv (first points incl FT)
  python3 analysis/nba/combo_links.py report                           # hit vs expected, paper ROI at FD product, by group/size
  python3 analysis/nba/combo_links.py backfill DATE --tips "SA=74,LAC=64,..."   # one-off from older files (12/23)

Groups: main (default build, unchanged), tip60 (legs only from 60%+ calibrated tip favorites), lowtip (legs only from
tip favorites under 60%), tip65mix (12/26: one leg from the top 2 of a 65%+ tip favorite + a different game's #1 at
16%+), tip65pair (12/26: top 2 of two different 65%+ tip favorites), tipteam / top2all (12/25 tip-team rule tracking,
written by the play-list run), mixed (history only: an older combo with legs from both). $0.10 each.
fd_product = product of FanDuel straight leg prices (FanDuel's own parlay price can differ); vs_take compares it with take-at.
Paper P&L: $0.10 on every combo with a full FD price. Real P&L: placed rows only. A void leg drops out (FanDuel rule).
"""
import argparse, csv, json, math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')
LOG = os.path.join(OUT, 'combo_test_log.csv')
FE = os.path.join(HERE, '..', 'first_events', 'log.csv')
COLS = ['date', 'group', 'size', 'legs', 'games', 'teams', 'leg_p', 'leg_tip', 'combined_p', 'fair', 'take',
        'fd_legs', 'fd_product', 'vs_take', 'link', 'status', 'stake', 'placed', 'result', 'leg_results',
        'pnl_paper', 'pnl_real', 'note']
GROUPS = ['main', 'tip60', 'lowtip', 'tip65mix', 'tip65pair', 'tipteam', 'top2all', 'set_fav', 'set_best', 'mixed']   # set_*: fb_sets.py (12/27)
BUILT = {'main', 'tip60', 'lowtip', 'tip65mix', 'tip65pair'}   # groups `links` builds from combos_<OUT>.json
STAKE = 0.10


def am(p):
    return f"-{round(p / (1 - p) * 100)}" if p >= 0.5 else f"+{round((1 / p - 1) * 100)}"


def take_at(p):
    dec = (1 / p) * 1.2
    return f"+{round((dec - 1) * 100)}" if dec >= 2 else f"-{round(100 / (dec - 1))}"


def dec(a):
    a = float(str(a).replace('+', ''))
    return 1 + a / 100 if a > 0 else 1 + 100 / -a


def amer_from_dec(d):
    return f"+{round((d - 1) * 100)}" if d >= 2 else f"-{round(100 / (d - 1))}"


def read_log():
    return list(csv.DictReader(open(LOG))) if os.path.exists(LOG) else []


def write_log(rows):
    rows.sort(key=lambda r: (r['date'], GROUPS.index(r['group']) if r['group'] in GROUPS else 99, int(r['size'] or 0)))
    w = csv.DictWriter(open(LOG, 'w', newline=''), fieldnames=COLS)
    w.writeheader()
    w.writerows([{k: r.get(k, '') for k in COLS} for r in rows])


def upsert(date, new_rows, groups):
    keep = [r for r in read_log() if not (r['date'] == date and r['group'] in groups and not r['result'])]
    have = {(r['date'], r['group'], r['legs']) for r in keep}
    keep += [r for r in new_rows if (r['date'], r['group'], r['legs']) not in have]
    write_log(keep)


def row(date, group, legs, games, teams, ps, tips, fd_legs, link, status, placed='', note=''):
    p = math.prod(ps)
    ok = fd_legs and all(fd_legs)
    fdp = amer_from_dec(math.prod(dec(x) for x in fd_legs)) if ok else ''
    vs = ('TAKE' if dec(fdp) >= dec(take_at(p)) else 'SHORT') if ok else ''
    return dict(date=date, group=group, size=len(legs), legs=' + '.join(legs), games=' / '.join(games),
                teams=' / '.join(teams), leg_p=' / '.join(f'{x:.4f}' for x in ps),
                leg_tip=' / '.join(str(t) for t in tips), combined_p=f'{p:.6f}', fair=am(p), take=take_at(p),
                fd_legs=' / '.join(x or 'n/a' for x in (fd_legs or [])), fd_product=fdp, vs_take=vs, link=link,
                status=status, stake=f'{STAKE:.2f}', placed=placed, note=note)


# ---------------------------------------------------------------- links
def cmd_links(a):
    sys.path.insert(0, os.path.join(HERE, '..', 'odds'))
    import log_prices as LP, unabated as U
    out = a.out or a.date
    dump = json.load(open(os.path.join(OUT, f'combos_{out}.json')))
    combos = [r for name, rs in dump.items() for r in rs if r.get('group') in BUILT]
    b = LP.Board('nba', ['fb'])
    res, rows = [], []
    for c in combos:
        ids, prices, miss = [], [], []
        for L in c['legs']:
            ls = [l for l in b.select('fb', a.date, L['label'], None, 0, L['game']) if l['book'] == b.fd]
            if not ls:
                miss.append(L['label']); prices.append(''); continue
            l = max(ls, key=lambda x: U.to_dec(x['price']))
            ids.append(l['line_id']); prices.append(U.fmt(l['price']))
        if miss:
            link, status = '', 'missing legs: ' + ', '.join(miss)
        else:
            link, status = U.parlay_link(ids, [None] * len(ids))
            if status != 'full_support':
                status = status or 'no status'
        r = row(a.date, c['group'], [L['label'] for L in c['legs']], [L['game'] for L in c['legs']],
                [L.get('tm') or '' for L in c['legs']], [L['p'] for L in c['legs']], [L.get('tip') or '' for L in c['legs']],
                prices, link, status)
        rows.append(r)
        res.append(dict(group=c['group'], section=c['section'], legs=[L['label'] for L in c['legs']],
                        games=[L['game'] for L in c['legs']], p=c['p'], fair=r['fair'], take=r['take'],
                        fd_legs=prices, fd_product=r['fd_product'], vs_take=r['vs_take'], link=link, status=status))
    if a.dry_run:
        print('DRY RUN: nothing written')
    else:
        json.dump(res, open(os.path.join(OUT, f'combo_links_{a.date}.json'), 'w'), indent=1)
        upsert(a.date, rows, BUILT)
    for g in ('tip65mix', 'tip65pair'):
        if not any(r['group'] == g for r in rows):
            print(f"\n### TEST {g}: no combos tonight" + (' (no 65%+ tip game)' if g == 'tip65mix' else ' (needs 2+ games at 65%+)'))
    print_lines(rows)


def print_lines(rows):
    titles = {'main': 'Main FB combos (default build)', 'tip60': 'TEST Tip 60%+ combos (legs from 60%+ tip favorites only)',
              'lowtip': 'TEST Lower-tip combos (legs from tip favorites under 60% only)',
              'tip65mix': 'TEST Tip 65 mix (one 65%+ tip-team leg + another game #1 at 16%+)',
              'tip65pair': 'TEST Tip 65 pair (top 2 of two 65%+ tip teams)',
              'tipteam': 'Tip-team rule tracking', 'top2all': 'Top 2 overall tracking', 'mixed': 'Mixed (history only)'}
    for g in GROUPS:
        rs = [r for r in rows if r['group'] == g]
        if not rs:
            continue
        print(f"\n### {titles[g]} ($0.10 each)")
        for r in rs:
            legs = ' + '.join(f"{n} {t}".strip() for n, t in zip(r['legs'].split(' + '), r['teams'].split(' / ')))
            tail = r['link'] if r['link'] else r['status']
            print(f"- {r['size']}-leg {legs} | {float(r['combined_p'])*100:.2f}% | fair {r['fair']} | take {r['take']} | "
                  f"FD {r['fd_legs']} -> {r['fd_product'] or 'n/a'} {r['vs_take'] or ''} | {tail}")


# ---------------------------------------------------------------- placed / grade / report
def cmd_placed(a):
    rows = read_log()
    want = set(a.legs or [])
    n = 0
    for r in rows:
        if r['date'] == a.date and r['group'] == a.group and (not want or r['legs'] in want):
            r['placed'] = 'Yes'; n += 1
    write_log(rows)
    print(f'{n} rows marked placed')


def first_scorers(date):
    fs = {}
    for r in csv.DictReader(open(FE)):
        if r['date'] == date and r['sport'] == 'NBA':
            fs[r['game'].replace(' ', '')] = re.sub(r'\s*\(.*\)$', '', r['first_points_any'] or r['first_score']).strip()
    return fs


def norm(n):
    return re.sub(r'[^a-z]', '', n.lower().replace(' jr.', '').replace(' jr', '').replace(' iii', '').replace(' ii', ''))


def cmd_grade(a):
    fs = first_scorers(a.date)
    voids = {norm(v) for v in (a.void or [])}
    rows = read_log()
    for r in rows:
        if r['date'] != a.date:
            continue
        legs, games = r['legs'].split(' + '), r['games'].split(' / ')
        fd = r['fd_legs'].split(' / ') if r['fd_legs'] else [''] * len(legs)
        lr, d, full = [], 1.0, True
        for leg, g, price in zip(legs, games, fd):
            if norm(leg) in voids:
                lr.append('V'); continue
            if g not in fs:
                lr.append('?'); continue
            lr.append('W' if norm(fs[g]) == norm(leg) else 'L')
            if price in ('', 'n/a'):
                full = False
            else:
                d *= dec(price)
        if '?' in lr:
            print('no first scorer for', r['games']); continue
        r['leg_results'] = ' / '.join(lr)
        live = [x for x in lr if x != 'V']
        r['result'] = 'Void' if not live else ('W' if all(x == 'W' for x in live) else 'L')
        if r['result'] == 'Void':
            pnl = 0.0
        elif r['result'] == 'W':
            pnl = STAKE * (d - 1) if full else None
        else:
            pnl = -STAKE
        r['pnl_paper'] = f'{pnl:.2f}' if full and pnl is not None else ''
        r['pnl_real'] = f'{pnl:.2f}' if r['placed'] == 'Yes' and pnl is not None else ''
    write_log(rows)
    cmd_report(a, only=a.date)


def cmd_report(a, only=None):
    rows = [r for r in read_log() if r['result'] and (only is None or r['date'] == only)]
    nights = len({r['date'] for r in rows})
    print(f"Combo test log{' ' + only if only else ''}: {len(rows)} graded combos, {nights} night(s)")
    print(f"{'group':9} {'size':>4} {'n':>4} {'hits':>4} {'exp':>6} {'paper n':>7} {'paper $':>8} {'ROI':>7} {'placed':>6} {'real $':>7}")
    for g in GROUPS:
        for s in ('2', '3', '4', 'all'):
            rs = [r for r in rows if r['group'] == g and (s == 'all' or r['size'] == s) and r['result'] != 'Void']
            if not rs:
                continue
            hits = sum(r['result'] == 'W' for r in rs)
            exp = sum(float(r['combined_p']) for r in rs)
            pp = [float(r['pnl_paper']) for r in rs if r['pnl_paper'] != '']
            pr = [float(r['pnl_real']) for r in rs if r['pnl_real'] != '']
            roi = f"{sum(pp) / (STAKE * len(pp)) * 100:+.0f}%" if pp else ''
            print(f"{g:9} {s:>4} {len(rs):>4} {hits:>4} {exp:>6.2f} {len(pp):>7} {sum(pp):>8.2f} {roi:>7} {len(pr):>6} {sum(pr):>7.2f}")


# ---------------------------------------------------------------- backfill (older files)
def cmd_backfill(a):
    tips = {k: int(v) for k, v in (x.split('=') for x in a.tips.split(','))}
    rows = []
    main = json.load(open(os.path.join(OUT, f'combo_links_{a.date}.json')))
    pm = {tuple(L['label'] for L in c['legs']): c['p'] for c in json.load(open(os.path.join(OUT, f'combos_{a.date}.json')))[f'combos_fb_{a.date}']}
    cand = {r['player']: r for r in json.load(open(os.path.join(OUT, 'fb_candidates.json')))}
    for c in main:
        ps = [cand[n]['p_v2'] if n in cand else c['p'] ** (1 / len(c['legs'])) for n in c['legs']]
        scale = (c['p'] / math.prod(ps)) ** (1 / len(ps))   # keep the published combined % exactly
        ps = [x * scale for x in ps]
        teams = [cand[n]['tm'] if n in cand else '' for n in c['legs']]
        placed = 'Yes' if c.get('status') == 'full_support' else ''
        rows.append(row(a.date, 'main', c['legs'], c['games'], teams, ps, [tips.get(t, '') for t in teams],
                        [x if x != 'n/a' else '' for x in c.get('fd_legs', [])] if c.get('status') == 'full_support' else
                        [x if x != 'n/a' else '' for x in c.get('fd_legs', [])],
                        c.get('link', ''), c.get('status', ''), placed, note='backfill from play list'))
    tf = json.load(open(os.path.join(OUT, f'tipfav_combos_{a.date}.json')))
    placed_tf = set(a.placed_tipfav or [])
    for c in tf:
        names, teams, prices = [], [], []
        for leg in c['legs']:
            m = re.match(r'(.+?)\s+([A-Z]{2,4})\s+([+-]\d+)$', leg)
            names.append(m.group(1)); teams.append(m.group(2)); prices.append(m.group(3))
        ts = [tips[t] for t in teams]
        g = 'tip60' if all(t >= 60 for t in ts) else 'lowtip' if all(t < 60 for t in ts) else 'mixed'
        ps = [cand[n]['p_v2'] if n in cand else c['p'] ** (1 / len(names)) for n in names]
        scale = (c['p'] / math.prod(ps)) ** (1 / len(ps))
        ps = [x * scale for x in ps]
        key = ' + '.join(names)
        rows.append(row(a.date, g, names, c['games'], teams, ps, ts, prices, c.get('link', ''), c.get('status', ''),
                        'Yes' if key in placed_tf else '', note='backfill from tip-favored list (built ad hoc 12/23)'))
    upsert(a.date, rows, {'main', 'tip60', 'lowtip', 'mixed'})
    print_lines(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['links', 'placed', 'grade', 'report', 'backfill'])
    ap.add_argument('date', nargs='?')
    ap.add_argument('--out')
    ap.add_argument('--group', default='main')
    ap.add_argument('--legs', action='append')
    ap.add_argument('--void', action='append')
    ap.add_argument('--tips')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--placed-tipfav', action='append')
    a = ap.parse_args()
    {'links': cmd_links, 'placed': cmd_placed, 'grade': cmd_grade, 'report': cmd_report, 'backfill': cmd_backfill}[a.cmd](a)


if __name__ == '__main__':
    main()
