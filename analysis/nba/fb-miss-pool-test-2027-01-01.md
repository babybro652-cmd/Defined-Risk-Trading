# First-shot misses and combo pools (Tim 1/1/27, after SA@WSH)

Tim: "Think we need to factor in these misses... especially for Spurs." 1/1 SA@WSH: SA won the tip (Wembanyama vs Sarr),
Vassell took the first shot and missed (j2), Dybantsa scored first. Wemby and Vassell straights and all 28 SA parlays lost.
Logged to `analysis/first_events/log.csv` (--live, game in progress; STEP 0 reruns the date).

RESEARCH ONLY. No model, skill or play-list change. Script: `python3 analysis/nba/fb_miss_pool_test.py`.
Data: live chain, walk-forward (backtest_chain.run with backtest_firstshot's wrappers: calibrated tip, actual starters and
jumpers, every stat from games BEFORE the date). Bench first scorers kept (count as misses). 2025-26 from 12/1/25 (933
games, 118 play-list), 2026-27 through 12/31/26 (505 games, 100 play-list). 2025-26 = fit season, 2026-27 = out of sample.
LL = game first points log loss (FT count), d = paired delta vs the chain (SE); positive = worse.

## Verdict
- Per-player first-shot fades: do NOT add. Every version is worse on log loss in both seasons (stronger = worse).
  Walk-forward, players with a poor past first-shot record score first about as often as the model says.
- Pools: do NOT split the pair across teams. Tip-team top 2 / top 2 overall beat "tip #1 + other #1" in both seasons.
  Same-team pairs die together on a tip-team miss (tonight), but they hit more often; the model UNDERRATES the tip team.
- Spurs: the model does not overrate SA or Vassell. SA scored first MORE than the model said this season. The recent run
  (SA won 6 of 8 tips since 12/16, scored first after 2 of those 6) is a cold stretch, inside noise.
- Sample: fades and pools per game are big enough (1,438 games; SE 1 to 3 pts). 2-leg grids are thin (64 nights, 16-17 hits),
  3-leg grids are far too thin (19 nights, 1 hit). Spurs-only numbers (36 games) are noise-level.

## 1. Per-player first-shot fade

Post-hoc on the chain's game first-basket chances, renormalized per game. F1 = the 12/30 fade list (4+ past first shots,
make rate shrunk k 5 toward 44%, under 36%) with stronger multipliers. F2 = every player x (shrunk first-shot make / 44%)^a.
F3 = each player's own first-basket calibration, x (past actual FB + k) / (past model-expected FB + k), capped 0.5 to 1.5
(F3f = fades only). ROI = flat $1 on the #1 pick at real FanDuel prices (2026-27, about 100 priced).

