"""NFL first TD phone cards (Tim 12/12): same look as analysis/nba/make_fb_chart.py (2 x 2 grid, big text).
Per game: each team's chance to score the first TD, top 2 first TD scorers per team (chance | fair | take-at; the top pick
of the favored side bold), and the 2 best "2+ TDs" candidates in the game (2 different players).
Usage: python3 analysis/nfl/make_ftd_cards.py --week 14 [--note "..."] [--all]
  reads out/first_td_wk<N>.json (first_td_week.py) and out/week_shortlist.csv (build_tracker.py, anytime TD model v2)
  writes out/charts/ftd_cards_wk<N>[_pK].png and out/td2_wk<N>.csv
  Games already kicked off are left out unless --all.

2+ TDs (README "2+ TDs"): anytime chance p -> expected TDs lam = -ln(1 - p) (Poisson), P(2+) = 1 - e^-lam (1 + lam),
then x0.90 (TD2_SHRINK) for WR/TE only (Tim 12/13): the 12/13 TD model test showed raw Poisson already runs cold for RB/QB
(10%+ candidates hit 19.7% vs 15.1% with the cut), so RB/QB use raw Poisson.
Fair = 1 / P, take-at = fair decimal x1.2."""
import csv, json, math, os, sys, textwrap
from collections import defaultdict
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')
TD2_SHRINK = 0.90
TD2_SHRINK_POS = ('WR', 'TE')   # x0.90 for these only; RB/QB raw Poisson (Tim 12/13)
TEAM_FIX = {'LAR': 'LA', 'WSH': 'WAS'}       # shortlist (ESPN) codes -> first TD json (nflverse) codes
DROP_WHY = ('Unavailable', 'Injury status')  # shortlist Skip reasons that mean he is not playing


def am(p):
    """American odds string for probability p."""
    if p >= 0.5:
        return f"-{round(p / (1 - p) * 100)}"
    return f"+{round((1 / p - 1) * 100)}"


def take(p):
    """Take-at: fair decimal x1.2."""
    dec = (1 / p) * 1.2
    return f"+{round((dec - 1) * 100)}" if dec >= 2 else f"-{round(100 / (dec - 1))}"


def p_two(p_any, pos='RB'):
    lam = -math.log(max(1e-9, 1 - p_any))
    mult = TD2_SHRINK if pos in TD2_SHRINK_POS else 1.0
    return mult * (1 - math.exp(-lam) * (1 + lam))


def kick_label(k):
    """'Sunday 2026-12-13 13:00' -> 'Sun 1:00 PM'."""
    day, d, t = k.split()
    dt = datetime.strptime(f"{d} {t}", "%Y-%m-%d %H:%M")
    return f"{day[:3]} {dt.strftime('%I:%M %p').lstrip('0')}"


def kicked_off(k):
    """Kickoff (ET in the schedule) already passed."""
    from datetime import timedelta
    _, d, t = k.split()
    return datetime.strptime(f"{d} {t}", "%Y-%m-%d %H:%M") < datetime.utcnow() - timedelta(hours=5)


def load_games(week, include_all=False):
    """Games with per-team first TD chance and the top 2 first TD scorers per team (Out players already dropped)."""
    d = json.load(open(os.path.join(OUT, f'first_td_wk{week}.json')))
    games = []
    for g in d['games']:
        if not include_all and kicked_off(g['kickoff']):
            continue
        a, h = [s.strip() for s in g['game'].split('@')]
        pt = {a: g['p_away'], h: g['p_home']}
        status = {r['name']: r.get('status', '') for r in g['top']}
        teams = {}
        for tm in (a, h):
            rows = []
            for r in g['team_top'].get(tm, [])[:2]:
                rows.append(dict(name=r['name'], team=tm, p=r['share'] * pt[tm], status=status.get(r['name'], '')))
            teams[tm] = rows
        fav = a if pt[a] >= pt[h] else h
        games.append(dict(game=f"{a}@{h}", away=a, home=h, kick=g['kickoff'], label=kick_label(g['kickoff']),
                          pt=pt, fav=fav, teams=teams))
    return games


def load_td2(week, games):
    """2 best 2+ TD candidates per game (different players), from the anytime TD model on the Week Shortlist."""
    teams = {}
    for G in games:
        teams[G['away']] = G['game']; teams[G['home']] = G['game']
    by = defaultdict(list)
    for r in csv.DictReader(open(os.path.join(OUT, 'week_shortlist.csv'))):
        tm = TEAM_FIX.get(r['Team'], r['Team'])
        if tm not in teams or r['Verdict'] == 'Skip' and r['Why'].startswith(DROP_WHY):
            continue
        if r['Injury status'] in ('Out', 'Doubtful', 'IR', 'Suspended'):
            continue
        try:
            pa = float(r['New TD chance'].strip('%')) / 100
        except ValueError:
            continue
        by[teams[tm]].append(dict(name=r['Player'], team=tm, pos=r['Pos'], p_any=pa, p=p_two(pa, r['Pos']),
                                  status='Questionable' if r['Injury status'] == 'Questionable' else ''))
    out = {}
    for g, rows in by.items():
        rows.sort(key=lambda r: -r['p'])
        out[g] = rows[:2]
    return out


