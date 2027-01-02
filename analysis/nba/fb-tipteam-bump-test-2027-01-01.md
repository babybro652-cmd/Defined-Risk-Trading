# Tip-team bump test (Tim approved 1/1/27)

Follow-up to `fb-miss-pool-test-2027-01-01.md`: in the backtest the tip favorite scores first 61-62% in play-list games,
the chain says 57-58%. Test a bump on P(tip-favored team scores first).

RESEARCH ONLY. No live model, skill or play-list change. Script: `python3 analysis/nba/fb_tipteam_bump_test.py`
(`FBMP_CACHE=<pickle>` reuses the fb_miss_pool_test chain run). Same data: live chain, walk-forward, calibrated tip,
actual starters and jumpers. 2025-26 from 12/1/25 (933 games), 2026-27 through 12/31/26 (505 games).

## Verdict: do NOT adopt
- Best bump: "scaled" T + 0.25 x (tip - 50%) (about +2.5 pts at 60% tip, +6 at 74%) or flat +1.7 pts. The knob is the
  same fit on either season (scaled 0.25 / 0.25; add 0.018 / 0.016), so it is stable.
- The gain is tiny and inside noise: out of sample, team first score log loss -0.0015 (SE 0.0024) on 2026-27 and
  -0.0012 (SE 0.0016) on 2025-26. Under 1 SE both ways. Expanding monthly refit: -0.0008 (SE 0.0012).
  Knob SE is about half its size (scaled 0.25 SE 0.13; add 0.017 SE 0.013): 1 to 2 SE from zero.
- The first basket log loss moves by exactly the same amount (the bump only moves weight between teams; shares inside a
  team are unchanged), so team first score is the only thing the bump can improve.
- Why not: the gap is a BACKTEST artifact. The backtest knows the actual jumpers. With them the tip favorite at 60%+
  won 64-91% of tips by bucket vs our calibrated 62-75% (mostly 73-91% in 2025-26). Live (projected jumpers, co-start rule) the tip is about right and the
  gap is gone: 60%+ tip games, tip favorite won the tip 64.7% (model 66.6%) and scored first 55.2% (model about 56.6%,
  116 games, SE 4.6). Play list live 59.7% vs about 57.3% (77 games, SE 5.7). After a tip win the chain is already
  about right or a bit high (model 68-70%, actual 56-77% by bucket).
- Trust: low. Under 1 SE out of sample, and the live data (the only data that matches how we pick) shows no gap.

## 1. Where the gap sits (backtest)
| Season | Tip % | Games | Tip-fav first model | actual | Tip won model | actual | First after tip win, model | actual |
|---|---|---|---|---|---|---|---|---|
| 2025-26 | 50-55 | 363 | 51.1% | 52.3% | 52.4% | 48.2% | 68.8% | 72.0% |
| 2025-26 | 55-60 | 283 | 52.7% | 53.7% | 57.2% | 64.0% | 68.4% | 61.3% |
| 2025-26 | 60-65 | 172 | 54.5% | 55.8% | 62.1% | 72.7% | 68.7% | 65.6% |
| 2025-26 | 65-70 | 81 | 56.6% | 60.5% | 67.0% | 77.8% | 68.8% | 66.7% |
| 2025-26 | 70+ | 34 | 59.7% | 70.6% | 74.6% | 91.2% | 69.1% | 71.0% |
| 2026-27 | 50-55 | 190 | 50.9% | 52.6% | 52.4% | 48.4% | 68.4% | 65.2% |
| 2026-27 | 55-60 | 152 | 53.1% | 53.9% | 57.4% | 62.5% | 68.9% | 65.3% |
| 2026-27 | 60-65 | 92 | 55.2% | 50.0% | 62.2% | 64.1% | 69.2% | 55.9% |
| 2026-27 | 65-70 | 35 | 57.7% | 74.3% | 67.6% | 74.3% | 69.7% | 76.9% |
| 2026-27 | 70+ | 36 | 60.4% | 66.7% | 74.3% | 80.6% | 69.9% | 69.0% |

All of the gap is the tip itself at 60%+ (with the real jumpers known), not what happens after the tip.

