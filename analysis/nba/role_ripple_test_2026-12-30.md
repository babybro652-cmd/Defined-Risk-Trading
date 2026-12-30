# Model test 12/30/26: role-aware injury ripple (NOT ADOPTED)

Tim: "Do we factor in how out players affect game play, pace, and our top 2?" Yes, today: when a regular starter is out,
the chain only sees tonight's five, so his shooter share goes to the other four IN PROPORTION to their own shares, and
the replacement starter is rated on his own history. Usage, make rates, FT trips and rebounds are each player's own.
This test asks whether a specific teammate's share rises MORE than proportional.

Script: `python3 analysis/nba/backtest_rolerip.py` (results `out/backtest_rolerip.json`). Same walk-forward games as
backtest_chain.py / backtest_firstshot.py (actual starters and jumpers, every stat from earlier games only, chain on the
calibrated tip). Knobs tuned on 2025-26 (933 games), checked out of sample on 2026-27 10/20-12/28 (490 games).
chain_model.py and the build are unchanged.

Regular starter: 20+ starts for the team in its last 60 games, still on the roster (next game played is for that team),
and started 70%+ of his last 10 games played. Absent = not in tonight's five. Subsets: "absent" = a regular missing on
either team (778 / 405 games, about 83%: most nights someone is out); "star out" = a missing regular with 25%+ of his
five's usage events (430 / 162 games).

Variants
- 1a pair on/off, first 3 FGA: P's share of the team's first 3 FGA with X absent vs X starting, shrunk to the
  proportional baseline with kap pseudo games.
- 1b pair on/off, usage: same with P's share of the five's FGA + FT trips over the full game (much more data).
- 2a position: part w of X's vacated share goes to same-position (G/F/C) teammates. 2b: to the replacement (non-regular)
  starter. 2c: a guard out -> the highest-usage remaining guard (no assist data; usage proxy).
- 3 usage: part w of X's vacated share spread by remaining starters' usage per minute instead of shooter share.

Results (dLL = game first points log loss vs the chain, paired SE; + is worse)

| Variant | 25-26 all | 25-26 star out | 26-27 all | 26-27 absent | 26-27 star out | #1 / top-2 26-27 all |
|---|---|---|---|---|---|---|
| Chain (current) | 2.2561 | 2.2612 | 2.2643 | 2.2549 | 2.2423 | 15.5% / 28.8% |
| 1a f3 kap10 | +.0179 (.0058) | +.0224 | +.0028 (.0057) | +.0034 | -.0028 | 15.1% / 27.8% |
| 1a f3 kap100 | +.0014 (.0012) | +.0013 | -.0010 (.0014) | -.0012 | -.0012 | 15.3% / 29.0% |
| 1b usage kap10 | +.0054 (.0021) | +.0055 | -.0018 (.0027) | -.0022 | -.0028 | 14.9% / 28.4% |
| 1b usage kap30 | +.0029 (.0011) | +.0028 | -.0014 (.0016) | -.0017 | -.0013 | 15.1% / 29.0% |
| 1b usage kap100 | +.0011 (.0004) | +.0011 | -.0007 (.0007) | -.0008 | -.0005 | 15.5% / 29.2% |
| 2a position w0.25 | +.0007 (.0024) | +.0090 (.0042) | +.0009 (.0027) | +.0011 | +.0089 (.0058) | 16.1% / 28.0% |
| 2a position w0.5 | +.0061 | +.0250 (.0080) | +.0049 | +.0059 | +.0226 (.0111) | 15.9% / 27.3% |
| 2b replacement w0.25 | +.0057 (.0030) | +.0049 | -.0020 (.0028) | -.0024 | +.0006 | 15.9% / 28.8% |
| 2c ball handler w0.25 | +.0000 (.0026) | -.0006 | -.0022 (.0030) | -.0026 | -.0012 | 18.0% / 29.6% |
| 3 usage w0.5 | +.0001 (.0006) | +.0005 | -.0004 (.0008) | -.0004 | +.0001 | 15.1% / 29.2% |
| 3 usage w1.0 | +.0005 (.0011) | +.0012 | -.0005 (.0015) | -.0007 | +.0004 | 15.9% / 29.4% |

Brier moved the same way (under .002 for the milder settings). Full grid (kap 3-100, w 0.25-1.0) in the JSON.
SE of a #1 hit rate is about 1.2 pts (25-26) and 1.6 pts (26-27); top-2 about 1.5 / 2.0.

Findings
- On the fit season every variant is worse, and the stronger the role term the worse it gets. The CV pick is the
  weakest setting (kap 100 / w 0.25), which is the current proportional ripple. Same-position redistribution is clearly
  worse when a star sits (+.025, 3 SE, both seasons).
- 2026-27 out of sample leans slightly better for the usage on/off (1b, -.0018, 0.7 SE) and the ball-handler rule
  (2c, -.0022, 0.7 SE; #1 hit 18.0% vs 15.5%, about 12 games of 490), but the same settings lost on 2025-26. Noise.
- Why: the chain already shrinks every first-shot share hard toward usage (k 50), and usage counts all of a player's
  games, including the ones the star missed. Pair on/off samples are small (often 5-15 off games) and mostly noise.

Example role bumps the usage on/off term would make (first-possession shooter share, before -> after):
- DEN Peyton Watson with Jokic and Cam Johnson out, Jan 2026: about 19% -> 27% (7 games).
- PHX Jalen Green with Booker and Dillon Brooks out, Feb 2026: 33% -> 41%.
- MIL Ousmane Dieng with Giannis, Kuzma and Porter Jr. out, 3/8/26: 21% -> 30%.
These are real usage jumps, but as a rule they did not improve first basket predictions.

Verdict: NOT ADOPTED, no flag added. Keep the proportional ripple. Recheck with more 2026-27 games (about 800, with the
mid-February tip-team recheck) for 1b usage kap 30 and 2c ball handler w 0.25, the only two that leaned better out of
sample.
