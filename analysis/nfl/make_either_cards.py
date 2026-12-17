"""NFL phone cards for the Either Player - First TD pairs and the first TD table (Tim 12/13).
Same look as make_ftd_cards.py / the NBA fb cards: one card per game, 2 x 2 grid, big names, chance | fair | take-at.
Usage: python3 analysis/nfl/make_either_cards.py --week 15 [--note "..."] [--all]
  reads out/first_td_wk<N>.json (first_td_week.py)
  writes out/charts/ftd_either_cards_wk<N>[_pK].png  (per game: top-2 combo, pairs #2-#3, best same-team pair per team)
         out/charts/ftd_table_cards_wk<N>[_pK].png   (per game: team first TD %, no-offense TD %, top 5 first TD scorers)
  Games already kicked off are left out unless --all.
Either pair: P = pA + pB (first TD scorers are mutually exclusive), fair = 1 / P, take-at = fair decimal x1.2."""
import json, os, textwrap

from make_ftd_cards import OUT, am, take, kick_label, kicked_off

GREEN, NAVY, GRAY, PURPLE = '#1e7b34', '#1f3a5f', '#555555', '#6a1b9a'
LINE = 0.55
CARD_W = 8.0
GAP, HEAD, PER_PAGE = 0.3, 1.6, 4


def load(week, include_all):
    d = json.load(open(os.path.join(OUT, f'first_td_wk{week}.json')))
    games = []
    for g in d['games']:
        if not include_all and kicked_off(g['kickoff']):
            continue
        a, h = [s.strip() for s in g['game'].split('@')]
        g = dict(g, away=a, home=h, label=kick_label(g['kickoff']),
                 fav=a if g['p_away'] >= g['p_home'] else h)
        games.append(g)
    return games


def render(games, week, kind, note):
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch
    plt.rcParams['text.parse_math'] = False
    n_lines = 13.2 if kind == 'either' else 10.9
    CARD_H = n_lines * LINE

    def draw(ax, x0, ytop, G):
        W = CARD_W
        bottom = ytop - CARD_H + 0.15
        ax.add_patch(FancyBboxPatch((x0 + 0.2, bottom), W - 0.4, ytop - bottom,
                                    boxstyle="round,pad=0.02,rounding_size=0.15", fc='#f6f8fb', ec=NAVY, lw=1.5))
        a, h, fav = G['away'], G['home'], G['fav']
        y = ytop - 0.45
        ax.text(x0 + W / 2, y, f"{a} @ {h}   {G['label']}", ha='center', va='center', fontsize=20,
                fontweight='bold', color=NAVY)
        y -= LINE
        ax.text(x0 + W / 2, y, f"First TD team: {a} {G['p_away']*100:.0f}%  /  {h} {G['p_home']*100:.0f}%   "
                f"({fav} favored)", ha='center', va='center', fontsize=15, color=GREEN)

        def pair_line(label, r, y, bold=False):
            ax.text(x0 + 0.45, y, label, ha='left', va='center', fontsize=14, fontweight='bold',
                    color=PURPLE if label.startswith('Same') else NAVY)
            ax.text(x0 + W - 0.45, y, f"{r['p']*100:.1f}%  |  {r['fair']}  |  take {r['take_at']}", ha='right',
                    va='center', fontsize=15.5, fontweight='bold' if bold else 'normal')
            ax.text(x0 + 0.55, y - LINE * 0.85, r['pair'], ha='left', va='center', fontsize=16.5,
                    fontweight='bold' if bold else 'normal')

        if kind == 'either':
            e = G['either']
            labels = ['Top-2 combo', 'Pair #2', 'Pair #3']
            for i, r in enumerate(e['top_pairs'][:3]):
                y -= LINE * 1.75 if i == 0 else LINE * 1.85
                pair_line(labels[i], r, y, bold=(i == 0))
            for tm in (fav, h if fav == a else a):
                r = e['same_team'].get(tm)
                if not r:
                    continue
                y -= LINE * 1.85
                pair_line(f"Same team {tm}" + (" (favored)" if tm == fav else ""), r, y)
        else:
            y -= LINE * 0.85
            ax.text(x0 + W / 2, y, f"No offensive TD first: {(G['p_non'] + G['p_none'])*100:.1f}%", ha='center',
                    va='center', fontsize=13.5, color=GRAY)
            y -= LINE * 0.4
            for i, r in enumerate(G['top'][:5]):
                y -= LINE * 1.2
                nm = f"{i+1}. {r['name']} {r['team']} {r['pos']}{' (Q)' if r.get('status') else ''}"
                ax.text(x0 + 0.5, y, nm, ha='left', va='center', fontsize=16.5, fontweight='bold' if i == 0 else 'normal')
                ax.text(x0 + W - 0.45, y, f"{r['p']*100:.1f}%  |  {am(r['p'])}  |  take {take(r['p'])}", ha='right',
                        va='center', fontsize=15.5, fontweight='bold' if i == 0 else 'normal')

    title = {'either': f"NFL Either Player First TD  Week {week}", 'table': f"NFL First TD Top 5  Week {week}"}[kind]
    sub = {'either': "A or B scores the first TD. Chance | fair | TAKE-AT (straights only at take-at or longer)",
           'table': "Our model. Chance | fair | TAKE-AT (bet only at this or longer)"}[kind]
    stem = {'either': 'ftd_either_cards', 'table': 'ftd_table_cards'}[kind]
    pages = [games[i:i + PER_PAGE] for i in range(0, len(games), PER_PAGE)]
    paths = []
    for pi, page in enumerate(pages):
        cols = 1 if len(page) == 1 else 2
        rows = (len(page) + cols - 1) // cols
        W = cols * CARD_W
        foot = 0.7 if note else 0.3
        H = HEAD + rows * (CARD_H + GAP) + foot
        fig = plt.figure(figsize=(W, H)); ax = fig.add_axes([0, 0, 1, 1]); ax.axis('off')
        ax.set_xlim(0, W); ax.set_ylim(0, H)
        ax.text(W / 2, H - 0.55, title + (f"   ({pi+1}/{len(pages)})" if len(pages) > 1 else ""), ha='center',
                va='center', fontsize=23 if cols == 2 else 18, fontweight='bold', color=NAVY)
        ax.text(W / 2, H - 1.05, sub, ha='center', va='center', fontsize=13 if cols == 2 else 10.5, color=GRAY)
        for k, G in enumerate(page):
            r, c = divmod(k, cols)
            draw(ax, c * CARD_W, H - HEAD - r * (CARD_H + GAP), G)
        if note:
            for i, ln in enumerate(textwrap.wrap(note, 60 * cols)):
                ax.text(W / 2, foot - 0.3 - i * 0.3, ln, ha='center', va='center', fontsize=12, color=GRAY)
        name = os.path.join(OUT, 'charts', f'{stem}_wk{week}' + (f'_p{pi+1}' if len(pages) > 1 else '') + '.png')
        plt.savefig(name, dpi=150, bbox_inches='tight'); plt.close(fig)
        paths.append(name)
    return paths


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--week', type=int, required=True)
    ap.add_argument('--note', default='')
    ap.add_argument('--all', action='store_true', help='include games already played')
    a = ap.parse_args()
    games = load(a.week, a.all)
    for kind in ('either', 'table'):
        for p in render(games, a.week, kind, a.note):
            print(p)


if __name__ == '__main__':
    main()
