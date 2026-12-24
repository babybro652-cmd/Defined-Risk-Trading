# NFL model audit (Thu 12/24/2026)

Tim: "We need to check all NFL models before making them skills." Read only for live picks: no pick, rank, fair or
take-at rule changed. Script: `python3 analysis/nfl/model_audit.py` -> `out/model_audit.txt` / `.json` (full numbers).
Backtest refreshed: `td_model_test.py` now runs through 2026 Week 15 (`out/td_model_test.txt`).

Sources: live tracking `out/nfl_track.csv` (graded through Week 15 MNF), FanDuel and consensus prices from
`analysis/odds/out/market_check.csv` (Week 15 only: the feed started 12/16), the Bet Tracker snapshot (tab full at row
1935, current), walk-forward backtests (refit weekly, 2025 Wk 1-18 + 2026 Wk 1-15, 496 games). NFL Scorer Tracker sheet
checked read only: all 6 tabs current (Notes "Last update Wed 12/23 10:13 AM, games through Week 15"; Week Shortlist =
Week 16).

## Scorecard

| Model | Backtest n | Backtest hit vs expected | Live n | Live hit vs expected | ROI at FD (priced) | Exp. ROI at FD if our % is right | Verdict |
|---|---|---|---|---|---|---|---|
| First TD chain, #1 + #2 per game | 992 | 137 vs 121.8 (z +1.6) | 150 | 25 vs 19.0 (z +1.5) | +19% (39 rows; 3 TAKE: +$9.00) | -18% | KEEP |
| Either pair (top 2) | 496 | 137 vs 121.8 (z +1.6) | 66 | 23 vs 17.0 (z +1.7) | +73% (5 slip legs) | -23% | KEEP |
| Anytime TD v2 | 6,726 | calib err 1.1 pts; RB/QB 40%+ 216 / 413 vs 50.7% | 87 | 45 vs 39.6 (z +1.2) | -6% (55 rows; 2 TAKE: 0-2) | -15% | KEEP (model); market beats us live |
| 2+ TDs (Poisson) | 774 top-2 picks | 113 vs 94.4 (z +2.1); 2026 10%+ 16.9% vs 16.8% | 58 | 7 vs 7.4 | -20% (31 rows; 4 TAKE: 0-4) | -11% | KEEP on cards, TRACK-ONLY for money |
| First TD combos ($0.10) | legs = above | hit at leg rate (2-leg 57 vs 39) | 47 | 1 vs 1.1 | FD product = 0.77x our fair | -23% | TRACK-ONLY |
| 2+ TD combos ($0.10) | 312 | 17 vs 9.8 | (in combos above) | 0 hits | FD product mostly short | negative | TRACK-ONLY |
| Receptions shortlist (`rec_shortlist.py`) | 294 (proxy lines) | 42.9% vs 52.9% (z -3.5) | 58 (Wk 15, not logged) | 31 vs 30.9 | n/a (not bet) | log loss 0.753 vs FD 0.681 | FIX, track only |
| First scoring play (`first_score_model.py`) | 587 | log loss 1.360 vs 1.374 spread+total | 0 | not tracked | n/a | n/a | TRACK-ONLY |
| Sides / totals | none (no model) | n/a | 12 (Oct backfill) | 6-6 | -5% (2) | n/a | DROP (no model; CBB/CFB style only if Tim wants one built) |
| Parlays / SGPs (Tim's) | n/a | n/a | 20 | 3-17 | -72% (19) | -28% | DROP for money (TD parlays over 2 legs) |
| Keep Your Million | n/a | n/a | 2 | 2-0 | n/a | n/a | KEEP as is (no model, Tim's boxes) |

Week 15 reconciles exactly with the Wk 16 file (Sat-Mon 12/19-12/21): first TD 5-25 +$5.50, either 5-10, anytime 19-18
-$1.31, 2+ TD 4-24 -$9.20, combos 1-19.

## What the numbers say

1. **The models are honest; the price is where the money goes.** Across every market FanDuel sits 11-23% below our
   fair on average. Only 3 of 39 first TD prices, 2 of 55 anytime, 4 of 31 2+ TD and 3 of 27 combos reached take-at.
   First TD paper profit (+19%) is one +1100 hit (Monangai) on SHORT prices: expected ROI at those prices was -18%.
2. **First TD chain (KEEP).** Backtest calibration error 0.22 pts over 11,872 player-games; beats the spread x TD-share
   baseline (log loss 0.1514 vs 0.1564) in both seasons. #1 and #2 run slightly hot (15-20% bucket 20.0% vs 16.9%, z
   +1.1). Live 25 vs 19.0. On 30 Week 15 rows ours beat the market consensus (log loss 0.499 vs 0.511). By-week 2026
   #1 + #2 hits 2-8 a week against about 3.7 expected: no drift. Position check: TE and QB top picks under (2 vs 5.0,
   1 vs 3.3). The 12/13 position-multiplier fix still tests small on the 2026 holdout (calib err 0.36 -> 0.16 pts, log
   loss 0.15133 -> 0.15130, #1 hits 37 -> 35): hold, recheck after Week 18.
3. **Either pair (KEEP).** The top pair is our #1 + #2, so it hits exactly when one of the straights hits. Backtest 27.6%
   vs 24.5% expected, 25-30% pairs ran hot (33.5%, z +1.9). Not on the free odds feed: Tim's app price is the only
   check, and his slips ran 10-31% below fair.
4. **Anytime TD v2 (KEEP the model, betting rule unchanged).** Backtest calibrated (err 1.1 pts), beats shrunk hit rate
   (0.4973 vs 0.5048). WR/TE 40%+ still cold (39.7% vs 44.5%), which backs the WR/TE +250 rule. Live, the market beat us
   on Week 15 (log loss 0.662 vs 0.679, n=40): MKT HIGHER rows hit 53% vs our 40% and the market's 55% (Corum, Pollard,
   Hubbard, Golden, Watson: role changes from teammate injuries the market priced and we did not). Those were SHORT
   prices anyway, so the rule "bet only at take-at" already skips them.
