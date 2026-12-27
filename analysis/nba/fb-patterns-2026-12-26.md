# NBA first basket patterns, 12/26/26

Tim asked: "are you noticing any patterns when it comes to 'favorites' for first basket? Like certain days, early game
vs late, etc." Read-only check. No model, rule or play-list change.

Data
- All regular-season games 2023-24 to 2026-27 (through 12/25): 4,159 games (`data/games_*.json`, tip times from
  `data/schedule_*.json` converted to ET). First points incl FT (FanDuel's rule). Tip data in 4,141.
- FanDuel method (layup / dunk / 3 / FT / other): 2025-26 and 2026-27 only, 1,590 games (`data/fdmethod_*.json`).
- Tip favorite strength: walk-forward tip % with the actual jumpers, calibrated (b 0.5), 2024-25 to 2026-27, 2,914 games;
  plus our live published tip % (top3_log tip_cal), 295 games.
- Our picks: `out/top3_log.csv`, 11/4 to 12/25, 291 graded games (873 top-3 rows). Expected = the published chance.
- FanDuel favorite: we only have FD prices for players we priced (top 3, guards, market check), about 3 per game, 58
  games 11/15 to 12/25. "FD favorite" = shortest of those, so it can miss the real board favorite.
- Back-to-back = the team played the previous ET day.
- Script: `analysis/nba/fb_patterns.py` (prints every table below).
- Rule of thumb: a gap under 2 SE is noise; with 7 days or 4 time slots, one slot at 2 SE is expected by luck alone.

## The real patterns

### 1. Back-to-back teams score first less often (1,016 games, strongest finding)

Games with exactly one team on a back-to-back: the B2B team scored first 44.0% (SE 1.6), about 3.8 SE below 50%.

| Season | Games | B2B team scored first |
|---|---|---|
| 2023-24 | 308 | 40.9% |
| 2024-25 | 308 | 40.3% |
| 2025-26 | 301 | 49.8% |
| 2026-27 | 99 | 47.5% |

- Two parts: the B2B team wins the tip less (46.2%, SE 1.6) and converts a tip win less (scored first 59.2% after
  winning it vs 66.1% when both teams are rested).
- Same size for home and away B2B (44.1% / 43.9%). Home team scores first 44.1% when only the home team is on a B2B,
  56.1% when only the away team is, 52.4% when both are rested.
- Caution: below 50% every season, but much weaker in 2025-26 and this season (48-50%). Our model has no rest term.
- Our #1 picks on B2B teams: 8 of 47 (17.0%) vs 16.1% expected. Too small to say anything.

### 2. Strong tip favorites (65%+) are the only tip edge that shows up as scoring first

Walk-forward (actual jumpers, calibrated):

| Tip fav % | Games | Fav won tip | Fav team scored first (SE) | Tip winner scored first |
|---|---|---|---|---|
| 50-55 | 976 | 54.0% | 51.1% (1.6) | 65.6% |
| 55-60 | 787 | 58.7% | 53.7% (1.8) | 62.3% |
| 60-65 | 578 | 64.4% | 52.1% (2.1) | 64.2% |
| 65%+ | 573 | 77.7% | 65.6% (2.0) | 70.9% |

Live (our published calibrated tip %, 11/4 to 12/25):

| Tip fav % | Games | Fav won tip | Fav team scored first (SE) |
|---|---|---|---|
| 50-55 | 101 | 55.4% | 51.5% (5.0) |
| 55-60 | 89 | 55.1% | 51.7% (5.3) |
| 60-65 | 54 | 53.7% | 40.7% (6.7) |
| 65%+ | 51 | 74.5% | 70.6% (6.4) |

- 65%+: the favorite scores first about two thirds of the time in both samples. Tip winners in those games also convert
  better (70.9% vs about 64%), likely because those jumpers are elite bigs on good teams.
- 60-65%: barely better than a coin flip at scoring first (52% walk-forward; 41% live on 54 games). From the tip edge
  alone we would expect about 54-55%. The walk-forward gap is about 1 SE (noise); the live dip is 54 games (noise
  alone, but it points the same way).
- Our #1 pick by his team's tip %: 60-65 bucket 5 of 53 (9.4%) vs 17.3% expected (-1.5 SE); 65+ 8 of 50 (16.0%) vs 21.5%.

### 3. Tip winner scores first about 65%, the same every day and every time slot

- All 4,141 games: 65.9%. By season 66.7 / 65.4 / 66.4 / 62.8% (this season a bit lower, 457 games, SE 2.3).
- By day: 64.8% (Tue) to 67.8% (Sun), all within 1.5 SE of each other. By tip time: 64.9-66.8%. No day or time edge.
- Home tip winner converts slightly more (67.3% vs 64.2% away, about 2 SE). Small.

### 4. Who scores first: guards 43%, forwards 36%, centers 21% (16.8% this season); always a starter

- First scorer was a starter in 100% of 4,159 games. Never bet a bench player on first basket.
- Centers this season: 16.8% (458 games, SE 1.7) vs about 21% the three seasons before (2.5 SE lower). Our #1 picks are
  centers 48% of the time (139 of 291) and hit 12.9% vs 16.5% expected. The 12/11 and 12/16 guard tests found no fix,
  so this is a watch item, not a change.
- Method of first points (FanDuel categories, 1,590 games): other 29.8%, three 27.5%, layup 23.4%, dunk 10.4%, FT 8.9%.
  Steady across both seasons. Guards' first points are a three 35.6% of the time, forwards 25.8%, centers 13.1%.

### 5. Late games (9:30 PM ET+) lean to threes and away from centers

| Tip time ET | Games | First points a three | First scorer a center |
|---|---|---|---|
| Before 6 PM | 312 (121 with method) | 27.3% | 25.0% |
| 7 PM | 1,722 (634) | 26.5% | 22.3% |
| 8-9 PM | 1,368 (532) | 25.4% | 18.8% |
| 9:30 PM+ | 757 (303) | 33.3% | 17.7% |

- Late vs 7 PM: centers 4.6 points lower (about 2.7 SE), threes 7 points higher (about 2.4 SE). Late games are mostly
  West-coast home teams, so this is probably the team mix, not the clock. The model already prices each player's own
  shot mix, so treat it as a lean for method picks, not a new rule.

## Noise (do not act on these)

- Day of week for our picks. #1 pick by day: Mon 11%, Wed 13%, Thu 17%, Fri 16%, Sat 11%, Sun 16%, all within
  1 SE of expected; Tue is 5 games, Thu 29. All top 3: Mon 17.4% (109) and Wed 10.6% (245) are the extremes, about
  1 SE each way.
- Tip time for our picks. #1 pick: before 6 PM 4 of 23, 7 PM 12%, 8-9 PM 13%, late 8 of 45 (18%). All within 1 SE.
  Early games are 23 picks: too few.
- Home team scores first by day: Thu 56.1% (451 games) and Sat 48.3% (534) are the extremes, out of 7 days. Overall
  home first is 52% (about 1.5 points of home edge). Not a day effect.
- Home vs away for our #1: away 14.8% (155), home 12.5% (136), expected about 16.7% both. Noise.
- FanDuel favorite (shortest price we had): 12 of 58 (20.7%) vs 17.5% implied, +$8.30 on $1 each. SE 5.3, so noise.
  When FD's favorite was not our #1 (29 games): FD favorite hit 4, our #1 hit 3. No winner yet.
- Our #1 overall: 40 of 291 (13.7%) vs 16.7% expected (-1.4 SE). Since the 12/13 tip calibration: 10 of 56 (17.9%)
  vs 16.5%. #2 and #3 are on target (12.7% vs 13.1% and 11.7%). Rule-pass #1: 11 of 61 (18.0%) vs 22.3%.
- Combo test: 0 hits in 50 combos over 2 nights, 0.6 expected. Tip-team tracker: 0 of 4 on 12/25. Guard tracker: 5 of
  66 vs 8.2 expected. All too small.

## Ideas to test (tracking only, Tim decides)

1. Back-to-back term: add a "B2B" column to top3_log / tipteam_track and back-test a small team-first-points cut for the
   B2B team (about -3 to -6 points, with a tip cut) on 2024-25 to 2026-27. Adopt only if it beats the current chain on
   walk-forward log loss in every season (2025-26 is the weak one).
2. Play-list tip band: back-test the 12/13 rule split at 60-65% vs 65%+ (tip_calib_bt.py). If the #1 pick in 60-65%
   games has no edge over the market, consider a 65%+ tip filter, or keep 60-65% games for $0.10 combos only. Recheck
   at the 100 live rule bets already planned.
