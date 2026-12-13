"""Tim's phone chart: tip % + top 2 FB per team + longshot, one card per game, 2 x 2 grid (4 games per page).
Usage: python3 analysis/nba/make_fb_chart.py DATE 'AWAY,HOME,TIME,AWAYTIP;...' [note] [outname]
12/11 (Tim): old wide table was unreadable on the phone; rebuilt as cards, then stacked 2 x 2.
1 game = one card; 2 games = side by side; 3-4 = 2 x 2; more = extra pages (fb_<out>_p1.png ...)."""
import json, collections, sys, textwrap
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
plt.rcParams['text.parse_math'] = False

date = sys.argv[1]
games = [(a, h, t, int(p)) for a, h, t, p in (g.split(',') for g in sys.argv[2].split(';'))]
note = sys.argv[3] if len(sys.argv) > 3 else ""
out = sys.argv[4] if len(sys.argv) > 4 else "latest"

d = [r for r in json.load(open('analysis/nba/out/fb_candidates.json')) if r.get('inj') != 'Out']
t = collections.defaultdict(list)
for r in d: t[r['tm']].append(r)
for v in t.values(): v.sort(key=lambda r: -r['p_v2'])
# 12/13/26 tip calibration: the build stores each team's calibrated tip % in fb_candidates (p_tip_team); use it over the
# AWAYTIP argument so the card can never show the old raw tip.
_tip = {r['tm']: r['p_tip_team'] for r in d if r.get('p_tip_team') is not None}
for i, (a, h, tm, ap) in enumerate(games):
    if a in _tip:
        cal = round(100 * _tip[a])
        if abs(cal - ap) > 1:
            print(f"tip check {a}@{h}: argument {ap}% -> calibrated {cal}% (fb_candidates)", file=sys.stderr)
        games[i] = (a, h, tm, cal)
take = lambda f: f"+{round(((int(f.strip('+')) / 100 + 1) * 1.2 - 1) * 100)}"

# Best player + method bet per game (Tim 12/11), from out/method_longshots_<date>.json if it exists.
MNAME = {'dunk': 'Dunk', 'layup': 'Layup', 'other': 'Other', '3': 'Three Point Field Goal', 'ft': 'Free Throw'}
best_method = {}
player_method = {}   # Tim 12/12: each listed player's own best method, shown under his line
SHORT = {'Three Point Field Goal': '3PT'}
try:
    for g in json.load(open(f'analysis/nba/out/method_longshots_{date}.json'))['games']:
        cands = [(p['p'][m], p['player'], m) for p in g['players'] for m in p['p']]
        for p in g['players']:
            if p['p']:
                m = max(p['p'], key=p['p'].get)
                player_method[p['player']] = (MNAME.get(m, m), p['p'][m])
        if cands:
            picks, seen = [], set()          # 2 best, different players (Tim 12/11)
            for pr, pl, m in sorted(cands, reverse=True):
                if pl not in seen:
                    seen.add(pl); picks.append((pl, MNAME.get(m, m), pr))
                if len(picks) == 2:
                    break
            best_method[g['game'].replace(' ', '')] = picks
except (FileNotFoundError, KeyError):
    pass

GREEN, NAVY, GRAY, BROWN = '#1e7b34', '#1f3a5f', '#555555', '#8a4b00'
LINE = 0.55                 # inches per text line
SUB = 0.42                  # inches for the small 'best method' line under each player
CARD_W, CARD_H = 8.0, (15 if best_method else 12) * LINE + (5 * SUB if player_method else 0)
GAP = 0.3
HEAD = 1.6                  # title block height
PER_PAGE = 4


