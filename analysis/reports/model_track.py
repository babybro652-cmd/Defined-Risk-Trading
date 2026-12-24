"""One tracking log format for every model (Tim 12/13/26: "track all data relevant on each model so we can tweak,
like the first basket model"). Modeled on analysis/nba/top3_track.py.

Every pick is one row in its sport's log (LOGS below), with the model inputs that matter, the model chance, fair,
take-at, the real book price when known (Tim's slips / board screenshots), the result and P&L at the real price.

Columns (FIELDS):
  date        YYYY-MM-DD (game date)
  sport       NFL, NBA, NHL, NCAAB, NCAAF, Soccer, Underdog, CS2
  model       model key, e.g. nfl_first_td, nfl_anytime_td, nfl_2td, nfl_either, cbb_spread, cbb_ml, nhl_sog (MODELS)
  game        "AWAY @ HOME"
  market      FanDuel market words ("First TD", "Anytime TD", "Spread", "Moneyline", "3+ SOG", ...)
  pick        player / side with line ("Kyren Williams", "Radford +19.5", "Over 150.5")
  line        number when the market has one (spread, total, prop line)
  rank        model rank inside the game (1 = top pick), blank when n/a
  inputs      the model inputs that matter, "k=v; k=v" (team_first=0.49; share=0.26; bpi=91.7; fair_line=+15.2; gap=4.3)
  model_p     model chance 0-1 (the honest hit chance we quote Tim)
  fair        fair American price (1 / model_p)
  take_at     our take-at price (fair x1.2 for longshots, model rules otherwise)
  book_price  real price Tim saw / bet (American), blank if unknown
  stake       $ placed (blank = not placed)
  placed      Yes / Pick / No
  result      W / L / Void / Push, blank until graded
  actual      what happened (first TD scorer, final score, stat line)
  pnl_1       $1 flat at book_price when graded and priced (W: profit, L: -1, Void/Push: 0)
  source      live / backfill:<where>

CLI (any sport):
  python3 analysis/reports/model_track.py add --sport NFL --model nfl_first_td --date 2026-12-14 --game "BUF @ NE" \
      --market "First TD" --pick "James Cook" --rank 1 --p 0.154 --inputs "team_first=0.52; share=0.30" [--book +450]
  python3 analysis/reports/model_track.py odds  --sport NFL --date 2026-12-14 "James Cook=+500" "Radford +19.5=-110"
  python3 analysis/reports/model_track.py grade --sport NFL --date 2026-12-14 "James Cook=L" "Radford +19.5=W:lost 70-85"
  python3 analysis/reports/model_track.py placed --sport NCAAB --date 2026-12-13 "Radford +19.5=0.75"
  python3 analysis/reports/model_track.py report [--sport NFL] [--since 2026-12-01]
  python3 analysis/reports/model_track.py import-tracker   # backfill from the Bet Tracker snapshot (reports/data/bets_snapshot.csv)

Pick matching in odds/grade/placed: case-insensitive substring of the pick text, same date (and --model if given).
The combined weekly report is analysis/reports/model_scorecard.py.
"""
import argparse, csv, datetime, math, os, re, sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
A = os.path.join(ROOT, 'analysis')
SNAP = os.path.join(HERE, 'data', 'bets_snapshot.csv')

FIELDS = ['date', 'sport', 'model', 'game', 'market', 'pick', 'line', 'rank', 'inputs', 'model_p', 'fair', 'take_at',
          'book_price', 'stake', 'placed', 'result', 'actual', 'pnl_1', 'source']

LOGS = {
    'NFL': os.path.join(A, 'nfl', 'out', 'nfl_track.csv'),
    'NBA': os.path.join(A, 'nba', 'out', 'props_track.csv'),       # NOT first basket #1-#3 (that is top3_log.csv)
    'NHL': os.path.join(A, 'nhl', 'out', 'nhl_track.csv'),
    'NCAAB': os.path.join(A, 'ncaab', 'out', 'cbb_track.csv'),
    'NCAAF': os.path.join(A, 'ncaaf', 'out', 'cfb_track.csv'),
    'Soccer': os.path.join(A, 'ucl', 'out', 'soccer_track.csv'),
    'Underdog': os.path.join(A, 'underdog', 'streaks_track.csv'),
}

