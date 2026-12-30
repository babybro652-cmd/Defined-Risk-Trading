# First shot missed % test (Tim 12/30), log analysis/first_events/log.csv, 453 NBA games 10/20-12/28
- Game's first shot misses 56.3% of the time. First make on attempt 1: 198 (44%), 2: 115, 3: 64, 4+: 76.
- After a first-shot miss: the shooter still scores first 10.6%; his team scores first 36.9% (other team 63.1%).
- Tip winner takes the first shot 82.8%; tip winner scores first 62.3% overall.
- Tip team misses its first shot 57.1%; then it still scores first only 37.9%.
- By shot type: first shot at the rim misses 37% (119); first shot a 3 misses 64% (193).
- Players (first shots, miss%): Bam 9 (33%), Brunson 9 (56%), Vassell 8 (62%), Klay 8 (100%), Luka 7 (43%), Barnes 7 (43%), Maxey 6 (50%), J. Allen 5 (0%), Nembhard 5 (80%), Ace Bailey 5 (60%).
Next: per-player first-shot rate x make rate as a model input / card column; flag 3-point-first shooters (Klay) as fades.

Backtest 12/30 (backtest_firstshot.py, README "Model test 12/30/26 (first-shot miss)"): none of the three ideas (first-shot make history, after-miss split, fade list) beats the chain out of sample. Not adopted.