def draw_card(ax, x0, ytop, game):
    a, h, tm, ap = game
    W = CARD_W
    bottom = ytop - CARD_H + 0.15
    ax.add_patch(FancyBboxPatch((x0 + 0.2, bottom), W - 0.4, ytop - bottom,
                                boxstyle="round,pad=0.02,rounding_size=0.15", fc='#f6f8fb', ec=NAVY, lw=1.5))

    def player_line(r, y, bold=False):
        q = ' (Q)' if r.get('inj') else ''
        ax.text(x0 + 0.55, y, f"{r['player']}{q}", ha='left', va='center', fontsize=17,
                fontweight='bold' if bold else 'normal')
        ax.text(x0 + W - 0.45, y, f"{r['p_v2']*100:.0f}%  |  {r['fair_v2']}  |  take {take(r['fair_v2'])}",
                ha='right', va='center', fontsize=15.5, fontweight='bold' if bold else 'normal')
        pm = player_method.get(r['player'])
        if pm:
            m, pr = pm
            fair = round((1 / pr - 1) * 100)
            ax.text(x0 + 0.85, y - SUB, f"best method: {SHORT.get(m, m)}", ha='left', va='center', fontsize=13,
                    color='#6a1b9a')
            ax.text(x0 + W - 0.45, y - SUB, f"{pr*100:.1f}%  |  +{fair}  |  take +{round(((fair/100+1)*1.2-1)*100)}",
                    ha='right', va='center', fontsize=13, color='#6a1b9a')
            return SUB
        return 0

    y = ytop - 0.45
    ax.text(x0 + W / 2, y, f"{a} @ {h}   {tm} PM", ha='center', va='center', fontsize=20, fontweight='bold', color=NAVY)
    y -= LINE
    fav = a if ap >= 50 else h
    ax.text(x0 + W / 2, y, f"Tip: {a} {ap}%  /  {h} {100-ap}%   ({fav} favored)", ha='center', va='center',
            fontsize=15, color=GREEN)
    for team in (a, h):
        y -= LINE * 1.15
        ax.text(x0 + 0.45, y, f"{team} top 2" + ("  (tip favorite)" if team == fav else ""), ha='left',
                va='center', fontsize=15, fontweight='bold', color=GREEN if team == fav else NAVY)
        for i, r in enumerate(t[team][:2]):
            y -= LINE
            y -= player_line(r, y, bold=(team == fav and i == 0))
    shown = {r['player'] for r in t[a][:2] + t[h][:2]}
    lsr = next((r for r in sorted(t[a] + t[h], key=lambda r: -r['p_v2']) if r['player'] not in shown), None)
    if lsr:
        y -= LINE * 1.15
        ax.text(x0 + 0.45, y, "Longshot (next best in game)", ha='left', va='center', fontsize=15,
                fontweight='bold', color=BROWN)
        y -= LINE
        y -= player_line(lsr, y)
    bms = best_method.get(f"{a}@{h}", [])
    if bms:
        y -= LINE * 1.15
        ax.text(x0 + 0.45, y, "Best method bets", ha='left', va='center', fontsize=15, fontweight='bold', color='#6a1b9a')
        for pl, m, pr in bms:
            fair = round((1 / pr - 1) * 100)
            y -= LINE
            ax.text(x0 + 0.55, y, f"{pl} - {SHORT.get(m, m)}", ha='left', va='center', fontsize=15.5)
            ax.text(x0 + W - 0.45, y, f"{pr*100:.1f}%  |  +{fair}  |  take +{round(((fair/100+1)*1.2-1)*100)}",
                    ha='right', va='center', fontsize=15.5)


pages = [games[i:i + PER_PAGE] for i in range(0, len(games), PER_PAGE)]
npages = len(pages)
for pi, page in enumerate(pages):
    cols = 1 if len(page) == 1 else 2
    rows = (len(page) + cols - 1) // cols
    W = cols * CARD_W
    foot = 0.7 if note else 0.3
    H = HEAD + rows * (CARD_H + GAP) + foot
    fig = plt.figure(figsize=(W, H)); ax = fig.add_axes([0, 0, 1, 1]); ax.axis('off')
    ax.set_xlim(0, W); ax.set_ylim(0, H)
    ax.text(W / 2, H - 0.55, f"NBA First Basket  {date}" + (f"   ({pi+1}/{npages})" if npages > 1 else ""),
            ha='center', va='center', fontsize=24, fontweight='bold', color=NAVY)
    ax.text(W / 2, H - 1.05, "Our model. Chance | fair | TAKE-AT (bet only at this or longer)",
            ha='center', va='center', fontsize=14, color=GRAY)
    for k, game in enumerate(page):
        r, c = divmod(k, cols)
        draw_card(ax, c * CARD_W, H - HEAD - r * (CARD_H + GAP), game)
    if note:
        for i, ln in enumerate(textwrap.wrap(note, 60 * cols)):
            ax.text(W / 2, foot - 0.3 - i * 0.3, ln, ha='center', va='center', fontsize=12, color=GRAY)
    name = f'analysis/nba/out/charts/fb_{out}' + (f'_p{pi+1}' if npages > 1 else '') + '.png'
    plt.savefig(name, dpi=150, bbox_inches='tight'); plt.close(fig)
    print(name)