# model key -> (label, recheck at N graded picks)
MODELS = {
    'nfl_first_td': ('NFL first TD (chain), #1-#2 per game', 100),
    'nfl_anytime_td': ('NFL anytime TD (v2)', 100),
    'nfl_2td': ('NFL 2+ TDs (Poisson)', 100),
    'nfl_either': ('NFL either-player first TD', 60),
    'nfl_ftd_combo': ('NFL first TD combos ($0.10)', 100),
    'nfl_props': ('NFL player props (receptions, yards)', 50),
    'nfl_sides': ('NFL spread / total', 50),
    'nfl_kym': ('NFL Keep Your Million', 20),
    'nfl_parlay': ('NFL parlays / SGP', 30),
    'nfl_live_parlay': ('NFL halftime live parlays (live_parlay.py)', 30),
    'nba_points': ('NBA points', 60),
    'nba_threes': ('NBA threes', 60),
    'nba_method': ('NBA method of first basket', 100),
    'nba_fb_combo': ('NBA first basket combos ($0.10)', 100),
    'nba_method_combo': ('NBA method combos ($0.10)', 100),
    'nba_team_fb': ('NBA team first basket', 150),
    'nba_fb_placed': ('NBA first basket, Tim placed', 60),
    'nba_parlay': ('NBA parlays', 60),
    'nba_live_parlay': ('NBA halftime live parlays (live_parlay.py)', 30),
    'nba_streaks': ('Underdog Streaks NBA props', 50),
    'nhl_anytime_goal': ('NHL anytime goal', 100),
    'nhl_first_goal': ('NHL first goal', 100),
    'nhl_sog': ('NHL SOG', 100),
    'nhl_parlay': ('NHL parlays', 30),
    'cbb_spread': ('CBB spreads (BPI)', 100),
    'cbb_total': ('CBB totals', 40),
    'cbb_ml': ('CBB moneylines (BPI)', 50),
    'cbb_parlay': ('CBB parlays', 20),
    'cbb_props': ('CBB props (dropped 11/15)', 100),
    'cfb_spread': ('CFB spreads (FPI)', 60),
    'cfb_td': ('CFB TD props', 40),
    'cfb_other': ('CFB other', 20),
    'soccer_goal': ('Soccer anytime / first goal', 60),
    'soccer_sot': ('Soccer SOT', 60),
    'soccer_team': ('Soccer totals / BTTS / corners / ML', 60),
    'soccer_parlay': ('Soccer parlays', 20),
    'ud_streaks': ('Underdog Streaks (any sport)', 50),
    'cs2_props': ('CS2 kills / HS (Underdog)', 60),
}


# ---------------------------------------------------------------- prices
def to_dec(a):
    a = float(a)
    return 1 + a / 100 if a > 0 else 1 + 100 / -a


def implied(a):
    return 1 / to_dec(a)


def american(p):
    if not p or p <= 0 or p >= 1:
        return ''
    return f'+{round(100 * (1 - p) / p)}' if p < 0.5 else f'-{round(100 * p / (1 - p))}'


# longshot markets price take-at as fair DECIMAL x1.2 (first basket, first TD, either, 2+ TD, combos, first goal);
# the rest stretch the profit x1.2 (TD model v2 rule: +300 fair -> +360; -150 fair -> -125)
DEC_MODELS = ('nfl_first_td', 'nfl_either', 'nfl_2td', 'nfl_ftd_combo', 'nba_method', 'nba_fb_combo', 'nba_method_combo',
              'nba_team_fb', 'nba_fb_placed', 'nhl_first_goal', 'soccer_goal', 'nba_live_parlay', 'nfl_live_parlay')


def take_at(p, mult=1.2, decimal=False):
    """Take-at price for chance p. decimal=True: fair decimal x mult; else profit x mult."""
    if not p or p <= 0 or p >= 1:
        return ''
    prof = (1 / p) * mult - 1 if decimal else (1 / p - 1) * mult
    return f'+{round(prof * 100)}' if prof >= 1 else f'-{round(100 / prof)}'


def price_num(s):
    s = str(s or '').strip().replace('−', '-')
    m = re.fullmatch(r'([+-]?\d+(?:\.\d+)?)', s)
    if not m:
        return None
    v = float(m.group(1))
    return v if abs(v) >= 100 else None


def pnl(result, book):
    b = price_num(book)
    if result in ('Void', 'Push'):
        return '0.00' if b is not None else ''
    if result not in ('W', 'L') or b is None:
        return ''
    return f'{to_dec(b) - 1:.2f}' if result == 'W' else '-1.00'


# ---------------------------------------------------------------- io
def read(path):
    if not os.path.exists(path):
        return []
    return list(csv.DictReader(open(path)))


