# NBA team first basket recheck, 12/24/26

Why: the model scorecard flagged team first basket "RECHECK NOW". Live rows (12/16 on, props_track source "live"):
179 graded, 33 hits (18.4%) vs 45.8 expected (25.6%). All rows incl the tracker backfill since 11/8: 501 graded, 110 hits
(22.0%) vs 128.7 expected (25.7%), z about -1.9. At FanDuel prices: 176 priced, ROI -33% (no money on it).

Scripts: `analysis/nba/backtest_teamfb.py` (walk-forward, same games as backtest_chain.py, actual starters and jumpers,
games with a bench first scorer kept; writes `out/backtest_teamfb.json`). Live splits: props_track joined to
`data/games_2026-27.json` and the opening cache (401 of 501 rows matched by name; 100 early rows had no usable name).

## What the logged team FB % is

The build logs `team_share` = P(he scores the GAME's first points) / P(his team scores the game's first points). That is
his share of the team's first points ONLY in the games where his team scores first. It folds the tip into a team market:
the opening-possession shooters (and the tip jumper's x1.2 boost) get the weight, and the later scorers (rebounds,
putbacks, the possession after an opponent make) get too little. FanDuel's team market pays on the team's first points
whether the team scores first or second. The chain already has the right number, `team_first()` (the team's own first
points chain, tip ignored), but the build only used it for the two-slot labels.

## Live picks: where the misses are (401 matched rows)

| Split | Rows | Hit | Expected |
|---|---|---|---|
| All | 401 | 86 (21.4%) | 103.2 (25.7%) |
| Team won the tip | 204 | 48 (23.5%) | 26.1% |
| Team lost the tip | 197 | 38 (19.3%) | 25.4% |
| Team scored the game's first points | 203 | 46 (22.7%) | 25.9% |
| Team scored second | 198 | 40 (20.2%) | 25.6% |
| Our pick did not start | 9 | 0 | 2.1 |
| Team's first points off the bench | 2 | 0 | 0.5 |
| Rank #1 (live) | 87 | 17 (19.5%) | 28.5% |
| Rank #2 (live) | 92 | 16 (17.4%) | 22.9% |

- The gap is biggest when the team lost the tip / scored second: exactly the case the logged % models worst.
- Lineups and injuries are NOT the cause: 9 picks did not start, team first points off the bench 2 of 401 (0.1-0.2% in
  the backtest too). No bench term needed.
- #1 hits no more often than #2: little ordering skill at team level (random per starter is 20%).
- Teams: worst ATL 0 of 12 (2.8 exp), DET 0 of 11 (2.6), MIA 2 of 14 (4.4), MEM 1 of 13 (3.3); best BOS 5 of 11 (2.9),
  DAL 6 of 16 (4.2), NO 5 of 14 (3.3). 11-16 rows a team: noise, no team rule.

## Tip and the tip-winner-scores-first rate

The tip winner scored first 201 of 317 this season (63%; 10 of 15 on 12/23). That rate drives GAME first basket. For the
team market it should not matter much: a team's first scorer is the same people whether it gets the ball first or second.
Backtest: using the raw vs calibrated tip in the logged % changes nothing (LL +0.0000); a tip-aware team chain
(jumper boost on the opening possession when the team wins the tip) is no better than the tip-free one out of sample.
So the current % does double count the tip (it conditions on the team scoring first), and the fix is to take the tip
out, not to add the 63% rate.

## Backtest: current vs fixes (same team-games)

2025-26 = 1,866 team-games (fit season), 2026-27 = 874 (out of sample). #1 and top 2 = hit / expected; LL = log loss of
the team's first points scorer over its five (lower is better), change vs current with paired SE.

