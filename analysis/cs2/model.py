"""CS2 player prop model v1 (kills / headshots, maps 1+2). Tim 12/4/26.

Data: analysis/cs2/data/maps.csv (bo3.gg, see fetch_data.py).
Method:
  1. Team win prob p: de-vigged pre-match odds (typed in, or bo3.gg upcoming), else our Elo.
     History uses Elo only (bo3.gg stores live/closing odds on finished matches).
  2. Kills per round (KPR) from the player's last N maps, each map adjusted for that match's win prob
     (strong-team players frag more), shrunk toward the league KPR.
  3. Rounds per map sampled from real maps with a similar win-prob gap (close games = more rounds).
  4. Kills per map ~ negative binomial (mean KPR x rounds, dispersion fit from data).
     Headshots ~ binomial(kills, HS%), HS% from the player's last maps (shrunk to league).
  5. Monte Carlo over 2 maps -> mean, range, P(over line), Higher-at / Lower-at cutoffs.
"""
import csv, math, os
from collections import defaultdict
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
N_KPR = 20        # recent maps for KPR
N_HS = 30         # recent maps for HS%
PRIOR_ROUNDS = 60  # KPR shrink weight
PRIOR_KILLS = 60   # HS% shrink weight
EDGE = 0.58        # P needed for a Higher / Lower call
RANK_C = 0.9       # rank-gap slope when no odds


def _num(x, f=float):
    try:
        return f(x)
    except (TypeError, ValueError):
        return None


def load():
    maps = []
    with open(os.path.join(DATA, "maps.csv")) as f:
        for r in csv.DictReader(f):
            for k in ("rounds", "kills", "headshots", "deaths", "map_no", "win"):
                r[k] = _num(r[k], int)
            if r["rounds"] and r["kills"] is not None:
                maps.append(r)
    matches = {}
    with open(os.path.join(DATA, "matches.csv")) as f:
        for r in csv.DictReader(f):
            matches[r["match_id"]] = r
    # dedupe (same game fetched twice)
    seen, out = set(), []
    for r in maps:
        k = (r["game_id"], r["player_id"])
        if k not in seen:
            seen.add(k)
            out.append(r)
    out.sort(key=lambda r: (r["date"], r["match_id"], r["map_no"] or 0))
    return out, matches


def odds_prob(o1, o2):
    o1, o2 = _num(o1), _num(o2)
    if not o1 or not o2 or o1 <= 1 or o2 <= 1:
        return None
    a, b = 1 / o1, 1 / o2
    return a / (a + b)


def rank_prob(r1, r2):
    r1, r2 = _num(r1) or 60, _num(r2) or 60
    return 1 / (1 + math.exp(-RANK_C * (math.log(r2) - math.log(r1))))


ELO_K = 32


def elo_init(rank):
    return 1700 - 60 * math.log(_num(rank) or 60)


def build_elo(matches):
    """Pre-match Elo win prob for team1 in every match (bo3.gg stored odds are live/closing,
    favorites won 90%, so they leak results and are NOT used for history). Returns ratings too."""
    R = {}
    for m in sorted(matches.values(), key=lambda r: (r["date"], r["match_id"])):
        a, b = m["team1_id"], m["team2_id"]
        ra = R.setdefault(a, elo_init(m.get("team1_rank")))
        rb = R.setdefault(b, elo_init(m.get("team2_rank")))
        p = 1 / (1 + 10 ** ((rb - ra) / 400))
        m["_p1"] = p
        s1, s2 = _num(m["score1"], int) or 0, _num(m["score2"], int) or 0
        if s1 == s2:
            continue
        w = 1.0 if s1 > s2 else 0.0
        k = ELO_K * (1 + abs(s1 - s2) / 4)
        R[a] = ra + k * (w - p)
        R[b] = rb - k * (w - p)
    return R


def elo_prob(R, ta, tb, ranka=None, rankb=None):
    ra = R.get(str(ta), elo_init(ranka))
    rb = R.get(str(tb), elo_init(rankb))
    return 1 / (1 + 10 ** ((rb - ra) / 400))


def match_prob(m, team_id):
    """Pre-match win prob for team_id in match row m (Elo, after build_elo)."""
    p1 = m.get("_p1", 0.5)
    return p1 if str(team_id) == str(m["team1_id"]) else 1 - p1