### Live check (top3_log tip + first_events, 11/4/26 to 1/1/27)
| Games | n | Tip model | Tip won | Tip-fav first, model est | actual (SE) |
|---|---|---|---|---|---|
| all | 338 | 58.8% | 57.4% | 53.5% | 55.3% (2.7) |
| under 60% tip | 222 | 54.7% | 53.6% | 51.9% | 55.4% (3.4) |
| 60%+ tip | 116 | 66.6% | 64.7% | 56.6% | 55.2% (4.6) |
| play list | 77 | 68.2% | 62.3% | 57.3% | 59.7% (5.7) |
Model T estimated from the backtest line T = 0.299 + 0.402 x tip (live T is not logged; top3_log holds the top 3 only).

## 2. Families and fits
T = model P(tip favorite scores first). Tip-team players x T'/T, the other team x (1-T')/(1-T).
add T+x, mult T(1+x), logit shift, scaled T + x(tip-0.5), hinge T + x max(0, tip-0.60).

| Family | Fit 25-26 (SE) | Fit 26-27 (SE) | Fit both (SE) |
|---|---|---|---|
| add | 0.018 (0.016) | 0.016 (0.022) | 0.017 (0.013) |
| mult | 0.038 (0.031) | 0.034 (0.041) | 0.036 (0.025) |
| logit | 0.072 (0.066) | 0.064 (0.090) | 0.068 (0.053) |
| scaled | 0.250 (0.166) | 0.250 (0.204) | 0.250 (0.129) |
| hinge | 0.770 (0.414) | 0.620 (0.434) | 0.700 (0.298) |

Team LL curve (d x1000 vs chain, 25-26 / 26-27): add +1 pt -0.53/-0.44, +2 pts -0.66/-0.48, +4 pts +0.29/+0.66 (worse
past +3). scaled 0.25 -1.17/-1.46, 0.5 back to 0. hinge best 0.7-0.8 in 25-26, 0.6 in 26-27; past 1.1 it hurts 26-27.

## 3. Out of sample (fit on one season, score the other)
LL deltas x1000, negative = better. Grids: tip-team top 2 of each play-list game, one leg per game, every leg combo;
FD-like price from the BASE chain chance (the market does not move with our bump). Real FD ROI only exists for 2026-27
(about 100 priced #1 picks).

| Variant | Test | d team LL (SE) | d FB LL (SE) | #1 hit | Play list n / #1 hit (exp) | PL tip-fav first model / actual | PL tip-team pair hit (exp) | 2-leg grid hits/n, ROI FD-like (SE) | 3-leg hits/n | ROI #1 real FD (n) |
|---|---|---|---|---|---|---|---|---|---|---|
| chain | 26-27 | 0 | 0 | 15.4% | 100 / 22.0% (20.6%) | 57.9 / 61.0 | 34.0% (33.3%) | 4/228 -40% (30) | 0/136 | +6% (101) |
| add 0.018 | 26-27 | -0.50 (1.60) | -0.50 (1.60) | 16.6% | 108 / 22.2% (20.9%) | 59.5 / 61.1 | 35.2% (34.0%) | 7/260 +0% (48) | 1/152 | +20% (100) |
| mult 0.038 | 26-27 | -0.62 (1.82) | -0.62 (1.82) | 16.4% | 109 / 22.9% (20.9%) | 59.9 / 61.5 | 35.8% (34.2%) | 8/268 +16% (48) | 1/160 | +20% (100) |
| scaled 0.25 | 26-27 | -1.46 (2.38) | -1.46 (2.38) | 16.0% | 116 / 21.6% (21.4%) | 62.0 / 61.2 | 36.2% (35.2%) | 11/328 +34% (39) | 1/256 | +19% (101) |
| hinge 0.77 | 26-27 | -1.66 (3.32) | -1.66 (3.32) | 15.6% | 112 / 21.4% (22.1%) | 63.7 / 61.6 | 36.6% (36.2%) | 9/288 +16% (44) | 1/192 | +6% (101) |
| chain | 25-26 | 0 | 0 | 15.0% | 118 / 22.9% (18.8%) | 56.6 / 61.9 | 38.1% (31.0%) | 12/216 +111% (60) | 1/88 | - |
| add 0.016 | 25-26 | -0.66 (1.05) | -0.66 (1.05) | 15.2% | 138 / 23.9% (18.9%) | 58.1 / 59.4 | 37.7% (31.5%) | 14/300 +84% (44) | 1/160 | - |
| mult 0.034 | 25-26 | -0.78 (1.18) | -0.78 (1.18) | 14.9% | 140 / 23.6% (18.9%) | 58.4 / 60.0 | 37.9% (31.7%) | 15/308 +95% (43) | 1/168 | - |
| scaled 0.25 | 25-26 | -1.17 (1.59) | -1.17 (1.59) | 15.1% | 160 / 24.4% (19.2%) | 60.5 / 60.6 | 39.4% (32.5%) | 18/384 +95% (39) | 1/240 | - |
| hinge 0.62 | 25-26 | -1.64 (1.50) | -1.64 (1.50) | 15.3% | 154 / 24.0% (19.3%) | 60.7 / 61.0 | 39.0% (32.6%) | 17/360 +95% (43) | 1/200 | - |

Team Brier: 0.2447 -> 0.2440 (scaled, 26-27); 0.2456 -> 0.2451 (25-26). FB Brier moves in the 4th decimal.

- Calibration: the scaled bump closes the play-list team gap in the backtest (62.0 vs 61.2, 60.5 vs 60.6).
- #1 pick: about the same (+1.2 pts 26-27 with add, +0.1 25-26). Ranking changes only where a close #1 swaps team.
- Play list: the bump pushes more tip-team #1 picks over 16%, so the list grows 8-16% (100 -> 108-116 in 26-27,
  118 -> 138-160 in 25-26). The added games hit at about the same rate as the old ones.
