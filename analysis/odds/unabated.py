"""Unabated odds API client (free tier). Tim approved 12/16/26.

Key: saved as a network secret; the proxy injects X-Api-Key for data.unabated.com. This file sends
"X-Api-Key: placeholder" and the proxy swaps in the real key. Never put a key in code, files or logs.

Free-tier rules (docs.unabated.com, read 12/16/26):
  - ONE odds request every 5 s per key, shared across all odds endpoints (/market/.../odds). We enforce a
    global, cross-process queue (file lock + timestamp in cache/) with 5.1 s spacing, and honor Retry-After on 429/503.
    Discovery endpoints (/league, /bettype, /market/.../sources, /event/...) do not use the odds interval; we still
    space them 1 s apart.
  - Odds are delayed 15 s or more. No SSE, no edge calcs, no Unabated Line on free.
  - Deeplinks are generic Gambly links; add ?utm_campaign=<partner_code> (config.json) before any use.

CLI:
  python3 analysis/odds/unabated.py leagues
  python3 analysis/odds/unabated.py sources --league nba [--market straight|props]
  python3 analysis/odds/unabated.py bettypes [--grep "first basket"]
  python3 analysis/odds/unabated.py events --league nba
  python3 analysis/odds/unabated.py board --league nba --market straight [--bet-type 1] [--game "NYK@NO"] [--fresh]
  python3 analysis/odds/unabated.py fanduel --league nba --market props --grep "Jokic"
"""
import argparse, fcntl, gzip, hashlib, json, os, re, sys, time, unicodedata
import urllib.request, urllib.error, urllib.parse
from contextlib import contextmanager

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, 'cache')
CFG_PATH = os.path.join(HERE, 'config.json')
CFG = {'base_url': 'https://data.unabated.com', 'partner_code': '', 'min_interval_s': 5.1, 'cache_ttl_s': 60,
       'fanduel_name': 'FanDuel'}
if os.path.exists(CFG_PATH):
    CFG.update(json.load(open(CFG_PATH)))
CA = '/root/.ccr/ca-bundle.crt'


# ---------------------------------------------------------------- rate-limited fetch
@contextmanager
def _lock(name):
    os.makedirs(CACHE, exist_ok=True)
    with open(os.path.join(CACHE, name), 'a+') as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        try:
            yield fh
        finally:
            fcntl.flock(fh, fcntl.LOCK_UN)


def _wait_turn(is_odds):
    """Global queue across processes: hold the lock, sleep until last call + interval, stamp, release."""
    gap = CFG['min_interval_s'] if is_odds else 1.0
    name = '.odds_clock' if is_odds else '.disc_clock'
    with _lock(name) as fh:
        fh.seek(0)
        try:
            last = float(fh.read().strip() or 0)
        except ValueError:
            last = 0
        wait = last + gap - time.time()
        if wait > 0:
            time.sleep(wait)
        fh.seek(0); fh.truncate(); fh.write(str(time.time())); fh.flush()


def _push_clock(is_odds, delay):
    name = '.odds_clock' if is_odds else '.disc_clock'
    with _lock(name) as fh:
        fh.seek(0); fh.truncate(); fh.write(str(time.time() + delay - (CFG['min_interval_s'] if is_odds else 1.0)))


def _cache_path(path, params):
    key = path + '?' + urllib.parse.urlencode(sorted(params or []), doseq=True)
    slug = re.sub(r'[^a-z0-9]+', '_', path.lower()).strip('_')[:60]
    return os.path.join(CACHE, f'{slug}_{hashlib.md5(key.encode()).hexdigest()[:8]}.json.gz')


