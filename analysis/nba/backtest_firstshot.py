#!/usr/bin/env python3
"""Model test 12/30/26 (Tim: "test a 1st shot missed % with first baskets ... test it all to see if results improve").

Three ideas vs the default chain model (chain_model.py), same walk-forward games as backtest_chain.py (actual starters
and tip jumpers, no lookahead: every player stat below uses only games BEFORE the game date). All variants, the
baseline included, run the chain on the CALIBRATED tip % (tip_cal, b 0.5), as the live build does since 12/13.

  1  first-shot make history as a model input
     1a open k    each shot type's make rate shrunk toward his OPENING make rate for that type (his FGA before his
                  team's first points, opening.py ev): mk' = (oM + k mk) / (oA + k)
     1b first k   all his make rates scaled by his FIRST-SHOT make rate (team's first FGA only) vs the model's rate,
                  shrunk with k pseudo shots
     1c mix k     shot-type mix shrunk toward his OPENING mix (rim / j2 / 3 shares of his opening FGA)
  2  after a miss: model vs actual chance the other team scores first after the tip team's first shot misses
     (diagnostic); 2 ob x scales the offensive rebound rate (the only knob that moves the after-miss split)
  3  fade list: starters with 4+ past first shots and a poor shrunk first-shot make rate (or 3-heavy first shooters
     who miss) get their game first-basket chance x m (renormalized)

Scores: game log loss / Brier (first points incl FT, FanDuel rule), #1 pick hit, play-list rule (calibrated tip 60%+
and #1 16%+), ROI at real FanDuel prices (top3_log odds / fd_odds + odds feed market_check), team first basket
calibration (team chain share shrunk 0.1 to 1/5, as live). Fit season 2025-26 picks k / m; 2026-27 is out of sample.

  python3 analysis/nba/backtest_firstshot.py     # table, writes out/backtest_firstshot.json
"""
import csv, json, math, os, sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import backtest_chain as bc  # noqa: E402
import backtest_fix as bf  # noqa: E402
import chain_model as cm  # noqa: E402
from build_nba_tab import tip_cal  # noqa: E402

KI = {'rim': 0, 'j2': 1, '3': 2}
LG_FS = 0.44   # league first-shot make rate (prior for the fade rule)

# ---------- walk-forward first-shot stats ----------
STATE = {'d': None}
_orig_season_of = bf.season_of


def _season_of(d):
    STATE['d'] = d
    return _orig_season_of(d)


bf.season_of = _season_of


class FS:
    def __init__(self):
        games, self.OP = [], {}
        for s in ('2025-26', '2026-27'):
            games += [x for x in bf.load('games', s).values() if x['type'] == 2]
            self.OP.update(bf.load('opening', s))
        self.games = sorted(games, key=lambda x: (x['date'], x['id']))
        self.i = 0
        self.S = defaultdict(lambda: defaultdict(float))

    def advance(self, d):
        while self.i < len(self.games) and self.games[self.i]['date'] < d:
            g = self.games[self.i]; self.i += 1
            op = self.OP.get(g['id'], {})
            for tm, evs in op.get('ev', {}).items():
                first = True
                for pid, kind, made in evs:
                    if kind == 'ft':
                        continue
                    z = self.S[pid]
                    k = KI[kind]
                    z[f'oA{k}'] += 1; z[f'oM{k}'] += bool(made)
                    if first:
                        z['fsA'] += 1; z['fsM'] += bool(made); z[f'fsA{k}'] += 1; z[f'fsM{k}'] += bool(made)
                        first = False

    def get(self, pid):
        self.advance(STATE['d'])
        return self.S[pid]


FST = FS()

# ---------- wrappers (variants only; c keys starting fs_) ----------
_orig_pp = cm.player_params