| Variant | d LL 25-26 | d LL 26-27 | #1 hit 25-26 / 26-27 | Play list 26-27 hit/n (exp) | ROI #1 26-27 (n) |
|---|---|---|---|---|---|
| chain | 2.2561 | 2.2642 | 15.0% / 15.4% | 22/100 22.0% (20.6%) | +6% (101) |
| F1 fade list x0.7 | +0.0064 (0.0038) | +0.0035 (0.0049) | 15.9% / 17.0% | 24/111 21.6% (20.7%) | +14% (102) |
| F1 fade list x0.6 | +0.0127 (0.0055) | +0.0082 (0.0070) | 15.9% / 17.0% | 25/113 22.1% (20.8%) | +14% (102) |
| F1 fade list x0.5 | +0.0224 (0.0074) | +0.0159 (0.0095) | 15.9% / 17.0% | 26/118 22.0% (20.9%) | +14% (102) |
| F2 cont k5 a1 | +0.0214 (0.0071) | +0.0334 (0.0100) | 15.8% / 14.9% | 20/126 15.9% (21.4%) | +7% (87) |
| F2 cont k5 a2 | +0.0844 (0.0144) | +0.1118 (0.0201) | 15.2% / 11.7% | 19/153 12.4% (23.7%) | -9% (72) |
| F2 cont k10 a1 | +0.0103 (0.0049) | +0.0192 (0.0073) | 16.2% / 15.2% | 18/121 14.9% (21.1%) | +9% (91) |
| F2 cont k10 a2 | +0.0413 (0.0098) | +0.0640 (0.0147) | 15.3% / 12.9% | 19/142 13.4% (22.6%) | +3% (82) |
| F2 cont k20 a1 | +0.0041 (0.0031) | +0.0098 (0.0049) | 15.5% / 15.2% | 20/113 17.7% (21.1%) | -9% (99) |
| F2 cont k20 a2 | +0.0169 (0.0062) | +0.0317 (0.0099) | 15.4% / 14.3% | 18/130 13.8% (21.7%) | -1% (87) |
| F3 own cal k2 | +0.0315 (0.0084) | +0.0350 (0.0117) | 16.2% / 16.0% | 28/139 20.1% (23.0%) | +52% (88) |
| F3f fade-only k2 | +0.0134 (0.0056) | +0.0163 (0.0077) | 15.4% / 15.4% | 24/120 20.0% (21.3%) | +14% (99) |
| F3 own cal k5 | +0.0117 (0.0052) | +0.0164 (0.0082) | 15.8% / 15.2% | 27/129 20.9% (22.5%) | +21% (90) |
| F3f fade-only k5 | +0.0054 (0.0031) | +0.0067 (0.0050) | 15.2% / 16.0% | 25/116 21.6% (20.8%) | +6% (100) |
| F3 own cal k10 | +0.0042 (0.0032) | +0.0068 (0.0056) | 15.8% / 16.2% | 24/113 21.2% (22.7%) | +35% (97) |
| F3f fade-only k10 | +0.0025 (0.0018) | +0.0027 (0.0031) | 15.4% / 16.6% | 23/107 21.5% (20.8%) | +9% (99) |

- Best LL variant (F3f k10) is still worse, +.0027 (SE .0031). The stronger fade list (x0.5) is 3.0 SE worse in 2025-26
  and 1.7 SE worse out of sample. The #1 hit gain (17.0% vs 15.4%) is 8 games in 505, about 1 SE, same as 12/30.
- The ROI column swings from -9% to +52% on about 100 bets (SE about +-45 pts): noise, not a signal.
- Most flagged by the fade list: Camara, Miles Bridges, Ace Bailey, Nembhard, Brooks, Sarr, Coward. Vassell is on it now
  (6 of 20 first shots made).

### Walk-forward: does the model overrate poor first-shot players?
| Flag (past first shots, shrunk k5 make rate) | Season | Player-games | Model exp FB | Actual FB | Actual/exp |
|---|---|---|---|---|---|
| 4+ shots, under 36% (12/30 list) | 2025-26 | 1251 | 128.4 | 129 | 1.00 (SE 0.09) |
| 4+ shots, under 36% (12/30 list) | 2026-27 | 671 | 63.3 | 60 | 0.95 (SE 0.13) |
| 8+ shots, under 36% | 2025-26 | 573 | 60.1 | 56 | 0.93 (SE 0.13) |
| 8+ shots, under 36% | 2026-27 | 435 | 43.6 | 36 | 0.83 (SE 0.15) |
| 4+ shots, under 30% | 2025-26 | 382 | 41.4 | 43 | 1.04 (SE 0.16) |
| 4+ shots, under 30% | 2026-27 | 291 | 27.2 | 24 | 0.88 (SE 0.19) |
| 4+ shots, 50%+ | 2025-26 | 2263 | 249.3 | 254 | 1.02 (SE 0.06) |
| 4+ shots, 50%+ | 2026-27 | 1530 | 163.9 | 150 | 0.92 (SE 0.08) |

About calibrated. The only hint is 8+ shots under 36% in 2026-27 (0.83, about 1 SE low); 2025-26 was 0.93. Note 2026-27
runs a bit under for the good shooters too (0.92), so it is a season-wide level, not a poor-shooter effect.