def get(path, params=None, ttl=None, fresh=False, tries=3):
    """GET path (e.g. '/market/nba/straight/odds'). params: list of (k, v). Returns body['data'].
    Uses the cache when younger than ttl seconds (config cache_ttl_s). Every live pull also saves a timestamped
    raw snapshot (cache/snap_<slug>_<utc>.json.gz) for later price-history work."""
    params = params or []
    ttl = CFG['cache_ttl_s'] if ttl is None else ttl
    cp = _cache_path(path, params)
    if not fresh and os.path.exists(cp) and time.time() - os.path.getmtime(cp) < ttl:
        return json.load(gzip.open(cp, 'rt'))['data']
    is_odds = '/odds' in path and path.startswith('/market/')
    url = CFG['base_url'] + path + ('?' + urllib.parse.urlencode(params, doseq=True) if params else '')
    import ssl
    ctx = ssl.create_default_context(cafile=CA) if os.path.exists(CA) else None
    for attempt in range(tries):
        _wait_turn(is_odds)
        req = urllib.request.Request(url, headers={'X-Api-Key': 'placeholder', 'Accept': 'application/json',
                                                   'Accept-Encoding': 'gzip', 'User-Agent': 'odds-client/1.0'})
        try:
            with urllib.request.urlopen(req, timeout=40, context=ctx) as r:
                raw = r.read()
                if r.headers.get('Content-Encoding') == 'gzip':
                    raw = gzip.decompress(raw)
                body = json.loads(raw)
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and attempt < tries - 1:
                ra = e.headers.get('Retry-After')
                try:
                    delay = float(ra)
                except (TypeError, ValueError):
                    delay = 5.0 * (attempt + 1)
                _push_clock(is_odds, delay)
                continue
            msg = e.read()[:300].decode('utf-8', 'ignore')
            raise RuntimeError(f'HTTP {e.code} on {path}: {msg}')
        if isinstance(body, dict) and body.get('success') is False:
            raise RuntimeError(f'{path}: ' + '; '.join(map(str, body.get('messages') or [])))
        data = body.get('data') if isinstance(body, dict) else body
        os.makedirs(CACHE, exist_ok=True)
        with gzip.open(cp, 'wt') as fh:
            json.dump({'fetched': time.time(), 'path': path, 'params': params, 'data': data}, fh)
        if is_odds:
            _prune_snaps()
            stamp = time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())
            snap = os.path.join(CACHE, 'snap_' + os.path.basename(cp).replace('.json.gz', f'_{stamp}.json.gz'))
            with gzip.open(snap, 'wt') as fh:
                json.dump({'fetched': time.time(), 'path': path, 'params': params, 'data': data}, fh)
        return data
    raise RuntimeError(f'retry limit on {path}')


def _prune_snaps(days=14):
    cut = time.time() - days * 86400
    for fn in os.listdir(CACHE):
        if fn.startswith('snap_'):
            fp = os.path.join(CACHE, fn)
            if os.path.getmtime(fp) < cut:
                os.remove(fp)


# ---------------------------------------------------------------- discovery
def leagues():
    return get('/league', ttl=86400)


def bet_types():
    d = get('/bettype', ttl=86400)
    return {int(b['id']): b for b in (d or [])}


def sources(league='nba', market='straight'):
    """{marketSourceId: name} for books in free coverage."""
    try:
        d = get(f'/market/{league}/{market}/sources', ttl=86400) or []
    except RuntimeError:     # the straight sources call has failed server-side at times (12/16/26); same book ids
        d = get(f'/market/{league}/props/sources', ttl=86400) or []
    return {int(s['id']): s.get('name', str(s['id'])) for s in d}


def source_records(league='nba', market='straight'):
    return get(f'/market/{league}/{market}/sources', ttl=86400) or []


def fanduel_id(league='nba', market='straight'):
    for sid, name in sources(league, market).items():
        if name.lower().replace(' ', '') == CFG['fanduel_name'].lower():
            return sid
    return None


def events(league='nba'):
    return get(f'/event/{league}/upcoming', ttl=300) or []


def people(league='nba', market='props'):
    d = get(f'/market/{league}/{market}/people', ttl=3600) or {}
    return {int(k): v for k, v in d.items()} if isinstance(d, dict) else {int(p['id']): p for p in d}


def teams(league='nba', market='straight'):
    d = get(f'/market/{league}/{market}/teams', ttl=3600) or {}
    return {int(k): v for k, v in d.items()} if isinstance(d, dict) else {int(t['id']): t for t in d}


# ---------------------------------------------------------------- odds
def odds(league='nba', market='straight', bet_type_ids=None, fresh=False, ttl=None):
    params = [('betTypeId', b) for b in (bet_type_ids or [])]
    return get(f'/market/{league}/{market}/odds', params, fresh=fresh, ttl=ttl)


