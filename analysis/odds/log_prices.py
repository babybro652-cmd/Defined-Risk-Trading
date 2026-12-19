"""Fill real FanDuel prices into our tracking logs at plan time, plus a MARKET CHECK (Tim approved 12/16/26).

Goal: fix the price leak (Tim's NFL legs ran about 15% below fair) and test a hit-rate filter: does the market agree
with our pick? SHOWN AND TRACKED ONLY. It never changes a pick, a rank, a fair price or the play list.

Run right after the picks are built (NBA STEP 1 and STEP 2, NFL Thu / Sat / Sun inactives runs):
  python3 analysis/odds/log_prices.py --sport nba --date 2026-12-16            # writes logs + market_check.csv
  python3 analysis/odds/log_prices.py --sport nfl --date 2026-12-21 --dry-run  # prints only, writes nothing

What it reads (our picks for --date):
  NBA  out/top3_log.csv (first basket #1-#3)       -> fills fd_odds (FanDuel First Basket)
       out/props_track.csv nba_points / nba_threes / nba_team_fb -> fills book_price when blank and not placed
       out/guard_track.csv (game: First Basket, team: First Team Basket) -> fills fd_price when blank
       out/dd_log.csv (no price column)          -> market_check.csv only
  NFL  out/nfl_track.csv nfl_first_td / nfl_anytime_td / nfl_2td / nfl_props -> fills book_price when blank, not placed
Not on the free feed (market_check says "no market"): method of first basket, either-player first TD, combos.

Market check (analysis/odds/out/market_check.csv, one row per pick per run, reruns replace the same date+sport):
  our_p, fair, take_at          from our log
  fd_price, fd_vs_take          FanDuel price now; TAKE = at or longer than our take-at, SHORT = below it
  best_price, best_book         best price among free books (sportsbooks only, not DFS / prediction markets)
  mkt_p, mkt_fair, n_books      market consensus no-vig chance, FanDuel excluded:
                                - two-way props (O/U): each book's own no-vig over chance, averaged
                                - one-way (anytime TD with no Under): median implied of books / 1.06
                                - n-way (first basket, first TD, team first basket): each book's prices normalized
                                  to 100% across the event (200% for team first basket), books covering 70%+ of
                                  the field only, averaged
                                This is a consensus, NOT the Unabated Line (paid tiers only).
  gap                           our_p - mkt_p in percentage points
  flag                          AGREE / DISAGREE (market well below us) / MKT HIGHER (market above us) / NO MARKET
                                DISAGREE: mkt_p < 0.85 x our_p when our_p < 30%, else 7+ points below us.
  bet_link                      FanDuel Gambly deeplink with Tim's partner code (utm_campaign)

Bet links: the NBA play list (out/play_list_<date>.md) and analysis/odds/out/bet_links_<sport>_<date>.md get a
"Bet links" section (replaced on rerun) so Tim places from the tagged links (counts toward the free-tier traffic target).
"""
import argparse, csv, datetime, os, re, statistics, subprocess, sys
from collections import defaultdict
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
A = os.path.join(ROOT, 'analysis')
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(A, 'reports'))
import unabated as U  # noqa: E402

OUT = os.path.join(HERE, 'out')
MC = os.path.join(OUT, 'market_check.csv')
ET = ZoneInfo('America/New_York')
FD = 2   # FanDuel marketSourceId (GET /market/nba/props/sources, 12/16/26); re-checked at run time
# books that are not real sportsbook prices for "best price" (DFS pick'em and prediction markets)
NOT_BOOKS = {'PrizePicks', 'Underdog Fantasy', 'DraftKings Pick6', 'Kalshi', 'Polymarket', 'Polymarket US',
             'Underdog Prediction Market', 'Prophet Exchange', 'Novig'}
# DFS pick'em prices are fixed payouts, not odds: keep them out of the consensus too
NOT_CONSENSUS = {'PrizePicks', 'Underdog Fantasy', 'DraftKings Pick6'}

