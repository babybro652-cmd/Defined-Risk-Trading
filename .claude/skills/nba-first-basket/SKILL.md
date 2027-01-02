---
name: nba-first-basket
description: Tim's daily NBA first basket process for the bets agent. STEP 0 grades yesterday and schedules the night, STEP 1 builds the pre-game plan 1 hour before the first tip, STEP 2 reruns on official lineups 30 minutes before, HALFTIME checks games Tim bet. Triggers on "run skill nba-first-basket", the 10:07 AM NBA routine, "NBA: run the full pre-game job now (STEP 1)", "NBA: official lineup rerun now (STEP 2)", "Halftime check", "live check AWAY@HOME", or any NBA first basket picks / grading request.
argument-hint: "[step0 | step1 | step2 | halftime AWAY@HOME] [date]"
---

> PRICE RULE (Tim 12/31): never hold back, skip or pass a pick because of odds. Fair, take-at and TAKE/SHORT are info only. Only the NFL -300-or-shorter cutoff stays.

# NBA first basket: daily process

Who runs what: Jarvis runs STEP 0's schedule check and the `send_later` calls; the **bets agent**
(`.claude/agents/bets.md`) does the grading, builds and charts. Detail lives in `analysis/nba/README.md`
(model, refresh, lessons log) and `analysis/odds/README.md` (odds feed). This skill is the run order.
If a rule here and bets.md ever disagree, bets.md wins; fix this file.

**TIP-TEAM LIVE LOG (Tim 1/1/27):** at STEP 2 (final build), add one row per game to `analysis/nba/data/tipteam_live_log.csv`: tip favorite, model tip %, projected jumpers, the model's chance the tip favorite's TEAM scores first, play-list yes/no. STEP 0 fills actual tip winner and first-scoring team (ESPN). After ~300 games where the tip favorite is 60%+ (about 5 months, around June), rerun analysis/nba/fb_tipteam_bump_test.py on this live log and report to Tim.

**SET TRACKING (Tim 1/1/27):** every parlay set Tim plays (Early, Late, Combo; 2-legs and 3-legs, plus any named group) gets one row per set per day in `analysis/nba/data/set_track.csv` (combos, stake, model chance any hits, status planned/placed/dropped). STEP 0 grades each set the next morning (hits, returned, net) and, after 10+ days, reports which set type does best.

## Rules (read every run)

1. **OUR MODEL only.** StarTool cards, cheat sheets, TipProj, Gemini and the like are saved for comparison and
   tracking. They never change a pick, rank, fair, take-at or the play list, and are never blended in.
2. **Play list rule (Tim 12/13, calibrated):** a game is on the play list only if the CALIBRATED tip favorite is
   **60%+ AND** the game's #1 pick has a **16%+** chance (fair +525 or shorter). No exception games. Header exactly
   `Play list (tip 60%+ calibrated):` (hotcold.py parses it). Never compare a tip % from before 12/13.
3. **Take-at = fair x1.2** (decimal profit). Straights (Tim 12/24): bettable at any FanDuel price EXCEPT -300 or shorter; show take-at, TAKE/SHORT and the value tag as info. Combos keep their own rules. Sizing: $20/day across all sports;
   FB straights $0.50-1, longshots and combos $0.10-0.25 (bets.md "Daily budget"; balance in `analysis/bankroll.md`,
   ask Tim if unknown).
   Tails (Tim 12/27): bets copied from Jason ("First Basket King", @JPWVOH) or any outside picker are normal size
   ($0.50-1) and count INSIDE the daily budget. Log every Jason pick he posts (tailed or not) in
   `analysis/nba/data/jason_picks.csv` with our rank, chance and fair price; judge him only after 50+ picks. HellRaiser (another outside picker, first list 1/1/27) goes in `analysis/nba/data/hellraiser_picks.csv`, same columns and same 50-pick rule. Don't mix the two.
4. **Share every Gambly link, TAKE or SHORT** (Tim 12/23). Mark TAKE/SHORT next to it, never hold one back. Every
   link tagged `?utm_campaign=timwilliams` (`unabated.tracked_link()`; `log_prices.py` does it).
5. **Every combo gets ONE parlay link** with all legs: `analysis/odds/unabated.py` `parlay_link([line_ids], points)`.
   FanDuel only. Show it as a parlay only when status = `full_support`; else say which legs failed. Keep per-leg
   prices and links beside it.
6. **Bets tab is full** (row 1935). Log to files only (`out/play_list_<date>.md`, the CSV logs). If rows ever open
   up: explicit `update_values` on A:H, **never J:K** (ARRAYFORMULA), **never append**, re-read the last ~80 rows first.
