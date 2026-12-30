#!/usr/bin/env python3
"""Model test 12/30/26 (role-aware injury ripple; Tim: "Do we factor in how out players affect game play, pace, and
our top 2?").

Current chain: when a regular starter is out, the remaining five's shooter shares are renormalized, so his share goes
to the rest IN PROPORTION to their own shares; the replacement starter is rated on his own history. Here we test whether
a specific teammate's share rises MORE than proportional. Same walk-forward games as backtest_chain.py /
backtest_firstshot.py (actual starters and jumpers, every stat from games BEFORE the date, chain on the calibrated tip).
Fit season 2025-26 picks the knobs; 2026-27 is out of sample. All changes are post-hoc on the Team shooter shares
(q1, q2); chain_model.py is untouched.

Regular starter X of team T on date d: 20+ starts for T in T's last 60 games, his latest game (any team) was for T,
that game is within T's last 40, and he started 70%+ of his last 10 games played for T (5+). Absent = on tonight's
box score roster (so not traded or released) and not in tonight's five (out, rest, DNP or off the bench).
Vacated share v_X = X's average share of the five's usage events (FGA + FT trips) in his starts for T.

  1a pair on/off, first-3-FGA: for each starter P and absent X, P's share of the team's first 3 FGA in P-starts
     with X absent vs X starting; m = (O + kap e) / ((n_off + kap) e), O = observed off share sum, e = on-share /
     (1 - X's on-share), kap pseudo games; q x m (both shooter shares), renormalized.
  1b pair on/off, usage: same with P's share of the five's usage events (full game, much more data).
  2a position: a part w of v_X goes to same-position (G/F/C) teammates in proportion to their shares, the rest
     proportional as now.
  2b replacement: a part w of v_X goes to tonight's non-regular starter(s) (the replacement).
  2c ball handler: X a guard -> part w to the highest-usage remaining guard (no assist data; usage proxy).
  3  usage: a part w of v_X is spread by each remaining starter's usage per minute instead of his shooter share.

Scores on ALL games and on the SUBSET with a regular absent on either team (and the 'star out' subset, v_X 25%+):
game first points log loss (FT count), Brier, #1 hit, top-2 hit; paired SE vs the chain.

  python3 analysis/nba/backtest_rolerip.py      # table, writes out/backtest_rolerip.json
"""
import json, math, os, sys
from collections import defaultdict, deque

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import backtest_firstshot as fs  # noqa: E402  (calibrated tip, season_of date hook)
import backtest_chain as bc  # noqa: E402
import backtest_fix as bf  # noqa: E402
import chain_model as cm  # noqa: E402

REG_N, REG_WIN, REG_RECENT = 20, 60, 40


class Tracker:
    def __init__(self):
        games, self.F3, self.CH = [], {}, {}
        for s in ('2025-26', '2026-27'):
            games += [x for x in bf.load('games', s).values() if x['type'] == 2]
            self.F3.update(bf.load('first3', s)); self.CH.update(bf.load('chain', s))
        self.games = sorted(games, key=lambda x: (x['date'], x['id']))
        self.idx = {}
        for g in self.games:
            for tm in (g['away'], g['home']):
                st = frozenset(p[0] for p in g['pl'] if p[1] == tm and p[2])
                self.idx[(g['date'], st)] = (g, tm)
        self.apps = defaultdict(list)   # pid -> [(date, team)] games played, for the roster check
        for g in self.games:
            for p in g['pl']:
                if p[3]:
                    self.apps[p[0]].append((g['date'], p[1]))
        self.i = 0
        self.hist = defaultdict(lambda: deque(maxlen=REG_WIN))   # team -> starter sets, newest last
        self.ngames = defaultdict(int)                            # team game counter
        self.last = {}                                            # pid -> (team, team game no.)
        self.app = defaultdict(lambda: deque(maxlen=10))          # (pid, tm) -> started flags, last 10 games played
        self.pos = {}
        self.usum = defaultdict(float); self.un = defaultdict(int)  # (pid, tm) usage share in starts
        self.fsum = defaultdict(float)                            # (pid, tm) first-3-FGA share in starts
        # pair stats: (P, X, tm) -> [n_on, f3_on, u_on, n_off, f3_off, u_off]
        self.pair = defaultdict(lambda: [0, 0.0, 0.0, 0, 0.0, 0.0])

    def advance(self, d):
        while self.i < len(self.games) and self.games[self.i]['date'] < d:
            g = self.games[self.i]; self.i += 1
            pb = self.CH.get(g['id'], {}).get('pb', {})
            f3all = self.F3.get(g['id'], {})
            for tm in (g['away'], g['home']):
                pl = [p for p in g['pl'] if p[1] == tm]
                for p in pl:
                    self.pos[p[0]] = p[6]
                st = [p[0] for p in pl if p[2]]
                if len(st) != 5:
                    continue
                self.ngames[tm] += 1
                for p in pl:
                    self.last[p[0]] = (tm, self.ngames[tm])
                    if p[3]:
                        self.app[(p[0], tm)].append(bool(p[2]))
                ev = {pid: (pb[pid][7] + pb[pid][5]) if pid in pb else 0 for pid in st}
                te = sum(ev.values())
                f3 = f3all.get(tm)
                cand = set().union(*self.hist[tm]) if self.hist[tm] else set()
                for pid in st:
                    u = ev[pid] / te if te else 0.2
                    f = f3.count(pid) / len(f3) if f3 else None
                    self.usum[(pid, tm)] += u; self.un[(pid, tm)] += 1
                    if f is not None:
                        self.fsum[(pid, tm)] += f
                    for x in cand:
                        if x == pid:
                            continue
                        if x not in st and not self.on_roster(x, tm, g['date']):
                            continue   # off games only while X is on the roster
                        z = self.pair[(pid, x, tm)]
                        o = 0 if x in st else 3
                        if te:
                            z[o] += 1; z[o + 2] += u
                            z[o + 1] += f if f is not None else u
                self.hist[tm].append(frozenset(st))

    def regulars(self, tm):
        cnt = defaultdict(int)
        for s in self.hist[tm]:
            for p in s:
                cnt[p] += 1
        out = []
        for p, n in cnt.items():
            lt = self.last.get(p)
            a = self.app[(p, tm)]
            if (n >= REG_N and lt and lt[0] == tm and self.ngames[tm] - lt[1] < REG_RECENT
                    and len(a) >= 5 and sum(a) >= 0.7 * len(a)):
                out.append(p)
        return out

    def on_roster(self, pid, tm, d):
        """Still on the team (public roster info, not a game result): his next game played is for tm, or he has no
        later game and played for tm within the team's last 15 games."""
        nxt = next((t for dd, t in self.apps[pid] if dd >= d), None)
        if nxt is not None:
            return nxt == tm
        lt = self.last.get(pid)
        return bool(lt and lt[0] == tm and self.ngames[tm] - lt[1] < 15)

    def vshare(self, pid, tm):
        n = self.un[(pid, tm)]
        return (self.usum[(pid, tm)] + 5 * 0.2) / (n + 5)

    def fshare(self, pid, tm):
        n = self.un[(pid, tm)]
        return (self.fsum[(pid, tm)] + 5 * 0.2) / (n + 5)