| Variant | 25-26 #1 | 25-26 top 2 | 25-26 LL (d, SE) | 26-27 #1 | 26-27 top 2 | 26-27 LL (d, SE) |
|---|---|---|---|---|---|---|
| Current (logged team_share) | 25.7 / 27.5 | 47.5 / 50.1 | 1.5856 | 22.5 / 28.0 | 47.8 / 50.8 | 1.5969 |
| Current, raw tip | 25.5 / 27.5 | 47.7 / 50.1 | +.0000 (.0001) | 22.9 / 28.0 | 47.9 / 50.8 | -.0000 (.0002) |
| Team chain (team_first) | 25.8 / 26.7 | 48.2 / 49.3 | -.0004 (.0011) | 24.8 / 26.8 | 47.8 / 49.7 | -.0066 (.0019) |
| Team chain, tip-aware | 26.1 / 27.0 | 48.0 / 49.6 | -.0007 (.0007) | 24.1 / 27.2 | 48.4 / 50.1 | -.0049 (.0013) |
| Current, shrink 0.2 | 25.7 / 26.0 | 47.5 / 48.1 | -.0010 (.0013) | 22.5 / 26.4 | 47.8 / 48.7 | -.0045 (.0022) |
| **Team chain, shrink 0.1 (proposed)** | 25.8 / 26.0 | 48.2 / 48.4 | -.0008 (.0015) | 24.8 / 26.1 | 47.8 / 48.7 | **-.0080 (.0025)** |
| Team chain, shrink 0.2 | 25.8 / 25.4 | 48.2 / 47.5 | -.0004 (.0019) | 24.8 / 25.5 | 47.8 / 47.8 | -.0085 (.0032) |
| Team chain tip-aware, shrink 0.1 | 26.1 / 26.3 | 48.0 / 48.7 | -.0012 (.0011) | 24.1 / 26.5 | 48.4 / 49.1 | -.0066 (.0020) |

Shrink = (1 - s) x p + s / 5. Calibration of the #1 and #2 picks, 2026-27, 25-30% bucket: current 20% hit vs 27% priced
(509 picks); team chain 23% vs 27%; team chain shrink 0.2 25% vs 27%.

- Current is overconfident: #1 priced 28% in 2026-27, hit 22.5%. The team chain cuts it to 26-27% priced and hits 24.8%.
- Shrink 0.1 was the best team-chain shrink on 2025-26 (the fit season); on 2026-27 it beats current by 0.0080 log loss
  (3.2 SE). The strictest pick on 2025-26 is the tip-aware chain with shrink 0.1 (-0.0012), which also wins on 2026-27
  (-0.0066, 3.3 SE); the plain team chain is simpler and a little better out of sample, so it is the proposal.
- Top 2 hit rate does not move (about 48% vs 40% random): the fix mostly makes the stated % honest. It changes the
  team's top 2 in 17-19% of team-games (4 of 30 teams on 12/23, e.g. NY Brunson moves ahead of Towns) and trims the top
  end (12/23: Wembanyama 40% -> 34%, Adebayo 39% -> 33%, Doncic 40% -> 37%). Fairs get longer, so fewer "TAKE" calls.
- Even fixed, the honest #1 is about 25% (fair about +300). FanDuel's team FB prices (Brunson +200, Markkanen +310 on
  12/23) are mostly shorter than that, which is why priced ROI is -33%. Keep it tracking only.

## Done now (tracking only, no pick changes)

- `build_nba_tab.py` now also writes `team_share_tf` (team chain share, shrink 0.1) in `out/fb_candidates.json`, next to
  the unchanged `team_share`. Tested on the 12/23 slate (each team sums to 1.0). Picks, ranks, fairs still use team_share.
- bets.md: log "tf=<team_share_tf>" in each team FB row's inputs so live results can grade both side by side.

## Tim approved 12/24: switched

The build now uses the team chain shrink 0.1 as `team_share` (top 2, %, fair, team chart); the old % is
`team_share_old`, logged as "old=" in props_track inputs for a few weeks. `--team-fb old` rebuilds the old way.

## What Tim approved

"Team FB: switch to the team chain %." That means: the team FB top 2 per team, their % and fair / take-at come from
`team_share_tf` (team chain, shrink 0.1) instead of `team_share`. About 1 in 5 teams gets a different top 2. Still no
money on team FB. Recheck at 150 live graded rows on the new %: hit vs expected, and ROI at FanDuel prices.
