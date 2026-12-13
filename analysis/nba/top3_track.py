"""NBA #1/#2/#3 first basket tracking (Tim approved 12/13/26): one row per game and rank in out/top3_log.csv, with the
tip numbers, the play-list rule and the real FanDuel price, so the first basket model can be tested and tuned.

Columns (FIELDS): date, game ("AWAY @ HOME"), rank, player, p (published chance; calibrated tip since 12/13), result
(W / L / Void, blank until graded), odds (top3_odds.csv price), pnl_1 ($1 straight; at fd_odds when known), tip_raw /
tip_cal (the player's TEAM's raw and calibrated tip-win %), team, p_raw (his chance on the uncalibrated tip; before 12/13
the published p WAS the raw one), rule_pass (Y/N: game's calibrated tip favorite 60%+ AND its #1 pick 16%+), fd_odds
(FanDuel first basket price at plan time, from Tim's board screenshot; blank otherwise), first_scorer (first points incl
FT), tip_winner (team).

Daily flow:
  STEP 1 / STEP 2  python3 analysis/nba/top3_track.py plan [--date D] [--dry-run]
                   after build_nba_tab.py: writes the night's top 3 per game (ungraded rows of that date are replaced,
                   fd_odds kept for the same player). Prints the games that pass the rule (= play-list games).
  FanDuel board    python3 analysis/nba/top3_track.py odds --date D "Player=+650" "Other Player=+900" ...
                   (or --csv file with player,odds): fills fd_odds and pnl_1 at the real price.
  Next morning     analysis/reports/top3_coverage.py (after the COMMITS entry) grades result, first_scorer, tip_winner
                   and keeps every column above (merge()).
  Report           python3 analysis/nba/top3_track.py report [--since 2026-12-13]
  Backfill (once)  python3 analysis/nba/top3_track.py backfill   (tip numbers via tip_calib, firsts via first_events)
"""
import csv, json, os, re, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
LOG = os.path.join(HERE, 'out', 'top3_log.csv')
FE = os.path.join(ROOT, 'analysis', 'first_events', 'log.csv')
FIELDS = ['date', 'game', 'rank', 'player', 'p', 'result', 'odds', 'pnl_1', 'tip_raw', 'tip_cal', 'team', 'p_raw',
          'rule_pass', 'fd_odds', 'first_scorer', 'tip_winner']
EXTRA = ['tip_raw', 'tip_cal', 'team', 'p_raw', 'rule_pass', 'fd_odds']   # set at plan time, kept through regrading
RULE_TIP, RULE_P = 0.60, 0.16   # 12/13/26 play-list rule (unrounded numbers)
CUTOVER = '2026-12-13'          # first slate published on the calibrated tip


def norm(n):
    import unicodedata
    n = unicodedata.normalize('NFKD', n or '').encode('ascii', 'ignore').decode().lower()
    n = re.sub(r'\b(jr|sr|iii|ii)\b\.?', '', n)
    w = re.sub(r'[^a-z ]', '', n).split()
    return (w[-1] + ':' + n.strip()[0]) if w else ''


def load():
    if not os.path.exists(LOG):
        return []
    return [{k: r.get(k, '') or '' for k in FIELDS} for r in csv.DictReader(open(LOG))]