BT = {'fb': 158, 'team_fb': 159, 'pts': 73, 'threes': 69, 'dd': 330, 'ftd': 95, 'atd': 216, 'rec': 15}
NWAY = {'fb': 1, 'team_fb': 2, 'ftd': 1}           # n-way markets, field sums to this many winners
LABEL = {'nba_fb_top3': 'First basket', 'nba_points': 'Points', 'nba_threes': 'Threes', 'nba_team_fb': 'Team first basket',
         'nba_guard_game': 'First basket (guard track)', 'nba_guard_team': 'Team first basket (guard track)',
         'nba_dd': 'Double-double', 'nfl_first_td': 'First TD', 'nfl_anytime_td': 'Anytime TD', 'nfl_2td': '2+ TDs',
         'nfl_props': 'Receptions'}
MC_FIELDS = ['checked_at', 'date', 'sport', 'log', 'model', 'game', 'pick', 'market', 'points', 'our_p', 'fair',
             'take_at', 'fd_price', 'fd_vs_take', 'best_price', 'best_book', 'mkt_p', 'mkt_fair', 'n_books', 'gap',
             'flag', 'bet_link', 'note']


def game_filter(lines, game):
    """12/19 fix: name_key (last name + first initial) collides across games on one date (Javonte vs Jameson
    Williams, Kyren vs another K. Williams, Chase Brown). Keep only lines whose event name has both team
    abbreviations as whole words. If none match and the name hits more than one event, return nothing."""
    if not lines or not game:
        return lines
    toks = [t for t in re.split(r'[@/ ]+|\bat\b|\bvs\.?\b', game.upper()) if t]
    def ok(l):
        words = set(re.findall(r'[A-Z]+', (l.get('event') or '').upper()))
        return all(t in words for t in toks)
    hit = [l for l in lines if ok(l)]
    if hit:
        return hit
    return lines if len({l['event_id'] for l in lines}) == 1 else []


# ---------------------------------------------------------------- board
class Board:
    def __init__(self, league, keys, dry=False):
        self.league = league
        self.src = U.sources(league, 'props')
        fd = U.fanduel_id(league, 'props')
        self.fd = fd if fd is not None else FD
        ppl = U.people(league, 'props')
        self.pname = {pid: f"{p.get('firstName', '')} {p.get('lastName', '')}".strip() for pid, p in ppl.items()}
        data = U.odds(league, 'props', sorted({BT[k] for k in keys}))
        self.lines = [l for l in U.iter_lines(data, phases=('pregame',)) if l['period'] == 1]
        self.updated = data.get('lastUpdated') if data else None
        for l in self.lines:
            st = l.get('start')
            l['date'] = (datetime.datetime.fromisoformat(st.replace('Z', '+00:00')).astimezone(ET).date().isoformat()
                         if st else '')
            l['name'] = self.pname.get(l['person_id'], '')
            l['key'] = U.name_key(l['name'])
            l['bookname'] = self.src.get(l['book'], str(l['book']))

    def select(self, mkt, date, player, points=None, side=0, game=None):
        bt = BT[mkt]
        k = U.name_key(player)
        out = [l for l in self.lines if l['bet_type'] == bt and l['date'] == date and l['key'] == k
               and l['side_index'] == side]
        out = game_filter(out, game)
        # 12/19 PM fix: same initial + last name in ONE game (Bijan vs Brian Robinson, ATL@WAS) -> keep the full-name match
        if len({l['person_id'] for l in out}) > 1:
            full = [l for l in out if U.name_key(l['name']) == k and
                    re.sub(r'[^a-z]', '', l['name'].lower().replace(' jr', '').replace(' sr', '').replace(' iii', '').replace(' ii', ''))
                    == re.sub(r'[^a-z]', '', player.lower().replace(' jr', '').replace(' sr', '').replace(' iii', '').replace(' ii', ''))]
            out = full if full else []
        if points is not None:
            out = [l for l in out if l['points'] is not None and abs(float(l['points']) - points) < 1e-6]
        return out

    def market_p(self, mkt, date, player, points=None, game=None):
        """Consensus no-vig chance (FanDuel excluded) -> (p, n_books, method)."""
        bt = BT[mkt]
        mine = self.select(mkt, date, player, points, 0, game)
        if not mine:
            return None, 0, ''
        ev = mine[0]['event_id']
        if mkt in NWAY:
            field = [l for l in self.lines if l['bet_type'] == bt and l['event_id'] == ev and l['side_index'] == 0
                     and not l['alt']]
            by = defaultdict(dict)
            for l in field:
                by[l['book']][l['person_id']] = l['price']
            mx = max(len(v) for v in by.values())
            ps = []
            for b, v in by.items():
                if b == self.fd or self.src.get(b) in NOT_CONSENSUS or len(v) < 0.7 * mx:
                    continue
                pid = mine[0]['person_id']
                if pid not in v:
                    continue
                tot = sum(U.implied(x) for x in v.values())
                ps.append(U.implied(v[pid]) / tot * NWAY[mkt])
            return (sum(ps) / len(ps), len(ps), 'n-way') if ps else (None, 0, '')
        unders = self.select(mkt, date, player, points, 1, game)
        ov = {l['book']: l['price'] for l in mine}
        un = {l['book']: l['price'] for l in unders}
        ps = [U.no_vig([ov[b], un[b]])[0] for b in ov if b in un and b != self.fd
              and self.src.get(b) not in NOT_CONSENSUS]
        if ps:
            return sum(ps) / len(ps), len(ps), 'two-way'
        one = [U.implied(p) for b, p in ov.items() if b != self.fd and self.src.get(b) not in NOT_CONSENSUS]
        if one:
            return min(statistics.median(one) / 1.06, 0.99), len(one), 'one-way'
        return None, 0, ''


