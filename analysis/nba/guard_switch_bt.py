#!/usr/bin/env python3
"""Guard switch back-test (Tim approved 12/16/26: "test the guard switch"; idea from fb_consistency_2026-12-16.md).

Play-list games = calibrated tip favorite 60%+ AND the game's #1 pick 16%+ (the 12/13 rule). Rules, $1 a bet:
  (a) #1        the current rule: the game's #1 pick
  (b) guard     the tip-favored team's TOP GUARD (highest model chance among its G starters) instead of the #1
  (c) both      the #1 plus that guard (one bet when the #1 is the guard)
  (d) C->guard  the guard only when the #1 is a center (ESPN box position C); otherwise the #1
  (b all)       the guard in every calibrated 60%+ tip game (no 16% filter)

Samples:
  live   what we published 11/4-12/13: the last committed out/fb_candidates.json per slate (git history, same commit as
         shortlist.md), every candidate's chance rescaled to the calibrated tip (tip_calib_bt method, b 0.5; rows from
         12/13 are already calibrated). Positions and starters from the ESPN box (data/games_2026-27.json).
  wf     walk-forward chain (backtest_chain.run: no lookahead, actual starters and jumpers) with the tip calibrated
         (b 0.5) inside the chain. 2025-26 (from 12/1/25) = HOLDOUT: the guard pattern was found on 2026-27 data.
         2026-27 overlaps the data the pattern came from.
Paper ROI at take-at: a hit pays 1.2 / p (assumes FanDuel offered exactly take-at). Real ROI: FanDuel prices we have
(top3_log fd_odds, top3_odds.csv, guard_track fd_price, Tim's placed bets in props_track), at that price.

  python3 analysis/nba/guard_switch_bt.py        # prints the tables, writes out/guard_switch_bt.json
"""
import csv, json, os, re, subprocess, sys, collections, math

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import tip_calib as T  # noqa: E402

B = 0.5
D = 0.31
FB = 'analysis/nba/out/fb_candidates.json'
SL = 'analysis/nba/out/shortlist.md'


def norm(n):
    return re.sub(r'[^a-z]', '', (n or '').lower().replace(' jr', '').replace(' iii', '').replace(' ii', ''))


def am_dec(a):
    a = float(a)
    return 1 + a / 100 if a > 0 else 1 + 100 / -a


def prices():
    P = {}
    o = os.path.join(HERE, 'out')
    for r in csv.DictReader(open(os.path.join(o, 'top3_odds.csv'))):
        P[(r['date'], norm(r['player']))] = float(r['odds'])
    for r in csv.DictReader(open(os.path.join(o, 'guard_track.csv'))):
        if r['scope'] == 'game' and r['fd_price']:
            P[(r['date'], norm(r['player']))] = float(r['fd_price'])
    for r in csv.DictReader(open(os.path.join(o, 'props_track.csv'))):
        if r['model'] == 'nba_fb_placed' and r['book_price']:
            P[(r['date'], norm(r['pick'].replace(' first basket', '')))] = float(r['book_price'])
    for r in csv.DictReader(open(os.path.join(o, 'top3_log.csv'))):
        if r['fd_odds']:
            P[(r['date'], norm(r['player']))] = float(r['fd_odds'])
    return P


def live_recs(since='2026-11-04', until='2026-12-13'):
    """One record per published game: every fb_candidates.json player's chance at the calibrated tip."""
    LR = collections.defaultdict(dict)
    for q, aw, d, game, _, _, pf, g in T.live_rows(since):
        a, h = game.split(' @ ')
        LR[d][frozenset((a, h))] = (q, pf, g, a, h)
    shas = subprocess.run(['git', '-C', ROOT, 'log', '--format=%H', '--', FB], capture_output=True, text=True).stdout.split()
    seen, recs = set(), []
    for sha in shas:   # newest first: the last published candidates of each slate
        sl = subprocess.run(['git', '-C', ROOT, 'show', f'{sha}:{SL}'], capture_output=True, text=True).stdout
        m = re.search(r'# NBA shortlist (\d{4}-\d{2}-\d{2})', sl)
        if not m or m.group(1) in seen or not (since <= m.group(1) <= until):
            continue
        d = m.group(1)
        try:
            C = json.loads(subprocess.run(['git', '-C', ROOT, 'show', f'{sha}:{FB}'], capture_output=True, text=True).stdout)
        except Exception:
            continue
        seen.add(d)
        by = collections.defaultdict(list)
        for c in C:
            by[frozenset((c['tm'], c['opp']))].append(c)
        for key, cs in by.items():
            if key not in LR[d]:
                continue
            q, pf, g, a, h = LR[d][key]
            if not g.get('fp') or not g.get('pl'):
                continue
            nm = {norm(v): k for k, v in g.get('nm', {}).items()}
            st = {p[0]: p for p in g['pl'] if p[2]}
            probs, tmof, pos = {}, {}, {}
            for c in cs:
                qt, pft = (q, pf) if c['tm'] == a else (1 - q, 1 - pf)
                if 'p_tip_team_raw' in c:           # 12/13 on: published chance is already calibrated
                    pc = c['p_v2']
                else:
                    qc = T.cal(qt, B)
                    mm = pft - (qt - .5) * D
                    pc = c['p_v2'] * (mm + (qc - .5) * D) / pft
                pid = nm.get(norm(c['player']))
                key2 = pid or 'x:' + c['player']
                probs[key2] = pc
                tmof[key2] = c['tm']
                pos[key2] = ('G' if st[pid][6] in ('G', 'PG') else st[pid][6]) if pid in st else 'bench'
                g['nm'].setdefault(key2, c['player'])
            recs.append(dict(d=d, g=g, probs=probs, tmof=tmof, pos=pos, qa=T.cal(q, B), win=g['fp'][0], a=a, h=h))
    return sorted(recs, key=lambda r: r['d'])