def player_params(p, L, c=cm.CH):
    out = _orig_pp(p, L, c)
    if not any(k.startswith('fs_') for k in c):
        return out
    pos = p.get('pos') if p.get('pos') in ('G', 'F', 'C') else 'F'
    A, M = (p['rA'], p['jA'], p['tA']), (p['rM'], p['jM'], p['tM'])
    mix = [(A[i] + c['k_mix'] * L['pmix'][pos][i]) / (sum(A) + c['k_mix']) for i in range(3)]
    mk = [(M[i] + c['k_fg'] * L['kfg'][i]) / (A[i] + c['k_fg']) for i in range(3)]
    z = FST.get(p['pid'])
    if c.get('fs_open'):
        k = c['fs_open']
        mk = [(z[f'oM{i}'] + k * mk[i]) / (z[f'oA{i}'] + k) for i in range(3)]
    if c.get('fs_mix'):
        k = c['fs_mix']
        oa = sum(z[f'oA{i}'] for i in range(3))
        mix = [(z[f'oA{i}'] + k * mix[i]) / (oa + k) for i in range(3)]
    if c.get('fs_mks'):   # idea 2 fix try: scale every make rate (longer opening, smaller tip-team edge)
        mk = [v * c['fs_mks'] for v in mk]
    fg = sum(x * y for x, y in zip(mix, mk))
    if c.get('fs_first'):
        k = c['fs_first']
        # his expected first-shot makes at the model's rates, on the types he actually took first
        exp = sum(z[f'fsA{i}'] * mk[i] for i in range(3))
        r = (z['fsM'] + k * fg) / (exp + k * fg) if (exp + k * fg) > 0 else 1
        fg = min(0.95, fg * r)
    out['fg'] = fg
    return out


cm.player_params = player_params

_orig_team_init = cm.Team.__init__


def team_init(self, P, to, ob, cred, jumper_idx=None, c=cm.CH):
    _orig_team_init(self, P, to, ob, cred, jumper_idx, c)
    if c.get('fs_ob'):
        self.ob = min(0.6, ob * c['fs_ob'])


cm.Team.__init__ = team_init

STASH = []   # (teams, pt, snapshot) for the baseline chain, in rec order
VSTASH = defaultdict(list)   # variant name -> [(teams, pt)] for variants with _diag
_orig_gp = cm.game_probs


def game_probs(teams, ptip_a, c=cm.CH):
    if not c.get('_rawtip'):
        ptip_a = tip_cal(ptip_a)
    if c.get('_stash'):   # walk-forward snapshot of each starter's first-shot counts (for the post-hoc fade)
        snap = {x['pid']: dict(FST.get(x['pid'])) for t in teams for x in t.P}
        STASH.append((teams, ptip_a, snap))
    if c.get('_diag'):
        VSTASH[c['_n']].append(teams)
    return _orig_gp(teams, ptip_a, c)


cm.game_probs = game_probs


# ---------- idea 2: after-miss chain ----------
def play_from(teams, fresh, resets, absorb, c=cm.CH):
    for _ in range(c['steps']):
        nf, nr, tot = {}, {}, 0.0
        for kind, (ti, ph), m in [('f', k, v) for k, v in fresh.items()] + [('r', k, v) for k, v in resets.items()]:
            if m < 1e-12:
                continue
            tot += m
            T = teams[ti]
            q = (T.q1b if ph == 0 else T.q1) if kind == 'f' and ph in (0, 1) else T.q2
            reb = []
            out = cm._segment(T, q, m, absorb[ti], None, reb)
            rs, o2 = cm._rebounds(T, reb, absorb[ti])
            nr[(ti, ph)] = nr.get((ti, ph), 0) + rs
            out += o2
            nf[(1 - ti, 1 if ph == 0 else 2)] = nf.get((1 - ti, 1 if ph == 0 else 2), 0) + out
        fresh, resets = nf, nr
        if tot < 1e-9:
            break
    return absorb


def after_miss(teams, f, c=cm.CH):
    """Tip team f's first shot (an FGA) missed. Returns (P other team scores first, P shooter scores first)."""
    T = teams[f]
    w = [T.q1b[i] * (1 - x['tr']) * (1 - x['fg']) for i, x in enumerate(T.P)]
    sw = sum(w); w = [v / sw for v in w]
    absorb = [[0.0] * len(t.P) for t in teams]
    reb = []
    cm._orebs(T, T.ob, reb)
    rs, o2 = cm._rebounds(T, reb, absorb[f])
    play_from(teams, {(1 - f, 1): (1 - T.ob) + o2}, {(f, 0): rs}, absorb, c)
    tot = sum(absorb[0]) + sum(absorb[1])
    return sum(absorb[1 - f]) / tot, sum(wi * a for wi, a in zip(w, absorb[f])) / tot