7. **Odds feed key:** scripts send `X-Api-Key: placeholder`; the proxy adds the real key. Never write a key anywhere.
8. **Unabated is slow** (about 37 s a call, 1 call per 5 s queued in the client). Run `log_prices.py`,
   `combo_links.py`, `live_parlay.py` and `live_check.py` with a long Bash timeout (`timeout: 600000`) or
   `run_in_background` and wait; never loop calls by hand, never kill it at 2 minutes.
9. **Parlay script side effect:** `analysis/parlays.py` overwrites `analysis/nhl/out/shortlist.md`. Before every
   commit: `git checkout -- analysis/nhl/out/shortlist.md` (unless the NHL job made it today).
10. **Shared tree:** other agents work in this checkout. `git add` only the files you changed; never `git add -A`.
11. **High-stakes days (Tim 12/27):** at the STEP 2 lineup rerun, SKIP a high-stakes game if any doubtful or
    questionable starter, or either likely jumper, is still unresolved (12/27 PHI@LAC: Embiid doubtful, played,
    scored first). Recheck the calibrated tip % on the confirmed jumpers; below 65% = skip.
12. Honest framing: first basket is mostly noise. Say the hit chance plainly (combos usually under 1%). Never
    promise wins. No em dashes or filler words in anything Tim reads.

## STEP 0: grade and schedule (10:07 AM routine)

1. Jarvis checks the ESPN NBA schedule for today. No regular-season games: reply with nothing and stop.
2. Bets agent grades yesterday (Y = yesterday's date):
   ```bash
   python3 analysis/first_events.py Y                    # first shot, first score, tip winner
   # add Y to COMMITS in analysis/reports/source_scorecard.py (commit of Y's final fb_candidates)
   python3 analysis/reports/top3_coverage.py Y           # fills top3_log result, first_scorer, tip_winner
   python3 analysis/nba/hotcold.py Y                     # hot/cold meter (tracking only)
   python3 analysis/nba/dd_model.py grade --date Y --final
   python3 analysis/odds/live_parlay.py grade --date Y   # long timeout
   python3 analysis/reports/model_track.py grade --sport NBA --date Y "Pick=W:actual" ...  # props, method, combos, team FB
   python3 analysis/nba/top3_track.py report
   ```
   `python3 analysis/nba/combo_links.py grade Y` then `combo_links.py report` (one line per group, incl. tip65mix / tip65pair).
   Also grade Y's Streaks 2, FB combos (main AND any test groups, kept separate), method combos, top guard
   (`out/guard_track.csv`), team FB, StarTool / cheat sheet side by side, and any parlays Tim placed.
   Settled wins only (Tim 12/27): count a first basket WIN only when FanDuel has settled it AND ESPN's play-by-play
   agrees. If they disagree (12/27 CHA@MIA: FanDuel paid Klay, then reversed it; ESPN had Larsson, who was right),
   mark it PENDING, tell Tim, and recheck next STEP 0. Add a row to `analysis/nba/data/fb_settlement_overrides.csv`
   only after FanDuel's settlement still differs at that recheck (the graders read it). Never report a disputed win as banked.
   Grading rule: FanDuel settles on first POINTS, free throws included. Results "W" / "L" / "Void" only.
   Bets rows still open (old rows only): column I only.
3. Add the day's results line to the README Lessons log, commit, push (see Commit).
4. Find today's earliest tip (ET). FanDuel lists tips about 10 minutes after ESPN. Jarvis sets two `send_later`:
   - first tip minus 1 hour (run now if passed): `NBA: run the full pre-game job now (STEP 1). Run skill nba-first-basket step1.`
   - first tip minus 30 min: `NBA: official lineup rerun now (STEP 2). Run skill nba-first-basket step2.`
5. Tim gets one short line: yesterday's grade summary, the `rule_pass #1` line from `top3_track.py report` (bets so far
   toward the 100-bet recheck, hit vs expected, ROI at real fd_odds), then
   "NBA plan at <time>, final after official lineups at <time>. Send StarTool + cheat sheets if you want them
   tracked, and your slips so halftime checks run."

## STEP 1: pre-game plan (first tip minus 1 hour)

Run in this order (D = today):
1. Latest injuries and expected fives into `analysis/nba/data/lineups_D.json` (no `"jumper"` unless a source names
   him; co-start jumper rule picks it).
2. Build: `python3 analysis/nba/build_nba_tab.py --lineups analysis/nba/data/lineups_D.json`. Read stderr
   "jumper check" / "tip check" lines.
3. Push the NBA tab (README "Refresh" step 2: `batch_clear_values` `'NBA'!A1:S480`, `update_formulas` from
   `out/sheet_values.json`, then `python3 analysis/tab_format.py nba` into `update_spreadsheet`, deleting old
   gradient rules first). Touch no other tab.