def write(path, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    rows.sort(key=lambda r: (r['date'], r['model'], r['game'], int(r['rank']) if str(r.get('rank', '')).isdigit() else 99, r['pick']))
    with open(path, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS, extrasaction='ignore')
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, '') for k in FIELDS})


def norm(s):
    return re.sub(r'[^a-z0-9+.\- ]', '', str(s).lower()).strip()


def make_row(**kw):
    r = {k: '' for k in FIELDS}
    r.update({k: ('' if v is None else v) for k, v in kw.items() if k in FIELDS})
    p = kw.get('model_p')
    if p not in (None, ''):
        p = float(p)
        r['model_p'] = f'{p:.4f}'
        r['fair'] = r['fair'] or american(p)
        r['take_at'] = r['take_at'] or take_at(p, decimal=r['model'] in DEC_MODELS)
    r['pnl_1'] = pnl(r['result'], r['book_price'])
    return r


def upsert(sport, new_rows, replace_ungraded=True):
    """Add rows; a new row replaces an UNGRADED row with the same date, model, game and pick (keeps book_price,
    stake and placed if the new row has none). Graded rows are never touched."""
    path = LOGS[sport]
    rows = read(path)
    idx = {(r['date'], r['model'], norm(r['game']), norm(r['pick'])): i for i, r in enumerate(rows)}
    added = 0
    for n in new_rows:
        k = (n['date'], n['model'], norm(n['game']), norm(n['pick']))
        if k in idx:
            old = rows[idx[k]]
            if old.get('result') or not replace_ungraded:
                continue
            for f in ('book_price', 'stake', 'placed'):
                if not n.get(f) and old.get(f):
                    n[f] = old[f]
            n['pnl_1'] = pnl(n['result'], n['book_price'])
            rows[idx[k]] = n
        else:
            rows.append(n); idx[k] = len(rows) - 1; added += 1
    write(path, rows)
    return added


def _match(rows, date, needle, model=None):
    nd = norm(needle)
    return [r for r in rows if r['date'] == date and nd in norm(r['pick']) and (not model or r['model'] == model)]


def set_field(sport, date, pairs, field, model=None):
    path = LOGS[sport]
    rows = read(path)
    for pair in pairs:
        if '=' not in pair:
            print('skip (need pick=value):', pair); continue
        needle, val = pair.rsplit('=', 1)
        hit = _match(rows, date, needle.strip(), model)
        if not hit:
            print(f'no {sport} row on {date} matching "{needle}"'); continue
        if not model and len({r['model'] for r in hit}) > 1:
            # 12/24 audit: "Kyren Williams=+450" also hits his anytime, 2+ TD, either and combo rows
            print(f'WARNING: "{needle}" matches {len(hit)} rows across models {sorted({r["model"] for r in hit})}; '
                  f'pass --model to set only one market')
        for r in hit:
            if field == 'result':
                res, _, act = val.partition(':')
                r['result'] = res.strip(); r['actual'] = act.strip() or r['actual']
            elif field == 'placed':
                r['stake'] = val.strip(); r['placed'] = 'Yes'
            else:
                r[field] = val.strip()
            r['pnl_1'] = pnl(r['result'], r['book_price'])
            print(f"{sport} {date} {r['model']} {r['pick']}: {field} = {val}")
    write(path, rows)


# ---------------------------------------------------------------- report
def summarize(rows):
    """rows: dicts with model_p (0-1 or ''), result, book_price, placed. Returns stats dict."""
    rows = [r for r in rows if r.get('placed') != 'Parlay leg']     # legs are scored in leg_edges()
    g = [r for r in rows if r.get('result') in ('W', 'L')]
    n = len(g); w = sum(r['result'] == 'W' for r in g)
    wp = [r for r in g if r.get('model_p') not in ('', None)]
    exp = sum(float(r['model_p']) for r in wp)
    pr = [r for r in g if price_num(r.get('book_price')) is not None and str(r.get('placed', '')).lower().startswith('y')]
    pl = sum((to_dec(price_num(r['book_price'])) - 1) if r['result'] == 'W' else -1 for r in pr)
    pa = [r for r in g if price_num(r.get('book_price')) is not None]
    pla = sum((to_dec(price_num(r['book_price'])) - 1) if r['result'] == 'W' else -1 for r in pa)
    return dict(n=n, w=w, n_p=len(wp), hit_p=sum(r['result'] == 'W' for r in wp), exp=exp, n_real=len(pr), pnl_real=pl,
                n_priced=len(pa), pnl_priced=pla, pending=sum(1 for r in rows if not r.get('result')))


