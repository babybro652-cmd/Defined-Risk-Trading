"""NFL first TD combo charts (Tim 12/12), same look as analysis/nba/make_combo_chart.py.
Usage: python3 analysis/nfl/make_ftd_combos.py --week 14 [--games 6] [--td2-3leg]
  reads out/first_td_wk<N>.json and out/week_shortlist.csv (through make_ftd_cards.py)
  writes out/charts/ftd_combos_wk<N>.png and out/charts/td2_combos_wk<N>.png, out/ftd_combos_wk<N>.csv
First TD legs: the top 2 first TD scorers of each game (either team). Games ranked by their best leg; the pool is the top
--games games. 2-, 3- and 4-leg combos, legs from different games, every pool player in at least one combo per size.
2+ TD legs: the 2 best 2+ TD candidates per game (2 different players); 2-leg combos from the top 3 games (every player
covered). 3-leg only with --td2-3leg (only when every leg's edge is really strong vs the FanDuel price).
Combined = product (different games, independent), fair = 1/combined, take-at = fair x1.2. $0.10 each."""
import csv, itertools, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_ftd_cards as fc  # noqa

NAVY, GREEN, GRAY, PURPLE = '#1f3a5f', '#1e7b34', '#555555', '#6a1b9a'


def pick_combos(glist, size, n, pool_games):
    gs = glist[:pool_games]
    if size > len(gs):
        return []  # late-week runs: fewer games left than legs
    cs = [c for sub in itertools.combinations(gs, size) for c in itertools.product(*[G['legs'] for G in sub])]
    P = lambda c: math.prod(L['p'] for L in c)
    cs.sort(key=lambda c: -P(c))
    # greedy cover: each pick covers the most not-yet-covered pool players, strongest first, until all are in a combo
    picked, todo = [], {L['label'] for G in gs for L in G['legs']}
    while todo:
        best = max(cs, key=lambda c: (len(todo & {L['label'] for L in c}), P(c)))
        picked.append(best); todo -= {L['label'] for L in best}
    for c in cs:
        if len(picked) >= n:
            break
        if c not in picked:
            picked.append(c)
    picked.sort(key=lambda c: -P(c))
    return picked


