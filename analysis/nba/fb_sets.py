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

# game -> (tip team, tip %, set fav legs, set best legs, {leg: next men in order; first one with an FD line is used})
GAMES = {
    'MIN@GS':  ('MIN', 65.6, ['LaMelo Ball', 'Jonathan Kuminga'], ['LaMelo Ball', 'Jonathan Kuminga'], {}),
    'PHI@LAC': ('LAC', 65.6, ['Brandon Ingram', 'Darius Garland'], ['Brandon Ingram', 'Darius Garland'],
                {'Darius Garland': ['Yanic Konan Niederhauser', 'Baba Miller', 'Aaron Gordon']}),
    'CHA@MIA': ('MIA', 62.7, ['Bam Adebayo', 'Giannis Antetokounmpo'], ['Bam Adebayo', 'Giannis Antetokounmpo'], {}),
    'MEM@LAL': ('LAL', 60.9, ['Austin Reaves', 'Walker Kessler'], ['Austin Reaves', 'Zach Edey'],
                {'Zach Edey': ['Cedric Coward']}),
}
SHORT = {'LaMelo Ball': 'LaMelo', 'Jonathan Kuminga': 'Kuminga', 'Brandon Ingram': 'Ingram', 'Darius Garland': 'Garland',
         'Yanic Konan Niederhauser': 'Niederhauser', 'Bam Adebayo': 'Bam', 'Giannis Antetokounmpo': 'Giannis',
         'Austin Reaves': 'Reaves', 'Walker Kessler': 'Kessler', 'Zach Edey': 'Edey', 'Cedric Coward': 'Coward', 'Baba Miller': 'Miller', 'Aaron Gordon': 'Gordon'}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--date', required=True)
    ap.add_argument('--log', action='store_true')
    a = ap.parse_args()
    cand = {(c['player']): c for c in json.load(open(os.path.join(CL.OUT, 'fb_candidates.json')))}
    b = LP.Board('nba', ['fb'])
    price, suspended = {}, set()
    raw = U.odds('nba', 'props', [158])
    susp = []
    for x in U.iter_lines(raw, phases=('pregame',), include_unavailable=True):
        if x['book'] == b.fd and x['bet_type'] == 158 and x['period'] == 1 and x['line_status'] == 2 and x['price'] is not None:
            x['key'] = U.name_key(b.pname.get(x['person_id'], ''))
            x['words'] = set(re.findall(r'[A-Z]+', (x.get('event') or '').upper()))
            susp.append(x)

    def leg(name, game):
        if (name, game) not in price:
            toks = [{'GS': 'GSW', 'SA': 'SAS', 'NY': 'NYK', 'WSH': 'WAS', 'UTAH': 'UTA', 'NO': 'NOP'}.get(t, t) for t in game.split('@')]   # strict: the line's event must name both teams (game_filter falls back loosely)
            ls = [l for l in b.select('fb', a.date, name, None, 0, game) if l['book'] == b.fd
                  and all(t in set(re.findall(r'[A-Z]+', (l.get('event') or '').upper())) for t in toks)]
            l = max(ls, key=lambda x: U.to_dec(x['price'])) if ls else None
            tag = ''
            if not l:   # suspended FD line (board paused on news): keep its id and last price, flag it
                sus = [x for x in susp if x['key'] == U.name_key(name) and all(t in x['words'] for t in toks)]
                l = sus[0] if sus else None
                tag = ' susp' if l else ''
            price[(name, game)] = (l['line_id'], U.fmt(l['price'])) if l else (None, '')
            if tag:
                suspended.add(name)
        c = cand[name]
        return dict(name=name, game=game, tm=c['tm'], p=c['p_v2'], id=price[(name, game)][0], fd=price[(name, game)][1])

    out = {'updated': b.updated, 'sets': {}}
    rows = []
    for key, idx in (('set_fav', 2), ('set_best', 3)):
        combos = []
        for size in (3, 4):
            for games in itertools.combinations(GAMES, size):
                for pick in itertools.product(*[GAMES[g][idx] for g in games]):
                    legs = [leg(n, g) for n, g in zip(pick, games)]
                    variants = [(legs, '')]
                    if any(not L['id'] for L in legs):
                        def sub(L):
                            for n in GAMES[L['game']][4].get(L['name'], []):
                                S = leg(n, L['game'])
                                if S['id']:
                                    return S
                            return L
                        alt = [sub(L) if not L['id'] else L for L in legs]
                        if alt != legs:
                            variants.append((alt, 'sub for ' + ', '.join(L['name'] for L in legs if not L['id'])))
                    for ls, note in variants:
                        miss = [L['name'] for L in ls if not L['id']]
                        if miss:
                            link, status = '', 'no FD line: ' + ', '.join(miss)
                        else:
                            link, status = U.parlay_link([L['id'] for L in ls], [None] * len(ls))
                        r = CL.row(a.date, key, [L['name'] for L in ls], [L['game'] for L in ls], [L['tm'] for L in ls],
                                   [L['p'] for L in ls], [GAMES[L['game']][1] for L in ls],
                                   [L['fd'] for L in ls], link, status, note=note)
                        if miss:
                            r['fd_product'], r['vs_take'] = '', ''
                        sus = [L['name'] for L in ls if L['name'] in suspended]
                        if sus and link:
                            r['status'] += '; FD line suspended now: ' + ', '.join(sus)
                        combos.append(dict(r, size=size, orig=' + '.join(L['name'] for L in legs)))
        out['sets'][key] = combos
        rows += combos
    json.dump(out, open(os.path.join(CL.OUT, f'fb_sets_{a.date}.json'), 'w'), indent=1)
    write_md(a.date, out, price, suspended)
    if a.log:
        CL.upsert(a.date, [r for r in rows if r['link']], {'set_fav', 'set_best'})
    print('board updated', b.updated)
    for (n, g), (i, p) in sorted(price.items()):
        print(f'  {g} {n}: {p or "no FD line"}')


