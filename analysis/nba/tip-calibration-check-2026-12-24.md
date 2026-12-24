# NBA tip calibration check, 12/24/26

Why: on 12/23 our tip favorites went badly (Tim counted 1 for 7). Question: is the 12/13 calibration (b = 0.5) off, or was it
a bad night?

Data: every published tip % this season, 11/4 to 12/23, 290 games (last committed `out/shortlist.md` per slate, raw tip %,
via `tip_calib.live_rows`), joined to the real tip winner (`data/games_2026-27.json`). Calibrated % = the 12/13 formula,
logit(cal) = 0.5 x logit(raw), applied to every game, so 11/4-12/12 is the sample b was fit on and 12/13-12/23 (53 games)
is the only true out-of-sample part. Script: scratch copy of the checks below (tip_calib.py functions, nothing changed).
`top3_log.csv` tip_raw / tip_cal agree with this (its report: favorite won 28 of 53 since 12/13; 27 of 53 here, POR@BOS at
59.95% sits on the line).

## 12/23 itself

| Game | Our favorite (cal) | Won tip? | Jumpers we published / actual |
|---|---|---|---|
| SA @ BKN | SA 74% | yes | right |
| GS @ LAC | LAC 64% | yes | wrong (Konan Niederhauser vs Lendeborg jumped) |
| CHA @ ORL | ORL 62% | no | right |
| POR @ BOS | POR 60% | no | right |
| CLE @ WSH | CLE 59% | yes | right |
| UTAH @ NY | UTAH 58% | no | wrong (Jaren Jackson Jr., not Nurkic) |
| HOU @ PHI | HOU 58% | no | right |
| DEN @ LAL | LAL 58% | no | right |
| TOR @ MEM | TOR 56% | no | wrong (Poeltl OUT, Murray-Boyles) |
| CHI @ MIA | MIA 55% | no | right |
| DET @ ATL, OKC @ NO, DAL @ SAC, IND @ PHX, MIN @ MIL | 52-53% | 2 of 5 (ATL, DAL) | right |

- All 15 favorites: 5 won, 8.7 expected. Chance of 5 or fewer at our %s: 4.9%.
- The 7 teams in Tim's combos (SA, LAC, ORL, POR, MIA, LAL, HOU): 2 won (SA, LAC), 4.3 expected. P(2 or fewer) 8.0%;
  P(1 or fewer) 1.4%. LAC won the tip with two jumpers we did not list, so "1 for 7" counts it as a loss.
- Our 7 most confident (59-74%): 3 won, 4.35 expected, P(3 or fewer) 25%.
- Tip winner scored first in 10 of 15 (season 201 of 317, 63%), which is why the tip losses sank the combos.

A bad night, about a 1-in-20 for the whole slate, not proof by itself. The season numbers below decide it.

## Season, favorite side, calibrated % (b 0.5)

| Bucket | Games | Priced | Won | Won % | SE | z |
|---|---|---|---|---|---|---|
| 50-55 | 99 | 52.3% | 53 | 53.5% | 5.0 | +0.24 |
| 55-60 | 91 | 57.4% | 49 | 53.8% | 5.2 | -0.68 |
| 60-65 | 51 | 62.2% | 27 | 52.9% | 6.8 | -1.37 |
| 65-70 | 23 | 67.5% | 17 | 73.9% | 9.8 | +0.65 |
| 70+ | 26 | 75.6% | 20 | 76.9% | 8.4 | +0.16 |
| All | 290 | 58.9% | 166 | 57.2% | | -0.59 |

Same games on the old raw %: 66.2% priced vs 57.2% won (z -3.3); raw 70%+ priced 79% won 64% (100 games). The
calibration fixed the big miss.

Out of sample only (12/13 to 12/23, 53 games):

| Bucket | Games | Priced | Won | Won % | SE | z |
|---|---|---|---|---|---|---|
| 50-55 | 15 | 52.1% | 8 | 53.3% | 12.9 | +0.10 |
| 55-60 | 23 | 57.4% | 8 | 34.8% | 10.3 | -2.20 |
| 60-65 | 10 | 62.4% | 7 | 70.0% | 15.3 | +0.49 |
| 65-70 | 2 | 69.2% | 2 | 100% | | |
| 70+ | 3 | 75.5% | 2 | 66.7% | | |
| All | 53 | 58.3% | 27 | 50.9% | | -1.10 |