### Players with the most first shots (team's first FGA), both seasons
| Player | First shots | Made | Team scored first after his miss | Starts | Model exp FB | Actual FB | Actual/exp | 26-27 exp / act |
|---|---|---|---|---|---|---|---|---|
| Luka Doncic | 43 | 17 (39.5%) | 11/26 | 77 | 14.2 | 13 | 0.92 | 5.7 / 6 |
| Bam Adebayo | 39 | 19 (48.7%) | 9/20 | 92 | 16.3 | 22 | 1.35 | 6.8 / 7 |
| Brandon Miller | 31 | 13 (41.9%) | 8/18 | 90 | 10.7 | 11 | 1.03 | 3.4 / 3 |
| Ace Bailey | 28 | 5 (17.9%) | 7/23 | 84 | 9.1 | 10 | 1.10 | 3.8 / 4 |
| Jalen Brunson | 28 | 14 (50.0%) | 8/14 | 94 | 12.5 | 16 | 1.28 | 4.6 / 4 |
| Victor Wembanyama | 28 | 16 (57.1%) | 7/12 | 78 | 16.7 | 22 | 1.32 | 7.5 / 9 |
| Jaylen Brown | 26 | 7 (26.9%) | 6/19 | 76 | 11.6 | 9 | 0.77 | 2.8 / 1 |
| Alperen Sengun | 25 | 8 (32.0%) | 5/17 | 85 | 12.4 | 12 | 0.96 | 4.6 / 3 |
| Julius Randle | 25 | 9 (36.0%) | 2/16 | 93 | 12.0 | 9 | 0.75 | 4.1 / 3 |
| Desmond Bane | 24 | 15 (62.5%) | 2/9 | 94 | 10.3 | 15 | 1.46 | 3.6 / 7 |
| Nikola Jokic | 24 | 15 (62.5%) | 4/9 | 78 | 13.6 | 13 | 0.96 | 5.6 / 7 |
| Kevin Durant | 24 | 12 (50.0%) | 3/12 | 98 | 12.6 | 12 | 0.95 | 3.9 / 5 |
| Paul George | 23 | 10 (43.5%) | 7/13 | 60 | 7.0 | 13 | 1.86 | 3.7 / 8 |
| Tyrese Maxey | 23 | 12 (52.2%) | 7/11 | 87 | 10.6 | 14 | 1.32 | 3.9 / 5 |
| Evan Mobley | 22 | 12 (54.5%) | 2/10 | 66 | 9.1 | 17 | 1.87 | 3.1 / 8 |
| Andrew Nembhard | 22 | 9 (40.9%) | 3/13 | 75 | 8.9 | 8 | 0.90 | 3.2 / 3 |
| Devin Vassell | 20 | 6 (30.0%) | 5/14 | 80 | 7.6 | 8 | 1.05 | 3.4 / 3 |

Careful reading the in-sample groups: 10+ first shots and made under 40% = 31 players, model 225 expected, 184 actual
(0.82); made 40%+ = 0.15 over. That split is built from the SAME games it grades: a made first shot is usually a first
basket, so a low make rate mechanically means fewer first baskets. Walk-forward (the table above) that gap goes away.
Vassell: 20 first shots, 6 made (30%), but 8 first baskets vs 7.6 expected (1.05). This season 3 vs 3.4. Not overrated.
The live build has him about 12% in SA tip-favored games (backtest average 10.2% over all his starts).

## 2. Pool structure (per game, "one of the two scores first")

(a) top 2 overall, (b) tip-team #1 + other team's #1, (c) top 2 unless same team, then #2 -> other team's #1,
(d) tip-team top 2 (the live tipteam / tip60 pool). (c) always equals (b): if the top 2 are on different teams they are
already each team's #1; if they share a team, the swap gives that team's #1 + the other #1. ROI = both legs as $1
straights at FD-like prices (fb_combo_research price curve fit on live FanDuel prices).