class Calib:
    """League constants fit from the data."""

    def __init__(self, maps, matches):
        self.elo = build_elo(matches)
        k = sum(r["kills"] for r in maps)
        rd = sum(r["rounds"] for r in maps)
        self.kpr = k / rd
        hk = [r for r in maps if r["headshots"] is not None]
        self.hs = sum(r["headshots"] for r in hk) / max(1, sum(r["kills"] for r in hk))
        # per-map win prob for player's team
        xs, ys, gaps, rounds = [], [], [], []
        pkpr = defaultdict(lambda: [0, 0])
        for r in maps:
            pkpr[r["player_id"]][0] += r["kills"]
            pkpr[r["player_id"]][1] += r["rounds"]
        seen_game = set()
        for r in maps:
            m = matches.get(r["match_id"])
            if not m:
                continue
            p = match_prob(m, r["team_id"])
            r["_p"] = p
            pk, pr = pkpr[r["player_id"]]
            if pr >= 150:
                xs.append(p - 0.5)
                ys.append((r["kills"] / r["rounds"]) / (pk / pr) - 1)
            if r["game_id"] not in seen_game:
                seen_game.add(r["game_id"])
                gaps.append(abs(p - 0.5))
                rounds.append(r["rounds"])
        xs, ys = np.array(xs), np.array(ys)
        # slope of KPR ratio on win prob (through origin)
        self.slope = float((xs * ys).sum() / max(1e-9, (xs * xs).sum())) if len(xs) else 0.3
        self.gaps, self.rounds = np.array(gaps), np.array(rounds)
        # NB dispersion: Var = mu + mu^2/r, fit on kills given player KPR x rounds
        mus, res = [], []
        for r in maps:
            pk, pr = pkpr[r["player_id"]]
            if pr >= 150:
                mu = pk / pr * r["rounds"] * (1 + self.slope * (r.get("_p", 0.5) - 0.5))
                mus.append(mu)
                res.append((r["kills"] - mu) ** 2 - mu)
        mus, res = np.array(mus), np.array(res)
        a = float((res * mus ** 2).sum() / max(1e-9, (mus ** 4).sum()))  # res ~ mu^2 / r
        self.nb_r = 1 / a if a > 1e-4 else 1e4

    def mult(self, p):
        return 1 + self.slope * (p - 0.5)

    def sample_rounds(self, p, n, rng):
        gap = abs(p - 0.5)
        idx = np.argsort(np.abs(self.gaps - gap))[: max(80, len(self.gaps) // 6)]
        return rng.choice(self.rounds[idx], size=n)


def player_history(maps, player, before=None):
    pl = player.lower()
    rows = [r for r in maps if (r["player"] or "").lower() == pl or r["player_id"] == player]
    if not rows:
        rows = [r for r in maps if pl in (r["player"] or "").lower()]
        names = {r["player"] for r in rows}
        if len(names) > 1:
            raise SystemExit(f"Player '{player}' matches several: {sorted(names)}")
    if before:
        rows = [r for r in rows if r["date"] < before]
    return rows


def rates(hist, cal):
    """Opponent-adjusted KPR and HS% from recent maps."""
    rk = hist[-N_KPR:]
    k = sum(r["kills"] / cal.mult(r.get("_p", 0.5)) for r in rk)
    rd = sum(r["rounds"] for r in rk)
    kpr = (k + cal.kpr * PRIOR_ROUNDS) / (rd + PRIOR_ROUNDS)
    rh = [r for r in hist[-N_HS:] if r["headshots"] is not None]
    hk = sum(r["kills"] for r in rh)
    hs = (sum(r["headshots"] for r in rh) + cal.hs * PRIOR_KILLS) / (hk + PRIOR_KILLS)
    return kpr, hs, hk


def simulate(kpr, hs, hs_kills, p, cal, prop="kills", n=20000, seed=7):
    rng = np.random.default_rng(seed)
    total = np.zeros(n)
    k_hs = hs_kills + PRIOR_KILLS
    hs_draw = rng.beta(hs * k_hs, (1 - hs) * k_hs, size=n)
    for _ in range(2):
        R = cal.sample_rounds(p, n, rng)
        mu = kpr * cal.mult(p) * R
        lam = rng.gamma(cal.nb_r, mu / cal.nb_r)
        kills = rng.poisson(lam)
        total += rng.binomial(kills, hs_draw) if prop == "hs" else kills
    return total


def summarize(sims, line=None):
    out = {"mean": float(sims.mean()), "p10": float(np.percentile(sims, 10)),
           "median": float(np.median(sims)), "p90": float(np.percentile(sims, 90))}
    if line is not None:
        out["p_over"] = float((sims > line).mean())
    # cutoffs on .5 lines
    lines = np.arange(0.5, sims.max() + 1, 1.0)
    over = np.array([(sims > L).mean() for L in lines])
    hi = lines[over >= EDGE]
    lo = lines[(1 - over) >= EDGE]
    out["higher_at"] = float(hi.max()) if len(hi) else None
    out["lower_at"] = float(lo.min()) if len(lo) else None
    return out
