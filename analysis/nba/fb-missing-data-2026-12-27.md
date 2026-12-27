# First basket: is there data we are missing? (Tim 12/27/26)

Tim: "There has got to be some data we are missing. I have hit 2 fb tailing someone else." He tailed Jason
("First Basket King") on Klay Thompson (CHA@MIA +900, won) and Mikal Bridges (BKN@NY +750, won); a third $5 tail lost.
Report only: no model change without Tim's OK. Script: `analysis/nba/fb_missing_data.py` (results `out/fb_missing_data.json`).

## What our model said about the two winners
| Player | Ours tonight | Fair | FD | Our team #1 | Season (our data) |
|---|---|---|---|---|---|
| Klay Thompson (MIA) | 11.0% | +806 | +900 (past our fair) | Bam 22.0% | 34 starts: took MIA's first shot 12 (35%, cheat sheet 37%), MADE it 2 of 12; scored MIA's first points 6 (18%) |
| Mikal Bridges (NY) | 7.8% | +1186 | +750 (below our fair) | KAT 16.8% | 35 starts: first shot 5 (14%), team first points 7 (20%) |

Two hits at about 11% and 8% happen together about 1 night in 100 for any one pair, but across many tipsters and
nights someone hits a pair like this most nights. Two hits is not evidence of a method edge either way.
Note: Klay was a FanDuel winner but ESPN's play-by-play has Pelle Larsson's layup first (see grading note in
`out/play_list_2026-12-27.md`); on ESPN's data Klay's pick was a loss.

## Tests (walk-forward, actual fives and jumpers; fit 2025-26 from 12/1/25 = 933 games, read 2026-27 = 465 games)
Target = game first points incl FT. dLL = log loss change vs the live chain (minus = better), paired SE.
#1 = games where our top pick scored first; top 2 = first scorer in our top 2.

| Variant | dLL 25-26 (SE) | dLL 26-27 (SE) | #1 hits 25-26 / 26-27 | Top 2 25-26 / 26-27 |
|---|---|---|---|---|
| Live chain | 0 | 0 | 139 / 75 | 287 / 133 |
| First-shot share, less shrink (k 20) | +.0033 (.0023) | +.0055 (.0030) | 142 / 78 | 285 / 135 |
| First-shot share, less shrink (k 10, close to cheat sheet raw %) | +.0086 (.0040) | +.0122 (.0051) | 147 / 76 | 280 / 138 |
| First-shot MAKE rate, w 0.5 k 15 | +.0036 (.0020) | +.0029 (.0030) | 142 / 79 | 289 / 141 |
| First-shot make rate, w 1.0 k 5 | +.0238 (.0066) | +.0232 (.0090) | 148 / 68 | 281 / 134 |
| Last 10 starts first-shot share, w 0.25 | +.0080 (.0036) | +.0114 (.0052) | 146 / 80 | 270 / 141 |
| Last 10, w 0.5 | +.0274 (.0073) | +.0340 (.0103) | 138 / 78 | 269 / 133 |
| Opponent FB allowed by position (G/F/C), w 0.5 k 30 | +.0008 (.0023) | +.0008 (.0025) | 142 / 70 | 286 / 134 |
| Opponent by position, w 1.0 k 10 | +.0130 (.0064) | +.0071 (.0059) | 143 / 64 | 274 / 136 |

Lineup changes (a starter from the team's previous game missing; 1,542 team-games vs 1,254 unchanged): the team's #1
pick predicted 26.8%, hit 25.1% (unchanged lineups 26.7% / 25.8%). All starters on changed lineups: predicted 1,542,
hit 1,538. The chain already reshares first shots to whoever starts; no sign it misses who inherits them.

## Verdict
- Nothing beats the live chain on log loss in either season. Every variant is worse in both; the lighter ones are
  within about 1 SE (no gain), the stronger ones are clearly worse.
- Leaning harder on raw first-shot % (the cheat sheet way) or last-10 form adds a few #1 hits (139 to 147 of 933,
  under 1 SE of noise) but prices everything worse: it makes the top picks look more certain than they are.
- First-shot make rate (w 0.5, k 15) is the closest call: about flat on log loss, +3 / +4 #1 hits and +2 / +8 top 2.
  Not enough to adopt; worth a recheck at the end of the season.
- Opponent "FB by position allowed" is noise at any weight (a team allows 30 to 80 team-first scorers a season,
  split 3 ways).
- Same findings as the 11/11 (team-first share), 11/19 (recency, first-shot k 20 / 100) and 11/2 / 11/5 (first-shot
  share, last 20 starts) tests, now with 465 games of 2026-27 instead of 121 to 160.
- Klay is a good example of why: he takes MIA's first shot 35% of the time but made 2 of 12. The cheat sheet's
  37% "1st Shot" reads as a strong number; our chain prices the misses too.

## Jason / "First Basket King" (public sources only)
Found: X handle @JPWVOH ("Jason", #FirstBasketKing); a 2022 OddsJam guest pick column under that name; picks sold through
the paid "Beat the Books" group on Whop with a Discord; Beat the Books posts credit him with wins (e.g. Keyonte George
+750 / +1000, Nov 2025). A separate X account, @Booking_Bets, also calls itself First Basket King and is not clearly him.
Could not verify: his method (the OddsJam page returns 403; X posts need a login; his reasoning is in the paid Discord),
and any audited record. Win posts and Whop reviews are self-reported by the seller and its members. We did not sign up
or pay. Typical public first basket handicapping (BettingPros, Legal Sports Report) uses first-FGA %, tip winner,
team first-shot rates and lineup news, which our tests above cover.

Suggestion for Tim: if he wants to keep tailing, send Jason's picks each night and we log them next to ours
(`out/startool/`-style comparison, tracked like StarTool) to see hit rate vs price over 50+ picks. That is the only
honest way to know if his edge is real.