# ---------------------------------------------------------------- picks
def rd(path):
    return list(csv.DictReader(open(path))) if os.path.exists(path) else []


def clean_name(s):
    s = re.sub(r'\(.*?\)', '', s or '')
    s = re.sub(r"(?<![\w'])(OUT|Q|D|GTD)(?![\w'])", '', s)   # 12/19: keep the D in D'Andre
    s = re.sub(r'\s+[A-Z]{2,4}$', '', s.strip())   # trailing team abbr ("Bucky Irving TB")
    return ' '.join(s.split())


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def picks_nba(date):
    P = []
    for r in rd(os.path.join(A, 'nba', 'out', 'top3_log.csv')):
        if r['date'] == date:
            P.append(dict(log='top3_log', model='nba_fb_top3', game=r['game'], pick=r['player'], player=r['player'],
                          mkt='fb', points=None, our_p=f(r['p']), take=None, ref=r))
    for r in rd(os.path.join(A, 'nba', 'out', 'props_track.csv')):
        if r['date'] != date:
            continue
        m = None
        if r['model'] in ('nba_points', 'nba_threes'):
            m = re.match(r'(.+?)\s+(\d+)\+\s*(points|pts|threes|3s)', r['pick'], re.I)
            if m:
                P.append(dict(log='props_track', model=r['model'], game=r['game'], pick=r['pick'],
                              player=clean_name(m.group(1)), mkt='pts' if r['model'] == 'nba_points' else 'threes',
                              points=int(m.group(2)) - 0.5, our_p=f(r['model_p']), take=r['take_at'], ref=r))
        elif r['model'] == 'nba_team_fb':
            m = re.search(r'(?:#\d:\s*)?([A-Z][\w.\'-]+(?: [A-Z][\w.\'-]+)+)', r['pick'].split(':', 1)[-1])
            if m:
                P.append(dict(log='props_track', model=r['model'], game=r['game'], pick=r['pick'][:60],
                              player=m.group(1), mkt='team_fb', points=None, our_p=f(r['model_p']),
                              take=r['take_at'], ref=r))
        elif r['model'] in ('nba_method', 'nba_fb_combo', 'nba_method_combo'):
            P.append(dict(log='props_track', model=r['model'], game=r['game'], pick=r['pick'], player='', mkt=None,
                          points=None, our_p=f(r['model_p']), take=r['take_at'], ref=r))
    for r in rd(os.path.join(A, 'nba', 'out', 'guard_track.csv')):
        if r['date'] == date:
            P.append(dict(log='guard_track', model='nba_guard_' + r['scope'], game=r['game'], pick=r['player'],
                          player=r['player'], mkt='fb' if r['scope'] == 'game' else 'team_fb', points=None,
                          our_p=(f(r['model_pct']) or 0) / 100 or None, take=r['take_at'], ref=r))
    for r in rd(os.path.join(A, 'nba', 'out', 'dd_log.csv')):
        if r['date'] == date:
            P.append(dict(log='dd_log', model='nba_dd', game=r['game'], pick=r['player'] + ' double-double',
                          player=r['player'], mkt='dd', points=0.5, our_p=(f(r['dd_pct']) or 0) / 100 or None,
                          take=r['take_at'], ref=r))
    return P