def tipteam_first(teams, f, c=cm.CH):
    a = cm.play(teams, f, c)
    return sum(a[f]) / (sum(a[0]) + sum(a[1]))


# ---------- idea 3: fade (post-hoc on game chances) ----------
def fade(pr, snap, m, mode):
    out = {}
    for p, v in pr.items():
        z = defaultdict(float, snap.get(p, {}))
        flag = False
        if z['fsA'] >= 4:
            rate = (z['fsM'] + 5 * LG_FS) / (z['fsA'] + 5)
            flag = rate < 0.36
            if mode == '3s':
                f3 = z['fsA2'] / z['fsA']
                flag = f3 >= 0.5 and (z['fsM2'] + 5 * 0.36) / (z['fsA2'] + 5) < 0.30
        out[p] = v * (m if flag else 1)
    s0, s1 = sum(pr.values()), sum(out.values())
    return {p: v * s0 / s1 for p, v in out.items()}, sum(1 for p in pr if out[p] < pr[p] * 0.999)


# ---------- real FanDuel prices ----------
def dec(o):
    o = float(o)
    return 1 + o / 100 if o > 0 else 1 + 100 / -o


def load_prices():
    pr = {}
    for r in csv.DictReader(open(os.path.join(HERE, 'out', 'top3_log.csv'))):
        o = r.get('fd_odds') or r.get('odds')
        if o:
            try:
                pr[(r['date'], r['player'])] = dec(o)
            except ValueError:
                pass
    mc = os.path.join(os.path.dirname(HERE), 'odds', 'out', 'market_check.csv')
    if os.path.exists(mc):
        for r in csv.DictReader(open(mc)):
            if r['sport'] == 'NBA' and r['market'] == 'fb' and r['fd_price']:
                try:
                    pr.setdefault((r['date'], r['pick']), dec(r['fd_price']))
                except ValueError:
                    pass
    return pr


# ---------- scoring ----------
def se_pair(a, b):
    d = [x - y for x, y in zip(a, b)]
    m = sum(d) / len(d)
    return m, math.sqrt(sum((x - m) ** 2 for x in d) / (len(d) - 1) / len(d))


def evaluate(rs, k, prices):
    o = bf.score(rs, k)
    top = [0, 0]; pl = [0, 0, 0.0]; roi_take = [0, 0.0, 0]; roi_top = [0, 0.0, 0]; roi_pl = [0, 0.0, 0]
    for r in rs:
        pr = r['probs'][k]
        if r['win'] not in pr:
            continue
        s = sum(pr.values())
        best = max(pr, key=pr.get)
        top[0] += best == r['win']; top[1] += 1
        tc = tip_cal(r['pt'])
        on_pl = max(tc, 1 - tc) >= 0.60 and pr[best] / s >= 0.16
        if on_pl:
            pl[0] += best == r['win']; pl[1] += 1; pl[2] += pr[best] / s
        nm = r['g'].get('nm', {})
        for p, v in pr.items():
            dd = prices.get((r['d'], nm.get(p)))
            if not dd:
                continue
            win = p == r['win']
            pnl = dd - 1 if win else -1
            if v / s * dd >= 1.2:
                roi_take[0] += 1; roi_take[1] += pnl; roi_take[2] += win
            if p == best:
                roi_top[0] += 1; roi_top[1] += pnl; roi_top[2] += win
                if on_pl:
                    roi_pl[0] += 1; roi_pl[1] += pnl; roi_pl[2] += win
    return dict(n=o['n'], ll=o['ll'], br=o['br'], llg=o['llg'], top=top, pl=pl, roi_take=roi_take, roi_top=roi_top,
                roi_pl=roi_pl, dec=o['dec'])