5. **2+ TDs (track only for money).** 2026 is calibrated at 10%+ (16.9% vs 16.8%). Fix test: a RB/QB boost fit on 2025
   (x1.38) makes 2026 worse (log loss 0.13789 -> 0.13871): no fix. Market beat us live (0.356 vs 0.377) and TAKE rows
   went 0-4.
6. **Combos (track only).** Legs from different games multiply as expected (live 1 vs 1.1). FanDuel pays the product
   of leg prices, and those average 0.77x our fair, so a $0.10 combo expects about -23%. Keep the cards for fun; the
   $0.40-$1.00 a night is entertainment, not edge.
7. **Receptions shortlist (FIX).** It is a hit-rate counter, not a model. On proxy lines it says 53% and hits 43%; at
   est 60%+ it hits 39% (z -3.9). Week 15 live lines averaged right (31 vs 30.9) but FanDuel was sharper (0.681 vs
   0.753). Fix test, same 294 games: a shrunk Poisson mean (85% season/last-5 blend + 15% x 4.0) cuts log loss 0.741 ->
   0.690 (coin flip 0.693): better, still no edge. Rows are not logged to nfl_track. bets.md lists "NFL receptions" as
   a parlay leg category that "beat their price": nothing in our data shows that (live props 24-15 on Oct-Nov rows,
   priced rows -38%).

## Data issues

- FIXED (clear bug, no result changed): `nfl_track.py grade` never matched a 2+ TD combo leg ("Name 2+ TDs (Q)" kept
  "tds" in the key), so every 2+ TD leg counted as a miss. No 2+ TD combo had every leg hit, so W/L stands; the
  "actual" leg count on 3 Week 14 rows is corrected (0/2 -> 1/2).
- FIXED (guard): `model_track.py odds/grade/placed` matches by substring across models. "Kyren Williams=+450" sets his
  first TD, anytime, 2+ TD, either and combo rows. It now prints a WARNING when a pick hits rows in more than one
  model; always pass `--model` with Tim's board prices.
- Name matching: every live pick (first TD, anytime, 2+ TD, either legs, combo legs) matches a box-score name. The only
  miss is RJ Harvey 11/22 (healthy scratch, graded Void). The earlier fixes (Javonte / Jameson Williams, Kyren /
  Chase Brown, Swift apostrophe, Bijan / Brian Robinson in `log_prices.py`) hold: all Week 15 FanDuel prices agree with
  4-5 other books.
- Gaps: no FanDuel prices before Week 15 (feed started 12/16); either pairs never priced (not on free feed); Week 15
  Sunday inactives rerun did not run (session paused); receptions shortlist never logged; Saturday routine prompt still
  tells the agent to compare against Bets tab rows (tab is full since row 1935; picks live in files).

## Fixes needing Tim's OK