def picks_nfl(date):
    P = []
    for r in rd(os.path.join(A, 'nfl', 'out', 'nfl_track.csv')):
        if r['date'] != date:
            continue
        mk = {'nfl_first_td': ('ftd', None), 'nfl_anytime_td': ('atd', 0.5), 'nfl_2td': ('atd', 1.5)}.get(r['model'])
        if mk:
            P.append(dict(log='nfl_track', model=r['model'], game=r['game'], pick=r['pick'], player=clean_name(r['pick']),
                          mkt=mk[0], points=mk[1], our_p=f(r['model_p']), take=r['take_at'], ref=r))
        elif r['model'] == 'nfl_props':
            m = re.match(r'(.+?)\s+(\d+)\+\s*receptions', r['pick'], re.I)
            if m:
                P.append(dict(log='nfl_track', model=r['model'], game=r['game'], pick=r['pick'],
                              player=clean_name(m.group(1)), mkt='rec', points=int(m.group(2)) - 0.5,
                              our_p=f(r['model_p']), take=r['take_at'], ref=r))
        elif r['model'] in ('nfl_either', 'nfl_ftd_combo'):
            P.append(dict(log='nfl_track', model=r['model'], game=r['game'], pick=r['pick'], player='', mkt=None,
                          points=None, our_p=f(r['model_p']), take=r['take_at'], ref=r))
    return P


# ---------------------------------------------------------------- check
def take_at_dec(p):
    return U.fmt((1 / p) * 1.2 * 100 - 100) if p and (1 / p) * 1.2 >= 2 else ''


def flag_for(our, mkt):
    if mkt is None or our is None:
        return 'NO MARKET'
    if our < 0.30:
        if mkt < 0.85 * our:
            return 'DISAGREE'
        if mkt > 1.15 * our:
            return 'MKT HIGHER'
        return 'AGREE'
    if our - mkt >= 0.07:
        return 'DISAGREE'
    if mkt - our >= 0.07:
        return 'MKT HIGHER'
    return 'AGREE'


