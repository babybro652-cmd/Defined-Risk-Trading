# First basket calibration fix test (12/3/26)

TEST ONLY. The live model, play-list rules and the 70% tip rule are unchanged.

Why: `tip_bucket_trend.md` showed our #1 pick on 70%+ tip games hitting 9 of 71 (13%) vs 14.0 expected (20%).

Method: `analysis/nba/calib_test.py`. Walk-forward chain model (live settings, actual starters and tip jumpers, no lookahead) from `backtest_chain.run`. Fit on 2025-26 (from 12/1/25), test on 2026-27. Every version keeps each team's total and changes only the split among its five starters. Plays = proxy FanDuel book (backtest_fix, 30% overround) at take-at (fair x1.2) or longer, $1 flat. The proxy book is not real prices, so P&L is a rough guide only.

## Results

Train 2025-26: 933 games. Test 2026-27: 321 games (111 with tip edge 70%+).
Fitted on 2025-26: shrink-flat w=1.0, shrink-pos w=1.0, shrink-rank w=0.55, power a=1.0.
Position shares (2025-26): C 21%, F 35%, G 44%. Rank shares (model #1..#5 in team): 26%, 24%, 21%, 18%, 11%

| Version | Set | Games | Log loss | Brier | #1 hit | #1 predicted | Plays | Plays W | P&L $1 flat | Median #1 take-at |
|---|---|---|---|---|---|---|---|---|---|---|
| current | train 25-26 | 933 | 2.2552 | 0.8897 | 139 (14.9%) | 148.6 (15.9%) | 541 | 55 | +178.2 | +675 |
| current | test 26-27 | 321 | 2.2471 | 0.8882 | 49 (15.3%) | 53.8 (16.8%) | 213 | 31 | +274.9 | +657 |
| current | test 70%+ | 111 | 2.1867 | 0.8753 | 21 (18.9%) | 21.8 (19.6%) | 85 | 7 | +26.1 | +538 |
| flat | train 25-26 | 933 | 2.2552 | 0.8897 | 139 (14.9%) | 148.6 (15.9%) | 541 | 55 | +178.2 | +675 |
| flat | test 26-27 | 321 | 2.2471 | 0.8882 | 49 (15.3%) | 53.8 (16.8%) | 213 | 31 | +274.9 | +657 |
| flat | test 70%+ | 111 | 2.1867 | 0.8753 | 21 (18.9%) | 21.8 (19.6%) | 85 | 7 | +26.1 | +538 |
| pos | train 25-26 | 933 | 2.2552 | 0.8897 | 139 (14.9%) | 148.6 (15.9%) | 541 | 55 | +178.2 | +675 |
| pos | test 26-27 | 321 | 2.2471 | 0.8882 | 49 (15.3%) | 53.8 (16.8%) | 213 | 31 | +274.9 | +657 |
| pos | test 70%+ | 111 | 2.1867 | 0.8753 | 21 (18.9%) | 21.8 (19.6%) | 85 | 7 | +26.1 | +538 |
| rank | train 25-26 | 933 | 2.2533 | 0.8896 | 140 (15.0%) | 141.8 (15.2%) | 574 | 55 | +152.3 | +703 |
| rank | test 26-27 | 321 | 2.2417 | 0.8874 | 49 (15.3%) | 50.6 (15.8%) | 231 | 35 | +329.1 | +691 |
| rank | test 70%+ | 111 | 2.1782 | 0.8742 | 21 (18.9%) | 20.0 (18.0%) | 93 | 8 | +38.6 | +586 |
| power | train 25-26 | 933 | 2.2552 | 0.8897 | 139 (14.9%) | 148.6 (15.9%) | 541 | 55 | +178.2 | +675 |
| power | test 26-27 | 321 | 2.2471 | 0.8882 | 49 (15.3%) | 53.8 (16.8%) | 213 | 31 | +274.9 | +657 |
| power | test 70%+ | 111 | 2.1867 | 0.8753 | 21 (18.9%) | 21.8 (19.6%) | 85 | 7 | +26.1 | +538 |

Test log loss change flat: -0.0000 (SE 0.0000)
Test log loss change pos: -0.0000 (SE 0.0000)
Test log loss change rank: -0.0054 (SE 0.0041)
Test log loss change power: +0.0000 (SE 0.0000)

Calibration by decile, test 2026-27 (predicted / actual):
- current: 5.2%/4.7% 6.8%/7.5% 7.7%/8.4% 8.4%/9.0% 9.2%/7.5% 9.9%/9.3% 10.7%/10.3% 11.7%/12.8% 13.1%/14.3% 17.3%/16.2%
- flat: 5.2%/4.7% 6.8%/7.5% 7.7%/8.4% 8.4%/9.0% 9.2%/7.5% 9.9%/9.3% 10.7%/10.3% 11.7%/12.8% 13.1%/14.3% 17.3%/16.2%
- pos: 5.2%/4.7% 6.8%/7.5% 7.7%/8.4% 8.4%/9.0% 9.2%/7.5% 9.9%/9.3% 10.7%/10.3% 11.7%/12.8% 13.1%/14.3% 17.3%/16.2%
- rank: 5.2%/5.3% 6.6%/5.6% 7.7%/7.2% 8.6%/9.7% 9.4%/10.0% 10.2%/8.7% 11.0%/10.9% 11.9%/11.8% 13.2%/14.3% 16.2%/16.5%
- power: 5.2%/4.7% 6.8%/7.5% 7.7%/8.4% 8.4%/9.0% 9.2%/7.5% 9.9%/9.3% 10.7%/10.3% 11.7%/12.8% 13.1%/14.3% 17.3%/16.2%

## Read

- Shrink to flat 1/5, shrink to position shares and power scaling all fit to "no change" (w = 1.0, a = 1.0) on 2025-26. The data does not want stars flattened in general.
- Shrink to rank shares (w = 0.55 toward 26/24/21/18/11% by model rank) is the only version that moves. Out of sample: log loss -0.0054 (SE 0.0041, about 1.3 SE, not significant), Brier 0.8882 to 0.8874, #1 hit unchanged (49 of 321), #1 predicted 16.8% to 15.8% (actual 15.3%).
- On 70%+ tip games in the backtest the current model is already calibrated at #1: 21 of 111 (18.9%) vs 19.6% predicted. The live 13% vs 20% gap is not reproduced. At 71 games it is about 1.5 SD below expected, so chance (plus projected vs confirmed lineups in live runs) is the likeliest cause.
- Rank shrink on 70%+ games: #1 predicted 19.6% to 18.0%; median #1 take-at moves from +538 to +586; plays 85 to 93 (8 added, net), wins 7 to 8, proxy P&L +26 to +39.

## Recommendation

Not yet. The gain is small and inside noise. Recheck at about 300 live 70%+ games, or rerun this test monthly (`python3 analysis/nba/calib_test.py`, about 30 seconds). If adopted later, the change is the rank shrink with w = 0.55.