def main():
    import argparse
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch
    plt.rcParams['text.parse_math'] = False

    ap = argparse.ArgumentParser()
    ap.add_argument('--week', type=int, required=True)
    ap.add_argument('--games', type=int, default=6, help='first TD pool: top N games')
    ap.add_argument('--td2-3leg', action='store_true')
    ap.add_argument('--all', action='store_true')
    a = ap.parse_args()
    games = fc.load_games(a.week, a.all)
    td2 = fc.load_td2(a.week, games)
    q = lambda r: ' (Q)' if r['status'] else ''

    ftd = []
    for G in games:
        legs = sorted((r for tm in (G['away'], G['home']) for r in G['teams'][tm]), key=lambda r: -r['p'])[:2]
        ftd.append(dict(game=G['game'], legs=[dict(game=G['game'], label=f"{r['name']} {r['team']}{q(r)}", p=r['p'])
                                              for r in legs]))
    ftd.sort(key=lambda G: -G['legs'][0]['p'])
    t2 = []
    for G in games:
        rows = td2.get(G['game'], [])
        if rows:
            t2.append(dict(game=G['game'], legs=[dict(game=G['game'], label=f"{r['name']} 2+ TDs{q(r)}", p=r['p'])
                                                 for r in rows]))
    t2.sort(key=lambda G: -G['legs'][0]['p'])

    CARD_W, LINE = 8.0, 0.55
    card_h = lambda size: (2.2 + size) * LINE + 0.4

    def draw_card(ax, x0, ytop, combo, title):
        h = card_h(len(combo))
        ax.add_patch(FancyBboxPatch((x0 + 0.2, ytop - h), CARD_W - 0.4, h - 0.1,
                                    boxstyle="round,pad=0.02,rounding_size=0.15", fc='#f6f8fb', ec=NAVY, lw=1.5))
        y = ytop - 0.45
        ax.text(x0 + 0.45, y, title, ha='left', va='center', fontsize=16, fontweight='bold', color=NAVY)
        for L in combo:
            y -= LINE
            ax.text(x0 + 0.55, y, L['label'], ha='left', va='center', fontsize=15)
            ax.text(x0 + CARD_W - 0.45, y, f"{L['game']}  {L['p']*100:.0f}%", ha='right', va='center', fontsize=13.5,
                    color=GRAY)
        p = math.prod(L['p'] for L in combo)
        y -= LINE * 1.2
        ax.text(x0 + 0.45, y, f"Hit {p*100:.2f}%  |  fair {fc.am(p)}  |  TAKE {fc.take(p)}  |  $0.10",
                ha='left', va='center', fontsize=15, fontweight='bold', color=GREEN)

    rows_csv = []

    def render(sections, heading, name, kind):
        H, layout = 1.6, []
        for st, cs in sections:
            if not cs:
                continue
            H += 0.7
            layout.append(('head', st, H))
            for i in range(0, len(cs), 2):
                pair = cs[i:i + 2]
                layout.append(('row', pair, H))
                H += max(card_h(len(c)) for c in pair) + 0.2
            for c in cs:
                p = math.prod(L['p'] for L in c)
                rows_csv.append([kind, len(c), ' + '.join(L['label'] for L in c), ' / '.join(L['game'] for L in c),
                                 f"{p*100:.2f}%", fc.am(p), fc.take(p), '0.10'])
        H += 0.4
        W = 2 * CARD_W
        fig = plt.figure(figsize=(W, H)); ax = fig.add_axes([0, 0, 1, 1]); ax.axis('off')
        ax.set_xlim(0, W); ax.set_ylim(0, H)
        ax.text(W / 2, H - 0.55, heading, ha='center', va='center', fontsize=24, fontweight='bold', color=NAVY)
        ax.text(W / 2, H - 1.05, "Our model. Legs from different games. Bet only at TAKE or longer. (Q) = questionable.",
                ha='center', va='center', fontsize=14, color=GRAY)
        k = 0
        for item in layout:
            if item[0] == 'head':
                ax.text(0.45, H - item[2] - 0.15, item[1], ha='left', va='center', fontsize=18, fontweight='bold',
                        color=PURPLE if '2+' in heading else GREEN)
            else:
                for j, c in enumerate(item[1]):
                    k += 1
                    draw_card(ax, j * CARD_W, H - item[2] - 0.4, c, f"Combo {k}  ({len(c)} legs)")
        path = os.path.join(fc.OUT, 'charts', f'{name}.png')
        plt.savefig(path, dpi=150, bbox_inches='tight'); plt.close(fig)
        print(path)

    pg = a.games
    render([("2-leg", pick_combos(ftd, 2, 6, pg)), ("3-leg", pick_combos(ftd, 3, 4, pg)),
            ("4-leg", pick_combos(ftd, 4, 4, pg))], f"NFL First TD Combos  Week {a.week}", f"ftd_combos_wk{a.week}", 'First TD')
    secs = [("2-leg", pick_combos(t2, 2, 6, 3))]
    if a.td2_3leg:
        secs.append(("3-leg (strong edge only)", pick_combos(t2, 3, 4, 3)))
    render(secs, f"NFL 2+ TD Combos  Week {a.week}", f"td2_combos_wk{a.week}", '2+ TDs')
    path = os.path.join(fc.OUT, f'ftd_combos_wk{a.week}.csv')
    with open(path, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['Type', 'Legs', 'Combo', 'Games', 'Hit', 'Fair', 'Take at', 'Stake'])
        w.writerows(rows_csv)
    print(path)


if __name__ == '__main__':
    main()