def iter_lines(data, phases=('pregame', 'live'), include_unavailable=False):
    """Flatten an odds board: one dict per (event, period, betType, side, book[, alternate])."""
    for lg in ((data or {}).get('odds') or {}).values():
        for per in (lg.get('periodTypes') or {}).values():
            for phase in phases:
                for grp in (per.get(phase) or {}).values():
                    for side in (grp.get('sides') or {}).values():
                        for ln in (side.get('marketSourceLines') or {}).values():
                            base = dict(phase=phase, league_id=lg.get('leagueId'), period=per.get('periodTypeId'),
                                        event_id=grp.get('eventId'), event=grp.get('eventName'),
                                        start=grp.get('eventStart') or grp.get('startTime'),
                                        status=grp.get('statusId'), bet_type=grp.get('betTypeId'),
                                        side_index=side.get('sideIndex'), side=side.get('sideName'),
                                        team_id=side.get('teamId'), person_id=side.get('personId'),
                                        book=ln.get('marketSourceId'), line_id=ln.get('marketLineId'),
                                        points=ln.get('points'), price=ln.get('price'), opener=ln.get('openerPrice'),
                                        line_status=ln.get('statusId'), disabled=ln.get('disabled'),
                                        deeplink=ln.get('deepLink'), modified=ln.get('modifiedOn'), alt=False)
                            if include_unavailable or (base['line_status'] == 1 and not base['disabled']
                                                       and base['price'] is not None):
                                yield base
                            for al in (ln.get('alternateLines') or []):
                                a = dict(base, points=al.get('points'), price=al.get('price'),
                                         line_status=al.get('statusId', base['line_status']),
                                         disabled=al.get('disabled'), deeplink=al.get('deepLink'), alt=True,
                                         line_id=al.get('marketLineId', base['line_id']))
                                if include_unavailable or (a['line_status'] in (1, None) and not a['disabled']
                                                           and a['price'] is not None):
                                    yield a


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


def fmt(a):
    if a is None or a == '':
        return ''
    a = int(round(float(a)))
    return f'+{a}' if a > 0 else str(a)


def no_vig(prices):
    """Two-way (or n-way) list of American prices from ONE book -> list of no-vig probabilities (multiplicative)."""
    imp = [implied(p) for p in prices]
    s = sum(imp)
    return [x / s for x in imp]


def consensus(group_lines, n_sides=2, exclude=()):
    """group_lines: lines of one market (same event/period/betType/points) from many books.
    Returns {side_index: (p_novig_avg, n_books)} averaging each book's own no-vig chance. Only books with every side
    priced count. A consensus, not the Unabated Line (that is not on the free tier)."""
    by_book = {}
    for l in group_lines:
        if l['book'] in exclude:
            continue
        by_book.setdefault(l['book'], {})[l['side_index']] = l['price']
    acc = {}
    nb = 0
    for b, sides in by_book.items():
        if len(sides) < n_sides:
            continue
        keys = sorted(sides)
        nv = no_vig([sides[k] for k in keys])
        nb += 1
        for k, p in zip(keys, nv):
            acc.setdefault(k, []).append(p)
    return {k: (sum(v) / len(v), len(v)) for k, v in acc.items()}, nb


def best_price(lines):
    lines = [l for l in lines if l.get('price') is not None]
    return max(lines, key=lambda l: to_dec(l['price'])) if lines else None


# ---------------------------------------------------------------- names
def norm_name(n):
    n = unicodedata.normalize('NFKD', str(n or '')).encode('ascii', 'ignore').decode().lower()
    n = re.sub(r'\b(jr|sr|iii|ii|iv)\b\.?', '', n)
    return ' '.join(re.sub(r'[^a-z ]', ' ', n).split())


def name_key(n):
    w = norm_name(n).split()
    return (w[-1] + ':' + w[0][0]) if w else ''


# ---------------------------------------------------------------- deeplinks
def tracked_link(link, partner_code=None):
    """Append ?utm_campaign=<partner code> to a generic Gambly odds link (per docs; replaces any existing value)."""
    if not link:
        return ''
    code = CFG.get('partner_code') if partner_code is None else partner_code
    u = urllib.parse.urlsplit(link)
    if u.scheme != 'https' or 'gambly.com' not in u.netloc or not code:
        return link
    q = [(k, v) for k, v in urllib.parse.parse_qsl(u.query, keep_blank_values=True) if k != 'utm_campaign']
    q.append(('utm_campaign', code))
    return urllib.parse.urlunsplit((u.scheme, u.netloc, u.path, urllib.parse.urlencode(q), u.fragment))