def wf_recs():
    import backtest_chain as bc
    cm = bc.cm
    orig = cm.game_probs
    cm.game_probs = lambda teams, pa, c=cm.CH: orig(teams, T.cal(pa, B), c)
    bc.KEEP_BENCH = True
    out = []
    for r in bc.run({'chain': {}}):
        g = r['g']
        pos = {p[0]: ('G' if p[6] in ('G', 'PG') else p[6]) for p in g['pl'] if p[2]}
        out.append(dict(d=r['d'], g=g, probs=r['probs']['chain'], tmof=r['tmof'], pos=pos, qa=T.cal(r['pt'], B),
                        win=r['win'], a=g['away'], h=g['home']))
    cm.game_probs = orig
    return out


def bets(r):
    """Returns {rule: [pid, ...]} for one game, or None if the game is not a 60%+ tip game."""
    qa = r['qa']
    fav, q = (r['a'], qa) if qa >= .5 else (r['h'], 1 - qa)
    if q < .6:
        return None
    pr = r['probs']
    order = sorted(pr, key=pr.get, reverse=True)
    top = order[0]
    gd = next((p for p in order if r['tmof'].get(p) == fav and r['pos'].get(p) == 'G'), None)
    out = {'b all': [gd] if gd else []}
    if pr[top] >= .16:
        out['a'] = [top]
        out['b'] = [gd] if gd else []
        out['c'] = [top] + ([gd] if gd and gd != top else [])
        out['d'] = [gd] if (gd and r['pos'].get(top) == 'C') else [top]
        out['d only'] = [gd] if (gd and r['pos'].get(top) == 'C') else []
    for k in ('a', 'b', 'c', 'd', 'd only'):
        out.setdefault(k, [])
    return out


RULES = ('a', 'b', 'c', 'd', 'd only', 'b all')
NAMES = {'a': '(a) #1 (current)', 'b': '(b) guard instead', 'c': '(c) guard + #1', 'd': '(d) guard if #1 is C, else #1',
         'd only': '(d2) guard only when #1 is C', 'b all': '(b2) guard, all 60%+ tip games'}


def tally(recs, P=None):
    S = {k: dict(n=0, h=0, e=0.0, ret=0.0, rn=0, rh=0, rret=0.0, games=collections.Counter(), per=[]) for k in RULES}
    for r in recs:
        B_ = bets(r)
        if B_ is None:
            continue
        for k in RULES:
            s = S[k]
            for p in B_[k]:
                pp = r['probs'][p]
                hit = p == r['win']
                s['n'] += 1; s['h'] += hit; s['e'] += pp; s['ret'] += hit * 1.2 / pp
                s['per'].append(hit * 1.2 / pp - 1)
                if P is not None:
                    am = P.get((r['d'], norm(r['g']['nm'].get(p, ''))))
                    if am is not None:
                        s['rn'] += 1; s['rh'] += hit; s['rret'] += hit * am_dec(am)
    return S


def fmt(S, real=False):
    lines = ['| Rule | n | Hit | Exp | Paper ROI take-at (SE)' + (' | Real FD prices: n, hits, ROI' if real else '') + ' |',
             '|---|---|---|---|---|' + ('---|' if real else '')]
    for k in RULES:
        s = S[k]
        if not s['n']:
            lines.append(f'| {NAMES[k]} | 0 | | | |' + (' |' if real else ''))
            continue
        n = s['n']
        roi = s['ret'] / n - 1
        m = sum(s['per']) / n
        se = math.sqrt(sum((x - m) ** 2 for x in s['per']) / max(1, n - 1) / n)
        rr = ''
        if real:
            rr = f" | {s['rn']}, {s['rh']}, {100 * (s['rret'] / s['rn'] - 1):+.0f}%" if s['rn'] else ' | 0'
        lines.append(f"| {NAMES[k]} | {n} | {s['h']} ({100 * s['h'] / n:.1f}%) | {100 * s['e'] / n:.1f}% | "
                     f"{100 * roi:+.0f}% ({100 * se:.0f}){rr} |")
    return '\n'.join(lines)


def main():
    P = prices()
    out = {}
    L = live_recs()
    print(f'LIVE (published, calibrated tip) {L[0]["d"]} to {L[-1]["d"]}: {len(L)} games')
    for name, f in (('live all', lambda r: True), ('live Nov', lambda r: r['d'] < '2026-12-01'),
                    ('live Dec', lambda r: r['d'] >= '2026-12-01')):
        S = tally([r for r in L if f(r)], P)
        print(f'\n## {name}\n' + fmt(S, real=True))
        out[name] = {k: {x: v for x, v in s.items() if x not in ('games', 'per')} for k, s in S.items()}
    W = wf_recs()
    for name, f in (('WF 2025-26 holdout', lambda r: r['d'] < '2026-07-01'),
                    ('WF 2026-27 to date', lambda r: r['d'] >= '2026-07-01'),
                    ('WF 2026-27 Dec', lambda r: r['d'] >= '2026-12-01')):
        S = tally([r for r in W if f(r)])
        print(f'\n## {name}\n' + fmt(S))
        out[name] = {k: {x: v for x, v in s.items() if x not in ('games', 'per')} for k, s in S.items()}
    json.dump(out, open(os.path.join(HERE, 'out', 'guard_switch_bt.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
