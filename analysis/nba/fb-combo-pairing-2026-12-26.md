# NBA first basket combo pairing research, 12/26/26

Tim: "research n analysis our combos. I know they are longshots but I think we can figure out how to pair these fb
better." Report only. No model, rule, play-list or combo-build change. Script: `python3 analysis/nba/fb_combo_research.py`
(about 1 min, prints every table; writes `out/fb_combo_research.json`).

## Data and method

- Live chain model, walk-forward (backtest_chain.run: no lookahead, actual starters and tip jumpers, calibrated tip
  b 0.5, bench first scorers kept). 2025-26 from 12/1/25 (933 games, 126 nights) and 2026-27 through 12/25 (457 games,
  63 nights). Each season is scored on its own; no rule below was fit on either season.
- Game FB leg = his chance to score the game's first points (FT count). Team FB leg = chain team share shrunk 0.1 to 1/5
  (the live 12/24 build). Every combination a rule allows on a night is built (one leg per game unless "SGP").
- FanDuel-like price: fitted on our live FD prices. Game FB (178 prices): FD implied = 0.499 x p^0.627. FanDuel is
  flatter than our model: our 25% pick is about +380 on FD (implied 21%), our 12% pick about +660 (13%). Team FB (234
  prices): 0.576 x p^0.556; FanDuel sits SHORTER than our fair on team FB (our 22% = FD about +330, implied 23.5%).
  Different-game parlays pay the product of the legs (checked on combo_test_log). Same-game SGP = product x 0.87 (Tim's
  12/26 slip: +230 / +230 = +989 product, paid +853; one data point).
- ROI at fair = hits / expected - 1 (pure model calibration). ROI at FD-like = what the FD price curve would have paid.
  SE clusters by night (combos on one night share legs). A gap under 2 SE is noise; with 15 rules tested, one at 2 SE
  is expected by luck alone.

## The key fact: a combo is only as good as its legs

Legs in different games are independent, so a combo's hit / expected is the product of its legs' hit / expected, and
the hold compounds (two FD legs at about -5% each lose about 10% together, three about 15%, before any edge). Pairing
cannot create an edge; it can only pick legs that have one and avoid legs that don't. So the first table matters most.

### Single legs, hit vs expected (both seasons, walk-forward)

| Leg pool | Legs | Hit (SE) | Expected | hit / exp 25-26 | hit / exp 26-27 | hit / FD-like |
|---|---|---|---|---|---|---|
| Tip team top 2, tip 65%+ | 368 | 21.2% (2.1) | 15.5% | 1.40 | 1.33 | 1.38 |
| of which the tip team's #2 | 184 | 21.2% (3.0) | 12.6% | 1.52 | 1.96 | 1.56 |
| of which the tip team's #1 | 184 | 21.2% (3.0) | 18.3% | 1.32 | 0.93 | 1.24 |
| Tip team top 2, tip 60-65% | 508 | 13.6% (1.5) | 14.1% | 1.05 | 0.79 | 0.93 |
| Tip team top 2, tip under 60% | 1,904 | 13.3% (0.8) | 13.1% | 1.01 | 1.02 | 0.95 |
| Game #1 pick, any game | 1,390 | 15.2% (1.0) | 15.6% | 0.98 | 0.96 | 0.98 |
| Game #1 pick at 16%+ | 489 | 18.6% (1.8) | 18.3% | 0.96 | 1.10 | 1.08 |
| Tip team top 2 centers, 60%+ | 275 | 17.5% (2.3) | 15.1% | 1.25 | 1.00 | 1.15 |
| Tip team top 2 guards, 60%+ | 296 | 15.9% (2.1) | 13.5% | 1.19 | 1.14 | 1.12 |
| Team FB #1 (any team) | 2,780 | 25.4% (0.8) | 26.1% | 0.99 | 0.94 | 0.93 |
| Team FB #2 | 2,780 | 22.5% (0.8) | 22.4% | 1.00 | 1.01 | 0.90 |

- The ONLY leg pool with an edge in both seasons: the top 2 of a 65%+ calibrated tip favorite (21% hit vs 15.5%,
  about 2.7 SE; the pair covers 42% of those games vs 31% expected). Same finding as fb-tests-2026-12-26.md: the chain
  under-prices 65%+ favorites as a team (they score first 63-71% vs 57-59% priced), and the #2 gets the most of it.
