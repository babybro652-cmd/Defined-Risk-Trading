"""Tim's phone chart: tip % + top 2 FB per team + longshot, one card per game (portrait, big text).
Usage: python3 analysis/nba/make_fb_chart.py DATE 'AWAY,HOME,TIME,AWAYTIP;...' [note] [outname]
12/11 (Tim): old wide table was unreadable on the phone (Vassell longshot text overlapped). Rebuilt as cards."""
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
take = lambda f: f"+{round(((int(f.strip('+')) / 100 + 1) * 1.2 - 1) * 100)}"

PER_PAGE = 4
pages = [games[i:i + PER_PAGE] for i in range(0, len(games), PER_PAGE)]
npages = len(pages)
for pi, page in enumerate(pages):
    GREEN, NAVY, GRAY = '#1e7b34', '#1f3a5f', '#555555'
    LINE = 0.55            # inches per text line
    lines_per_game = 12
    H = 1.6 + lines_per_game * LINE * len(page) + (0.6 if note else 0.3)
    W = 8.0
    fig = plt.figure(figsize=(W, H)); ax = fig.add_axes([0, 0, 1, 1]); ax.axis('off')
    ax.set_xlim(0, W); ax.set_ylim(0, H)

    y = H - 0.55
    ax.text(W / 2, y, f"NBA First Basket  {date}" + (f"   ({pi+1}/{npages})" if npages > 1 else ""), ha='center', va='center', fontsize=22, fontweight='bold', color=NAVY)
    y -= 0.5
    ax.text(W / 2, y, "Our model. Chance | fair | TAKE-AT (bet only at this or longer)", ha='center', va='center', fontsize=12.5, color=GRAY)
    y -= 0.55

    def player_line(r, y, bold=False):
        q = ' (Q)' if r.get('inj') else ''
        ax.text(0.55, y, f"{r['player']}{q}", ha='left', va='center', fontsize=17, fontweight='bold' if bold else 'normal')
        ax.text(W - 0.45, y, f"{r['p_v2']*100:.0f}%  |  {r['fair_v2']}  |  take {take(r['fair_v2'])}",
                ha='right', va='center', fontsize=15.5, fontweight='bold' if bold else 'normal')

    for a, h, tm, ap in page:
        top = y; bottom = y - lines_per_game * LINE + 0.15
        ax.add_patch(FancyBboxPatch((0.2, bottom), W - 0.4, top - bottom, boxstyle="round,pad=0.02,rounding_size=0.15",
                                    fc='#f6f8fb', ec=NAVY, lw=1.5))
        y -= 0.45
        ax.text(W / 2, y, f"{a} @ {h}   {tm} PM", ha='center', va='center', fontsize=20, fontweight='bold', color=NAVY)
        y -= LINE
        fav = a if ap >= 50 else h
        ax.text(W / 2, y, f"Tip: {a} {ap}%  /  {h} {100-ap}%   ({fav} favored)", ha='center', va='center', fontsize=15, color=GREEN)
        for team, pct in ((a, ap), (h, 100 - ap)):
            y -= LINE * 1.15
            ax.text(0.45, y, f"{team} top 2" + ("  (tip favorite)" if team == fav else ""), ha='left', va='center',
                    fontsize=15, fontweight='bold', color=GREEN if team == fav else NAVY)
            for i, r in enumerate(t[team][:2]):
                y -= LINE
                player_line(r, y, bold=(team == fav and i == 0))
        g = sorted(t[a] + t[h], key=lambda r: -r['p_v2'])
        shown = {r['player'] for r in t[a][:2] + t[h][:2]}
        lsr = next((r for r in g if r['player'] not in shown), None)
        if lsr:
            y -= LINE * 1.15
            ax.text(0.45, y, "Longshot (next best in game)", ha='left', va='center', fontsize=15, fontweight='bold', color='#8a4b00')
            y -= LINE
            player_line(lsr, y)
        y = bottom - 0.3

    if note:
        for i, ln in enumerate(textwrap.wrap(note, 70)):
            ax.text(W / 2, 0.35 - i * 0.3 + 0.15, ln, ha='center', va='center', fontsize=11.5, color=GRAY)
    name = f'analysis/nba/out/charts/fb_{out}' + (f'_p{pi+1}' if npages > 1 else '') + '.png'
    plt.savefig(name, dpi=150, bbox_inches='tight'); plt.close(fig)
    print(name)