TR = Tracker()
ABS = {}   # (gid, tm) -> [(X, v_X, pos)]
EX = defaultdict(list)   # variant -> example bumps (d, tm, P, X, q before, q after)


def context(P):
    d = fs.STATE['d']
    TR.advance(d)
    key = (d, frozenset(x['pid'] for x in P))
    if key not in TR.idx:
        return None
    g, tm = TR.idx[key]
    if (g['id'], tm) not in ABS:
        now = {x['pid'] for x in P}
        ABS[(g['id'], tm)] = [(x, TR.vshare(x, tm), TR.pos.get(x, 'F')) for x in TR.regulars(tm)
                              if x not in now and TR.on_roster(x, tm, d)]
    return g, tm, ABS[(g['id'], tm)]


def norm(q):
    s = sum(q)
    return [v / s for v in q]


def ripple(P, q, c, tm, absent):
    pids = [x['pid'] for x in P]
    pos = [TR.pos.get(p, 'F') for p in pids]
    regs = set(TR.regulars(tm))
    q = list(q)
    for X, v, px in absent:
        if c.get('rr_pair'):
            kap, fld = c['rr_pair'], c.get('rr_fld', 'f3')
            o = 1 if fld == 'f3' else 2
            xs = TR.fshare(X, tm) if fld == 'f3' else v
            m = []
            for p in pids:
                z = TR.pair.get((p, X, tm))
                if not z or z[0] < 5 or z[3] < 1:
                    m.append(1.0); continue
                e = z[o] / z[0] / max(0.3, 1 - xs)   # proportional expectation per off game
                m.append((z[o + 3] + kap * e) / ((z[3] + kap) * e) if e > 0 else 1.0)
            q = norm([a * b for a, b in zip(q, m)])
            continue
        w = c.get('rr_w', 0)
        if not w:
            continue
        if c.get('rr_mode') == 'pos':
            tgt = [1.0 if pp == px else 0.0 for pp in pos]
        elif c.get('rr_mode') == 'repl':
            tgt = [0.0 if p in regs else 1.0 for p in pids]
        elif c.get('rr_mode') == 'bh':
            if px != 'G':
                continue
            gs = [i for i, pp in enumerate(pos) if pp == 'G']
            if not gs:
                continue
            b = max(gs, key=lambda i: P[i]['upm'])
            tgt = [1.0 if i == b else 0.0 for i in range(5)]
        elif c.get('rr_mode') == 'usage':
            U = sum(x['upm'] for x in P)
            tgt = None
            via = [x['upm'] / U for x in P]
        else:
            continue
        if c.get('rr_mode') != 'usage':
            S = sum(a * t for a, t in zip(q, tgt))
            if S <= 0:
                continue
            via = [a * t / S for a, t in zip(q, tgt)]
        q = norm([a * (1 - v) + v * ((1 - w) * a + w * b) for a, b in zip(q, via)])
    return q