# ---------------------------------------------------------------- CLI
TEAM_ABBR = {}


def _game_match(event_name, game):
    if not game:
        return True
    toks = [t for t in re.split(r'[@ ]+|\bat\b|\bvs\.?\b', game.lower()) if t]
    en = (event_name or '').lower()
    return all(t in en for t in toks)



def parlay_link(line_ids, points=None, partner_code=None):
    """One Gambly deeplink with ALL legs on the slip (Tim 12/18: parlays, not straights).
    line_ids: market line ids, same book. points: list (None/'_' for no points).
    Returns (url_tagged, status_string). status 'full_support' = every leg lands on the slip."""
    params = [('ids', ','.join(str(i) for i in line_ids))]
    if points:
        params.append(('points', ','.join('_' if p in (None, '', '_') else str(p) for p in points)))
    data = get('/deeplink', params, ttl=0, fresh=True) or {}
    return tracked_link(data.get('url', ''), partner_code), data.get('statusString', '')

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['leagues', 'sources', 'bettypes', 'events', 'board', 'fanduel', 'people'])
    ap.add_argument('--league', default='nba')
    ap.add_argument('--market', default='straight')
    ap.add_argument('--bet-type', type=int, action='append')
    ap.add_argument('--grep')
    ap.add_argument('--game')
    ap.add_argument('--fresh', action='store_true')
    ap.add_argument('--limit', type=int, default=60)
    a = ap.parse_args()
    if a.cmd == 'leagues':
        for l in leagues() or []:
            print(l.get('id'), l.get('name'), l.get('fullName', ''))
    elif a.cmd == 'sources':
        for s in source_records(a.league, a.market):
            print(s.get('id'), s.get('name'), 'active' if s.get('isActive') else 'inactive',
                  'status', s.get('statusId'), 'props', s.get('propsStatusId'))
        print('FanDuel id:', fanduel_id(a.league, a.market))
    elif a.cmd == 'bettypes':
        for i, b in sorted(bet_types().items()):
            s = json.dumps(b)
            if not a.grep or a.grep.lower() in s.lower():
                print(i, b.get('name'), '| sides', b.get('sides'), '| points', b.get('hasPoints', b.get('usesPoints')))
    elif a.cmd == 'events':
        for e in events(a.league)[:a.limit]:
            print(e.get('eventId') or e.get('id'), e.get('eventStart') or e.get('startTime'), e.get('name') or e.get('eventName'),
                  'status', e.get('statusId'))
    elif a.cmd == 'people':
        for pid, p in list(people(a.league, a.market).items())[:a.limit]:
            print(pid, f"{p.get('firstName', '')} {p.get('lastName', '')}", p.get('position', ''))
    else:
        data = odds(a.league, a.market, a.bet_type, fresh=a.fresh)
        src = sources(a.league, a.market)
        bt = bet_types()
        fd = fanduel_id(a.league, a.market)
        ppl = people(a.league, a.market) if a.market == 'props' else {}
        n = 0
        for l in iter_lines(data):
            if a.cmd == 'fanduel' and l['book'] != fd:
                continue
            if not _game_match(l['event'], a.game):
                continue
            pp = ppl.get(l['person_id'], {}) if l['person_id'] else {}
            who = f"{pp.get('firstName', '')} {pp.get('lastName', '')}".strip()
            text = f"{l['event']} | {bt.get(l['bet_type'], {}).get('name', l['bet_type'])} | p{l['period']} | " \
                   f"{who or l['side']} {'' if l['points'] is None else l['points']} | {src.get(l['book'], l['book'])} " \
                   f"{fmt(l['price'])}{' (alt)' if l['alt'] else ''} | {l['phase']}"
            if a.grep and a.grep.lower() not in text.lower():
                continue
            print(text)
            n += 1
            if n >= a.limit:
                break
        print(f'-- {n} lines shown; board lastUpdated {data.get("lastUpdated") if data else None}')


if __name__ == '__main__':
    main()