def check(board, p, date):
    row = {k: '' for k in MC_FIELDS}
    row.update(date=date, log=p['log'], model=p['model'], game=p['game'], pick=p['pick'][:80],
               market=p['mkt'] or 'not on free feed', points='' if p['points'] is None else p['points'])
    our = p['our_p']
    row['our_p'] = f'{our:.4f}' if our else ''
    row['fair'] = U.american(our) if our else ''
    take = p.get('take') or (take_at_dec(our) if p['mkt'] in NWAY else '')
    row['take_at'] = take
    if not p['mkt'] or not p['player']:
        row['flag'] = 'NO MARKET'
        return row, None
    lines = board.select(p['mkt'], date, p['player'], p['points'], 0, p.get('game'))
    if not lines:
        row['flag'] = 'NO MARKET'
        row['note'] = 'no line found (name, date or market not posted)'
        return row, None
    fd = [l for l in lines if l['book'] == board.fd]
    fdl = max(fd, key=lambda l: U.to_dec(l['price'])) if fd else None
    if fdl:
        row['fd_price'] = U.fmt(fdl['price'])
        row['bet_link'] = U.tracked_link(fdl['deeplink'])
        tk = f(str(take).replace('+', '')) if take else None
        if tk is not None:
            row['fd_vs_take'] = 'TAKE' if U.to_dec(fdl['price']) >= U.to_dec(tk) - 1e-9 else 'SHORT'
    books = [l for l in lines if l['bookname'] not in NOT_BOOKS]
    b = U.best_price(books)
    if b:
        row['best_price'], row['best_book'] = U.fmt(b['price']), b['bookname']
    mp, n, meth = board.market_p(p['mkt'], date, p['player'], p['points'], p.get('game'))
    if mp:
        row['mkt_p'], row['mkt_fair'], row['n_books'] = f'{mp:.4f}', U.american(mp), n
        row['note'] = meth
        if our:
            row['gap'] = f'{100 * (our - mp):+.1f}'
    row['flag'] = flag_for(our, mp)
    return row, fdl


# ---------------------------------------------------------------- write back
def write_csv(path, rows, fields):
    with open(path, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)


def apply_prices(sport, date, results, dry):
    """results: list of (pick dict, mc row). Fill FanDuel prices into the source logs."""
    msgs = []
    # top3_log via top3_track.py odds (the documented path); overwrite = latest FanDuel price at plan time
    pairs = [f"{p['player']}={r['fd_price']}" for p, r in results if p['log'] == 'top3_log' and r['fd_price']]
    if pairs:
        cmd = [sys.executable, os.path.join(A, 'nba', 'top3_track.py'), 'odds', '--date', date] + pairs
        if dry:
            msgs.append(f'top3_log: would fill fd_odds for {len(pairs)} players')
        else:
            subprocess.run(cmd, check=False, capture_output=True)
            msgs.append(f'top3_log: fd_odds filled for {len(pairs)} players')
    # model_track logs: book_price only when blank and not placed (never touch Tim's real slip price)
    for log, path in (('props_track', os.path.join(A, 'nba', 'out', 'props_track.csv')),
                      ('nfl_track', os.path.join(A, 'nfl', 'out', 'nfl_track.csv'))):
        hits = [(p, r) for p, r in results if p['log'] == log and r['fd_price']]
        if not hits:
            continue
        rows = rd(path)
        fields = list(rows[0].keys()) if rows else []
        n = 0
        for p, r in hits:
            ref = p['ref']
            for x in rows:
                if all(x.get(k) == ref.get(k) for k in ('date', 'model', 'game', 'pick')):
                    if not x.get('book_price') and x.get('placed') != 'Yes':
                        x['book_price'] = r['fd_price']; n += 1
        if not dry and n:
            write_csv(path, rows, fields)
        msgs.append(f"{log}: {'would fill' if dry else 'filled'} book_price on {n} rows")
    # guard_track: fd_price when blank
    hits = [(p, r) for p, r in results if p['log'] == 'guard_track' and r['fd_price']]
    if hits:
        path = os.path.join(A, 'nba', 'out', 'guard_track.csv')
        rows = rd(path); fields = list(rows[0].keys()); n = 0
        for p, r in hits:
            for x in rows:
                if all(x.get(k) == p['ref'].get(k) for k in ('date', 'game', 'scope', 'player')) and not x['fd_price']:
                    x['fd_price'] = r['fd_price']; n += 1
        if not dry and n:
            write_csv(path, rows, fields)
        msgs.append(f"guard_track: {'would fill' if dry else 'filled'} fd_price on {n} rows")
    return msgs