4. `python3 analysis/nba/top3_track.py plan --date D` (logs #1/#2/#3 with tip_raw, tip_cal, p_raw, rule_pass).
5. Save Tim's StarTool cards / cheat sheets to `analysis/nba/out/startool/` and `out/cheatsheet/` (comparison only).
6. Play list (rule 2) into `out/play_list_D.md`, in tip-time order: tip side and %, the #1 straight with fair and
   take-at. Team first basket top 2 per team (team chain % since 12/24, Tim approved; log "old=<team_share_old>" in the inputs): list every pick with %, fair, take-at, FD price (market 159), TAKE/SHORT and a
   tagged Gambly link, TAKE or SHORT (Tim 12/24); Tim decides, $0.10-$0.25 on TAKE prices only.
7. `python3 analysis/nba/method_longshots.py ...` (player + method only, FanDuel format), THEN the fb cards:
   `python3 analysis/nba/make_fb_chart.py D 'AWAY,HOME,TIME,AWAYTIP;...'` (2 x 2 grid, 2 best method bets per game
   from 2 different players).
8. **Combos:** see the Combos section below.
9. Top-guard tracking line per game (no money) into `out/guard_track.csv`.
10. Streaks 2: our 2 strongest NBA player props (points, threes, rebounds, assists, PRA), Higher or Lower, with
    projection and Higher-at / Lower-at cutoffs (bets.md "Underdog Streaks 2").
11. Double-doubles: `python3 analysis/nba/dd_data.py --season 2026-27` then
    `python3 analysis/nba/dd_model.py picks --date D --log`. Bet-eligible only: bigs, confirmed starters, model 35%+,
    spread under 10, not -300 or shorter (12/24 price rule); max 2 at $0.25. Quote the bet chance as the honest hit chance.
12. Log props / method / combos / team FB with `model_track.py add` (bets.md "Model tracking").
13. Prices (tracking only, never changes a pick): `python3 analysis/odds/log_prices.py --sport nba --date D`
    (long timeout). Fills top3 fd_odds, props_track, guard_track, `analysis/odds/out/market_check.csv`, and bet links
    in the play list.
14. Charts, all phone-card style: fb cards, plan (`out/charts/plan_chart.py`), team FB top 2
    (`out/charts/team_chart.py`), method longshots (`out/charts/method_chart.py`), FB combo chart and method combo
    chart (`make_combo_chart.py`).
15. Commit and push. Then send Tim (SendUserFile) all charts plus a short list:
    - per game: time, tip edge, injuries; picks with take-at AND FanDuel live price (TAKE / SHORT), market flag
      (AGREE / DISAGREE / MKT HIGHER), tagged Gambly link
    - combos and method combos with combined %, fair, take-at, ONE parlay link each
    - Streaks 2 and DD picks
    - end with: "Preliminary, final after official lineups."

## STEP 2: official lineups (first tip minus 30 min)

1. Official / confirmed fives into `lineups_D.json`; rebuild with `--lineups` (co-start jumper rule).
2. Rebuild the play list if any game crosses 60% calibrated tip, a #1 pick crosses 16%, or a pick changes.
3. Rerun `top3_track.py plan --date D` (log must match the final fives) and `log_prices.py --sport nba --date D`.
4. Rebuild any combo with a changed or OUT leg (and its parlay link). Recheck Streaks 2 (swap if out or minutes
   change). Rerun `dd_model.py picks --date D --log`.
5. Flag any leg of a parlay Tim placed whose player is out.
6. Changed picks: mark the old entry "Dropped", stake 0, with a note; add the new one (files, or A:H if rows exist).
7. Re-render changed charts, commit, push. Send Tim the final list with take-at, FanDuel price and links, final
   combos, Streaks 2 and DD picks: "Final. Place any of these unless FanDuel is -300 or shorter (TAKE = at take-at, best value)."

## HALFTIME (only games Tim bet in)

- When Tim sends a slip: log it (bets.md "Tim's bets"; `model_track.py placed` / `odds`), then Jarvis sets one
  `send_later` per game at tip + 75 min:
  `Halftime check: run python3 analysis/odds/live_parlay.py --games "<AWAY>@<HOME>" --with-check and send Tim the short result.`
- `--with-check` prints the live check first (open legs ON TRACK / AT RISK / LOSING, hedge only if +EV, 2nd-half
  lines past take-at), then up to 2 live parlays with tagged links. Legs and stakes: bets.md "HALFTIME LIVE PARLAYS";
  never loosen them (parlays ran -72% ROI).
- Skip games that end before it fires. Push Tim only if a hedge is worth it, a line is past take-at, or a live parlay
  qualifies. "live check AWAY@HOME" from Tim anytime = same command, on demand.

## Combos

**"Build 2, 3, 4 leg parlays for first basket" (Tim 12/25) = top 2 players of the TIP-WINNING team per play-list game, every combination per size, one full parlay link each** (bets.md, under "Combo variations").
Track the tip-team rule every night in `out/tipteam_track.csv` and grade it in STEP 0 (bets.md).

**Source of truth: bets.md "Combo variations" and "Parlay bet links".** Do not copy the leg rules here; they are
changing (12/24: main combos unchanged, plus a TEST split into "Tip 60%+ combos" and "Lower-tip combos", tracked
separately, never mixing legs). Read the current bets.md section and the `make_combo_chart.py` header each run.
Fixed parts: legs from different games, combined % = product, fair = 1/combined, take-at = fair x1.2, $0.10 each,
FanDuel format, ONE parlay link per combo (rule 5), every test group graded and reported on its own line.

**Tip 65 tests (Tim 12/26 night):** STEP 1 (and STEP 2 if legs change) `make_combo_chart.py` also builds `tip65mix`
(a 65%+ tip-team top-2 leg + another game's #1 at 16%+) and `tip65pair` (top 2 of two different 65%+ tip teams), 2-leg,
up to 4 each, on the combos test chart; `combo_links.py links D` prices them, gives ONE parlay link each and logs them.
No 65%+ game (or under 2 for tip65pair) = no combos: the script prints it, say it in the report. STEP 0:
`combo_links.py grade Y` grades every group, then `combo_links.py report` and send one line per group (main, tip60,
lowtip, tip65mix, tip65pair, tipteam, top2all): combos, hits vs expected, paper P&L. Recheck the tip 65 tests at about
500 combos. Dry run on an old date: `make_combo_chart.py D '<games>' dryrun_D --cand=<old fb_candidates.json>` then
`combo_links.py links D --out dryrun_D --dry-run` (writes nothing to the log); delete the dryrun files after.

## Tim's "2 legs" / "3 legs" grids (Tim 12/29: "so when I ask for 2 or 3 legs you know what I mean")
When Tim asks for "2 legs" or "3 legs", he means a GRID, not single best combos:
- Pick the games (his games, or "our games" = the play list games). Per game, list a POOL of players:
  default = OUR top 2 from the TIP-FAVORED team; add his own picks from that game when he says "include my picks"
  (pool can be 3).
- "3 legs" = one player from each of 3 games, EVERY combination (2x2x2 = 8, 3x3x3 = 27). One player per game per
  combo, so if a pool player scores first in every game, exactly one combo hits.
- "2 legs" = every pair of games from the chosen games, every player pairing (CHI 3 x SA 2 + CHI 3 x MIA 3 + SA 2 x MIA 3 = 21).
- "the ones that are missing" = the full grid minus combos already placed.
- FIRST give an OUTLINE only: games, pool per game, numbered list of combos. No odds, no fair, no links unless asked
  ("Nevermind odds. Just give me the parlays"). Send links only when he says "send the links": one parlay link per combo
  via unabated.parlay_link (FD book 2, full URL with ?utm_campaign=timwilliams), and "include the straights" = straight
  links for pool players he has not played.
- Flag tip times and any Q jumper (rule 11) in one line. Log what he places in analysis/bankroll.md.
- Example 12/29: analysis/nba/out/grid_3leg_2026-12-29.md, grid_missing_links_2026-12-29.txt, grid_2leg_links_2026-12-29.txt.
  Tim placed his 2x2x2 (CHI Powell/Buzelis x ORL Bane/Suggs x MIA Bam/Klay) at $1, then the missing 19 with
  Claxton/Carter/Giannis added, then the 21 two-legs (CHI/SA/MIA) at $1, plus all 9 pool straights at $5.
  Grade each grid separately so we learn which pool rule works.

## Commit

```bash
git checkout -- analysis/nhl/out/shortlist.md   # rule 9
git add analysis/nba/data analysis/nba/out analysis/odds/out analysis/reports <files you changed>
git commit -m "NBA <date> <step>: <one-line result>"   # with the session trailers
git fetch origin main && git merge origin/main && git push origin claude/custom-jarvis-claude-8t99na
```
Commit and push to the branch and `main`, as bets.md says. ("Keep main" on 12/24 meant the main COMBOS, not the git branch.)

## Report to Tim (via Jarvis)

Phone-friendly, short. Outcome first, then what still needs him (slips, StarTool cards, balance). No push
notification from this skill except a halftime hedge / line past take-at.