def fmt(label, s, recheck=None):
    if not s['n'] and not s['pending']:
        return None
    hv = (f"{s['hit_p']}/{s['n_p']} hit {s['hit_p'] / s['n_p'] * 100:.0f}% vs exp {s['exp'] / s['n_p'] * 100:.0f}%"
          if s['n_p'] else f"{s['w']}-{s['n'] - s['w']} (no model %)")
    roi = (f"real ${s['pnl_real']:+.2f} on {s['n_real']} (ROI {s['pnl_real'] / s['n_real'] * 100:+.0f}%)" if s['n_real'] else 'real: none priced')
    if s['n_priced'] > s['n_real']:
        roi += f"; all priced {s['n_priced']} ROI {s['pnl_priced'] / s['n_priced'] * 100:+.0f}%"
    flag = ''
    if recheck:
        flag = f'  RECHECK NOW ({s["n"]} >= {recheck})' if s['n'] >= recheck else f'  recheck at {recheck} ({s["n"]} so far)'
    return f"{label}: {s['n']} graded ({s['w']}-{s['n'] - s['w']}), {hv}; {roi}; pending {s['pending']}{flag}"


def report(sport=None, since=None):
    out = []
    for sp, path in LOGS.items():
        if sport and sp != sport:
            continue
        rows = [r for r in read(path) if not since or r['date'] >= since]
        by = defaultdict(list)
        for r in rows:
            by[r['model']].append(r)
        for m in sorted(by):
            lab, rc = MODELS.get(m, (m, 100))
            line = fmt(f'{sp} {lab}', summarize(by[m]), rc)
            if line:
                out.append(line)
    return out


def leg_edges(rows):
    """Parlay legs Tim placed: our chance x real decimal price - 1, averaged (negative = book price shorter than our fair)."""
    lg = [r for r in rows if r.get('placed') == 'Parlay leg' and r.get('model_p') and price_num(r.get('book_price')) is not None]
    if not lg:
        return None
    e = [float(r['model_p']) * to_dec(price_num(r['book_price'])) - 1 for r in lg]
    return len(lg), sum(e) / len(e), sum(x > 0 for x in e)


# ---------------------------------------------------------------- backfill from the Bet Tracker snapshot
FAIR_RE = re.compile(r'fair (?:about )?([+-]\d{3,5})', re.I)
PCT_RE = re.compile(r'(?:est(?:imate)?|ours|our|model|chance|chain model|est\.)\s*(?:chance\s*)?(\d{1,2}(?:\.\d)?)%', re.I)
TAKE_RE = re.compile(r'take(?:-at| at)? ([+-]\d{3,5})', re.I)


def tracker_model(sport, bt, pick):
    b = bt.lower(); p = pick.lower()
    if 'parlay' in b or 'sgp' in b or 'round robin' in b:
        return {'NFL': 'nfl_parlay', 'NBA': 'nba_parlay', 'NHL': 'nhl_parlay', 'UCL': 'soccer_parlay', 'Soccer': 'soccer_parlay'}.get(sport, 'other_parlay')
    if sport == 'NFL':
        if 'either' in b:
            return 'nfl_either'
        if b == 'first td':
            return 'nfl_first_td'
        if b == 'anytime td':
            return 'nfl_anytime_td'
        if '2+' in b:
            return 'nfl_2td'
        if b in ('spread', 'total', 'moneyline'):
            return 'nfl_sides'
        if 'million' in b or 'kym' in b:
            return 'nfl_kym'
        return 'nfl_props'
    if sport == 'NBA':
        if 'method' in b:
            return 'nba_method'
        if b == 'team first basket':
            return 'nba_team_fb'
        if b.startswith('first basket'):
            return 'nba_fb_placed'
        if 'three' in b:
            return 'nba_threes'
        if 'point' in b:
            return 'nba_points'
        return 'nba_other'
    if sport == 'NHL':
        return {'anytime goal': 'nhl_anytime_goal', 'first goal': 'nhl_first_goal'}.get(b, 'nhl_sog' if 'sog' in b or 'shots' in b else 'nhl_other')
    if sport == 'NCAAB':
        return {'spread': 'cbb_spread', 'total': 'cbb_total', 'moneyline': 'cbb_ml'}.get(b, 'cbb_props')
    if sport == 'NCAAF':
        if 'td' in b:
            return 'cfb_td'
        return 'cfb_spread' if b == 'spread' else 'cfb_other'
    if sport in ('UCL', 'Soccer'):
        if 'goal' in b and 'total' not in b:
            return 'soccer_goal'
        if 'sot' in b or 'shots on target' in b:
            return 'soccer_sot'
        return 'soccer_team'
    return None


