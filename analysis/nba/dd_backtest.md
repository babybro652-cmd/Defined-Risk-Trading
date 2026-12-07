# NBA double-double model: backtest (built 12/6/26; 2024-25 test added 12/7/26)

Model: `analysis/nba/dd_model.py` (data cache `dd_data.py`, fit `data/dd_fit.json`). Full tables: `out/dd_backtest_tables.md`,
row-level results `out/dd_backtest_<season>.json`. Rerun: `python3 analysis/nba/dd_model.py backtest`.

## How it works
1. Minutes: his average in games with the same role (starter / bench) this season, last 10 weighted 60%; +0.08 min per
   vacated minute of a missing regular (max +4); starters lose 0.46% of minutes per point of spread beyond 8
   (fitted 2025-26: starters' minutes fall only in 12+ point spreads). 2.7% early-exit chance (injury, fouls, ejection).
2. Per-minute pts / reb / ast: this season (minute weighted) + last 10 counted twice + 400 minutes of prior
   (last season's rate, or position average).
3. Adjustments: game pace vs his team's pace; opponent pts / reb / ast allowed per possession (shrunk 20 games);
   home +1-2%; missing regulars' rebounds / assists / points shared by his share of what is left.
4. Correlated simulation: minutes shared by all three stats, then Poisson counts with correlated game multipliers
   (fitted on 2025-26: pts-reb +0.26, reb-ast +0.69, pts-ast 0.02). DD = two of pts, reb, ast at 10+.
5. Calibration (logistic, fitted on 2025-26): logit(P) = -0.042 + 0.452 logit(sim) + 0.662 logit(r), r = his DD rate this
   season in the same role, shrunk (DD + 0.9) / (games + 3); with under 5 games in that role (new starter), r = sim.
   His own DD history carries more weight than the sim; the sim adds minutes, lineup, matchup and blowout information.

## Sample
Players whose season DD rate was 15%+ going in, 5+ games played, game played (DNP = void).
Fitted parts (sim variance, blowout slope, CAL) came from 2025-26 only. Out-of-sample tests: 2026-27 through 12/5
(847 player-games) and 2024-25 full regular season (4,041, added 12/7). 2025-26: 3,528 (in sample).
Since 12/7 the history holds 2023-24 too, so prior rates are always last season's real per-minute rates (2023-24 for
2024-25; before 12/7, 2025-26 used position averages). Data: `build_past_season.py` (games file + box cache); 2023-24
and 2024-25 closing spread / total come from the ESPN core odds feed (`dd_data.fill_odds`; summary pickcenter is empty
for those seasons). Rerun all three: `python3 analysis/nba/dd_model.py backtest --season all`.

## 2024-25 test (12/7, no refit, current dd_fit.json and CAL)
| Model bucket | n | Model avg | Hit rate |
|---|---|---|---|
| 15-20% | 598 | 17.6% | 15.2% |
| 20-30% | 759 | 24.2% | 23.7% |
| 30-40% | 587 | 35.2% | 40.9% |
| 40-50% | 618 | 44.7% | 44.7% |
| 50-60% | 437 | 54.6% | 53.1% |
| 60-70% | 187 | 63.8% | 61.0% |
| 70%+ | 292 | 79.2% | 78.4% |

Mean 35.2% vs 35.0% hit. Brier 0.1878 vs season-rate baseline 0.1929 (log loss 0.556 vs 0.573), about 2.6% better.
Calibrated: every bucket within 3 points except 30-40% (runs 6 points low, safe side). No refit needed.
- Bigs: model 36.8% vs 37.2% hit, Brier 0.1913 vs 0.1954. Guards / wings: 29.9% vs 27.8% (runs 2 points high again),
  Brier 0.1765 vs 0.1849.
- Bench: 12.9% vs 11.9%, Brier 0.107 vs 0.127.
- Spread 10+: model 0.1874 vs baseline 0.1937 (better this time); spread under 10: 0.1878 vs 0.1923.

## Calibration, all three test seasons (8,416 player-games, model / hit)
| Model bucket | n | Model avg | Hit rate | Bigs (model / hit) | Guards / wings (model / hit) |
|---|---|---|---|---|---|
| 15-20% | 1,360 | 17.6% | 15.7% | 17.6 / 16.1 | 17.5 / 14.7 |
| 20-30% | 1,958 | 24.5% | 23.6% | 24.6 / 24.8 | 24.1 / 20.3 |
| 30-40% | 1,329 | 34.8% | 36.5% | 34.8 / 36.5 | 34.5 / 36.6 |
| 40-50% | 1,103 | 44.7% | 43.3% | 44.7 / 43.8 | 44.5 / 41.1 |
| 50-60% | 746 | 54.6% | 53.9% | 54.6 / 54.3 | 54.6 / 52.1 |
| 60-70% | 388 | 64.2% | 62.4% | 64.2 / 63.9 | 63.9 / 53.4 (58) |
| 70%+ | 452 | 78.7% | 76.1% | 78.9 / 76.9 | 73.4 / 53.3 (15) |

Bigs are calibrated in every bucket. Guards / wings run high at 60%+ (small samples) and 2-4 points high overall.

## Accuracy vs the simple baseline (season DD rate)
| | Model Brier | Baseline Brier | Model log loss | Baseline log loss |
|---|---|---|---|---|
| 2026-27 (out of sample) | 0.1666 | 0.1744 | 0.508 | 0.528 |
| 2024-25 (out of sample) | 0.1878 | 0.1929 | 0.556 | 0.573 |
| 2025-26 (fitted) | 0.1864 | 0.1917 | 0.554 | 0.572 |
| All three | 0.1851 | 0.1905 | 0.551 | 0.568 |

The season rate runs hot (players at a 70%+ season rate hit 73.5% over three seasons, 50-60% hit 47.5%). The model
fixes most of that. Gain is real but modest (about 3% lower Brier), and it holds in both out-of-sample seasons.

By type (all three): bigs 0.1886 vs 0.1936; guards / wings 0.1728 vs 0.1801 (model 28.7% vs 25.8% hit); bench 0.107 vs
0.133; spread 10+ 0.1879 vs 0.1897 (small gain). Note: bigs on 10+ point FAVORITES hit more than the model says every
season (2024-25 48.3% vs 39.7%, 2025-26 40.1% vs 35.1%, 2026-27 46.3% vs 36.2%); underdog bigs are on target. The
blowout minutes trim looks too strong for favored bigs. Candidate model change, not made (no refit in this pass).

## Betting sim (PRICES ESTIMATED)
No historical double-double odds on hand. Assumed book price = his recent DD rate (60% season, 40% last 10, shrunk
4 games toward 35%) plus 4% or 7% margin on the Yes side. Bet only at take-at (fair x1.2) or longer, never shorter than -300.

| Filter | Bets | Hit | ROI, 4% margin | ROI, 7% margin |
|---|---|---|---|---|
| RULE (bigs, starters, 35%+, spread under 10), 2024-25 | 126 | 35% | +11.1% | +13.8% (108 bets) |
| RULE, 2025-26 | 114 | 41% | +24.0% | +23.9% (99) |
| RULE, 2026-27 | 8 | 50% | +58.7% | +76.3% (7) |
| RULE, all three | 248 | 38% | +18.6% | +20.5% (214) |
| Same rule but guards / wings, all three | 36 | 31% | +13.2% | +16.5% (34) |
| All take-at spots, all three | 566 | 34% | +20.1% | +23.8% (484) |

The bigs-only edge holds in 2024-25 but thinner. On the 2024-25 rule bets the model said 49% on average, the
estimated book 33%, and they hit 35%. Over all three seasons: model 49%, book 33%, hit 38%. So on the bets we pick,
the model's chance runs about 10 points high (it picks spots where it disagrees most with the player's own rate, and
only part of that gap is real). The take-at cushion (fair x1.2) is what keeps the sim positive; never bet at fair.

Read the ROI as an upper bound. The assumed book is the naive season rate, which runs hot; real books are sharper. On
12/6 DraftKings had Sengun -112, Ware +101, Kessler -116, all shorter than our fair (44%, 48%, 53%), so none were
take-at bets. With a 2-point real edge in 2024-25 against even a naive book, expect qualifying bets at real prices to
be rare and close to break-even. Track real prices before raising stakes.

## Rules from the result
- Bet only bigs (rebound path), confirmed starters, model 35%+, spread under 10, at take-at (fair x1.2) or longer.
- Never shorter than -300. Guards / wings and bench players: tracking only.
- Max 2 DD bets a night, $0.25 each, inside the $1 NBA cap. DD parlays are tracking only (each leg's margin compounds).
- Rerun after official lineups (a new starter changes minutes the most); drop a pick if his minutes outlook changes.
- 12/7 (2024-25 test): rules unchanged. The edge held but was thin; the shown DD % on bet-eligible picks runs about
  10 points high, so take-at is the floor, not a target, and stakes stay at $0.25.
- Recheck calibration monthly with `dd_model.py backtest`; refit (`dd_model.py fit`) before next season.
