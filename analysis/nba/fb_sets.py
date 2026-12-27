"""Two FB parlay sets, every 3-leg and 4-leg variation (Tim 12/27).
SET fav  = top 2 of the tip-favored team per game (our model).
SET best = top 2 per game by our model, either team.
One leg per game. Live FanDuel first basket prices (fresh pull), one Gambly parlay link per combo.
A leg with no FD line: combo marked "no FD line" and a version with that team's next man is added.

  python3 analysis/nba/fb_sets.py --date 2026-12-27 [--log]
Games / legs are set in GAMES below for the night (edit per night)."""
import argparse, itertools, json, math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'odds'))
import combo_links as CL
import unabated as U

_odds = U.odds
U.odds = lambda *a, **k: _odds(*a, **dict(k, fresh=True))   # live prices, no cache
import log_prices as LP

# game -> (tip team, tip %, set fav legs, set best legs). v2 12/27 STEP 2: official/expected fives (Ingram, Garland OUT).
GAMES = {
    'MIN@GS':  ('MIN', 65.6, ['LaMelo Ball', 'Jonathan Kuminga'], ['LaMelo Ball', 'Jonathan Kuminga']),
    'PHI@LAC': ('LAC', 65.6, ['Yanic Konan Niederhauser', 'Baba Miller'], ['Jaylen Brown', 'Yanic Konan Niederhauser']),
    'CHA@MIA': ('MIA', 62.7, ['Bam Adebayo', 'Giannis Antetokounmpo'], ['Bam Adebayo', 'Giannis Antetokounmpo']),
    'MEM@LAL': ('LAL', 60.9, ['Austin Reaves', 'Walker Kessler'], ['Austin Reaves', 'Zach Edey']),
}
# swap game for PHI@LAC if its board is closed: next best tip favorite with open lines
ALT = ('PHI@LAC', 'POR@DET', ('POR', 57.4, ['Donovan Clingan', 'Deni Avdija'], ['Donovan Clingan', 'Paul Reed']))
SHORT = {'LaMelo Ball': 'LaMelo', 'Jonathan Kuminga': 'Kuminga', 'Yanic Konan Niederhauser': 'Niederhauser',
         'Baba Miller': 'B.Miller', 'Jaylen Brown': 'J.Brown', 'Bam Adebayo': 'Bam', 'Giannis Antetokounmpo': 'Giannis',
         'Austin Reaves': 'Reaves', 'Walker Kessler': 'Kessler', 'Zach Edey': 'Edey', 'Donovan Clingan': 'Clingan',
         'Deni Avdija': 'Avdija', 'Paul Reed': 'Reed'}
TOK = {'GS': 'GSW', 'SA': 'SAS', 'NY': 'NYK', 'WSH': 'WAS', 'UTAH': 'UTA', 'NO': 'NOP'}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--date', required=True)
    ap.add_argument('--log', action='store_true')
    a = ap.parse_args()
    cand = {(c['player']): c for c in json.load(open(os.path.join(CL.OUT, 'fb_candidates.json')))}
    b = LP.Board('nba', ['fb'])
    raw = U.odds('nba', 'props', [158])
    susp = []
    for x in U.iter_lines(raw, phases=('pregame',), include_unavailable=True):
        if x['book'] == b.fd and x['bet_type'] == 158 and x['period'] == 1 and x['line_status'] == 2:
            x['key'] = U.name_key(b.pname.get(x['person_id'], ''))
            x['words'] = set(re.findall(r'[A-Z]+', (x.get('event') or '').upper()))
            susp.append(x)
    price = {}   # (name, game) -> (line_id or None, price, state OPEN / SUSPENDED / NO LINE)

    def leg(name, game, tip):
        if (name, game) not in price:
            toks = [TOK.get(t, t) for t in game.split('@')]
            ls = [l for l in b.select('fb', a.date, name, None, 0, game) if l['book'] == b.fd
                  and all(t in set(re.findall(r'[A-Z]+', (l.get('event') or '').upper())) for t in toks)]
            if ls:
                l = max(ls, key=lambda x: U.to_dec(x['price']))
                price[(name, game)] = (l['line_id'], U.fmt(l['price']), 'OPEN')
            else:
                sus = [x for x in susp if x['key'] == U.name_key(name) and all(t in x['words'] for t in toks)]
                price[(name, game)] = (None, U.fmt(sus[0]['price']) if sus and sus[0]['price'] is not None else '',
                                       'SUSPENDED' if sus else 'NO LINE')
        c = cand[name]
        i, fd, st = price[(name, game)]
        return dict(name=name, game=game, tm=c['tm'], p=c['p_v2'], id=i, fd=fd, state=st, tip=tip)

    def build(games, key, idx, need=None):
        kept, dropped = [], 0
        for size in (3, 4):
            for gs in itertools.combinations(games, size):
                if need and need not in gs:
                    continue
                for pick in itertools.product(*[games[g][idx] for g in gs]):
                    ls = [leg(n, g, games[g][1]) for n, g in zip(pick, gs)]
                    if any(L['state'] != 'OPEN' for L in ls):
                        dropped += 1
                        continue
                    link, status = U.parlay_link([L['id'] for L in ls], [None] * len(ls))
                    r = CL.row(a.date, key, [L['name'] for L in ls], [L['game'] for L in ls], [L['tm'] for L in ls],
                               [L['p'] for L in ls], [L['tip'] for L in ls], [L['fd'] for L in ls], link, status)
                    if status != 'full_support':
                        dropped += 1
                        continue
                    kept.append(dict(r, size=size))
        return kept, dropped

    out = {'updated': b.updated, 'sets': {}, 'dropped': {}}
    for key, idx in (('set_fav', 2), ('set_best', 3)):
        out['sets'][key], out['dropped'][key] = build(GAMES, key, idx)
    lac_closed = any(price.get((n, 'PHI@LAC'), (0, 0, 'NO LINE'))[2] != 'OPEN'
                     for n in set(GAMES['PHI@LAC'][2] + GAMES['PHI@LAC'][3]))
    alt_games = {g: v for g, v in GAMES.items() if g != ALT[0]}
    alt_games[ALT[1]] = ALT[2]
    for key, idx in (('set_fav_alt', 2), ('set_best_alt', 3)):
        out['sets'][key], out['dropped'][key] = build(alt_games, key, idx, need=ALT[1])
    out['lac_closed'] = lac_closed
    json.dump(out, open(os.path.join(CL.OUT, f'fb_sets_{a.date}.json'), 'w'), indent=1)
    write_md(a.date, out, price, alt_games)
    if a.log:
        rows = [r for k in out['sets'] for r in out['sets'][k]]
        CL.upsert(a.date, rows, {'set_fav', 'set_best', 'set_fav_alt', 'set_best_alt'})
    print('board updated', b.updated, 'LAC closed' if lac_closed else 'LAC open')
    for (n, g), (i, p, st) in sorted(price.items(), key=lambda x: x[0][1]):
        print(f'  {g} {n}: {p or "-"} {st}')
    for k, v in out['sets'].items():
        print(k, 'kept', len(v), '(3-leg', sum(r['size'] == 3 for r in v), '4-leg', sum(r['size'] == 4 for r in v),
              ') TAKE', sum(r['vs_take'] == 'TAKE' for r in v), 'dropped', out['dropped'][k])