def save(rows):
    rows = sorted(rows, key=lambda r: (r['date'], r['game'], int(r['rank'])))
    with open(LOG, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows({k: r.get(k, '') for k in FIELDS} for r in rows)


def pnl(odds, result):
    if odds in ('', None) or result not in ('W', 'L'):
        return ''
    o = float(odds)
    return round(o / 100 if o > 0 else 100 / abs(o), 2) if result == 'W' else -1.0


def rule_rows(game_rows):
    """Y/N for one game's ranked rows (dicts with tip_cal, p, rank)."""
    tc = [float(r['tip_cal']) for r in game_rows if r.get('tip_cal') not in ('', None)]
    if not tc:
        return ''
    fav = max(max(tc), 1 - min(tc))
    top = min(game_rows, key=lambda r: int(r['rank']))
    return 'Y' if fav >= RULE_TIP and float(top['p']) >= RULE_P else 'N'


# ---------- first scorer / tip winner ----------
def firsts():
    """(date, game) -> (first scorer name incl FT, tip winner team) from first_events/log.csv, games json fallback."""
    out = {}
    gp = os.path.join(HERE, 'data', 'games_2026-27.json')
    if os.path.exists(gp):
        G = json.load(open(gp))
        for g in (G.values() if isinstance(G, dict) else G):
            if not isinstance(g, dict) or not g.get('fp'):
                continue
            out[(g['date'], f"{g['away']} @ {g['home']}")] = (g.get('nm', {}).get(g['fp'][0], ''), (g.get('tip') or {}).get('w') or '')
    if os.path.exists(FE):
        for r in csv.DictReader(open(FE)):
            if r.get('sport') != 'NBA':
                continue
            fp = re.sub(r'\s*\([A-Z]+\)\s*$', '', r.get('first_points_any') or r.get('first_score') or '').strip()
            k = (r['date'], r['game'])
            old = out.get(k, ('', ''))
            out[k] = (fp or old[0], r.get('tip_winner') or old[1])
    return out


def fill_firsts(rows, F=None):
    """Fill first_scorer / tip_winner on graded rows. ESPN game dates can be a day late for late tips: try date+1."""
    import datetime as dt
    F = F or firsts()
    for r in rows:
        if r['result'] not in ('W', 'L', 'Void'):
            continue
        k = (r['date'], r['game'])
        v = F.get(k) or F.get(((dt.date.fromisoformat(r['date']) + dt.timedelta(1)).isoformat(), r['game']))
        if v:
            r['first_scorer'] = r['first_scorer'] or v[0]
            r['tip_winner'] = r['tip_winner'] or v[1]
    return rows


def merge(graded):
    """Called by top3_coverage.py: regraded rows (core columns) + plan-time columns from the existing log + ungraded
    plan rows for games not graded yet. Returns the full row list (not saved)."""
    old = load()
    by_pl = {(r['date'], r['game'], norm(r['player'])): r for r in old}
    by_game = collections.defaultdict(list)
    for r in old:
        by_game[(r['date'], r['game'])].append(r)
    out, done = [], set()
    for g in graded:
        r = {k: g.get(k, '') for k in FIELDS}
        r['rank'] = str(r['rank'])
        r['p'] = str(r['p'])
        o = by_pl.get((r['date'], r['game'], norm(r['player'])))
        if o:
            for k in EXTRA + ['first_scorer', 'tip_winner']:
                r[k] = r[k] or o[k]
        else:   # rank list changed after the plan run: carry the team-level tip numbers from the same team
            for o2 in by_game.get((r['date'], r['game']), []):
                if o2['team'] and o2['team'] == r.get('team'):
                    r['tip_raw'], r['tip_cal'] = o2['tip_raw'], o2['tip_cal']
        if r['fd_odds']:
            r['pnl_1'] = pnl(r['fd_odds'], r['result'])
        out.append(r)
        done.add((r['date'], r['game']))
    for k, v in by_game.items():
        if k not in done:
            out.extend(v)
    gr = collections.defaultdict(list)
    for r in out:
        gr[(r['date'], r['game'])].append(r)
    for v in gr.values():   # rule_pass is a game-level flag: recompute where the tip numbers are known
        if any(x['tip_cal'] for x in v) and not all(x['rule_pass'] for x in v):
            rp = rule_rows(v)
            for x in v:
                x['rule_pass'] = x['rule_pass'] or rp
    return fill_firsts(out)


# ---------- plan ----------
def slate_date():
    t = open(os.path.join(HERE, 'out', 'shortlist.md')).read()
    m = re.search(r'# NBA shortlist (\d{4}-\d{2}-\d{2})', t)
    return m.group(1) if m else None, t


def plan_rows(date):
    sd, txt = slate_date()
    if sd != date:
        sys.exit(f'out/shortlist.md is for {sd}, not {date}: run build_nba_tab.py --date {date} first')
    games = {}   # team -> (away, home)
    tips = {}    # away -> (away cal, away raw) from the shortlist (fallback)
    for m in re.finditer(r'^- (\S+) @ (\S+) [\d:]+ ET: .*?away wins tip (\d+)%.*?(?:raw tip (\d+)%)?$',
                         txt.split('## Tip-off', 1)[-1], re.M):
        a, h = m.group(1), m.group(2)
        games[a] = games[h] = (a, h)
        tips[a] = (int(m.group(3)) / 100, int(m.group(4)) / 100 if m.group(4) else None)
    C = [r for r in json.load(open(os.path.join(HERE, 'out', 'fb_candidates.json'))) if r.get('inj') != 'Out']
    by = collections.defaultdict(list)
    for r in C:
        if r['tm'] in games:
            by[games[r['tm']]].append(r)
    rows = []
    for (a, h), rs in by.items():
        top = sorted(rs, key=lambda r: -r['p_v2'])[:3]
        if len(top) < 3:
            continue
        for i, r in enumerate(top, 1):
            tc, tr = r.get('p_tip_team'), r.get('p_tip_team_raw')
            if tc is None:   # older fb_candidates: shortlist printed % (rounded)
                ac, ar = tips.get(a, (None, None))
                tc = ac if r['tm'] == a else (1 - ac if ac is not None else None)
                tr = (ar if r['tm'] == a else 1 - ar) if ar is not None else None
            p_raw = r.get('p_v2_tipraw')
            rows.append({k: '' for k in FIELDS} | dict(
                date=date, game=f'{a} @ {h}', rank=str(i), player=r['player'], p=str(round(r['p_v2'], 4)),
                tip_raw='' if tr is None else str(round(tr, 4)), tip_cal='' if tc is None else str(round(tc, 4)),
                team=r['tm'], p_raw='' if p_raw is None else str(round(p_raw, 4))))
    gr = collections.defaultdict(list)
    for r in rows:
        gr[r['game']].append(r)
    for v in gr.values():
        rp = rule_rows(v)
        for x in v:
            x['rule_pass'] = rp
    return rows


def plan(date, dry):
    new = plan_rows(date)
    old = load()
    keep_odds = {(r['date'], norm(r['player'])): r['fd_odds'] for r in old if r['date'] == date and r['fd_odds']}
    for r in new:
        r['fd_odds'] = keep_odds.get((date, norm(r['player'])), '')
    graded = {(r['date'], r['game']) for r in old if r['date'] == date and r['result']}
    new = [r for r in new if (r['date'], r['game']) not in graded]   # never overwrite a graded game
    rows = [r for r in old if not (r['date'] == date and not r['result'] and (r['date'], r['game']) not in graded)] + new
    games = collections.OrderedDict()
    for r in new:
        games.setdefault(r['game'], []).append(r)
    print(f'{date}: {len(new)} top-3 rows, {len(games)} games' + (' (dry run, log not written)' if dry else f' -> {LOG}'))
    for g, v in games.items():
        tc = [float(x['tip_cal']) for x in v if x['tip_cal']]
        fav = max(max(tc), 1 - min(tc)) if tc else 0
        print(f"  {g}: tip fav {100 * fav:.1f}% cal | rule {v[0]['rule_pass']} | " +
              ' / '.join(f"#{x['rank']} {x['player']} {x['team']} {100 * float(x['p']):.1f}%"
                         f"{' (raw ' + format(100 * float(x['p_raw']), '.1f') + '%)' if x['p_raw'] else ''}" for x in v))
    passing = [g for g, v in games.items() if v[0]['rule_pass'] == 'Y']
    print('Rule pass (play-list games): ' + (', '.join(passing) if passing else 'none'))
    if not dry:
        save(rows)
    return new


# ---------- FanDuel odds ----------
def odds(date, pairs, dry):
    rows = load()
    want = {norm(p): float(o) for p, o in pairs}
    hit = set()
    for r in rows:
        if r['date'] == date and norm(r['player']) in want:
            o = want[norm(r['player'])]
            r['fd_odds'] = str(int(o)) if o == int(o) else str(o)
            if r['result'] in ('W', 'L'):
                r['pnl_1'] = pnl(r['fd_odds'], r['result'])
            hit.add(norm(r['player']))
    for p, _ in pairs:
        print(f"  {p}: {'filled' if norm(p) in hit else 'not in the top 3 log for ' + date}")
    if not dry:
        save(rows)


# ---------- report ----------
def report(since, until):
    R = [r for r in load() if r['result'] in ('W', 'L') and since <= r['date'] <= until]

    def line(name, rs):
        n = len(rs)
        if not n:
            return f'| {name} | 0 | | | | |'
        h = sum(r['result'] == 'W' for r in rs)
        e = sum(float(r['p']) for r in rs)
        pr = [r for r in rs if r['fd_odds']]
        roi = (f"{100 * sum(float(pnl(r['fd_odds'], r['result'])) for r in pr) / len(pr):+.0f}%" if pr else '')
        return f'| {name} | {n} | {h} ({100 * h / n:.1f}%) | {100 * e / n:.1f}% | {len(pr)} | {roi} |'

    print(f'Top 3 log {since} to {until}: {len(R)} graded picks (Void left out). Expected = mean published p '
          f'(before {CUTOVER} that p used the raw, overconfident tip).')
    print('\n| Group | Bets | Hit | Expected | Priced (fd_odds) | ROI at fd_odds |\n|---|---|---|---|---|---|')
    for k in ('1', '2', '3'):
        print(line(f'Rank #{k}', [r for r in R if r['rank'] == k]))
    for rp in ('Y', 'N'):
        print(line(f'rule_pass {rp}, all ranks', [r for r in R if r['rule_pass'] == rp]))
        for k in ('1', '2', '3'):
            print(line(f'rule_pass {rp}, #{k}', [r for r in R if r['rule_pass'] == rp and r['rank'] == k]))
    print(line('rule_pass blank (no tip data)', [r for r in R if not r['rule_pass']]))
    bets = [r for r in R if r['rule_pass'] == 'Y' and r['rank'] == '1']
    live = [r for r in bets if r['date'] >= CUTOVER]
    tw = [r for r in R if r['tip_winner'] and r['tip_cal']]
    if tw:
        g = {(r['date'], r['game']): r for r in tw}
        fav_won = sum((float(r['tip_cal']) >= .5) == (r['tip_winner'] == r['team']) for r in g.values())
        print(f'\nTip: our calibrated favorite won {fav_won} of {len(g)} tips in these games.')
    print(f'\nRule bets (rule_pass Y, #1): {len(bets)} graded, {len(live)} since {CUTOVER}. '
          f'Recheck the 12/13 rule at 100 live bets ({max(0, 100 - len(live))} to go).')


# ---------- backfill ----------
def backfill(dry):
    import tip_calib as T
    rows = load()
    live = {(r[2], r[3]): r for r in T.live_rows('2026-11-04')}
    n = 0
    for r in rows:
        if r['tip_raw'] or r['date'] >= CUTOVER:
            continue
        lr = live.get((r['date'], r['game']))
        if not lr:
            continue
        q, g = lr[0], lr[7]
        a, h = r['game'].split(' @ ')
        tm = next((t for pid, t, *_ in g['pl'] if norm(g.get('nm', {}).get(pid, '')) == norm(r['player'])), None)
        if tm is None:
            continue
        qt = q if tm == a else 1 - q
        r['team'] = tm
        r['tip_raw'] = str(round(qt, 4))
        r['tip_cal'] = str(round(T.cal(qt, 0.5), 4))
        r['p_raw'] = r['p']   # published in the raw-tip era
        n += 1
    by_gt = {}
    for r in rows:   # a ranked player missing from the box (void): team-level tip numbers from his team or the opponent
        if r['tip_raw'] and r['team']:
            by_gt[(r['date'], r['game'], r['team'])] = (float(r['tip_raw']), float(r['tip_cal']))
    for r in rows:
        if r['tip_raw'] or not r['team'] or r['date'] >= CUTOVER:
            continue
        a, h = r['game'].split(' @ ')
        opp = h if r['team'] == a else a
        v = by_gt.get((r['date'], r['game'], r['team']))
        o = by_gt.get((r['date'], r['game'], opp))
        v = v or (o and (1 - o[0], 1 - o[1]))
        if v:
            r['tip_raw'], r['tip_cal'], r['p_raw'] = str(round(v[0], 4)), str(round(v[1], 4)), r['p']
            n += 1
    # rule_pass with the calibrated chances (tip_calib_bt.py map: the player's chance moves with his team's first chance)
    D = 0.31
    gr = collections.defaultdict(list)
    for r in rows:
        if r['date'] < CUTOVER and r['tip_raw']:
            gr[(r['date'], r['game'])].append(r)
    for (d, gm), v in gr.items():
        lr = live[(d, gm)]
        pf_a = lr[6]
        a = gm.split(' @ ')[0]
        best = None
        for r in v:
            qt, qc = float(r['tip_raw']), float(r['tip_cal'])
            pft = pf_a if r['team'] == a else 1 - pf_a
            pc = float(r['p']) * (pft - (qt - qc) * D) / pft
            best = pc if best is None or pc > best else best
        fav = max(max(float(r['tip_cal']) for r in v), 1 - min(float(r['tip_cal']) for r in v))
        rp = 'Y' if fav >= RULE_TIP and best >= RULE_P else 'N'
        for r in v:
            r['rule_pass'] = rp
    fill_firsts(rows)
    print(f'backfilled tip numbers on {n} rows; rule_pass on {sum(len(v) for v in gr.values())} rows '
          f'({sum(len(v) for v in gr.values() if v[0]["rule_pass"] == "Y") // 3} games pass); '
          f'first_scorer on {sum(bool(r["first_scorer"]) for r in rows)} of {len(rows)}')
    bad = [r for r in rows if r['result'] in ('W', 'L') and r['first_scorer']
           and (r['result'] == 'W') != (norm(r['first_scorer']) == norm(r['player']))]
    print(f'first_scorer vs result disagreements: {len(bad)}' + ''.join(f"\n  {r['date']} {r['game']} #{r['rank']} {r['player']} {r['result']} fs={r['first_scorer']}" for r in bad[:10]))
    if not dry:
        save(rows)


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    cmd, dry = a[0], '--dry-run' in a
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    import datetime as dt
    today = dt.datetime.now(dt.timezone(dt.timedelta(hours=-5))).date().isoformat()
    if cmd == 'plan':
        plan(opt('--date', today), dry)
    elif cmd == 'odds':
        pairs = []
        if opt('--csv'):
            pairs = [(r['player'], r['odds']) for r in csv.DictReader(open(opt('--csv')))]
        skip = {opt('--date'), opt('--csv')}
        for x in a[1:]:
            if '=' in x and x not in skip:
                p, o = x.rsplit('=', 1)
                pairs.append((p.strip(), o.strip().replace('+', '')))
        odds(opt('--date', today), pairs, dry)
    elif cmd == 'report':
        report(opt('--since', '2026-11-04'), opt('--until', '9999'))
    elif cmd == 'backfill':
        backfill(dry)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