1. Receptions: switch `rec_shortlist.py` to the shrunk Poisson estimate and log every row to nfl_track
   (`nfl_props`); drop "NFL receptions" from the parlay leg list until 50 priced rows show it beats the price.
2. 2+ TDs, combos: money off (cards stay). Straights at take-at only; combos only when the FanDuel leg product is at or
   past take-at (rare).
3. First TD position multipliers (RB x1.09, WR x0.91, TE x1.11, QB x0.86): hold until Week 18 recheck (small gain).
4. Update the Saturday 10:47 routine text (no Bets tab compare) and add `first_td_data.py --download`,
   `nfl_track.py grade`, `td_model_test.py`, `model_audit.py` and `live_parlay.py grade` to the Tuesday routine.

## Routine steps (for the nfl-first-td skill, after Tim approves)

**Tue 9:52 AM, tracker weekly update** (week N just finished incl. MNF)
1. `python3 analysis/nfl/first_td_data.py --download` (nflverse pbp, rosters, snaps, depth; rebuild data/).
2. `python3 analysis/nfl/build_tracker.py --week N` (Week Shortlist = N+1); push 6 tabs of NFL Scorer Tracker 2026
   (`batch_clear_values` A2:AD500 then `update_values` A1 from out/sheet_values.json).
3. `python3 analysis/nfl/nfl_track.py grade --week N`; `python3 analysis/odds/live_parlay.py grade --date <D>`
   per game date; `model_track.py grade` for any slip rows.
4. `python3 analysis/nfl/td_model_test.py` and `python3 analysis/nfl/model_audit.py`; flag any z beyond +-2.
5. First-look file `analysis/nfl-picks-2026-wk<N+1>.md`; commit and push both branches; short report to Tim.

**Thu 3:23 PM (TNF) and Sat 3:23 PM (final Sun/MNF), first TD run**
1. `python3 analysis/nfl/build_tracker.py --week N-1 --slate N --injuries-only` (Week Shortlist, injuries).
2. `python3 analysis/nfl/first_td_week.py --week N` (chain model + availability.py + either pairs); read
   `out/first_td_status_wk<N>.csv` (Hand check = yes) and `out/anytime_status_wk<N>.csv`.
3. `make_ftd_cards.py --week N`, `make_ftd_combos.py --week N`, `make_either_cards.py --week N`; `ftd_combo_links.py`.
4. `nfl_track.py plan --week N`, then `log_prices.py --sport nfl --date <D>` for each game date.
5. Report: per game top 3 first TD (fair, take-at, FD price, TAKE/SHORT, flag, link), top either pair, combos, 2+ TD,
   injury changes. Thursday marks Sunday as preliminary. Saturday games: schedule a send_later about 90 min before each.
6. Halftime: send_later kickoff + 95 min only for games on Tim's slip.

**Sat 10:47 AM, injury recheck**
1. `build_tracker.py --week N-1 --slate N --injuries-only`; push Injuries, Week Shortlist, Notes.
2. `rec_shortlist.py --week N` (receptions, FanDuel lines).
3. Compare against `analysis/nfl-picks-2026-wk<N>.md` picks; flag drops (Out / Doubtful / QB change).
4. Report: TD shortlist, receptions shortlist, drops. Singles or 2-leg max.

**Sun 11:43 AM, inactives rerun** (and about 90 min before 4 PM / SNF; Christmas and Saturday games by send_later)
1. Same as the Thu/Sat run steps 1-4, after the ESPN game-day inactives post (status CSV says "posted").
2. List changes since Saturday (drops and why, moved picks); flag any of Tim's placed legs now inactive.
3. Bet only off this run. Late games preliminary until their inactives post.

**Week 18 only**: rest rule (bets.md) at the top of every report.

## Tonight, HOU @ PHI (5:30 PM run)

- Nothing in the audit changes the first TD or anytime picks. Straights only at take-at or longer.
- PHI: Barkley Questionable (neck), Joe Milton III Doubtful. Confirm the starting QB and Barkley in the 5:30 run (QB
  flag, backup shift) before any PHI bet; rerun once inactives post about 6:45 PM.
- 2+ TD and combos: show them, do not bet unless the FanDuel price (leg product for combos) is at or past take-at.
- Either pair: check the app price against take-at; most pairs come in short.
- Receptions: ignore TAKE verdicts where our estimate is 60%+ (that bucket hits about 39%).
- Christmas games (GB @ CHI 1 PM, BUF @ DEN 4:30, LAR @ SEA 8:15) and Sat 12/26 games need their own runs: the
  Thursday routine only covers TNF.