def sh(legs):
    return ' + '.join(SHORT.get(n, n) for n in legs.split(' + '))


def line(r):
    p = float(r['combined_p'])
    return (f"{sh(r['legs'])} | {p * 100:.2f}% | fair {r['fair']} | take {r['take']} | FD {r['fd_legs']} -> "
            f"{r['fd_product']} | {r['vs_take']} | {r['link']}")


def write_md(date, out, price, alt_games):
    n = sum(len(v) for v in out['sets'].values())
    L = [f"# NBA {date} FB parlays v2 (official/expected fives, live FD board): open legs only, $0.10 each", '',
         f"FanDuel board updated {out['updated']}. Every combo below has ALL legs open on FanDuel and a full_support "
         "Gambly parlay link. Combos with any suspended / missing leg were dropped.",
         'Hit % = product of our legs (different games). Fair = 1/hit. Take = fair x1.2. FD = product of FanDuel '
         'straight prices (the app parlay price can differ).',
         'Changes since v1: LAC Ingram and Garland OUT (LAC tip team top 2 now Niederhauser / Baba Miller (Miller '
         'day-to-day); PHI LeBron and Embiid OUT, Jaylen Brown is the PHI@LAC #1). MIN Kuminga day-to-day.', '',
         'Leg status: ' + '; '.join(f"{SHORT.get(n, n)} ({g}) {p or '-'} {st}" for (n, g), (i, p, st)
                                    in sorted(price.items(), key=lambda x: x[0][1])), '',
         f"Total: {n} combos = ${n * 0.10:.2f} at $0.10.", '']
    titles = {'set_fav': 'SET 1: top 2 of the tip-favored team', 'set_best': 'SET 2: top 2 best by our model',
              'set_fav_alt': 'SET 1 ALT: POR@DET (POR 57.4% tip) in place of PHI@LAC (only combos with POR@DET)',
              'set_best_alt': 'SET 2 ALT: POR@DET in place of PHI@LAC (only combos with POR@DET)'}
    if not out['lac_closed']:
        L += ['PHI@LAC legs are open, so the ALT sets are backups only (use if the LAC board closes).', '']
    for key, rs in out['sets'].items():
        L += [f"## {titles[key]}", '']
        for size in (3, 4):
            s = sorted([r for r in rs if r['size'] == size], key=lambda r: -float(r['combined_p']))
            L += [f"### {size}-leg ({len(s)} open; TAKE {sum(r['vs_take'] == 'TAKE' for r in s)})"]
            L += ['- ' + line(r) for r in s] + ['']
        L += [f"Dropped (a leg closed or link not full): {out['dropped'][key]}", '']
    open(os.path.join(CL.OUT, f'fb_sets_3and4leg_{date}.md'), 'w').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
