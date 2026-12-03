# First basket by tip bucket, trend (as of 12/3/26)

Source: `top3_log.csv` (11/5 to 12/2, graded games) and the pre-game tip % of the favorite side from the last committed `shortlist.md` for each slate (git history). 184 games matched; the 14 games on 11/4 have no saved tip % and are left out. Two-week blocks. "Exp" = sum of model p (calibration check).

| Bucket | Block | Games | Top-1 hit | Top-1 exp | Top-3 hit | Top-3 exp |
|---|---|---|---|---|---|---|
| <70 | 11/02-11/15 | 45 | 7 (16%) | 6.7 (15%) | 18 (40%) | 17.7 (39%) |
| <70 | 11/16-11/29 | 55 | 5 (9%) | 8.4 (15%) | 20 (36%) | 21.7 (39%) |
| <70 | 11/30-12/02 | 13 | 2 (15%) | 2.0 (15%) | 4 (31%) | 5.0 (38%) |
| <70 | All | 113 | 14 (12%) | 17.1 (15%) | 42 (37%) | 44.3 (39%) |
| >=70 | 11/02-11/15 | 25 | 3 (12%) | 5.1 (20%) | 14 (56%) | 11.2 (45%) |
| >=70 | 11/16-11/29 | 41 | 6 (15%) | 7.8 (19%) | 16 (39%) | 17.8 (43%) |
| >=70 | 11/30-12/02 | 5 | 0 (0%) | 1.1 (22%) | 2 (40%) | 2.3 (47%) |
| >=70 | All | 71 | 9 (13%) | 14.0 (20%) | 32 (45%) | 31.3 (44%) |

Baseline: about 11-13% top-1, 33-40% top-3.

Read: the <70 bucket is not improving (top-1 16% then 9% then 15%; top-3 40% then 36% then 31%). It sits at baseline (12% / 37%) and runs a bit below its own p. The >=70 bucket is better on top-3 (45%, calibrated) but its top-1 is 13% against an expected 20% (overconfident at the top). Samples are small: at 113 and 71 games, one standard error on top-3 is about 5-6 points, so the 8-point gap is suggestive, not proof. No case to change the 70% rule; keep it and recheck at about 300 games.

Caveats: tip % is from the shortlist run, not always the confirmed-lineup rerun. Method: `analysis/nba/out/top3_log.csv` joined to git history of `analysis/nba/out/shortlist.md`.