def team_eval(rs, k):
    ll, pts = [], []
    for r in rs:
        pr = r['team'][k]
        for tm in (r['g']['away'], r['g']['home']):
            tgt = r['tp'].get(tm)
            mine = [p for p in pr if r['tmof'][p] == tm]
            if not tgt or tgt not in mine:
                continue
            for p in mine:
                v = 0.9 * pr[p] + 0.02
                pts.append((v, p == tgt))
                if p == tgt:
                    ll.append(-math.log(v))
    pts.sort()
    b = []
    for i in range(5):
        ch = pts[i * len(pts) // 5:(i + 1) * len(pts) // 5]
        b.append((sum(v for v, _ in ch) / len(ch), sum(h for _, h in ch) / len(ch), len(ch)))
    return ll, b


def main():
    V = {'chain': {'_stash': True}, 'chain rawtip': {'_rawtip': True}}
    for k in (20, 50, 150):
        V[f'1a open k{k}'] = {'fs_open': k}
    for k in (5, 15, 40):
        V[f'1b first k{k}'] = {'fs_first': k}
    for k in (20, 60):
        V[f'1c mix k{k}'] = {'fs_mix': k}
    for x in (0.85, 1.15):
        V[f'2 ob x{x}'] = {'fs_ob': x}
    for x in (0.9, 0.8):
        V[f'2 make x{x}'] = {'fs_mks': x, '_diag': True}
    if len(sys.argv) > 1 and sys.argv[1].startswith('{'):
        V.update(json.loads(sys.argv[1]))
    for name in V:
        if name != 'chain':
            V[name]['_n'] = name   # keeps variant dicts distinct
    recs = bc.run(V)
    assert len(STASH) == len(recs), (len(STASH), len(recs))
    # idea 3 fade variants, post-hoc on the baseline chain and on any combined variant
    nflag = defaultdict(int)
    for r, (_, _, snap) in zip(recs, STASH):
        base = r['probs']['chain']
        for m in (0.9, 0.8, 0.7):
            r['probs'][f'3 fade x{m}'], n = fade(base, snap, m, 'all'); nflag[f'3 fade x{m}'] += n
            r['probs'][f'3 fade3s x{m}'], n = fade(base, snap, m, '3s'); nflag[f'3 fade3s x{m}'] += n
            r['team'][f'3 fade x{m}'] = r['team']['chain']; r['team'][f'3 fade3s x{m}'] = r['team']['chain']
        for name in V:
            if name.startswith('combo'):
                for m in (0.9, 0.8):
                    r['probs'][f'{name} +fade x{m}'], _ = fade(r['probs'][name], snap, m, 'all')
                    r['team'][f'{name} +fade x{m}'] = r['team'][name]
    # idea 2 diagnostic (baseline chain)
    diag = {}
    for p0, p1 in (('2025-26', ('0', '2026-07-01')), ('2026-27', ('2026-07-01', '9'))):
        m_oth, m_sh, a_oth, a_sh, n = 0.0, 0.0, 0, 0, 0
        m_tt, a_tt, ntt = 0.0, 0, 0
        for r, (teams, pt, _) in zip(recs, STASH):
            if not (p1[0] <= r['d'] < p1[1]):
                continue
            g = r['g']
            f = 0 if g['tip']['w'] == g['away'] else 1
            ftm = g['tip']['w']
            m_tt += tipteam_first(teams, f); a_tt += g['fp'][1] == ftm; ntt += 1
            seq = bc_seq(g['id'])
            if not seq:
                continue
            e = seq[0]
            if e[0] != 'S' or e[1] != ftm or e[4]:
                continue
            po, ps = after_miss(teams, f)
            m_oth += po; m_sh += ps; a_oth += g['fp'][1] != ftm; a_sh += g['fp'][0] == e[2]; n += 1
        diag[p0] = dict(n=n, model_other=m_oth / n, actual_other=a_oth / n, model_shooter=m_sh / n,
                        actual_shooter=a_sh / n, n_tip=ntt, model_tipteam=m_tt / ntt, actual_tipteam=a_tt / ntt)
    for name, TL in VSTASH.items():   # tip team scores first, model vs actual, per diag variant
        for p0, lo, hi in (('2025-26', '0', '2026-07-01'), ('2026-27', '2026-07-01', '9')):
            m = a = n = 0
            for r, teams in zip(recs, TL):
                if lo <= r['d'] < hi:
                    g = r['g']; f = 0 if g['tip']['w'] == g['away'] else 1
                    m += tipteam_first(teams, f); a += g['fp'][1] == g['tip']['w']; n += 1
            diag[f'{name} {p0}'] = dict(model_tipteam=m / n, actual_tipteam=a / n, n_tip=n)
            print(f"  {name} {p0}: tip team scores first model {m / n:.1%} actual {a / n:.1%} (n {n})")
    prices = load_prices()
    parts = {'2025-26': [r for r in recs if r['d'] < '2026-07-01'], '2026-27': [r for r in recs if r['d'] >= '2026-07-01']}
    keys = list(V) + [k for k in recs[0]['probs'] if k not in V and k != 'current']
    res, team = {}, {}
    for k in keys:
        res[k] = {p: evaluate(rs, k, prices) for p, rs in parts.items()}
        team[k] = {p: team_eval(rs, k) for p, rs in parts.items()}
    print(f"games {', '.join(f'{p} {len(rs)}' for p, rs in parts.items())}; priced players {len(prices)}")
    print('idea 2 diagnostic (tip team first shot missed):')
    for p, d in ((p, d) for p, d in diag.items() if 'n' in d):
        print(f"  {p}: n {d['n']}  other team scores first model {d['model_other']:.1%} actual {d['actual_other']:.1%}"
              f" (SE {math.sqrt(d['actual_other'] * (1 - d['actual_other']) / d['n']):.1%});  shooter model "
              f"{d['model_shooter']:.1%} actual {d['actual_shooter']:.1%};  tip team scores first (all {d['n_tip']}) "
              f"model {d['model_tipteam']:.1%} actual {d['actual_tipteam']:.1%}")
    hdr = (f"{'variant':24}" + ''.join(f" | {p}: LL (d, SE)  Brier  #1 hit  playlist hit/exp  ROI#1 n  ROItake n"
                                       for p in parts) + " | teamLL d26")
    print(hdr)
    out = {'diag': diag, 'n_flag': dict(nflag), 'variants': {}}
    for k in keys:
        row = f'{k:24}'
        out['variants'][k] = {}
        for p in parts:
            e = res[k][p]
            d, s = se_pair(e['llg'], res['chain'][p]['llg']) if k != 'chain' else (0, 0)
            tl = team[k][p][0]
            td, ts = se_pair(tl, team['chain'][p][0]) if k != 'chain' else (0, 0)
            pl = e['pl']
            rt, rk = e['roi_top'], e['roi_take']
            row += (f" | {e['ll']:.4f} ({d:+.4f}, {s:.4f}) {e['br']:.4f} {e['top'][0] / e['top'][1]:5.1%} "
                    f"{pl[0]}/{pl[1]} {pl[0] / max(1, pl[1]):5.1%}/{pl[2] / max(1, pl[1]):5.1%} "
                    f"{rt[1] / max(1, rt[0]):+5.0%} {rt[0]:3d} {rk[1] / max(1, rk[0]):+5.0%} {rk[0]:3d}")
            out['variants'][k][p] = dict(ll=e['ll'], d_ll=d, se=s, brier=e['br'], top=e['top'], playlist=pl,
                                         roi_top=rt, roi_take=rk, roi_playlist=e['roi_pl'], team_ll=sum(tl) / len(tl),
                                         d_team=td, se_team=ts, team_cal=team[k][p][1], calib=e['dec'])
        row += f" | {out['variants'][k]['2026-27']['d_team']:+.4f}"
        print(row)
    for p in parts:
        print(f"team FB calibration (chain, {p}, quintiles pred/hit/n):",
              ' '.join(f"{a:.1%}/{h:.1%}/{n}" for a, h, n in team['chain'][p][1]))
    print('flagged player-games:', dict(nflag))
    json.dump(out, open(os.path.join(HERE, 'out', 'backtest_firstshot.json'), 'w'), indent=1)


_SEQ = {}


def bc_seq(gid):
    if not _SEQ:
        for s in ('2025-26', '2026-27'):
            for k, v in bf.load('chain', s).items():
                _SEQ[k] = v.get('seq')
    return _SEQ.get(gid)


if __name__ == '__main__':
    main()
