"""First basket combo charts (Tim 12/12): 2-, 3- and 4-leg first basket combos + 2-leg method combos.
Legs come from different games. Card style like make_fb_chart.py (big text, 2 columns).
Usage: python3 analysis/nba/make_combo_chart.py DATE 'AWAY,HOME,TIME,AWAYTIP;...' [outname] [--method3]
  reads analysis/nba/out/fb_candidates.json and analysis/nba/out/method_longshots_<DATE>.json
  writes analysis/nba/out/charts/combos_fb_<out>.png, combos_fbtest_<out>.png and combos_method_<out>.png
TEST (Tim 12/24, tracked separately, never mixes legs): "Tip 60%+" combos use legs only from games whose calibrated tip
favorite is 60%+, "Lower-tip" combos only from games under 60%. Top 2 of the tip-favored team, one leg per game,
2/3/4-leg, up to 4 per size (each player at most twice per size). Main build above is unchanged and stays the default.
Then run analysis/nba/combo_links.py DATE for FD prices, one Gambly parlay link per combo and the combo_test_log.csv rows.
FB legs: top 2 scorers of the tip-favored team in each game (Tim 12/12); games ranked tip-edge 60%+ (calibrated, 12/13) first, then
best leg. Each size uses the top N games and mixes both players per game. Method legs: best player+method per game. Combined = product
(different games, independent), fair = 1/combined, take-at = fair x 1.2. $0.10 each."""
import json, collections, sys, itertools
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
plt.rcParams['text.parse_math'] = False

args = [a for a in sys.argv[1:] if not a.startswith('--')]
date = args[0]
games = [(a, h, t, int(p)) for a, h, t, p in (g.split(',') for g in args[1].split(';'))]
out = args[2] if len(args) > 2 else date
METHOD3 = '--method3' in sys.argv

NAVY, GREEN, GRAY, PURPLE = '#1f3a5f', '#1e7b34', '#555555', '#6a1b9a'
MNAME = {'dunk': 'Dunk', 'layup': 'Layup', 'other': 'Other', '3': 'Three Point FG', 'ft': 'Free Throw'}


def am(p):
    """American odds string for probability p."""
    if p >= 0.5:
        return f"-{round(p / (1 - p) * 100)}"
    return f"+{round((1 / p - 1) * 100)}"


def take(p):
    dec = (1 / p) * 1.2
    return f"+{round((dec - 1) * 100)}" if dec >= 2 else f"-{round(100 / (dec - 1))}"


# ---------- leg pools ----------
fb = [r for r in json.load(open('analysis/nba/out/fb_candidates.json')) if r.get('inj') != 'Out']
byteam = collections.defaultdict(list)
for r in fb: byteam[r['tm']].append(r)
# 12/13/26 tip calibration: use the calibrated tip % the build stored (p_tip_team) over the AWAYTIP argument.
_tip = {r['tm']: r['p_tip_team'] for r in fb if r.get('p_tip_team') is not None}
for i, (a, h, tm, ap) in enumerate(games):
    if a in _tip:
        cal = round(100 * _tip[a])
        if abs(cal - ap) > 1:
            print(f"tip check {a}@{h}: argument {ap}% -> calibrated {cal}% (fb_candidates)", file=sys.stderr)
        games[i] = (a, h, tm, cal)
PLAY_TIP = 60   # play-list tip line on the calibrated tip (12/13/26; was 70 on the raw tip, about the same games)
# Tim 12/12: we play the top 2 scorers from the tip-favored team (e.g. DEN: Jokic AND Murray), so each game
# offers 2 legs, and the combos mix both.
fb_games = []
for a, h, tm, ap in games:
    fav = a if ap >= 50 else h
    pool = sorted(byteam[fav], key=lambda r: -r['p_v2'])[:2]
    if not pool: continue
    edge = max(ap, 100 - ap)
    fb_games.append(dict(game=f"{a}@{h}", edge=edge,
                         legs=[dict(game=f"{a}@{h}", label=r['player'], p=r['p_v2'], tm=fav, edge=edge) for r in pool]))
fb_games.sort(key=lambda G: (G['edge'] < PLAY_TIP, -G['legs'][0]['p']))


