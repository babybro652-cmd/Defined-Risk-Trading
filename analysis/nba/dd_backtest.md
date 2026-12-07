# NBA double-double model: backtest (built 12/6/26)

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
2026-27 through 12/5: 847 player-games (out of sample for the fitted parts). 2025-26: 3,528 (fitted on it).

## Calibration, 2026-27 (out of sample)
| Model bucket | n | Model avg | Hit rate |
|---|---|---|---|
| 15-20% | 164 | 17.4% | 16.5% |
| 20-30% | 264 | 24.5% | 23.9% |
| 30-40% | 136 | 34.3% | 31.6% |
| 40-50% | 82 | 45.0% | 41.5% |
| 50-60% | 26 | 54.2% | 73.1% |
| 60-70% | 29 | 65.6% | 75.9% |
| 70%+ | 37 | 76.9% | 83.8% |

Both seasons (4,375): 15-20% 17.5 / 16.5, 20-30% 24.6 / 25.0, 30-40% 34.6 / 33.4, 40-50% 44.7 / 43.0, 50-60% 54.4 / 58.2,
60-70% 64.4 / 60.6, 70%+ 78.0 / 77.3 (model / hit). Well calibrated; at 50%+ it runs a little low (safe side).

## Accuracy vs the simple baseline (season DD rate)
| | Model Brier | Baseline Brier | Model log loss | Baseline log loss |
|---|---|---|---|---|
| 2026-27 (out of sample) | 0.1667 | 0.1744 | 0.508 | 0.528 |
| 2025-26 (fitted) | 0.1865 | 0.1917 | 0.555 | 0.572 |

The season rate runs hot: players at a 70%+ season rate hit 70.5%, at 50-60% hit 48.7% (regression to the mean).
The model fixes most of that. Gain is real but modest (about 4% lower Brier).

By type (both seasons): bigs (reb path) 0.1865 vs 0.1918; guards / wings (ast path) 0.1684 vs 0.1758 but the model
runs 2-4 points high on guards (2026-27: 25.4% vs 21.4% hit). Bench players: model 0.106 vs 0.139 (it fades them well;
they hit 11.6%). Spread 10+: model 0.1883 vs baseline 0.1860, no better than the baseline in lopsided games.

## Betting sim (PRICES ESTIMATED)
No historical double-double odds on hand. Assumed book price = his recent DD rate (60% season, 40% last 10, shrunk
4 games toward 35%) plus 4% or 7% margin on the Yes side. Bet only at take-at (fair x1.2) or longer, never shorter than -300.

| Filter (both seasons) | Bets | Hit | ROI, 4% margin | ROI, 7% margin |
|---|---|---|---|---|
| All take-at spots | 233 | 35% | +27.5% | +29.1% (190 bets) |
| Bigs, starters, model 35%+, spread under 10 | 98 | 43% | +32.6% | +26.8% (86 bets) |
| Guards / wings | 31 | 23% | -11.7% | -3.9% (24 bets) |

Read this as an upper bound. The assumed book is the same season rate the backtest shows runs hot, so the sim mostly
measures the model's regression-to-the-mean edge over that naive price. Real books are sharper: on 12/6 DraftKings had
Sengun -112, Ware +101, Kessler -116, all shorter than our fair (44%, 48%, 53%), so none were take-at bets. Expect
qualifying bets to be rare (2026-27 sim: 21 in about 6 weeks) and track real prices before raising stakes.

## Rules from the result
- Bet only bigs (rebound path), confirmed starters, model 35%+, spread under 10, at take-at (fair x1.2) or longer.
- Never shorter than -300. Guards / wings and bench players: tracking only.
- Max 2 DD bets a night, $0.25 each, inside the $1 NBA cap. DD parlays are tracking only (each leg's margin compounds).
- Rerun after official lineups (a new starter changes minutes the most); drop a pick if his minutes outlook changes.
- Recheck calibration monthly with `dd_model.py backtest`; refit (`dd_model.py fit`) before next season.