- 60-65% legs have no edge (13.6% vs 14.1%). The 60% line dilutes the 65%+ edge.
- Caution: in our live published picks (51 games at 65%+, fb-tests TEST 2) the favorite's 2 hit 33% vs 35% expected,
  so the live edge has not shown yet. Expect a smaller edge than the backtest.

## Pairing rules, 2-leg (both seasons; per night = combos a night; nights = nights with at least one)

| Rule | Combos | Nights | Per night | Hit | Exp | ROI fair (SE) | 25-26 / 26-27 fair | Avg FD-like | ROI FD-like (SE) |
|---|---|---|---|---|---|---|---|---|---|
| (a) main build (tip team top 2, top 2 games) | 748 | 187 of 189 | 4.0 | 2.94% | 2.25% | +30% (26) | +59 / -19 | +4449 | +22% (25) |
| (b) tip team top 2, 60%+ all games | 2,064 | 130 | 10.9 | 3.10% | 2.12% | +46% (26) | +73 / -3 | +4581 | +34% (24) |
| (b2) 12/25 play-list version (60%+ and #1 16%+) | 428 | 62 | 2.3 | 3.74% | 2.56% | +46% (38) | +129 / -30 | +4153 | +36% (36) |
| **(c) tip team top 2, 65%+ only** | 268 | 49 | 1.4 | 4.10% | 2.35% | +74% (60) | +122 / +11 | +4337 | +68% (57) |
| (c1) tip team #1 only, 65%+ | 67 | 49 | 0.4 | 4.48% | 3.22% | +39% (78) | +68 / +4 | +3465 | +49% (83) |
| (d) best #1 per game, top 4 games | 1,033 | 187 | 5.5 | 3.39% | 2.97% | +14% (22) | +15 / +12 | +3628 | +17% (23) |
| (d2) every #1 at 16%+ | 652 | 130 | 3.4 | 3.99% | 3.38% | +18% (26) | +16 / +21 | +3301 | +28% (29) |
| (f1) tip team top 2, no centers, 60%+ | 2,064 | 130 | 10.9 | 2.33% | 1.71% | +36% (25) | +42 / +23 | +5317 | +13% (21) |
| (f2) tip team top 2 guards only, 60%+ | 1,869 | 130 | 9.9 | 1.12% | 1.15% | -2% (33) | +37 / -86 | +6968 | -31% (24) |
| (f3) best guard per game, top 4 games | 1,033 | 187 | 5.5 | 1.06% | 1.96% | -46% (16) | -28 / -84 | +4761 | -50% (15) |
| **(g) mix: one 65%+ tip-team leg + a #1 at 16%+ from another game** | 936 | 113 | 5.0 | 4.59% | 2.81% | +64% (33) | +62 / +66 | +3799 | +65% (33) |
| (e1) team FB SGP, #1 A + #1 B same game | 1,390 | 189 | 7.4 | 5.18% | 6.80% | -24% (9) | -23 / -26 | +1096 | -39% (7) |
| (e2) team FB SGP, top 2 x top 2 same game (Tim's NAW + Miller type) | 5,560 | 189 | 29.4 | 5.68% | 5.89% | -3% (5) | -3 / -4 | +1198 | -27% (4) |
| (e3) team FB #1s across games, top 4 | 1,007 | 187 | 5.3 | 8.14% | 8.85% | -8% (13) | 0 / -24 | +1073 | -7% (13) |
| (e4) team FB #1 of the 65%+ tip team, across games | 67 | 49 | 0.4 | 10.45% | 7.98% | +31% (46) | +64 / -13 | +1146 | +29% (45) |

3-leg (sample is a handful of hits in every rule, so read only the direction): main 4 hits in 1,416 (-31% FD-like),
tip 60%+ 18 in 3,080 (+71%, SE 66), 65%+ 1 in 72 (qualifies 9 of 189 nights), mix (one 65%+ leg + two #1s at 16%+)
11 in 1,124 (+98%, SE 83), team FB across games 12 in 518 (-11%). Nothing at 3 legs is readable; 4 legs even less.

What it says:
- Best two, both built on the 65%+ legs: (g) the mix, +64% at fair in BOTH seasons (+62 / +66), about 2 SE, about 5
  combos on 60% of nights; and (c) 65%+ pairs, +74% but noisier (SE 60) and only 1 night in 4 (needs two 65%+ games).
- Main build and the 60%+ build ride the same 65%+ legs, watered down by 60-65% legs: positive in 2025-26, negative this
  season, inside 1-2 SE. No reason to prefer them over a 65%+ version.
- Strong #1s (d, d2) are close to fair: no edge, no harm beyond the hold.
- Guards-only combos lose (f2, f3). Dropping centers (f1) does not help: centers are not the problem inside 60%+ games.
- Team FB: no edge in any pairing; same-game SGPs are the worst at FD prices (-27% to -39%).

## Team first basket and Tim's 12/26 win

- Tim's real results 12/26: NAW (ATL) + Brandon Miller (CHA) team FB SGP won at +853; NAW team FB (+230) and Miller team
  FB (+230) singles both won. Our model had both as their team's #2 (22.3% and 21.9%, fair +348 and +356), so the
  singles were priced SHORT of our fair (+230 vs +348) and the SGP at +853 vs our independent fair of about +1950.
- "Team FB hits about 4x more": true per leg (team FB #1 about 25% vs about 10% for an average starter in the game market,
  15% for the game #1), and a team FB pair hits 5-8% vs about 3% for a game FB pair. But FanDuel pays about +1100 instead
  of about +4000, and prices team FB legs a bit SHORTER than our fair (the reverse of game FB). Hit rate is not value:
  at FD-like prices team FB pairs return -7% to -39%, game FB pairs on 65%+ legs about +65%.
- Same-game team pair check (1,390 games): both #1s hit 5.2% vs 6.4% if the two sides were independent (6.8% model), the
  same shortfall in both seasons (about 2 SE), with or without tip jumpers among the two. Cause unknown; at minimum, the
  two sides of one game are no better than independent, and FanDuel's SGP cut (x0.87) is on top of that.
- Live team FB record (props_track, live rows): 39 of 199 (19.6%) vs 25.6% expected; at FD prices 196 bets, -$56.65 on
  $1 each (-29%). The 12/24 model switch makes the % honest, but FD's team prices still sit at or short of fair.
- So 12/26 was a good night, not a pattern. Keep team FB as tracking / small singles only at TAKE prices.

## Live combo logs so far (too small)

- combo_test_log graded (12/23, 12/25): 0 of 50 combos, 0.6 expected. props_track nba_fb_combo graded: 0 of 114, about
  1.2 expected (2-leg 0 of 35 vs 0.9). Method combos 0 of 42 vs 0.3. Zero is about a 30% outcome at those expectations.
  Not evidence either way. 12/26 combos are not graded yet (STEP 0 does that).

## Recommendations (tracking tests only; Tim decides; no live rule changed)

1. TEST "65 mix" (2-leg, best backtest, both seasons): legs A = top 2 (our model) of each game's tip-favored team where
   the calibrated tip is 65%+ (as rounded on the cards). Legs B = each OTHER game's #1 overall pick when he is 16%+.
   Combos = every A x B pair from different games, sorted by combined %; keep up to 4 a night, each player at most twice,
   every A leg in at least one combo. Each combo: combined %, fair, take-at (fair x1.2), FD product, TAKE/SHORT, one
   Gambly parlay link, $0.10. No 65%+ game = no combos that night. Expect about 1 hit every 5-6 nights at about +3800.
2. TEST "65 pair" (2-leg): both legs from two different 65%+ tip-favored teams (top 2 each, 4 combos per pair of games,
   cap 4 a night). Only on nights with two 65%+ games (about 1 in 4). Noisier than #1.
3. STOP building same-game team FB SGPs and guards-only combos as "our" plays (-27% to -50% at FD-like prices). Tim's own
   team FB bets stay his call; log and grade them as usual.
- Log both tests as new groups (`tip65mix`, `tip65pair`) in combo_test_log next to main / tip60 / lowtip, graded the
  same way. Building them is a change to make_combo_chart.py / combo_links.py: wait for Tim's OK.
- Honest size of the test: at about 4 combos a night and a 4.6% hit rate, confirming a +60% edge at 2 SE takes about
  500 combos (about 4 months). Before that, results are mostly luck. Keep 3- and 4-leg combos at $0.10 for fun only;
  the hold compounds and the backtest cannot tell them apart.
- If the 65%+ edge holds live, the cleaner fix is in the model (raise the 65%+ favorite's team share), not in pairing.
  That would be a separate back-test.