- 2-leg grids: more combos, similar hit rate. ROI SE 39-48 pts: nothing readable. 3-leg: 1 hit either way.
- Real FD ROI on the #1 pick: +6% -> +20% on about 100 bets (SE about 45 pts): noise.

### Expanding walk-forward (refit each month on all earlier games, 1/26 to 12/26, 1,241 games)
add -0.38 (SE 0.75), scaled -0.78 (SE 1.17), hinge -0.04 (SE 1.80) x1000 team LL. Knob settles by April 2026
(add 0.014-0.023, scaled 0.23-0.31).

## 4. Tonight-style (1/1/27 final build, Poeltl OUT)
| Game | Tip fav | Tip | Tip-fav first chain -> scaled 0.25 | #1 | Play list | Tip-team top 2 |
|---|---|---|---|---|---|---|
| SA @ WSH | SA | 74% | 61.6% -> 67.6% | Wembanyama 25.6 -> 28.1% | Y -> Y | Wemby 25.6 -> 28.1, Vassell 12.4 -> 13.6 |
| ORL @ DET | ORL | 61% | 51.6% -> 54.3% | Duren 15.2 -> 14.3% | N -> N | Bane 12.7 -> 13.4, Carter 12.0 -> 12.6 |
| LAC @ TOR | LAC | 58% | 49.6% -> 51.6% | Murray-Boyles 16.5 -> 15.8% | N -> N | Lopez 12.0 -> 12.5, Ingram 11.2 -> 11.7 |
| PHI @ MIL | MIL | 51% | 46.8% -> 47.2% | Ware 14.1 -> 14.2% | N -> N | unchanged |
| DAL @ HOU | HOU | 51% | 53.6% -> 53.8% | Sengun 16.9% | N -> N | unchanged |
| BOS @ UTAH | BOS | 50% | 49.8% -> 49.9% | George 16.4 -> 16.5% | N -> N | unchanged |

- SA pool: same two legs (Wemby, Vassell), each up about 10% relative (Wemby fair +290 -> +256). The pair still dies
  together on a WSH first score, as it did 1/1.
- Play list: no change at the 60% tip / 16% #1 cut. Flat add +1.7 pts lifts every tip favorite's #1 about 0.5 pt, but
  only SA has a 60%+ tip, so nothing joins. Hinge 0.7 moves only SA (Wemby 29.8%).

## What would change this
- Log the live model T (p_team_first of the tip favorite) every night in top3_log or a tip-team column; after about 300
  live 60%+ tip games (about 5 months) test the bump on LIVE numbers. If live 60%+ games run 4+ pts over the model
  at that size (about 1.5 SE), rerun this script on the live set.
- The backtest tip with actual jumpers runs about 10 pts hot at 60%+. Any future backtest of tip-driven rules
  should use projected jumpers, or it will overrate tip favorites.