def save_mc(sport, date, rows):
    os.makedirs(OUT, exist_ok=True)
    old = [r for r in rd(MC) if not (r['date'] == date and r['sport'] == sport)]
    write_csv(MC, old + rows, MC_FIELDS)


def links_md(sport, date, rows):
    out = [f'## Bet links ({sport.upper()} {date}, FanDuel via Gambly, tagged utm_campaign)', '',
           'Tap to load the bet on FanDuel. Check the price on the slip before placing: bet only at take-at or longer.', '']
    for r in rows:
        if r['bet_link']:
            out.append(f"- {LABEL.get(r['model'], r['model'])}: {r['pick'][:60]} | FD {r['fd_price']} | take-at {r['take_at'] or 'n/a'} | "
                       f"{r['flag']} | {r['bet_link']}")
    return '\n'.join(out) + '\n'


def put_section(path, text):
    beg, end = '<!-- bet-links:begin -->', '<!-- bet-links:end -->'
    body = open(path).read() if os.path.exists(path) else ''
    block = f'{beg}\n{text}{end}\n'
    if beg in body:
        body = re.sub(re.escape(beg) + r'.*?' + re.escape(end) + r'\n?', block, body, flags=re.S)
    else:
        body = body.rstrip('\n') + '\n\n' + block
    open(path, 'w').write(body)


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--sport', required=True, choices=['nba', 'nfl'])
    ap.add_argument('--date', default=datetime.datetime.now(ET).date().isoformat())
    ap.add_argument('--dry-run', action='store_true', help='print only, write nothing')
    a = ap.parse_args()
    picks = picks_nba(a.date) if a.sport == 'nba' else picks_nfl(a.date)
    if not picks:
        sys.exit(f'no {a.sport} picks logged for {a.date}: run the picks first')
    keys = ['fb', 'team_fb', 'pts', 'threes', 'dd'] if a.sport == 'nba' else ['ftd', 'atd', 'rec']
    board = Board(a.sport, keys)
    now = datetime.datetime.now(ET).strftime('%Y-%m-%d %H:%M ET')
    results = []
    for p in picks:
        r, _ = check(board, p, a.date)
        r['checked_at'], r['sport'] = now, a.sport.upper()
        results.append((p, r))
    rows = [r for _, r in results]
    # print
    print(f"{a.sport.upper()} {a.date} market check ({len(rows)} picks, FanDuel id {board.fd}, odds delayed 15 s+)"
          + (' DRY RUN' if a.dry_run else ''))
    print('pick | ours fair/take | FD | best | market fair (n) | gap | flag')
    for r in rows:
        if r['market'] == 'not on free feed':
            continue
        print(f"{r['game']} | {r['pick'][:42]} | {r['fair']}/{r['take_at']} | FD {r['fd_price'] or '-'} {r['fd_vs_take']} | "
              f"{r['best_price'] or '-'} {r['best_book']} | {r['mkt_fair'] or '-'} ({r['n_books'] or 0}) | "
              f"{r['gap']} | {r['flag']}")
    skipped = sum(1 for r in rows if r['market'] == 'not on free feed')
    if skipped:
        print(f'({skipped} picks in markets not on the free feed: method, either-player, combos)')
    cnt = defaultdict(int)
    for r in rows:
        cnt[r['flag']] += 1
    print('flags:', dict(cnt))
    for m in apply_prices(a.sport, a.date, results, a.dry_run):
        print(m)
    md = links_md(a.sport, a.date, rows)
    if a.dry_run:
        print(f"bet links: {sum(1 for r in rows if r['bet_link'])} (not written, dry run)")
        return
    save_mc(a.sport.upper(), a.date, rows)
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, f'bet_links_{a.sport}_{a.date}.md'), 'w').write(md)
    if a.sport == 'nba':
        pl = os.path.join(A, 'nba', 'out', f'play_list_{a.date}.md')
        if os.path.exists(pl):
            put_section(pl, md)
            print('bet links added to', pl)
    print('market check ->', MC)


if __name__ == '__main__':
    main()
