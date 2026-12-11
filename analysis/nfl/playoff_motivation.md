# Late-season playoff motivation vs the closing line (NFL)

Tim asked 12/10/26: late in the season, do teams that need wins beat the line?
Script: `analysis/nfl/test_playoff_motivation.py` (stdlib only, runs in about 1 second).
Data: nflverse `games.csv` (scores, closing spread_line / total_line / moneylines), regular season
weeks 14 to the final week, 2012-2025 (1,964 team-games). Snap counts: nflverse `snap_counts_<year>.csv`
(2013+, cached under `analysis/nfl/raw/snaps/`, gitignored).

## Verdict

**No usable, stable edge on sides.** The market already prices motivation.

- In the hunt vs Eliminated: hunt team covers 48.8% (102-107), p = 0.78 vs 50%. 48.0% early, 49.5% recent.
  Straight-up 71.2% vs 71.6% implied. Points vs implied team total +0.4 (se 0.6).
- In the hunt vs Clinched: 48.1% (26-28). Flips from 60% (2012-18, n 25) to 38% (2019-25, n 29): noise.
- Eliminated teams overall: 50.0% ATS (161-161), win 29.1% vs 29.8% implied. Not a fade, not a play.
- Nothing clears 52.4% with p < 0.10; no split holds across both eras.