## Scores (lower is better)

| Sample | n | Brier raw | Brier cal | Brier 50/50 | Log loss raw | Log loss cal | Log loss 50/50 | Best b |
|---|---|---|---|---|---|---|---|---|
| All 11/4-12/23 | 290 | .2500 | .2398 | .2500 | .6994 | .6720 | .6931 | 0.44 |
| Fit sample 11/4-12/12 | 237 | .2481 | .2387 | .2500 | .6971 | .6699 | .6931 | 0.45 |
| Out of sample 12/13-12/23 | 53 | .2585 | .2449 | .2500 | .7100 | .6814 | .6931 | 0.38 |

Leave-one-date-out over all 290: raw .6994, calibrated .6751 (b refit 0.40-0.48). Calibrated beats the coin flip in every
sample; raw loses to it in every sample.

## By jumper type (co-start rule since 11/20)

| Group | Games | Priced | Won | LL cal | Best b |
|---|---|---|---|---|---|
| Old jumper rule, before 11/20 | 113 | | | .6461 | 0.70 |
| Co-start rule, 11/20 on | 177 | 58.7% | 95 (53.7%) | .6885 | 0.29 |
| Co-start, published pair right | 151 | 58.8% | 80 (53.0%) | .6859 | 0.31 |
| Co-start, pair wrong | 26 | 58.6% | 15 (57.7%) | .7036 | 0.14 |
| All, pair right | 237 | 59.3% | 133 (56.1%) | .6692 | 0.45 |
| All, pair wrong | 53 | 57.5% | 33 (62.3%) | .6843 | 0.37 |

- The co-start rule names the right pair 151 of 177 (85%; 44 of 53 since 12/13). Wrong pairs do not lose more tips.
- The weak spot is the co-start era with the RIGHT jumpers at 55-65%: 32 of 69 won (46%) vs 59% priced. So the rate model
  itself is too confident there now, not the jumper pick.
- Does a smaller b help going forward? Fit on 11/20-12/12 gives b 0.26; scored on 12/13-12/23 it gets .6813 vs .6814 for
  b 0.5. No out-of-sample gain yet. b 0.3 / 0.4 / 0.5 on the last 53: .6806 / .6801 / .6814 (noise).

## Play list bucket (calibrated favorite 60%+)

- Season: 100 games, won 64 (64.0%) vs 66.9% priced, SE 4.7. Near its stated rate.
- Since 12/13: 15 games, won 11 (73.3%) vs 66.0%.
- 12/23: SA and LAC won, ORL lost (POR at 59.95% just under).
- First basket rule bets (tip 60%+ AND #1 16%+): 57 graded, 11 hits (19.3%) vs 22.4% expected; since 12/13 7 bets, 1 hit
  (Wembanyama 12/16). 93 to go to the 100-bet recheck.

## Verdict

Calibration is about right overall (57.2% won vs 58.9% priced, z -0.6) and the 60%+ play-list bucket hits near its rate.
12/23 was a bad night (about 5% to go 5 of 15 or worse), not a broken model. The soft spot is 55-60% favorites since 12/13
(8 of 23) and right-jumper 55-65% games since 11/20 (46%): those are close to coin flips. The play list never uses them, but
the tip-favored combos do (legs from 55%+ teams).

## Proposed (not applied; Tim decides)

1. No change to b (0.5) or the 60% play-list rule now. A smaller b did not score better out of sample.
2. Tip-favored combos: take legs only from 60%+ calibrated tip favorites (today 55%+). On 12/23 that keeps SA, LAC, ORL,
   POR and drops MIA, LAL, HOU, TOR, UTAH (4 of those 5 lost the tip). Fewer combos on thin slates. Tim approves: "combo legs
   from 60%+ tip teams only."
3. Recheck b at 100 out-of-sample games (about 1/2/27): rerun `python3 analysis/nba/tip_calib.py`; if the fit on games since
   11/20 is still under 0.4 AND it beats b 0.5 on the newest 2 weeks, propose b 0.4 (60% cal would then need raw about 73%
   instead of 70%). Tim approves the switch at that time.