def fb_combos(size, n, games_list=None, pool_games=None):
    gl = games_list if games_list is not None else fb_games
    gs = gl[:pool_games or size]
    cs = [c for sub in itertools.combinations(gs, size) for c in itertools.product(*[G['legs'] for G in sub])]
    P = lambda c: __import__('math').prod(L['p'] for L in c)
    cs.sort(key=lambda c: -P(c))
    # every player in the pool (both scorers per game) shows up in at least one combo, then fill by strength
    picked, covered = [], set()
    players = [L['label'] for G in gs for L in G['legs']]
    for pl in players:
        if pl in covered: continue
        best = next(c for c in cs if c not in picked and any(L['label'] == pl for L in c))
        picked.append(best); covered |= {L['label'] for L in best}
    target = max(n, len(picked))
    for c in cs:
        if len(picked) >= target: break
        if c not in picked: picked.append(c)
    picked.sort(key=lambda c: -P(c))
    return picked


# Method legs (Tim 12/12): the 2 best player+method bets per game from 2 different players (same as the fb cards),
# games ranked by their best method bet. Combos mix both, like the FB combos.
m_games = []
try:
    for g in json.load(open(f'analysis/nba/out/method_longshots_{date}.json'))['games']:
        c = sorted(((p['p'][m], p['player'], m) for p in g['players'] for m in p['p']), reverse=True)
        legs, seen = [], set()
        for pr, pl, m in c:
            if pl in seen: continue
            seen.add(pl); legs.append(dict(game=g['game'].replace(' ', ''), label=f"{pl} - {MNAME.get(m, m)}", p=pr))
            if len(legs) == 2: break
        if legs: m_games.append(dict(game=legs[0]['game'], legs=legs))
except FileNotFoundError:
    pass
m_games.sort(key=lambda G: -G['legs'][0]['p'])
m_legs = m_games


def combos(legs, size, n, top):
    pool = legs[:top]
    cs = [c for c in itertools.combinations(pool, size)]
    cs.sort(key=lambda c: -sum(L['p'] for L in c))   # keep variety but strongest first
    return cs[:n]


# ---------- drawing ----------
CARD_W, LINE = 8.0, 0.55


def card_h(size): return (2.2 + size) * LINE + 0.4


def draw_card(ax, x0, ytop, combo, title):
    h = card_h(len(combo))
    ax.add_patch(FancyBboxPatch((x0 + 0.2, ytop - h), CARD_W - 0.4, h - 0.1,
                                boxstyle="round,pad=0.02,rounding_size=0.15", fc='#f6f8fb', ec=NAVY, lw=1.5))
    y = ytop - 0.45
    ax.text(x0 + 0.45, y, title, ha='left', va='center', fontsize=16, fontweight='bold', color=NAVY)
    for L in combo:
        y -= LINE
        ax.text(x0 + 0.55, y, L['label'], ha='left', va='center', fontsize=15)
        ax.text(x0 + CARD_W - 0.45, y, f"{L['game']}  {L['p']*100:.0f}%", ha='right', va='center', fontsize=13.5, color=GRAY)
    p = 1.0
    for L in combo: p *= L['p']
    y -= LINE * 1.2
    ax.text(x0 + 0.45, y, f"Hit {p*100:.2f}%  |  fair {am(p)}  |  TAKE {take(p)}  |  $0.10",
            ha='left', va='center', fontsize=15, fontweight='bold', color=GREEN)


DUMP = {}   # 12/16: also write the combos as data (out/combos_<out>.json) for model_track logging and reports