### play-list games
| Pool | Season | Games | Hit | Model exp | Same-team pairs | ROI both legs as straights (FD-like) |
|---|---|---|---|---|---|---|
| a top 2 overall | 2025-26 | 118 | 33.1% (SE 4.3) | 31.8% | 61.9% | +2% |
| b tip #1 + other #1 | 2025-26 | 118 | 26.3% (SE 4.1) | 30.5% | 0.0% | -22% |
| c top 2, split if same team | 2025-26 | 118 | 26.3% (SE 4.1) | 30.5% | 0.0% | -22% |
| d tip-team top 2 (live) | 2025-26 | 118 | 38.1% (SE 4.5) | 31.0% | 100.0% | +22% |
| a top 2 overall | 2026-27 | 100 | 37.0% (SE 4.8) | 33.6% | 76.0% | +16% |
| b tip #1 + other #1 | 2026-27 | 100 | 31.0% (SE 4.6) | 31.8% | 0.0% | -4% |
| c top 2, split if same team | 2026-27 | 100 | 31.0% (SE 4.6) | 31.8% | 0.0% | -4% |
| d tip-team top 2 (live) | 2026-27 | 100 | 34.0% (SE 4.7) | 33.3% | 100.0% | +6% |
| a top 2 overall | all | 218 | 34.9% (SE 3.2) | 32.6% | 68.3% | +8% |
| b tip #1 + other #1 | all | 218 | 28.4% (SE 3.1) | 31.1% | 0.0% | -14% |
| c top 2, split if same team | all | 218 | 28.4% (SE 3.1) | 31.1% | 0.0% | -14% |
| d tip-team top 2 (live) | all | 218 | 36.2% (SE 3.3) | 32.1% | 100.0% | +15% |
### all games
| Pool | Season | Games | Hit | Model exp | Same-team pairs | ROI both legs as straights (FD-like) |
|---|---|---|---|---|---|---|
| a top 2 overall | 2025-26 | 933 | 29.9% (SE 1.5) | 28.3% | 44.2% | +2% |
| b tip #1 + other #1 | 2025-26 | 933 | 26.2% (SE 1.4) | 27.6% | 0.0% | -11% |
| c top 2, split if same team | 2025-26 | 933 | 26.2% (SE 1.4) | 27.6% | 0.0% | -11% |
| d tip-team top 2 (live) | 2025-26 | 933 | 28.7% (SE 1.5) | 26.8% | 100.0% | +1% |
| a top 2 overall | 2026-27 | 505 | 29.1% (SE 2.0) | 29.2% | 50.7% | -3% |
| b tip #1 + other #1 | 2026-27 | 505 | 24.6% (SE 1.9) | 28.2% | 0.0% | -18% |
| c top 2, split if same team | 2026-27 | 505 | 24.6% (SE 1.9) | 28.2% | 0.0% | -18% |
| d tip-team top 2 (live) | 2026-27 | 505 | 29.3% (SE 2.0) | 28.0% | 100.0% | +1% |
| a top 2 overall | all | 1438 | 29.6% (SE 1.2) | 28.6% | 46.5% | +0% |
| b tip #1 + other #1 | all | 1438 | 25.6% (SE 1.2) | 27.8% | 0.0% | -13% |
| c top 2, split if same team | all | 1438 | 25.6% (SE 1.2) | 27.8% | 0.0% | -13% |
| d tip-team top 2 (live) | all | 1438 | 28.9% (SE 1.2) | 27.2% | 100.0% | +1% |

- Play-list games: tip-team top 2 hit 36.2% (218 games), top 2 overall 34.9%, the split pair 28.4% (SE about 3). The split
  pair is 6 to 8 pts worse and also runs under its own model (28.4% vs 31.1%).
- Why: the tip-favored team scores first more than the model says. Play list 2025-26 model 56.6% vs actual 61.9%;
  2026-27 57.9% vs 61.0%; all games 53.0/54.8 and 53.5/55.0. Moving a leg to the other team moves it to the side that
  scores first about 39% of the time.