_orig_init = cm.Team.__init__


def team_init(self, P, to, ob, cred, jumper_idx=None, c=cm.CH):
    _orig_init(self, P, to, ob, cred, jumper_idx, c)
    ctx = context(P)
    if not ctx or not ctx[2] or not any(k.startswith('rr_') for k in c):
        return
    g, tm, absent = ctx
    q1o = self.q1
    self.q1 = ripple(P, self.q1, c, tm, absent)
    self.q2 = ripple(P, self.q2, c, tm, absent)
    self.q1b = cm.boosted(self.q1, jumper_idx, c['jq'])
    n = c.get('_n')
    if n:
        for i, x in enumerate(P):
            if self.q1[i] - q1o[i] >= 0.03:
                EX[n].append((g['date'], tm, g['nm'].get(x['pid'], x['pid']),
                              ', '.join(g['nm'].get(a[0], a[0]) for a in absent), q1o[i], self.q1[i]))


cm.Team.__init__ = team_init


def sc(rs, k):
    ll, br, t1, t2 = [], [], 0, 0
    for r in rs:
        pr = r['probs'][k]; w = r['win']
        s = sum(pr.values())
        ll.append(-math.log(max(pr[w] / s, 1e-6)))
        br.append(sum((v / s - (p == w)) ** 2 for p, v in pr.items()))
        top = sorted(pr, key=pr.get, reverse=True)
        t1 += top[0] == w; t2 += w in top[:2]
    return ll, br, t1, t2


def main():
    V = {'chain': {}}
    for kap in (3, 10, 30, 100):
        V[f'1a pair f3 kap{kap}'] = {'rr_pair': kap, 'rr_fld': 'f3'}
        V[f'1b pair usage kap{kap}'] = {'rr_pair': kap, 'rr_fld': 'u'}
    for w in (0.25, 0.5, 1.0):
        V[f'2a pos w{w}'] = {'rr_mode': 'pos', 'rr_w': w}
        V[f'2b repl w{w}'] = {'rr_mode': 'repl', 'rr_w': w}
        V[f'3 usage w{w}'] = {'rr_mode': 'usage', 'rr_w': w}
    for w in (0.25, 0.5):
        V[f'2c ballhandler w{w}'] = {'rr_mode': 'bh', 'rr_w': w}
    if len(sys.argv) > 1 and sys.argv[1].startswith('{'):
        V = {'chain': {}, **json.loads(sys.argv[1])}
    for name in V:
        if name != 'chain':
            V[name]['_n'] = name
    recs = bc.run(V)
    for r in recs:
        g = r['g']
        ab = ABS.get((g['id'], g['away']), []) + ABS.get((g['id'], g['home']), [])
        r['nabs'] = len(ab); r['star'] = any(v >= 0.25 for _, v, _ in ab)
    parts = {}
    for p, lo, hi in (('2025-26', '0', '2026-07-01'), ('2026-27', '2026-07-01', '9')):
        a = [r for r in recs if lo <= r['d'] < hi]
        parts[f'{p} all'] = a
        parts[f'{p} absent'] = [r for r in a if r['nabs']]
        parts[f'{p} star out'] = [r for r in a if r['star']]
    base = {p: sc(rs, 'chain') for p, rs in parts.items()}
    out = {'n': {p: len(rs) for p, rs in parts.items()}, 'variants': {}, 'examples': {}}
    print('games:', {p: len(rs) for p, rs in parts.items()})
    print(f"{'variant':24}" + ''.join(f" | {p:18}: dLL (SE)  dBr  #1  top2" for p in parts))
    for k in V:
        row = f'{k:24}'
        out['variants'][k] = {}
        for p, rs in parts.items():
            ll, br, t1, t2 = sc(rs, k)
            d, s = fs.se_pair(ll, base[p][0]) if k != 'chain' and len(ll) > 1 else (sum(ll) / len(ll), 0)
            db = (sum(br) - sum(base[p][1])) / len(br)
            row += f" | {d:+.4f} ({s:.4f}) {db:+.4f} {t1 / len(rs):5.1%} {t2 / len(rs):5.1%}"
            out['variants'][k][p] = dict(d_ll=d, se=s, d_br=db, br=sum(br) / len(br), top1=t1, top2=t2, n=len(rs))
        print(row)
    for k, ex in EX.items():
        ex.sort(key=lambda e: e[5] - e[4], reverse=True)
        out['examples'][k] = ex[:15]
    for k in ('1b pair usage kap10', '1a pair f3 kap10', '2a pos w0.5'):
        if k in EX:
            print(f'\nbiggest first-shot share bumps, {k} ({len(EX[k])} player-games of +3 pts or more):')
            for e in out['examples'][k][:10]:
                print(f'  {e[0]} {e[1]} {e[2]:22} {e[4]:.1%} -> {e[5]:.1%}  (out: {e[3]})')
    json.dump(out, open(os.path.join(HERE, 'out', 'backtest_rolerip.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