def tracker_rows(snap=SNAP, models=None):
    """Bet Tracker rows -> track rows (source backfill:tracker). Dropped rows are skipped."""
    out = []
    if not os.path.exists(snap):
        return out
    for r in csv.reader(open(snap)):
        r = (r + [''] * 9)[:9]
        d, sport, ev, bt, pk, odds, stake, placed, res = [x.strip() for x in r]
        if d == 'Date' or not sport or placed == 'Dropped':
            continue
        try:
            dt = datetime.datetime.strptime(d, '%m/%d/%y').date().isoformat()
        except ValueError:
            continue
        sp = 'Soccer' if sport in ('UCL', 'Soccer') else sport
        if sp not in LOGS:
            continue
        m = tracker_model(sport, bt, pk)
        if not m or (models and m not in models):
            continue
        if m == 'nba_fb_placed' and placed != 'Yes':
            continue                      # first basket picks are tracked in nba/out/top3_log.csv
        p = None
        mm = PCT_RE.search(pk)
        if mm:
            p = float(mm.group(1)) / 100
        else:
            fm = FAIR_RE.search(pk)
            if fm:
                p = implied(fm.group(1))
        tk = TAKE_RE.search(pk)
        res = {'Win': 'W', 'Loss': 'L', 'Push': 'Push'}.get(res, res)
        st = stake.replace('$', '').strip()
        book = odds if placed == 'Yes' else ''
        inputs = f'tracker_odds={odds}' if odds and placed != 'Yes' else ''
        game = ev.replace(' at ', ' @ ')
        out.append(make_row(date=dt, sport=sp, model=m, game=game, market=bt, pick=pk[:160], model_p=p,
                            take_at=tk.group(1) if tk else '', book_price=book, stake=st if placed == 'Yes' else '',
                            placed=placed, result=res if res in ('W', 'L', 'Void', 'Push') else '', inputs=inputs,
                            source='backfill:tracker'))
    return out


def import_tracker(models=None):
    rows = tracker_rows(models=models)
    by = defaultdict(list)
    for r in rows:
        by[r['sport']].append(r)
    for sp, rs in by.items():
        # tracker rows are the record of what was logged: replace every earlier tracker-sourced row for that sport
        path = LOGS[sp]
        keep = [r for r in read(path) if r.get('source') != 'backfill:tracker' or (models and r['model'] not in models)]
        write(path, keep)
        n = upsert(sp, rs, replace_ungraded=False)
        print(f'{sp}: {n} tracker rows -> {path}')


# ---------------------------------------------------------------- cli
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    a = sub.add_parser('add')
    for k in ('sport', 'model', 'date', 'game', 'market', 'pick'):
        a.add_argument('--' + k, required=True)
    for k in ('line', 'rank', 'inputs', 'p', 'fair', 'take', 'book', 'stake', 'placed', 'actual'):
        a.add_argument('--' + k, default='')
    for c in ('odds', 'grade', 'placed'):
        s = sub.add_parser(c)
        s.add_argument('--sport', required=True); s.add_argument('--date', required=True); s.add_argument('--model', default=None)
        s.add_argument('pairs', nargs='+')
    r = sub.add_parser('report'); r.add_argument('--sport'); r.add_argument('--since')
    sub.add_parser('import-tracker')
    x = ap.parse_args()
    if x.cmd == 'add':
        row = make_row(date=x.date, sport=x.sport, model=x.model, game=x.game, market=x.market, pick=x.pick, line=x.line,
                       rank=x.rank, inputs=x.inputs, model_p=x.p or None, fair=x.fair, take_at=x.take, book_price=x.book,
                       stake=x.stake, placed=x.placed or ('Yes' if x.stake else 'Pick'), actual=x.actual, source='live')
        upsert(x.sport, [row]); print('logged', x.sport, x.model, x.pick)
    elif x.cmd == 'odds':
        set_field(x.sport, x.date, x.pairs, 'book_price', x.model)
    elif x.cmd == 'grade':
        set_field(x.sport, x.date, x.pairs, 'result', x.model)
    elif x.cmd == 'placed':
        set_field(x.sport, x.date, x.pairs, 'placed', x.model)
    elif x.cmd == 'report':
        print('\n'.join(report(x.sport, x.since)) or 'no rows')
    elif x.cmd == 'import-tracker':
        import_tracker()


if __name__ == '__main__':
    main()