### Combo grids (play-list games each night, every game set, every leg combination: 2x2 = 4 per 2 games)
### 2-leg 2x2 grids, play-list games (every game set, every leg combination)
| Pool | Season | Combos | Nights | Hits | Hit % | Model exp % | ROI at fair | ROI FD-like (SE) |
|---|---|---|---|---|---|---|---|---|
| a top 2 overall | 2025-26 | 216 | 35 | 10 | 4.63% | 2.57% | +80% | +66% (54) |
| b tip #1 + other #1 | 2025-26 | 216 | 35 | 5 | 2.31% | 2.37% | -2% | -31% (28) |
| c top 2, split if same team | 2025-26 | 216 | 35 | 5 | 2.31% | 2.37% | -2% | -31% (28) |
| d tip-team top 2 (live) | 2025-26 | 216 | 35 | 12 | 5.56% | 2.42% | +129% | +111% (60) |
| a top 2 overall | 2026-27 | 228 | 29 | 7 | 3.07% | 2.76% | +11% | +16% (35) |
| b tip #1 + other #1 | 2026-27 | 228 | 29 | 6 | 2.63% | 2.44% | +8% | -5% (32) |
| c top 2, split if same team | 2026-27 | 228 | 29 | 6 | 2.63% | 2.44% | +8% | -5% (32) |
| d tip-team top 2 (live) | 2026-27 | 228 | 29 | 4 | 1.75% | 2.71% | -35% | -40% (30) |
| a top 2 overall | all | 444 | 64 | 17 | 3.83% | 2.67% | +43% | +41% (32) |
| b tip #1 + other #1 | all | 444 | 64 | 11 | 2.48% | 2.41% | +3% | -18% (22) |
| c top 2, split if same team | all | 444 | 64 | 11 | 2.48% | 2.41% | +3% | -18% (22) |
| d tip-team top 2 (live) | all | 444 | 64 | 16 | 3.60% | 2.57% | +40% | +33% (35) |
### 3-leg 2x2 grids, play-list games (every game set, every leg combination)
| Pool | Season | Combos | Nights | Hits | Hit % | Model exp % | ROI at fair | ROI FD-like (SE) |
|---|---|---|---|---|---|---|---|---|
| a top 2 overall | 2025-26 | 88 | 8 | 1 | 1.14% | 0.42% | +173% | +146% (247) |
| b tip #1 + other #1 | 2025-26 | 88 | 8 | 0 | 0.00% | 0.36% | -100% | -100% (0) |
| c top 2, split if same team | 2025-26 | 88 | 8 | 0 | 0.00% | 0.36% | -100% | -100% (0) |
| d tip-team top 2 (live) | 2025-26 | 88 | 8 | 1 | 1.14% | 0.38% | +198% | +146% (247) |
| a top 2 overall | 2026-27 | 136 | 11 | 0 | 0.00% | 0.45% | -100% | -100% (0) |
| b tip #1 + other #1 | 2026-27 | 136 | 11 | 0 | 0.00% | 0.38% | -100% | -100% (0) |
| c top 2, split if same team | 2026-27 | 136 | 11 | 0 | 0.00% | 0.38% | -100% | -100% (0) |
| d tip-team top 2 (live) | 2026-27 | 136 | 11 | 0 | 0.00% | 0.43% | -100% | -100% (0) |
| a top 2 overall | all | 224 | 19 | 1 | 0.45% | 0.43% | +3% | -3% (97) |
| b tip #1 + other #1 | all | 224 | 19 | 0 | 0.00% | 0.37% | -100% | -100% (0) |
| c top 2, split if same team | all | 224 | 19 | 0 | 0.00% | 0.37% | -100% | -100% (0) |
| d tip-team top 2 (live) | all | 224 | 19 | 1 | 0.45% | 0.41% | +9% | -3% (97) |

- 2-leg pooled: top 2 overall 17 hits in 444 (3.8%), tip-team top 2 16 (3.6%), split pair 11 (2.5%, about at model).
  ROI SE 22 to 35 pts on 64 nights: the order (a, d over b) matches the per-game table, the size of the edge does not hold.