def sh(legs):
    return ' + '.join(SHORT.get(n, n) for n in legs.split(' + '))


def line(r):
    p = float(r['combined_p'])
    head = f"{sh(r['legs'])} | {p * 100:.2f}% | fair {r['fair']} | take {r['take']} | FD {r['fd_legs']}"
    if not r['link']:
        return head + f" | {r['status']}"
    sus = ' | SUSP: ' + r['status'].split('suspended now: ')[1] if 'suspended now' in r['status'] else ''
    return head + f" -> {r['fd_product']} | {r['vs_take']}{sus} | {r['link']}"


def write_md(date, out, price, suspended=()):
    fav = {r['legs'] for r in out['sets']['set_fav']}
    L = [f"# NBA {date} FB parlays: two sets, every 3-leg and 4-leg variation ($0.10 each)", '',
         'Games (calibrated tip favorite): ' + ', '.join(f"{g} ({v[0]} {v[1]}%)" for g, v in GAMES.items()) + '.',
         'SET 1 "top 2 fav" = top 2 of the tip-favored team. SET 2 "top 2 best" = top 2 in the game by our model, either team.',
         'Hit % = product of our legs (different games). Fair = 1/hit. Take = fair x1.2. FD = product of FanDuel straight '
         'prices (the app parlay price can differ). One Gambly parlay link per combo (full_support = all legs on the slip).',
         'A leg with no FanDuel line is marked "no FD line"; the line under it swaps in that team\'s next man WITH a line.', '',
         'FanDuel first basket prices (live pull): ' + '; '.join(f"{SHORT.get(n, n)} {p or 'no line'}{' (suspended now)' if n in suspended else ''}"
                                                              for (n, g), (i, p) in sorted(price.items(), key=lambda x: x[0][1])), '']
    for key, title in (('set_fav', 'SET 1: top 2 of the tip-favored team'), ('set_best', 'SET 2: top 2 best by our model')):
        legs = {g: v[2 if key == 'set_fav' else 3] for g, v in GAMES.items()}
        L += [f"## {title}", 'Legs: ' + '; '.join(f"{g} {' / '.join(SHORT[n] for n in ns)}" for g, ns in legs.items()), '']
        for size in (3, 4):
            rs = [r for r in out['sets'][key] if r['size'] == size]
            base = sorted([r for r in rs if not r['note']], key=lambda r: -float(r['combined_p']))
            subs = {}
            for r in rs:
                if r['note']:
                    subs.setdefault(r['games'] + '|' + r['note'], []).append(r)
            n_link = sum(1 for r in rs if r['link'])
            n_take = sum(1 for r in rs if r['vs_take'] == 'TAKE')
            L += [f"### {size}-leg ({len(base)} variations; {n_link} with a full link incl. swaps; TAKE {n_take})"]
            for r in base:
                dup = ' (same as set 1)' if key == 'set_best' and r['legs'] in fav else ''
                L.append('- ' + line(r) + dup)
                if not r['link']:
                    # matching swap: same games, the missing legs replaced
                    for s in rs:
                        if s['note'] and s['orig'] == r['legs']:
                            dup = ' (same as set 1)' if key == 'set_best' and s['legs'] in fav else ''
                            L.append('  - swap: ' + line(s) + dup)
            L.append('')
    open(os.path.join(CL.OUT, f'fb_sets_3and4leg_{date}.md'), 'w').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
