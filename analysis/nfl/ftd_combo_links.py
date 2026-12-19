"""One Gambly parlay link per first TD / 2+ TD combo (bets.md 12/18 rule), with each leg's FanDuel price.

  python3 analysis/nfl/ftd_combo_links.py --week 15
Reads out/ftd_combos_wk<N>.csv and out/first_td_wk<N>.json (kickoff dates); writes out/ftd_combo_links_wk<N>.csv.
fd_parlay_est = product of the FD leg prices (different games); FanDuel's own parlay price can differ. vs_take compares it with take-at.
"""
import argparse, csv, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'odds'))
import log_prices as LP, unabated as U
ap = argparse.ArgumentParser(); ap.add_argument('--week', type=int, required=True); a = ap.parse_args()
js = json.load(open(os.path.join(HERE, 'out', f'first_td_wk{a.week}.json')))
gl = js if isinstance(js, list) else js.get('games', js)
gl = gl if isinstance(gl, list) else list(gl.values())
DATES = {x['game'].replace(' ', ''): re.search(r'\d{4}-\d\d-\d\d', x['kickoff']).group(0) for x in gl if isinstance(x, dict) and 'game' in x}
b = LP.Board('nfl', ['ftd', 'atd'])
rows = list(csv.DictReader(open(os.path.join(HERE, 'out', f'ftd_combos_wk{a.week}.csv'))))
out = []
for r in rows:
    legs = [l.strip() for l in r['Combo'].split(' + ')]
    games = [g.strip() for g in r['Games'].split(' / ')]
    ids, pts, info, ok = [], [], [], True
    for leg, g in zip(legs, games):
        two = '2+ TDs' in leg
        name = re.sub(r'\s+2\+ TDs|\s+\(Q\)|\s+[A-Z]{2,3}$', '', leg).strip()
        name = re.sub(r'\s+[A-Z]{2,3}$', '', name)
        mkt, p = ('atd', 1.5) if two else ('ftd', None)
        d = DATES.get(g, DATES.get(g.replace('LAR', 'LA').replace('WSH', 'WAS'), ''))
        ls = [l for l in b.select(mkt, d, name, p, 0, g) if l['book'] == b.fd]
        if not ls:
            ok = False; info.append(f'{name}: no FD line'); continue
        l = max(ls, key=lambda x: U.to_dec(x['price']))
        ids.append(l['line_id']); pts.append(p if p else None); info.append(f"{name} {U.fmt(l['price'])}")
    dec = 1
    for s in info:
        m = re.search(r'([+-]\d+)$', s)
        if m: dec *= U.to_dec(int(m.group(1)))
    fdpar = U.american(1 / dec) if ok else ''
    link, status = U.parlay_link(ids, pts) if ok else ('', 'missing legs')
    take = r['Take at']
    verdict = ''
    if ok:
        verdict = 'TAKE' if dec >= U.to_dec(int(take.replace('+', ''))) else 'SHORT'
    out.append(dict(type=r['Type'], legs=r['Legs'], combo=r['Combo'], hit=r['Hit'], fair=r['Fair'], take=take,
                    fd_legs='; '.join(info), fd_parlay_est=fdpar, vs_take=verdict, status=status, link=link))
    print(r['Type'], r['Legs'], '|', r['Combo'], '|', r['Hit'], r['Fair'], take, '|', '; '.join(info), '| est', fdpar, verdict, '|', status, '|', link)
w = csv.DictWriter(open(os.path.join(HERE, 'out', f'ftd_combo_links_wk{a.week}.csv'), 'w', newline=''), fieldnames=list(out[0]))
w.writeheader(); w.writerows(out)