**The one real effect is usage, not motivation:** clinched teams rest starters in the final week
(QB1 snaps -35% vs his own average, RB1/WR1 -25%; QB1 under 50% snaps in 36% of cases, vs 10% for
eliminated teams). Lines move for it (rested teams' implied win 47%), and those teams still went 7-14 ATS
(p 0.19, small sample). For our player models that matter, this is the part to act on.

## Recommendation (no model changed)

1. Sides/totals: no motivation filter. Do not bet "team needs it" angles.
2. Final week only (Week 18): add a "clinched, seed locked or nothing to gain" flag in `first_td_week.py`
   and the anytime TD shortlist. For those teams, skip starters for first TD / anytime TD until the coach
   confirms who plays, and do not rely on season usage shares (they overstate starters by about 25%).
   Backups get the usage, so the existing backup shift is the right tool once rest is announced.
3. Team scoring for rested teams: no extra cut beyond the line (points vs team total -0.8, se 1.7).
4. Revisit after Week 18 2026 with that season added.

## Rules used (walk-forward, results before the game only)

- Spots per conference: 6 through 2019 (4 division + 2 wild card), 7 from 2020. Ties count half a win.
  No tiebreakers, so the rules are conservative: some teams that had clinched by tiebreaker are labeled
  "In the hunt", and some tiebreaker-eliminated teams too. Clinched therefore has only 126 team-games.
- **Clinched**: division clinched (no rival's max wins reaches mine), or at most (wild cards - 1) other
  conference teams can reach my current wins.
- **Eliminated**: a division rival already has more wins than my max, and the conference teams already
  above my max, minus one per division they come from, number at least the wild card count.
- **In the hunt**: neither, and within 1 game (standard games back) of the division lead or the last wild card.
- **Long shot**: alive, more than 1 game back.
- ATS from the named team's side, pushes dropped. "p beat 52.4%" = one-sided binomial P(X >= wins) at 52.4%
  ("fade" = the other side was tested). Win % vs no-vig moneyline implied %. Pts vs team total =
  points scored minus (total + team spread) / 2.

## Tables

Team-games weeks 14+ by status: {'Long shot': 313, 'Clinched': 126, 'In the hunt': 1003, 'Eliminated': 486}

### In the hunt vs Eliminated (hunt team's side)

| Group | Games | ATS W-L | Cover % | p vs 50% | p beat 52.4% | Win % | Implied % | ATS margin | Pts vs team total | Opp pts vs total |
|---|---|---|---|---|---|---|---|---|---|---|
| All 2012-2025 | 212 | 102-107 | 48.8% | 0.78 | 0.66 (fade) | 71.2% | 71.6% | +1.1 (se 0.9) | +0.42 (se 0.62) | -0.64 |
| 2012-2018 | 101 | 48-52 | 48.0% | 0.76 | 0.57 (fade) | 73.3% | 70.8% | +0.6 (se 1.2) | -0.39 (se 0.84) | -1.00 |
| 2019-2025 | 111 | 54-55 | 49.5% | 1.00 | 0.69 (fade) | 69.4% | 72.4% | +1.5 (se 1.3) | +1.17 (se 0.89) | -0.32 |

### In the hunt vs Clinched (hunt team's side)

| Group | Games | ATS W-L | Cover % | p vs 50% | p beat 52.4% | Win % | Implied % | ATS margin | Pts vs team total | Opp pts vs total |
|---|---|---|---|---|---|---|---|---|---|---|
| All 2012-2025 | 54 | 26-28 | 48.1% | 0.89 | 0.59 (fade) | 42.6% | 41.5% | -2.3 (se 2.2) | -0.15 (se 1.51) | +2.13 |
| 2012-2018 | 25 | 15-10 | 60.0% | 0.42 | 0.29 | 48.0% | 39.6% | -0.7 (se 3.7) | -1.06 (se 2.53) | -0.34 |
| 2019-2025 | 29 | 11-18 | 37.9% | 0.26 | 0.20 (fade) | 37.9% | 43.2% | -3.6 (se 2.7) | +0.64 (se 1.79) | +4.26 |

### In the hunt vs Clinched, final week only

| Group | Games | ATS W-L | Cover % | p vs 50% | p beat 52.4% | Win % | Implied % | ATS margin | Pts vs team total | Opp pts vs total |
|---|---|---|---|---|---|---|---|---|---|---|
| All 2012-2025 | 22 | 10-12 | 45.5% | 0.83 | 0.51 (fade) | 50.0% | 44.8% | -1.4 (se 3.5) | -0.74 (se 2.05) | +0.69 |
| 2012-2018 | 9 | 6-3 | 66.7% | 0.51 | 0.30 | 66.7% | 41.3% | +3.8 (se 5.8) | -0.61 (se 3.84) | -4.39 |
| 2019-2025 | 13 | 4-9 | 30.8% | 0.27 | 0.17 (fade) | 38.5% | 47.3% | -5.0 (se 4.3) | -0.83 (se 2.39) | +4.21 |

### In the hunt vs Clinched, before final week

| Group | Games | ATS W-L | Cover % | p vs 50% | p beat 52.4% | Win % | Implied % | ATS margin | Pts vs team total | Opp pts vs total |
|---|---|---|---|---|---|---|---|---|---|---|
| All 2012-2025 | 32 | 16-16 | 50.0% | 1.00 | 0.67 | 37.5% | 39.3% | -2.9 (se 2.9) | +0.26 (se 2.14) | +3.12 |
| 2012-2018 | 16 | 9-7 | 56.2% | 0.80 | 0.48 | 37.5% | 38.7% | -3.2 (se 4.7) | -1.31 (se 3.41) | +1.94 |
| 2019-2025 | 16 | 7-9 | 43.8% | 0.80 | 0.48 (fade) | 37.5% | 39.8% | -2.5 (se 3.6) | +1.83 (se 2.64) | +4.30 |

### Eliminated vs anyone not eliminated (eliminated side)

| Group | Games | ATS W-L | Cover % | p vs 50% | p beat 52.4% | Win % | Implied % | ATS margin | Pts vs team total | Opp pts vs total |
|---|---|---|---|---|---|---|---|---|---|---|
| All 2012-2025 | 326 | 161-161 | 50.0% | 1.00 | 0.82 | 29.1% | 29.8% | -0.9 (se 0.7) | -0.35 (se 0.50) | +0.55 |
| 2012-2018 | 162 | 80-81 | 49.7% | 1.00 | 0.73 (fade) | 27.2% | 30.5% | -0.9 (se 1.0) | -0.75 (se 0.68) | +0.12 |
| 2019-2025 | 164 | 81-80 | 50.3% | 1.00 | 0.73 | 31.1% | 29.2% | -0.9 (se 1.0) | +0.05 (se 0.73) | +0.97 |

### Eliminated vs anyone, final week only

| Group | Games | ATS W-L | Cover % | p vs 50% | p beat 52.4% | Win % | Implied % | ATS margin | Pts vs team total | Opp pts vs total |
|---|---|---|---|---|---|---|---|---|---|---|
| All 2012-2025 | 124 | 64-59 | 52.0% | 0.72 | 0.57 | 29.8% | 30.8% | -0.8 (se 1.0) | +0.24 (se 0.78) | +1.02 |
| 2012-2018 | 64 | 32-32 | 50.0% | 1.00 | 0.70 | 21.9% | 29.0% | -1.8 (se 1.4) | -0.99 (se 1.07) | +0.80 |
| 2019-2025 | 60 | 32-27 | 54.2% | 0.60 | 0.44 | 38.3% | 32.6% | +0.3 (se 1.5) | +1.55 (se 1.12) | +1.25 |

### Clinched vs anyone not clinched, final week (clinched side)

| Group | Games | ATS W-L | Cover % | p vs 50% | p beat 52.4% | Win % | Implied % | ATS margin | Pts vs team total | Opp pts vs total |
|---|---|---|---|---|---|---|---|---|---|---|
| All 2012-2025 | 65 | 33-31 | 51.6% | 0.90 | 0.60 | 64.6% | 64.9% | +1.4 (se 1.7) | +1.49 (se 1.29) | +0.06 |
| 2012-2018 | 32 | 15-17 | 46.9% | 0.86 | 0.54 (fade) | 65.6% | 68.4% | +1.0 (se 2.6) | +0.48 (se 1.88) | -0.54 |
| 2019-2025 | 33 | 18-14 | 56.2% | 0.60 | 0.40 | 63.6% | 61.5% | +1.8 (se 2.3) | +2.47 (se 1.79) | +0.64 |

### Long shot vs Eliminated (long shot side)

| Group | Games | ATS W-L | Cover % | p vs 50% | p beat 52.4% | Win % | Implied % | ATS margin | Pts vs team total | Opp pts vs total |
|---|---|---|---|---|---|---|---|---|---|---|
| All 2012-2025 | 53 | 28-25 | 52.8% | 0.78 | 0.53 | 60.4% | 61.2% | -0.7 (se 1.9) | +0.07 (se 1.22) | +0.75 |
| 2012-2018 | 28 | 15-13 | 53.6% | 0.85 | 0.53 | 60.7% | 59.8% | -1.0 (se 2.6) | -0.37 (se 1.72) | +0.62 |
| 2019-2025 | 25 | 13-12 | 52.0% | 1.00 | 0.60 | 60.0% | 62.7% | -0.3 (se 2.8) | +0.55 (se 1.76) | +0.89 |

### All In the hunt teams vs non-hunt opponents

| Group | Games | ATS W-L | Cover % | p vs 50% | p beat 52.4% | Win % | Implied % | ATS margin | Pts vs team total | Opp pts vs total |
|---|---|---|---|---|---|---|---|---|---|---|
| All 2012-2025 | 441 | 223-207 | 51.9% | 0.47 | 0.61 | 68.3% | 65.1% | +1.2 (se 0.6) | +0.99 (se 0.45) | -0.26 |
| 2012-2018 | 205 | 108-92 | 54.0% | 0.29 | 0.35 | 71.2% | 64.3% | +1.4 (se 0.9) | +0.63 (se 0.71) | -0.74 |
| 2019-2025 | 236 | 115-115 | 50.0% | 1.00 | 0.79 | 65.7% | 65.7% | +1.1 (se 0.9) | +1.31 (se 0.58) | +0.16 |

### In the hunt vs Eliminated by games left (hunt side)

| Group | Games | ATS W-L | Cover % | p vs 50% | p beat 52.4% | Win % | Implied % | ATS margin | Pts vs team total | Opp pts vs total |
|---|---|---|---|---|---|---|---|---|---|---|
| 3+ games left | 66 | 34-31 | 52.3% | 0.80 | 0.56 | 74.2% | 75.3% | +0.4 (se 1.5) | +0.47 (se 0.95) | +0.07 |
| 2 games left | 66 | 31-33 | 48.4% | 0.90 | 0.60 (fade) | 71.2% | 71.4% | +2.6 (se 1.8) | +0.35 (se 1.35) | -2.20 |
| final week | 80 | 37-43 | 46.2% | 0.58 | 0.45 (fade) | 68.8% | 68.8% | +0.4 (se 1.3) | +0.45 (se 0.92) | +0.06 |

### Final week: starter offense snap % vs his own season average (2013-2025)

| Team status | Teams (QB1 n) | QB1 | RB1 | WR1 | WR2 | TE1 | QB1 under 50% snaps |
|---|---|---|---|---|---|---|---|
| Clinched | 58 | -35% | -25% | -25% | -19% | -23% | 21 (36%) |
| In the hunt | 135 | -13% | -10% | -12% | -7% | -6% | 21 (16%) |
| Long shot | 0 |  |  |  |  |  | 0 (0%) |
| Eliminated | 117 | -7% | -7% | -10% | -3% | -1% | 12 (10%) |

### Clinched teams in the final week: QB1 rested (<50%) vs played

| Group | Games | ATS W-L | Cover % | p vs 50% | p beat 52.4% | Win % | Implied % | ATS margin | Pts vs team total | Opp pts vs total |
|---|---|---|---|---|---|---|---|---|---|---|
| QB1 rested | 21 | 7-14 | 33.3% | 0.19 | 0.14 (fade) | 33.3% | 47.0% | -4.0 (se 2.7) | -0.81 (se 1.70) | +3.17 |
| QB1 played | 41 | 25-15 | 62.5% | 0.15 | 0.13 | 82.9% | 72.3% | +4.3 (se 2.2) | +2.40 (se 1.85) | -1.85 |