def render(sections, heading, name):
    import math as _m
    DUMP[name] = [dict(section=st, legs=[dict(label=L['label'], game=L['game'], p=L['p'], tm=L.get('tm'), tip=L.get('edge')) for L in c],
                       p=_m.prod(L['p'] for L in c), fair=am(_m.prod(L['p'] for L in c)),
                       take=take(_m.prod(L['p'] for L in c))) for st, cs in sections for c in cs]
    rows = []   # (section title, [combos]) laid out 2 per row
    H = 1.6
    layout = []
    for st, cs in sections:
        if not cs: continue
        H += 0.7
        layout.append(('head', st, H))
        for i in range(0, len(cs), 2):
            pair = cs[i:i + 2]
            rh = max(card_h(len(c)) for c in pair) + 0.2
            layout.append(('row', pair, H, len(cs[0])))
            H += rh
    H += 0.4
    W = 2 * CARD_W
    fig = plt.figure(figsize=(W, H)); ax = fig.add_axes([0, 0, 1, 1]); ax.axis('off')
    ax.set_xlim(0, W); ax.set_ylim(0, H)
    ax.text(W / 2, H - 0.55, heading, ha='center', va='center', fontsize=24, fontweight='bold', color=NAVY)
    ax.text(W / 2, H - 1.05, "Our model. Legs from different games. Bet only at TAKE or longer.",
            ha='center', va='center', fontsize=14, color=GRAY)
    k = 0
    for item in layout:
        if item[0] == 'head':
            _, st, off = item
            ax.text(0.45, H - off - 0.15, st, ha='left', va='center', fontsize=18, fontweight='bold',
                    color=PURPLE if 'ethod' in heading else ('#b35900' if 'Lower' in st else GREEN))
        else:
            _, pair, off, size = item
            for j, c in enumerate(pair):
                k += 1
                draw_card(ax, j * CARD_W, H - off - 0.4, c, f"Combo {k}  ({len(c)} legs)")
    path = f'analysis/nba/out/charts/{name}.png'
    plt.savefig(path, dpi=150, bbox_inches='tight'); plt.close(fig)
    print(path)


# 12/17: small slates (2-3 games) cannot fill a 4-leg (or 3-leg) combo with legs from different games; skip those sizes.
render([(f"{n}-leg", fb_combos(n, 4)) for n in (2, 3, 4) if n <= len(fb_games)],
       f"First Basket Combos  {date}", f"combos_fb_{out}")
if m_legs:
    secs = [("2-leg", fb_combos(2, 6, m_games, pool_games=3))]
    if METHOD3 and len(m_games) >= 3:
        secs.append(("3-leg (strong edge only)", fb_combos(3, 4, m_games)))
    render(secs, f"First Basket Method Combos  {date}", f"combos_method_{out}")


# ---------- TEST groups (Tim 12/24): Tip 60%+ vs Lower-tip, separate lists, legs never mix ----------
def test_combos(gl, size, n=4, max_use=2):
    import math as _m
    if len(gl) < size: return []
    cs = [c for sub in itertools.combinations(gl, size) for c in itertools.product(*[G['legs'] for G in sub])]
    cs.sort(key=lambda c: -_m.prod(L['p'] for L in c))
    picked, use, games_seen = [], collections.Counter(), set()
    for need_new in (True, False):   # first pass: each combo must add a game not yet used in this size (variety)
        for c in cs:
            if len(picked) >= n: break
            if c in picked or any(use[L['label']] >= max_use for L in c): continue
            if need_new and all(L['game'] in games_seen for L in c): continue
            picked.append(c); use.update(L['label'] for L in c); games_seen |= {L['game'] for L in c}
    picked.sort(key=lambda c: -_m.prod(L['p'] for L in c))
    return picked


TEST_GROUPS = [('tip60', 'Tip 60%+ test', [G for G in fb_games if G['edge'] >= PLAY_TIP]),
               ('lowtip', 'Lower-tip test', [G for G in fb_games if G['edge'] < PLAY_TIP])]
test_secs, TEST_GROUP_OF = [], {}
for key, title, gl in TEST_GROUPS:
    for n in (2, 3, 4):
        cs = test_combos(gl, n)
        if cs:
            test_secs.append((f"{title}: {n}-leg", cs))
            TEST_GROUP_OF[f"{title}: {n}-leg"] = key
    _gs = ', '.join('%s %d%%' % (G['game'], G['edge']) for G in gl) or 'none'
    print(f"{title}: {len(gl)} games ({_gs})", file=sys.stderr)
if test_secs:
    render(test_secs, f"First Basket Combos TEST  {date}", f"combos_fbtest_{out}")
for name, rows in DUMP.items():
    for r in rows:
        r['group'] = ('main' if name.startswith('combos_fb_') else 'method' if name.startswith('combos_method_')
                      else TEST_GROUP_OF.get(r['section'], 'test'))
json.dump(DUMP, open(f'analysis/nba/out/combos_{out}.json', 'w'), indent=1)