def write_td2_csv(week, td2, games):
    path = os.path.join(OUT, f'td2_wk{week}.csv')
    with open(path, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['Game', 'Player', 'Team', 'Pos', 'Anytime TD chance', '2+ TD chance', 'Fair', 'Take at', 'Status'])
        for G in games:
            for r in td2.get(G['game'], []):
                w.writerow([G['game'], r['name'], r['team'], r['pos'], f"{r['p_any']*100:.1f}%", f"{r['p']*100:.1f}%",
                            am(r['p']), take(r['p']), r['status']])
    return path


def main():
    import argparse
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch
    plt.rcParams['text.parse_math'] = False

    ap = argparse.ArgumentParser()
    ap.add_argument('--week', type=int, required=True)
    ap.add_argument('--note', default='')
    ap.add_argument('--all', action='store_true', help='include games already played')
    a = ap.parse_args()
    games = load_games(a.week, a.all)
    td2 = load_td2(a.week, games)
    print(write_td2_csv(a.week, td2, games))

    GREEN, NAVY, GRAY, PURPLE = '#1e7b34', '#1f3a5f', '#555555', '#6a1b9a'
    LINE = 0.55
    CARD_W, CARD_H = 8.0, 12.6 * LINE
    GAP, HEAD, PER_PAGE = 0.3, 1.6, 4

    def draw_card(ax, x0, ytop, G):
        W = CARD_W
        bottom = ytop - CARD_H + 0.15
        ax.add_patch(FancyBboxPatch((x0 + 0.2, bottom), W - 0.4, ytop - bottom,
                                    boxstyle="round,pad=0.02,rounding_size=0.15", fc='#f6f8fb', ec=NAVY, lw=1.5))

        def line(name, p, y, bold=False, q=''):
            ax.text(x0 + 0.55, y, f"{name}{' (Q)' if q else ''}", ha='left', va='center', fontsize=17,
                    fontweight='bold' if bold else 'normal')
            ax.text(x0 + W - 0.45, y, f"{p*100:.1f}%  |  {am(p)}  |  take {take(p)}", ha='right', va='center',
                    fontsize=15.5, fontweight='bold' if bold else 'normal')

        a, h, fav = G['away'], G['home'], G['fav']
        y = ytop - 0.45
        ax.text(x0 + W / 2, y, f"{a} @ {h}   {G['label']}", ha='center', va='center', fontsize=20, fontweight='bold',
                color=NAVY)
        y -= LINE
        ax.text(x0 + W / 2, y, f"First TD team: {a} {G['pt'][a]*100:.0f}%  /  {h} {G['pt'][h]*100:.0f}%   ({fav} favored)",
                ha='center', va='center', fontsize=15, color=GREEN)
        for tm in (a, h):
            y -= LINE * 1.15
            ax.text(x0 + 0.45, y, f"{tm} top 2" + ("  (favored)" if tm == fav else ""), ha='left', va='center',
                    fontsize=15, fontweight='bold', color=GREEN if tm == fav else NAVY)
            for i, r in enumerate(G['teams'][tm]):
                y -= LINE
                line(r['name'], r['p'], y, bold=(tm == fav and i == 0), q=r['status'])
        rows = td2.get(G['game'], [])
        if rows:
            y -= LINE * 1.15
            ax.text(x0 + 0.45, y, "2+ TDs (best 2 in game)", ha='left', va='center', fontsize=15, fontweight='bold',
                    color=PURPLE)
            for r in rows:
                y -= LINE
                line(f"{r['name']} {r['team']}", r['p'], y, q=r['status'])

    pages = [games[i:i + PER_PAGE] for i in range(0, len(games), PER_PAGE)]
    for pi, page in enumerate(pages):
        cols = 1 if len(page) == 1 else 2
        rows = (len(page) + cols - 1) // cols
        W = cols * CARD_W
        foot = 0.7 if a.note else 0.3
        H = HEAD + rows * (CARD_H + GAP) + foot
        fig = plt.figure(figsize=(W, H)); ax = fig.add_axes([0, 0, 1, 1]); ax.axis('off')
        ax.set_xlim(0, W); ax.set_ylim(0, H)
        ax.text(W / 2, H - 0.55, f"NFL First TD  Week {a.week}" + (f"   ({pi+1}/{len(pages)})" if len(pages) > 1 else ""),
                ha='center', va='center', fontsize=24, fontweight='bold', color=NAVY)
        ax.text(W / 2, H - 1.05, "Our model. Chance | fair | TAKE-AT (bet only at this or longer)",
                ha='center', va='center', fontsize=14, color=GRAY)
        for k, G in enumerate(page):
            r, c = divmod(k, cols)
            draw_card(ax, c * CARD_W, H - HEAD - r * (CARD_H + GAP), G)
        if a.note:
            for i, ln in enumerate(textwrap.wrap(a.note, 60 * cols)):
                ax.text(W / 2, foot - 0.3 - i * 0.3, ln, ha='center', va='center', fontsize=12, color=GRAY)
        name = os.path.join(OUT, 'charts', f'ftd_cards_wk{a.week}' + (f'_p{pi+1}' if len(pages) > 1 else '') + '.png')
        plt.savefig(name, dpi=150, bbox_inches='tight'); plt.close(fig)
        print(name)


if __name__ == '__main__':
    main()