- 3-leg: 19 nights, 1 hit in 224. Nothing can be read from it.
- 2026-27 alone, 2-leg: the split pair did better than tip-team top 2 (6 vs 4 hits of 228). That is 2 hits; the per-game
  rates (31.0% vs 34.0%) still favor the tip-team pool.

## 3. Spurs only (backtest, actual starters)


### 2025-26: 64 games
SA scores first: model 35.3 (55.1%), actual 36 (56.2%)
SA wins tip: model 62.6%, actual 51 (79.7%)
After SA wins the tip (51): SA scores first model 69.1%, actual 31 (60.8%)
SA first shot made 32/64; after a miss SA still scored first 9/32
| Player | Starts | Model exp FB | Actual FB | SA first shots (made) |
|---|---|---|---|---|
| Victor Wembanyama | 43 | 8.8 (20.6%) | 12 | 17 (11) |
| De'Aaron Fox | 62 | 7.4 (11.9%) | 7 | 13 (6) |
| Stephon Castle | 55 | 6.1 (11.2%) | 5 | 9 (5) |
| Devin Vassell | 47 | 4.2 (9.0%) | 5 | 10 (3) |
| Julian Champagnie | 54 | 3.6 (6.6%) | 3 | 7 (4) |
| Harrison Barnes | 34 | 2.4 (7.0%) | 2 | 3 (0) |
| Luke Kornet | 19 | 2.1 (10.9%) | 1 | 4 (2) |
| Bismack Biyombo | 1 | 0.1 (9.7%) | 1 | 1 (1) |

### 2026-27: 36 games
SA scores first: model 21.3 (59.1%), actual 24 (66.7%)
SA wins tip: model 71.4%, actual 29 (80.6%)
After SA wins the tip (29): SA scores first model 69.7%, actual 21 (72.4%)
SA first shot made 16/36; after a miss SA still scored first 10/20
| Player | Starts | Model exp FB | Actual FB | SA first shots (made) |
|---|---|---|---|---|
| Victor Wembanyama | 33 | 7.5 (22.8%) | 9 | 9 (4) |
| Devin Vassell | 33 | 3.4 (10.2%) | 3 | 10 (3) |
| Stephon Castle | 35 | 3.4 (9.6%) | 3 | 8 (3) |
| De'Aaron Fox | 23 | 2.5 (11.0%) | 5 | 5 (4) |
| Dylan Harper | 28 | 2.5 (8.9%) | 1 | 3 (1) |
| Julian Champagnie | 21 | 1.3 (6.2%) | 2 | 1 (1) |
| Carter Bryant | 2 | 0.2 (7.6%) | 1 | 0 (0) |

Reading it: the model underrates SA's tip (model 63% / 71% vs actual 80% both seasons) and SA's first score overall
(2026-27 model 59%, actual 67%). After a SA tip win it was 8 pts high in 2025-26 (69% vs 61%, 51 games, SE about 7)
and about right in 2026-27 (70% vs 72%, 29 games). Per player nothing is off by more than 1 to 2 baskets; Wemby runs
over (12 vs 8.8, 9 vs 7.5), Vassell on it (5 vs 4.2, 3 vs 3.4).

From the first_events log (live, through 1/1, 35 SA games): SA won the tip 29, scored first after 19 of them (66%).
Since 12/16: SA won the tip in 6 of 8 and scored first after 2 of the 6 (Giddey, Wolf, Diabate, Dybantsa).
Model says about 70% after a SA tip win; 2 of 6 at 70% or fewer happens about 7% of the time, and 21 of 29 (backtest) / 19 of 29
(log) for the season is in line with the model. No Spurs-specific fix is supported.

## What would change this
- Recheck the fade list and SA numbers at the All-Star break (about 900 2026-27 games, 60 SA games).
- The one thing both seasons agree on: the tip favorite scores first 3 to 5 pts more than the chain says in play-list games
  (about 1 SE per season). A tip-team bump is the next thing to test, not a fade.
