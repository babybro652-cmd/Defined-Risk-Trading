# NBA props tab (Bet Tracker)

Builds the **NBA** tab in Tim's Bet Tracker sheet
(https://docs.google.com/spreadsheets/d/1zrv3wVqAmBfJ3DW1jzBuOP6BhtM-K0vTVJxJl6zOwUc/edit#gid=9200,
tab `sheetId` 9200). First basket (the main ask), opening tip, points and threes, built for
consistency (hit rate game to game). Small stakes, for fun.

## First shot log (Tim, 10/22)

Tim wants to know who took the first shot in every game, even when they missed. When grading a
date, run:

```
python3 analysis/first_events.py <YYYY-MM-DD> nba
```

It appends one row per game to `analysis/first_events/log.csv` (re-running a date replaces its
rows): first shot of the game and its result, each team's first shot, the first basket (first made FG) and first points including free throws.
Include the first shot and first score for each game in the grading message to Tim.

## Refresh (daily on game days, before about 5 PM ET)

1. Build. `--date` is where to start looking for the slate (default: today, Eastern). The slate
   is the first date on or after it with games. Before the regular season starts (10/20/26),
   preseason dates are skipped and the slate is opening night.

   ```
   python3 analysis/nba/build_nba_tab.py
   python3 analysis/nba/build_nba_tab.py --date 2026-10-21
   ```

   Confirmed lineups (since 10/30): put them in `data/lineups_<date>.json`
   (`{"WSH": {"five": [names as on the ESPN roster], "jumper": "Anthony Davis"}}`) and add
   `--lineups analysis/nba/data/lineups_<date>.json`. Listed teams use those five and that jumper instead of the estimate.
   Jumper (11/19 diagnostic): leave `"jumper"` out unless a source names who jumps. With a five and no jumper the build
   picks him from the five by co-start tip history (`--jumper-rule costart`, default; `old` = the earlier rule): 94% right
   vs 81% for the old rule, walk-forward 2026-27 (`analysis/nba/reports/jumper_test.py`). When a hand-set jumper differs
   from the co-start pick the build prints "jumper check" on stderr; read it. OKC: Mara jumps whenever he starts next to
   Hartenstein (5 of 5). RotoWire "expected" fives were wrong in 1 of 3 team-games 11/4-11/19; rerun on the official
   starting lineups about 30 minutes before tip before anything is placed.

   It downloads only new final games (parsed games are cached in `data/games_<season>.json`,
   the schedule in `data/schedule_<season>.json`), then pulls current rosters and ESPN injuries,
   and writes:
   - `out/sheet_values.json`: the whole tab as one 2D array (`NBA`) plus row positions (`meta`)
   - `out/nba_tab.csv`: the same grid
   - `out/shortlist.md`: the slate's picks and tip matchups as text

   The first run downloads all 1,230 2025-26 games (about 2 minutes); later runs take seconds.

2. Push with the Google Sheets connector:
   - `batch_clear_values` on `'NBA'!A1:S480` (19 columns since 10/21; about 467 rows since the method
     sections were added 10/29). If the tab has fewer rows than the grid, first `appendDimension` rows
     (the formatting step then sets rowCount to rows + 20).
   - `update_formulas` on `'NBA'!A1` with the `NBA` array (split it in two calls if it is large)
   - Formatting: `python3 analysis/tab_format.py nba` prints the batchUpdate requests (header
     colors, number formats, gradients, widths) for the current row positions; pass them to
     `update_spreadsheet`. On a rerun, first delete the tab's old gradient rules
     (`deleteConditionalFormatRule`, index 0, repeated) so they don't stack.

   Do not touch the other tabs. The Bets tab has an ARRAYFORMULA in J2:K2; never write J3:K.

3. Commit `data/` and `out/` so the next run starts from the cache.

4. Log Tim's nightly plan (11/20 rules; replace the 11/14 volume plan and the 11/15 exception):
   - Our model only. StarTool, the cheat sheets and TipProj are saved and graded for comparison; they never change a
     pick, rank, fair price or the play list, and are never blended in.
   - Each game's top 3 game first-basket picks (by game chance in `out/fb_candidates.json`, Out players removed) are
     logged as Placed "Pick", odds blank, est % and fair in the text, for top-3 tracking.
   - Play list (12/13/26 rule, Tim approved; "Tip calibration 12/13/26" below): the tip % the build prints is now
     CALIBRATED (pulled toward 50%). A game is on the play list when our calibrated tip favorite is 60%+ (the same
     games the old raw 70% line picked), and the straight is the game's #1 pick only if his chance is 16%+ (fair
     +525 or shorter). No exception games. Write the header as "Play list (tip 60%+ calibrated): ..." (hotcold.py
     parses it). Build `out/play_list_<date>.md` in tip-time order: tip side and %, the straights with fair and
     take-at (fair x1.2).
   - Timing: first run about 1 hr before first tip; RERUN after official lineups (about 30 min before tip) with the
     confirmed five and the co-start jumper rule, and rebuild the list if a game crosses 60% (calibrated) or a #1
     pick crosses 16%. Tim places off the rerun.
   - Straights only, $0.20 to $0.50, and only at take-at or longer. No first basket parlays.
   - Team first basket: log top 2 per team plus FanDuel's team first basket price (Tim's board) for a week from
     11/20; no money there until that sample is reviewed.
   - Write with update_values to explicit A:H rows; never values.append on the Bets tab. Rows dropped after logging
     stay with Placed "Dropped", stake 0, and a note.

Top 3 tracking (12/13/26, Tim approved; "Top 3 tracking 12/13/26" below): STEP 1 and the STEP 2 rerun run
`python3 analysis/nba/top3_track.py plan --date <today>` right after build_nba_tab.py; when Tim sends the FanDuel first
basket board run `top3_track.py odds --date <today> "Name=+650" ...`.

FanDuel prices + market check (12/16/26, Unabated API; `analysis/odds/README.md`): STEP 1 and STEP 2 run
`python3 analysis/odds/log_prices.py --sport nba --date <today>` right after top3_track.py plan, dd_model.py picks and the
props_track adds. It fills fd_odds / book_price / fd_price, writes `analysis/odds/out/market_check.csv` and puts tagged
FanDuel bet links in out/play_list_<date>.md. Tracking only: it never changes a pick, rank, fair or the play list.
Halftime (tip + 75 min, games with Tim's open bets, 12/17): `python3 analysis/odds/live_parlay.py --games "AWAY@HOME" --with-check`
(live check plus halftime live parlays; `analysis/odds/README.md`). Next morning: `live_parlay.py grade --date <yesterday>`.

Grading (nightly): add the date to `COMMITS` in `analysis/reports/source_scorecard.py` (commit of the final
fb_candidates for that slate), run `python3 analysis/reports/top3_coverage.py <date>` and report top-3 coverage:
whether the game's first scorer was our #1, #2 or #3, the running hit rate by rank and the $1-straight P&L by rank
once odds are logged in `out/top3_odds.csv` (date,player,odds). `source_scorecard.py` prints the same by date.
Then run the HOT/COLD METER (Tim, 11/22; tracking only, never changes a pick, rank, fair or the play list):
`python3 analysis/nba/hotcold.py <date>` and send `out/charts/hotcold_<date>.png` with the grade. See "Hot/cold meter" below.
Backfilled 11/4 to 11/13: top 3 held the first scorer in 28 of 70 games (40%); #1 10 of 69, #2 9 of 70, #3 9 of 70.
11/13: 5 of 9 in the top 3, 1 of 9 at #1. 11/14: 2 of 5 (both #2); 11/4 to 11/14: 30 of 75 (40%).
11/15: 6 of 9 (#1 2, #2 1, #3 3); play-list games 3 of 4 (tip-70% games 3 of 3: Doncic #1, Garland #2, Wembanyama #1; exception ATL@MIL missed, Kuzma). 11/4 to 11/15: 36 of 84 (43%); $1 P&L on priced ranks #1 +3.70 (5), #2 +11.90 (7), #3 +11.00 (5).

## Layout (one tab, top to bottom)

- Row 1 title (frozen), legend, and **B3 = 26-27 game weight** (input, default 3). All Blend
  columns are one ARRAYFORMULA each (in the first data row) that reads B3.
- Slate shortlist: up to 8 first basket picks (max 2 per game) with an estimated chance and the
  fair (break-even) price, 4 team-first-basket picks, and up to 6 points / threes overs.
- Slate tip-off table: each game's main jumpers and their tip-win %, the chance the away team
  wins the tip and scores first, and notable Out / Doubtful players.
- First basket: the probable five for all 30 teams (FB, team first FG, first shot as a starter,
  26-27 and 25-26, blends, preseason line, first points including free throws).
- Tip-off by team: main jumper now, his tip record both seasons, the team's tip %, how often the
  team scores first, and how often it scores first after winning the tip.
- Points and threes: share of starts over 9.5 / 14.5 / 19.5 / 24.5 points and 1+ to 4+ threes.
- Next NBA games for 7 days with the jumper matchup.

## How numbers are computed

- First basket (FB) = first made field goal of the game. CORRECTION (Tim, 11/4): FanDuel
  credited Giannis's free throw over Bam's layup in MIA@LAC, so FanDuel settles on the first
  POINTS, free throws included. Grade Tim's FanDuel first basket bets on "First pts incl FT".
  Since 11/5 the model's target is first points incl FT (see "Model change 11/5/26").
- Team 1st = the player made his team's first field goal. 1st shot = he took the team's first
  field-goal attempt. All three count only games he started.
- Opening tip = the first jump ball in the 1st quarter; the winner is the team that gains
  possession.
- Blend = (W x 26-27 count + 25-26 count) / (W x 26-27 starts + 25-26 starts), W in B3.
  Preseason is shown but left out of the blend (starters rest, lineups are experiments).
- Estimated FB chance (model v2, 10/21/26) = P(team scores first) x the player's share of his team's
  first FG. P(team scores first) comes from the two main jumpers' tip rates (log5, each shrunk toward 50%
  with 6 pseudo tips) and the 2025-26 league rate that the tip winner scores first (64%).
  Since 12/13: the log5 tip % is calibrated toward 50% before anything is priced from it (`tip_cal`, b 0.5; section
  "Tip calibration 12/13/26"). Since 10/30: the jumper split and top-end shrink below ("Model changes 10/30/26"). Since 11/2: the first-3-FGA share
  (half the share, "Model change 11/2/26").
- Share, step by step (code: `V2` and `v2_shares` in build_nba_tab.py):
  1. Accuracy blend: 0.5 x first-FG share + 0.5 x first-shot share x (his FG% / league FG% 47%).
     Both shares are shrunk toward 1 in 5 with 10 pseudo starts; FG% is shrunk toward league with 150
     pseudo attempts. Since 10/23: a player with fewer than 10 starts in the data (both seasons, any team)
     gets up to 10 more pseudo starts (20 at 0 starts, fading to 10 at 10 starts), and his 26-27 games count
     1x at 0 starts for his current team, ramping to the full B3 weight at 5 (`cur_weight`, `ramp_n`,
     `k_new`, `settle_n` in V2). A player who takes the first shot a lot but misses often is discounted.
  2. Opponent defense: x (opponent's rate of allowing the first FG to his position G/F/C, 2025-26 plus
     2026-27 x weight, shrunk toward the league rate with 120 pseudo games) / league rate, kept within
     0.85 to 1.15. These rates match the public @nbafirstbasket "allowed by position" table closely
     (r = 0.93 for 22 teams checked 10/21/26).
  3. Injury ripple: the probable five's shares are rescaled to sum to 99% (starters scored 99.7% of team
     first FGs in 2025-26). When a regular who often took the first shot is Out, his share goes to the
     rest in proportion to their shares; the pick text names him ("X out (28% share spread to the rest)")
     when his share was 25%+ over 20+ starts.
- Main jumper: this season's opening tips for the team, newest first (weights 3, 2, 1.5, then 1; regular
  season counts double), plus 0.05 per tip last season for any team, so traded bigs carry over but the
  current role wins. The main jumper is always put in the probable five.
- Backtest (`python3 analysis/nba/backtest_fb.py`): walk-forward on 936 games (12/1/25 to 4/12/26 plus
  10/20/26), each predicted from earlier games only, with actual starters and jumpers. Log loss of the
  first-FG scorer among the 10 starters: v1 2.293, v2 2.283 (uniform is 2.303); Brier 0.898 vs 0.896; top
  pick hit 13.9% vs 14.0%. Accuracy was the biggest gain; defense was neutral (kept modest at k=120); the
  ripple alone was neutral to slightly better. First basket is mostly noise, so treat the edge as small.
  `out/fb_candidates.json` lists every starter with v2 and old-model (v1) chances side by side.
- 10/23 fix backtest (`python3 analysis/nba/backtest_fb.py --team`, applies W like the build): 2025-26 (933
  games) log loss 2.2828 old vs 2.2826 new, top pick 14.0% both; 2026-27 (16 games through 10/22) 2.2902 vs
  2.2861, top pick 1 of 16 both. Top pick changed in 27 of 948 games (3 right each way). Too small to call a
  real gain; it stops one-start players from taking the pick. Counting only starts with the current team for
  the extra shrink was worse (2.2830, top pick 13.7%): it discards traded regulars' real history (Herro).
- Not added: home/away (the tip winner scores first 65.3% at home vs 63.0% away, within noise of 2.7
  points, and home is already inside the tip rates) and pace (who scores first is settled in the first one
  or two trips; a team-accuracy factor on P(team scores first) was tested and did not help).
- Probable starters are an estimate (recent regular-season starts once the season begins,
  otherwise preseason starts plus last season's starter share). Players listed Out or Doubtful are left out.

## First basket method (added 10/29/26)

How the first points are scored, for "first basket method" markets and player + method props
("Ty Jerome first basket: 3-pointer"). Code: `fb_method.py` (imported by the build). Cache:
`data/methods_<season>.json`, one ESPN summary parse per game (first points method, first FG method,
each team's first points / first FG method and scorer, every player's made FGs by type).

- Methods from the ESPN play type: **rim** = dunk, layup, tip-in, putback, finger roll, alley-oop;
  **j2** = every other 2 (jump shots, floaters, hooks, fadeaways); **3**; **ft** (first points only).
  Book rules vary (some group hooks or floaters with layups); check the market's rules.
- League base rates, 2025-26 (1,235 games): first points rim 35.9%, j2 28.1%, 3 27.0%, FT 9.0%.
  First basket (FG only) rim 39.5%, j2 29.9%, 3 30.6%. 2026-27 so far (68 games): first points rim 30.9%,
  j2 29.4%, 3 29.4%, FT 10.3%; first basket rim 36.8%, j2 29.4%, 3 33.8%.
- By position, share of team first FGs (both seasons): G rim 30 / j2 30 / 3 40; F 41 / 28 / 30;
  C 52 / 30 / 18 (%). ESPN lists some centers as F (Sabonis, Gafford, Diabate).
- Game market: P(method) = P(away scores first) x away split + P(home first) x home split. A team's split
  = league rate x (team offense rate / league) x (opponent's allowed rate / league), each team rate
  shrunk toward the league with `K_TEAM` = 80 pseudo games, renormalized. Team first points and team
  first FG (both teams per game) are the sample, 26-27 games x B3 weight.
- Player prop: P(first basket) (model v2) x P(method | he scores first). P(method | first) = his own team-first
  FG methods (weighted counts) shrunk with `K_PLAYER` = 40 toward a prior = position first-FG mix x
  (his made-FG mix / position made-FG mix), his made mix shrunk toward the position with `K_MIX` = 10 makes.
- Check (`python3 analysis/nba/fb_method.py --base`): fit on 2025-26 games before 2/1/26, scored on the
  rest plus 2026-27 (1,146 team first FGs). Player method log loss: league 1.094, position 1.078, mix prior
  0.948, model 0.947. His overall shot mix is the real signal; his first-FG history adds almost nothing
  (samples are 5 to 25 first FGs), so it is weighted lightly. Team game split: first points 1.324 league vs
  1.315 model, first FG 1.094 vs 1.086. Small gain; game-level method is mostly the league rate.
- Output: the tab gets "First basket method: game level" (each slate game: P away first, first points
  split incl FT, first FG split, fair odds) and "First basket method: player props" (top 24 candidates:
  P(FB), the method split if he scores first, P and fair odds for FB dunk/layup, FB 2pt jumper, FB 3PT,
  and the weighted samples). `out/shortlist.md` has a "First basket method" section with the game
  splits and the 8 best player + method combos (max 3 per game).
- Minimum price: we log fair plus a 10% cushion (fair probability / 1.1) as "take X or better". These are
  long shots stacked on a noisy market; 0.20 to 0.50 stakes.
- first_events log: columns `first_basket_method` and `first_points_method` since 10/29 (backfilled for
  every NBA row from the cache with `python3 analysis/first_events.py --backfill-methods`).

## Method of First Basket longshots: PLAYER + METHOD only (Tim's correction 11/18/26)

FanDuel's "Method of First Basket" market is player + method only. Each option is one player and one method, e.g.
"Bam Adebayo - Dunk +3500", "Bam Adebayo - Free Throw +3000", "Bam Adebayo - Layup +2700", "Bam Adebayo - Other
+1200", "Bam Adebayo - Three Point Field Goal +2000", "Brayden Burries - Dunk +20000". There is no game-level bet
("DET@NO Free throw" or "DET@NO Dunk" cannot be placed). **Method longshots must always be player + method.**
The 11/17 and morning 11/18 game-level picks were the wrong shape; only "Carter first basket by dunk" fit.

- Methods (`fd_method.py`, cache `data/fdmethod_<season>.json`, ESPN play type): Free Throw; Three Point Field
  Goal; Dunk = any type with "dunk" (alley-oop, putback, tip dunks); Layup = "layup" or "finger roll" (driving,
  cutting, reverse, alley-oop, putback layups); **Other = every other made 2**: pullup, step-back, fadeaway,
  turnaround and plain jump shots, floaters, hooks, bank shots and tip shots ("Tip Shot" is about 8% of Other makes).
- League first points (both seasons): Dunk 10.5%, Layup 23%, Other 30%, 3PT 27%, FT 9%.
- `method_longshots.py`: P(player + method) = P(he scores the first points) (chain model p_v2) x P(method | he
  scores first). P(method | first) = his made dunk / layup / other / 3 / FT-trip mix (26-27 x3) shrunk toward
  his position's mix with K_MIX = 20 events, scaled by league first-points rate / league event rate per method
  (FT trips and dunks are rarer on the first trip), then his own game-first-points methods shrunk in with
  K_FIRST = 40. Check (`--check`, fit 2025-26, scored on 210 2026-27 first points given the scorer): log loss
  league 1.500, position 1.500, player model 1.405.
- Picks: 4 most likely combos in the play-list games, max 2 per game and 1 per player, $0.50 / $0.20 / $0.20 /
  $0.10. Fair = 1/p, take-at = fair decimal x1.2. With FanDuel prices in hand, rank by edge (price vs take-at).
- Chart: `python3 analysis/nba/out/charts/method_chart.py <date>` -> `out/charts/method_<date>.png`.
- Run: `python3 analysis/nba/fd_method.py` (update caches), then
  `python3 analysis/nba/method_longshots.py <date> --games "AWAY@HOME,..." --json out/method_longshots_<date>.json`.

## Model changes 10/30/26 (Tim approved, from `analysis/reports/2026-10-30-picks-vs-startool.md`)

Backtest: `python3 analysis/nba/backtest_fb.py --jumper` (walk-forward, current model V2 + ramp, actual starters and
jumpers, priced pregame through our tip chance; log loss renormalized over the 10 starters, uniform 2.303).

1. **Jumper split** (`JB`, `jumper_split` in build_nba_tab.py). The tip jumper's share of his team's first FG is
   x1.2 when his team wins the tip and x0.95 when it loses; the other four are rescaled so the team total holds.
   P(FB) = P(win tip) x 64% x boosted share + P(lose tip) x 36% x cut share.
2. **Top-end shrink** (`TOP`, `shrink_top`). Each game's 10 final chances are raised to the power 0.8 and rescaled to
   the same total. It pulls 15%+ chances in and lifts the under-8% names (they ran hot and cold). 0.8 is the 2025-26
   optimum (0.75 to 0.8 is flat); the report's guess was 0.9, which also helps but less.

| Model | 25-26 log loss (933) | 25-26 top pick hits | 26-27 log loss (71) | 26-27 top pick hits | Jumper FB expected / actual (25-26; 26-27) |
|---|---|---|---|---|---|
| Before (10/23 model) | 2.2826 | 131 | 2.2912 | 9 | 201.0 / 224; 16.0 / 20 |
| + jumper 1.2 / 0.95 | 2.2808 | 136 | 2.2875 | 10 | 223.1 / 224; 17.8 / 20 |
| + temp 0.9 | 2.2789 | 136 | 2.2838 | 10 | 219.0 / 224; 17.4 / 20 |
| **+ temp 0.8 (used)** | **2.2778** | 136 | **2.2813** | 10 | 215.0 / 224; 17.0 / 20 |

Calibration, 25-26, 15%+ chances: before 466 at 16.6% predicted vs 15.0% hit; after 280 at 16.5% vs 14.3%; 17%+ before
18.5% vs 15.0%. Under 8%: 6.6% vs 7.7% before, 6.9% vs 7.4% after. Brier 0.8958 to 0.8947. The 26-27 numbers through 10/29
are 71 games (the report's 68 plus 10/29). Gains are small; first basket is still mostly noise. Pick text marks the jumper
("tip jumper x1.2 if his team wins the tip"). `out/fb_candidates.json` keeps the pre-fix chance (`p_before_10_30_fix`).

3. **No StarTool blend.** Tim rejected it 10/30 (the gain could be zero). StarTool stays side by side only.
   Save each card's star/bomb in `out/startool/star_bomb.txt` (`date|AWAY @ HOME|star,star|bomb,bomb`, names as printed)
   and rerun the build: the shortlist's "StarTool check" section flags each game "agree (StarTool star)", "agree (StarTool
   bomb)" or "differs" when our top first basket pick is (or is not) one of its stars or bombs. Code: `agree_flag` in
   `analysis/parlays.py`. The NHL build does the same with our top anytime goal pick per game.
4. **Parlays** (`analysis/parlays.py`, a combined "## Parlays" section written into this shortlist and the NHL one, and the
   UCL one on matchdays). Legs only from categories that beat their price season to date: NBA 3+ threes, NHL 3+ SOG,
   NFL receptions, soccer 1+ shot on target. Never NBA points overs (singles only, at a higher alt line), never first
   basket, first goal or anytime goal. Each build writes `out/parlay_legs.json`; NFL receptions have no build, so write
   `analysis/nfl/out/parlay_legs.json` by hand (same format: date, sport "NFL", legs with player, team, game "AWAY @ HOME",
   market "4+ receptions", p) and run `python3 analysis/parlays.py <date>`. Rules: 2 or 3 legs, leg chance 55% to 88%,
   different games first (a same-game combo is marked correlated; its fair price is the plain product, so it is
   optimistic), each leg in at most two parlays. Fair = product of the leg chances. Minimum FanDuel price = fair chance /
   1.1 (10% cushion). Stake $0.10 to $0.20.
5. **-300 rule in the build** (Tim 10/29). Points and threes picks over 75% (fair shorter than -300) now say "take over X
   instead" with the next line's rate and fair price. Points picks say "singles only, never in a parlay".

## Model change 11/2/26: first-3-FGA share (Tim approved the test)

Idea from the @nbafirstbasket sheet's "# of 1st 3 shot attempts": how many of his team's first 3 field-goal attempts a
starter takes per start (early shot volume). Code: `first3.py` (cache `data/first3_<season>.json`, game id -> each team's
first 3 FGA shooters, FTs excluded; checked: the first entry matches the cached first shot in all 2,654 team-games) and
`w3` in `V2` / `v2_shares`. Step 1 of the share is now: 0.5 x (old accuracy blend) + 0.5 x first-3 share, where first-3
share = (his first-3 FGA / 3 + k / 5) / (starts + k), the same shrink toward 1 in 5 with the same pseudo starts (10, more
for new starters) and the same 26-27 weight ramp. Defense, ripple, jumper split and top-end shrink (0.8) are unchanged.

Backtest `python3 analysis/nba/backtest_fb.py --first3` (walk-forward, current model, log loss over the 10 starters):

| w3 | 25-26 log loss (933) | Brier | top pick hits | 26-27 log loss (92) | Brier | top pick hits |
|---|---|---|---|---|---|---|
| 0 (before) | 2.2778 | 0.8947 | 136 | 2.2894 | 0.8958 | 13 |
| 0.15 | 2.2760 | 0.8944 | 134 | 2.2840 | 0.8948 | 13 |
| 0.25 | 2.2750 | 0.8942 | 133 | 2.2808 | 0.8943 | 13 |
| 0.35 | 2.2742 | 0.8940 | 136 | 2.2779 | 0.8937 | 14 |
| **0.5 (used)** | **2.2734** | 0.8938 | **140** | **2.2741** | 0.8930 | 13 |
| 0.65 | 2.2730 | 0.8937 | 137 | 2.2709 | 0.8924 | 13 |
| 1.0 | 2.2739 | 0.8939 | 137 | 2.2653 | 0.8914 | 13 |

The gain kept growing past the planned 0.35, so 0.5 was picked on 2025-26 (0.5 to 0.65 is flat in log loss; 0.5 has the
best top pick). Multiplying the first-3 share by FG% lowers 25-26 log loss a bit more (0.5: 2.2727) but costs top-pick hits
(135; 127 at 0.8), so it is off. Paired per game, w3 = 0.5 vs before: 25-26 log loss down 0.0045 (SE 0.0023), 26-27 down
0.0152 (SE 0.0084), about 1.9 SE each. A bigger gain than the 10/30 changes, still small: first basket is mostly noise.
Retuning the top-end shrink with it in was flat (0.9 helps 25-26 by 0.0005, hurts 26-27), so 0.8 stays.
Top pick changed in 157 of 933 25-26 games. Pick text now shows "first 3 FGA x.xx per start".

## Model change 11/5/26: first points target + shot type (Tim approved the backtest)

Why: 11/2 and 11/4 our top picks went 1/15 and 3/14 (about the 14% we predict), but none took the game's first FGA on
11/2, and 7 of 14 first baskets on 11/4 were 3s, often by role players. FanDuel settles on first POINTS incl FT (11/4).

Data: `opening.py` caches one ESPN summary per game in `data/opening_<season>.json`: each team's first points scorer
(FT included), its shooting events up to its first score, and every player's attempts and makes by rim / j2 / 3 plus FT
trips (the build fetches new games itself). First points differ from the first made FG in 8% of 25-26 games (102 of 1,235).

Backtest `python3 analysis/nba/backtest_fix.py` (walk-forward, no lookahead, actual starters and jumpers, jumper split
and shrink 0.8 as built; target = first points incl FT; log loss over the 10 starters; SE = paired per game vs current):

| Model | LL 25-26 (933) | LL 26-27 (107) | Brier 25 / 26 | Top pick hit 25 / 26 | Top pick took team 1st FGA 25 / 26 |
|---|---|---|---|---|---|
| Current (11/2) | 2.2705 | 2.2486 | .8931 / .8886 | 140 (15.0%) / 14 (13.1%) | 286 / 26 |
| Fix 1: fit on first points | 2.2692 | 2.2447 | .8928 / .8876 | 140 / 16 | 285 / 28 |
| Fix 2: recent opening share (best: last 20 starts, k 10, w 0.25) | 2.2727 | 2.2457 | .8935 / .8881 | 140 / 16 | 281 / 26 |
| Fix 3: shot type w 0.7 | 2.2686 | 2.2317 | .8927 / .8856 | 133 / 17 | 266 / 26 |
| **Fix 1 + 3 (used)** | **2.2679** (SE .0022) | **2.2294** (SE .0056) | .8925 / .8850 | 133 (14.3%) / 17 (15.9%) | 272 / 25 |
| All three (fix 2 w 0.1) | 2.2706 | 2.2291 | .8929 / .8849 | 138 / 18 | 268 / 25 |

- Fix 1: share counts his team's first POINTS (`tp1`), tip-winner-scores-first rate on first points (66% vs 64%). Better on both.
- Fix 2: his share of his team's first FGA over his last N starts with this team (shrunk toward his season first-shot
  share), x FG% / league. Worse on 25-26 at every setting (N 10/15/20, w 0.1 to 0.7, added or replacing the season
  first-shot term); helps 26-27 a little. Not adopted: the season first-shot and first-3 shares already hold the signal and
  a 15 to 20 start window is mostly noise.
- Fix 3: event share x scoring chance. Early FGA share (half first shot, half first 3 FGA) x [his FGA mix rim / j2 / 3
  (shrunk to his position, 30 attempts) x his make rates (shrunk to league 63% / 45% / 36%, 40 attempts) + FT trips per
  FGA (shrunk, 100 FGA) x trips scored (91% league, 20 trips)], normalized per team, 70% of the share. Better on both at
  every weight (25-26 flat from 0.55 to 1.0; 0.7 picked). The FT term helps (no-FT version 2.2696 / 2.2378).
- Calibration by decile, 25-26 (pred / hit), current: 6.7/6.8 ... 12.0/12.5, top 14.1/16.2; new: 6.3/6.6 ... 12.3/12.1,
  top 14.8/15.4. The top decile was underpriced and is now close.
- Trade-off: top-pick hits drop on 25-26 (140 to 133) and rise on 26-27 (14 to 17); the top pick takes the team's first FGA
  slightly less often (it leans to efficient finishers and FT drawers, less to volume first shooters).
- Value sim (assumption, no Tim odds): FanDuel's view = the plain season model (team first FG share x tip chance) with a
  30% overround on the starters (FanDuel first basket boards sum to about 125 to 140%). Bet only when the price beats our
  fair by 20%+: current 2.1 bets/night (25-26) and 3.4 (26-27); new 2.8 and 3.9. Fewer than 3 or 4 a night either way.

Code: `FP` and the `fit_fp` / `w_shot3` branch of `v2_shares` in build_nba_tab.py; default `--fb-model fp`, and
`--fb-model fg` rebuilds with the 11/2 model. backtest_fix.py runs the adopted variants through the build's `v2_shares`
(checked: same numbers as its own copy). Gains are small; first basket is still mostly noise.

## Model change 11/5/26 (chain): first-possession chain + two-slot picks (Tim's idea, adopted)

Tim: "Who takes the first shot is important only if they are hitting more than missing, and if they are missing then
the second pick should be next in line." Example: Giannis took MIA's first shot 1 of 8 starts but scored MIA's first
points 4 of 8 (2 FT trips, putbacks after misses).

Model (`chain_model.py`, default `--fb-model chain`; `--fb-model fp` = the 11/5 morning model, `fg` = 11/2): the opening is
played possession by possession until someone scores (exact Markov chain, no simulation).
- Tip: jumper vs jumper tip chance decides who has the ball first. The tip winner's jumper gets x1.2 on his first-shot
  share in that first possession (`jq`).
- Each possession (or reset after an offensive rebound): turnover with the team's TO rate per possession end (offense x
  opponent, shrunk; league 12.3%). Else one starter ends it: first possession by his first-FGA share, later ones by his
  first-3-FGA share, both shrunk hard to his usage (FGA + FT trips per minute) with 50 pseudo starts (`k_sh1`, `k_f3`).
- His event: FT trip with his trip share (trips / (trips + FGA), and-ones excluded; league 10%), scores with his trip
  rate (94%); or an FGA that scores with his shot-type make rate (rim / j2 / 3 mix x make rates, as the 11/5 term).
- Miss: offensive rebound with the team's rate vs the opponent (league 31% after a missed FG, team rebounds included).
  Rebounder split by OREB per minute (shrunk to position). He takes a putback with his putback rate (league 53% of
  OREBs, scores 60%), else a reset possession. Otherwise the other team's possession.
- No top-end shrink (the chain is calibrated without it; temp 0.8 and 0.9 were worse once `k_sh1` was 50).

Data: `chain_data.py` caches one ESPN summary per game in `data/chain_<season>.json`: per player OREB, DREB, turnovers,
putback tries and makes, FT trips without and-ones, FGA; per team missed FG, OREB after a miss, turnovers; the opening
event sequence up to the first points. The build fetches new games itself.

Backtest `python3 analysis/nba/backtest_chain.py` (walk-forward, no lookahead, actual starters and jumpers, same games
and same "current" numbers as backtest_fix.py; target = first points incl FT; log loss over the 10 starters; SE paired
per game vs current). `--grid` runs the tuning grid; tuned on 25-26 only.

| Model | LL 25-26 (933) | LL 26-27 (121) | Brier 25 / 26 | Top pick hits 25 / 26 |
|---|---|---|---|---|
| Current (11/5 first points + shot type) | 2.2679 | 2.2417 | .8925 / .8867 | 133 / 18 |
| Chain, first-shot share k 8 | 2.2660 | 2.2378 | .8919 / .8860 | 146 / 19 |
| **Chain, k 50 (used)** | **2.2552** (SE .0046) | **2.2204** (SE .0111) | .8897 / .8819 | 139 / 21 |
| Blend 50/50 current + chain (k 8) | 2.2638 | 2.2364 | .8915 / .8856 | 142 / 19 |

- Better on both seasons (-0.013 and -0.021, about 2.8 and 1.9 SE). The big gain came from shrinking the first-shot share
  toward usage: who took the first shot in past games is mostly noise; who shoots, makes, draws fouls and rebounds is not.
- Calibration by decile, 25-26 (pred / hit): current 6.3/6.6 ... 12.3/12.1, top 14.8/15.4; chain 5.6/5.9, 6.9/6.8, 7.8/7.9,
  8.5/8.8, 9.2/9.8, 10.0/7.8, 10.8/11.0, 11.8/11.8, 13.1/14.1, top 16.3/16.1. Wider spread, still on the line.
- Flat (within 0.0005): usage shrink k_u 50 to 400, OREB k 50 to 500, putback k 5 to 60, make-rate k 15 to 100, trip k 300.

Two-slot pick rule (adopted for Tim's reports). Per team: **1st-shot pick** = most likely to score on the team's first
shot event (takes it x makes it, or draws FTs and scores); **2nd-chance pick** = the other starter most likely to score
the team's first points after a miss or turnover (team first points chance minus the first-event part). Pair coverage =
the team's first points scorer is one of its two picks (2 teams per game); game = the game's first points scorer is one
of the 4 picks.

| Rule | Team pair 25-26 (1,866) | Team pair 26-27 (242) | Game 4 picks 25-26 | Game 4 picks 26-27 |
|---|---|---|---|---|
| Current model top 2 | 47.9% | 43.4% | 49.2% | 51.2% |
| Chain top 2 | 47.7% | 48.8% | 50.1% | 57.0% |
| **Two-slot (used)** | **48.2%** | **48.3%** | 49.9% | 57.0% |

Slot 1 alone hit 26.2% / 20.2% of team first points, slot 2 alone 22.0% / 28.1%. Two-slot beats our old top 2 on both
seasons; it ties the chain's own top 2 (pick either; the two-slot pair says why each name is there). Small gains: first
basket is still mostly noise.

Report format (Tim's reports, confirmed-lineup reruns): per game the projected tip winner and tip %, then per team (tip
favorite first) "1st-shot pick" and "2nd-chance pick" with each one's chance to score the GAME's first points and fair
price. The shortlist writes this in "First basket two-slot picks (chain model)". Bet only past fair.

## Test 11/11/26: blend past team-first-points share into the chain (Tim, 11/8). Not adopted

Idea (the @NBAFirstBasket "1st Bsk" column, computed from our game data): blend each starter's past share of his
TEAM's first points (FT count, FanDuel rule) into the chain's first-possession shooter share, to cut players who take
the first shot often but rarely score first (Kuminga). `chain_model.py` `w_tp` (0 = off, the default): q1 = (1 - w) q1 +
w share, share = (team first points + k/5) / (starts + k), normalized over the five. `tp_q2` also blends the later
possessions. Backtest `python3 analysis/nba/backtest_tpshare.py` (same walk-forward games as backtest_chain.py, 933 +
160; out of sample: pick w and k on 2025-26, read 2026-27; deltas vs the default chain, paired SE in brackets).

| Variant | Game LL 25-26 | Team LL 25-26 | Game LL 26-27 | Team LL 26-27 | Top 2 25-26 / 26-27 |
|---|---|---|---|---|---|
| Chain (default, w 0) | 2.2552 | 1.5851 | 2.2259 | 1.5876 | 48.2% / 50.5% |
| w 0.15, k 20 | +.0005 (.0008) | +.0000 (.0004) | +.0006 (.0022) | -.0013 (.0011) | 48.1% / 50.2% |
| w 0.3, k 20 | +.0017 (.0016) | +.0003 (.0008) | +.0020 (.0043) | -.0023 (.0023) | 48.1% / 48.9% |
| w 0.5, k 20 | +.0040 (.0026) | +.0011 (.0013) | +.0050 (.0072) | -.0029 (.0037) | 48.9% / 48.6% |
| w 0.7, k 20 | +.0074 (.0037) | +.0024 (.0018) | +.0093 (.0100) | -.0028 (.0052) | 48.2% / 48.3% |
| w 0.5, k 40 | +.0038 (.0025) | +.0008 (.0012) | +.0037 (.0065) | -.0034 (.0034) | 47.9% / 49.8% |
| w 0.3, k 20, later possessions too | +.0029 (.0021) | +.0017 (.0014) | +.0041 (.0057) | -.0014 (.0043) | 48.6% / 49.5% |

k 10 and k 40 track k 20. Team LL = log loss of each team's own first points scorer over its five (team_first, other
team ignored); top 2 = team first points scorer in the team's two highest team-first chances (random 40%).

- 2025-26 (fit season): every weight is worse on both log losses, so the chosen weight is 0.
- 2026-27: team LL a little better (-.001 to -.004, under 1 SE), game LL worse; top 2 no better. Fails the adoption
  rule (better on both, or better on team without hurting game). Default stays w 0.
- Why: past team-first share is noisy (a starter has 5 to 20 tries a season) and the chain already carries what drives
  it (usage, make rate, FT trips, rebounds). Kuminga's team-first chance moves only from 23% to 20% at w 0.3.
- Sanity check vs `analysis/reports/2026-11-08-model-consistency-by-team.csv` (112 team-games, live top 2 hit 42%):
  the backtest chain on the same team-games with actual starters hits 46% (52), w 0.3 hits 49% (55). Three hits, noise.
  Part of the live 42% is projected lineups that changed. Recheck when 2026-27 has 400+ games.

## Test 11/15/26: current-season make rates for the cold opening (Tim, 11/14). Not adopted

Why: first shots go in 37.7% this season (183 games) vs 48.6% last season; our live #1 pick hit 10 of 73 since 11/4.
Opening FGA (each team's FGA until its first points, `opening.py` ev) make 42.7% this season vs 45.6% full game;
last season 47.6% vs 46.9%. So the opening is cold relative to the full game this season only.
Backtest `python3 analysis/nba/backtest_cold.py` (walk-forward via backtest_chain.run, actual starters and jumpers,
2026-27 games: tune 10/20-10/31 = 88, test 11/1-11/14 = 100). Knobs in `backtest_chain.cold_league` / `mk_counts`;
`chain_model.player_params` takes an optional `L['mkx']` make-rate scale (off unless set).
- (a) kfg_w: league make rate (player shrink target) = last season + N x this season (N 3, 10, 1000).
- (a') open_a: scale every make rate by (league first-3-FGA make rate / full-game rate) ** a, weight w on this season
  (a 0.5 / 1.0 / 1.5, w 3 / 10 / 1000).
- (b) mk_w: player make rates count this season's games 6x or 10x (3x now).

| Test (11/1-11/14, 100 games) | LL | #1 pred / hit | #2 pred / hit | #3 pred / hit | Top 3 |
|---|---|---|---|---|---|
| Chain (live) | 2.2916 | 16.6% / 13.0% | 13.5% / 16.0% | 11.5% / 12.0% | 41.0% |
| kfg_w 1000 (best on tune) | 2.2915 | 16.7% / 13.0% | 13.5% / 16.0% | 11.5% / 12.0% | 41.0% |
| open a1.5 w1000 | 2.2895 | 16.5% / 13.0% | 13.4% / 16.0% | 11.4% / 11.0% | 40.0% |
| mk_w 10 | 2.2907 | 16.8% / 12.0% | 13.5% / 17.0% | 11.5% / 14.0% | 43.0% |

Paired LL deltas on test (SE): kfg_w 1000 -.0000 (.0002), mk_w 10 -.0009 (.0021), open a1.5 w1000 -.0021 (.0014; it was
+.0008 worse on tune). Largest move of any player's chance: 0.1 to 2 points. Tune (88 games): #1 pred 16.7%, hit 18.2%.
- Result: no variant beats the chain by more than noise out of sample, and none moves #1 calibration (16.6% to 16.8%)
  or the #1 vs #3 gap (about 5 points). Live model unchanged.
- Why: a colder make rate for everyone lengthens the opening but barely changes who scores first; the chain's ranking
  comes from shot shares and FT trips. With actual starters the backtest #1 hit 15.4% on 188 games vs 16.7% predicted
  (about 1 SE). The live 14% vs about 20% gap is mostly the live #1 being priced higher than the backtest's (projected
  fives, late scratches) plus noise, not stale make rates. Recheck at 400+ games.

## Test 12/10/26: team-specific tip conversion (Tim approved). Not adopted

Idea: replace the flat league rate that the tip winner scores first (64-66%) with each team's own record, from our game
data only: P(team scores first | it won the tip) and P(opponent scores first | team lost the tip), shrunk toward the league
rate with k pseudo games, 2026-27 games x3 plus 2025-26 (the model's season weighting), combined additive in logit (log5):
logit c = logit lg + a x (offense term + opponent's allowed term). Applied to the live chain two ways: "repl" replaces the
team first-points total, "adj" shifts the chain's own team total in logit by (team-specific minus flat). Player split
inside each team unchanged. Walk-forward, time-ordered (only earlier games feed the rates), actual starters and jumpers,
same games as backtest_chain.py. Script: `python3 analysis/nba/backtest_teamconv.py`. dLL = paired change vs the live
chain (SE); team LL = log loss of which team scores first; jumper = his first points expected / actual.

| Variant (chain) | LL 25-26 (933) | dLL (SE) | LL 26-27 (341) | dLL (SE) | Top pick 25 / 26 | Team LL 25 / 26 | Jumper 25-26; 26-27 |
|---|---|---|---|---|---|---|---|
| **Live chain (kept)** | **2.2552** | | **2.2498** | | 139 / 52 | .6836 / .6762 | 228.0 / 237; 86.4 / 73 |
| repl k 10 | 2.2647 | +.0094 (.0051) | 2.2565 | +.0067 (.0089) | 138 / 52 | .6930 / .6829 | 228.2; 86.0 |
| repl k 20 | 2.2610 | +.0058 (.0039) | 2.2540 | +.0042 (.0076) | 145 / 52 | .6894 / .6804 | 228.1; 86.0 |
| repl k 40 | 2.2586 | +.0034 (.0027) | 2.2517 | +.0019 (.0060) | 145 / 52 | .6870 / .6780 | 227.9; 86.0 |
| adj k 20 | 2.2600 | +.0047 (.0041) | 2.2545 | +.0047 (.0086) | 144 / 53 | .6884 / .6809 | 228.4; 86.3 |
| adj k 40 | 2.2572 | +.0020 (.0028) | 2.2515 | +.0017 (.0068) | 144 / 53 | .6856 / .6779 | 228.3; 86.3 |
| adj k 20, half weight (a 0.5) | 2.2557 | +.0005 (.0020) | 2.2494 | -.0004 (.0043) | 142 / 52 | .6841 / .6757 | 228.2; 86.4 |
| repl flat league rate | 2.2576 | +.0024 (.0012) | 2.2529 | +.0031 (.0027) | 137 / 55 | .6860 / .6792 | 227.6; 86.2 |

- Every full-weight version is worse on both seasons, and worse the less it is shrunk (k 10 worst, k 40 least bad). Half
  weight or k 80 lands on the live chain within noise. Team-first log loss also gets worse, and calibration by favorite
  bucket gets worse at the top (chain repl k 20, 25-26: teams priced 65-70% scored first 60%, 70%+ priced 71% hit 50%).
- Why: in 2025-26 the spread of team tip conversion rates (observed variance .0077) is smaller than coin-flip noise alone
  (.0124 for 1,230 games); 2026-27 is also at noise level (.0228 vs .0225). There is no real team-level conversion skill to
  find, and the chain already prices team efficiency (make rates, FT trips, turnovers, offensive rebounds).
- The flat league rate replacing the chain's own team totals is also worse (+.0024 / +.0031), so the chain's team term helps.
- The same team rates on the 11/5 first points model (flat league rate) were within noise (k 80: -.0007 / -.0041, SE .0019
  / .0053), and that model stays behind the chain anyway.
- "FGA to first FG" (team possession efficiency) not tested separately: the chain already uses each team's make rates,
  turnovers and offensive rebounds, and the team-level target above shows no signal. Do not retest this idea before
  2026-27 has a full season of games.

## Test 12/11/26: guards vs bigs (Tim: "does the model lean too heavy on bigs?"). No change

Live check first (out/top3_log.csv): our rank-1 pick is a C 47% of the time, rank-1 hit rate is about 13% for C, F and G
alike, actual first scorers are G 45% / F 39% / C 16% (ESPN lists some centers as F).
Backtest `python3 analysis/nba/backtest_guards.py` (walk-forward chain probabilities via backtest_chain.run, no lookahead,
actual starters and jumpers; 2025-26 from 12/1 = 933 games, 2026-27 to date = 354; bench first scorers kept as losses).
$1 a bet. ROI at fair = paid at the model's own fair price (1/p). dROI / dHit = paired per game vs rank 1 (SE).

| Rule (both seasons, 1,287 games) | Bets | Hit | Model said | dHit vs rank 1 | ROI at fair | dROI vs rank 1 | Sim book ROI |
|---|---|---|---|---|---|---|---|
| (a) Rank 1 (C 581 / F 403 / G 303) | 1,287 | 15.1% | 16.2% | | -7.4% (6.2) | | -15.8% |
| (b) Top G in the game | 1,287 | 13.8% | 12.8% | -1.3 (1.3) | +9.5% (7.8) | +16.8 (9.8) | -6.6% |
| (c) Top G per team (2 a game) | 2,571 | 11.7% | 11.0% | -3.4 (1.2) | +6.8% (5.6) | +14.2 (8.7) | -10.3% |
| (d) Top non-C | 1,287 | 14.4% | 14.8% | -0.7 (1.0) | -2.8% (6.8) | +4.5 (7.0) | -14.7% |
| (e) Top non-C, non-jumper | 1,287 | 13.7% | 14.0% | -1.4 (1.2) | -1.5% (7.0) | +5.8 (8.1) | -14.8% |

By season (hit / ROI at fair): rank 1 14.9% / -7.0% (25-26), 15.5% / -8.3% (26-27); top G 13.7% / +9.0%, 13.8% / +10.7%;
top G per team 11.6% / +4.9%, 11.9% / +11.9%; top non-C 14.8% / +1.3%, 13.3% / -13.7%.

Calibration by position, all starters (model expected / actual first scorers): C 254 / 254, F 483 / 470, G 550 / 563
(both seasons; 2026-27 alone C 70 / 57, z -1.6; F 135 / 142; G 150 / 155).

- Verdict: the model does not overrate bigs as a group. Centers are priced right in total (254 / 254); they top the list
  because the jumper concentrates his team's chance in one player, while guards split theirs 2-3 ways. Rank 1 still hits
  the most (15.1%), more than the top guard (13.8%).
- Top guard beats its own price a little (13.8% vs 12.8%) and rank 1 falls a little short (15.1% vs 16.2%). The ROI gap
  (+16.8 points) is 1.7 SE: not significant. 2026-27 centers run slightly under the model (z -1.6): watch, not a change.
- Real FanDuel prices: only 17 prices (11/14-11/15, out/top3_odds.csv); 5-8 bets per rule, far too few. None met take-at
  (fair x1.2), so take-at ROI has no bets. Sim book (past first-FG share pricing, 30% overround) loses on every rule; top
  G loses least (-6.6% vs -15.8%), which hints books price guards on their tip-less first-FG rate, not proof.
- Action: no model or pick change. When a guard and a big are close, the guard at a price past take-at is fine.
  Recheck with real board prices (log FanDuel prices for the top G each night) after 300+ more games.

## Test 12/16/26: guard switch (Tim approved: "test the guard switch"). Not adopted

Idea (fb_consistency_2026-12-16.md): on a 60%+ calibrated tip team, play the team's TOP GUARD (highest model chance
among its G starters, ESPN box position) instead of our #1 (usually the center). Script `python3 analysis/nba/guard_switch_bt.py`
(writes out/guard_switch_bt.json). Play-list games = 12/13 rule (cal tip 60%+ AND #1 16%+). Live = last committed
fb_candidates.json per slate, rescaled to the calibrated tip (tip_calib_bt method); WF = walk-forward chain with the tip
calibrated inside the chain (b 0.5), actual starters. 2025-26 WF is the holdout (the guard lean was found on 2026-27 data).
Paper ROI = paid at take-at (fair x1.2); (SE) in points.

| Rule | Live 11/4-12/13: n, hit, exp, ROI | WF 2025-26 HOLDOUT | WF 2026-27 | Live Dec / WF Dec |
|---|---|---|---|---|
| (a) #1 (current) | 52, 19.2%, 21.1%, +10% (32) | 118, 22.9%, 18.8%, +42% (24) | 84, 23.8%, 20.3%, +45% | 1/9, 3/16 |
| (b) guard instead | 52, 13.5%, 13.1%, +30% (49) | 118, 13.6%, 12.4%, +33% (32) | 84, 13.1%, 12.8%, +28% | 0/9, 1/16 |
| (c) guard + #1 | 95, 15.8%, 16.5%, +20% (31) | 212, 17.9%, 15.4%, +36% (21) | 150, 18.7%, 16.0%, +41% | 1/16, 4/29 |
| (d) guard if #1 is C, else #1 | 52, 13.5%, 17.6%, -11% (35) | 118, 21.2%, 16.5%, +55% (30) | 84, 17.9%, 17.0%, +26% | 0/9, 2/16 |
| (d2) guard only when #1 is C | 23, 4.3%, 11.2%, -38% | 36, 13.9%, 11.2%, +57% (68) | 34, 8.8%, 10.6%, +10% | 0/3, 1/6 |
| (b2) guard, every 60%+ tip game | 86, 19.8%, 12.5%, +96% (44) | 287, 13.2%, 12.0%, +29% (20) | 134, 14.9%, 12.4%, +49% | 3/16, 4/22 |

- Real FanDuel prices: only 2 to 5 bets per rule (top3_odds, guard_track, Tim's slips). Unreadable.
- Verdict: neither (b) nor (d) beats (a). (b) wins only in the live sample, where the pattern was found (selection bias),
  and loses in both walk-forward samples; (d) wins only the holdout (+13 points, half an SE) and loses the other two.
  Every gap is under 1 SE. The guard is priced about right (hit near expected everywhere); the #1 keeps the most hits.
  December: guards 0 of 9 live. No live test, no play-list change. guard_track.csv (top guard, tracking only) continues;
  revisit with real FanDuel guard prices after about 100 graded guard_track rows with fd_price.

## Tests 12/26/26: back-to-back term and 60-65% vs 65%+ tip band (Tim approved). Report only (`fb-tests-2026-12-26.md`)

Script `python3 analysis/nba/fb_tests.py`. B2B term (B2B team vs rested opponent, -2/-4/-6 pts, tip conversion x0.85-0.95,
tip -4, walk-forward fit): helps 2023-24 and 2024-25, hurts 2025-26, flat 2026-27 on team-first log loss. No variant
improves every season: NOT ADOPTED; recheck after 2026-27. Tip band: 65%+ favorites score first 58-71% every season (model
says 56-59%: under-priced); 60-65% near a coin flip. The #1 pick hits about the same in both bands; the tip team's top 2
hit 42-44% in 65%+ walk-forward games (expected 30-33%), 33% live. No play-list change.

## Model test 12/30/26 (first-shot miss). NOT ADOPTED, no flag added

Tim: "test a 1st shot missed % with first baskets ... test it all to see if results improve". Background in
`first_shot_miss_test_2026-12-30.md` (first shot misses 56%; after a miss the shooter scores first 11%, the other team
63%). Script `python3 analysis/nba/backtest_firstshot.py` (wraps backtest_chain.run: same walk-forward games, actual
starters and jumpers, every player stat from games BEFORE the date; baseline = default chain on the calibrated tip).
Fit 2025-26 (933 games), out of sample 2026-27 10/20-12/28 (481). LL = game first points log loss (FT count), d = paired
delta vs the chain (SE). Play list = calibrated tip 60%+ and #1 16%+ (hit / model expected). ROI = flat $1 on the #1 pick
at the real FanDuel price (top3_log odds + odds feed, 2026-27 only, 77 priced #1s; take-at bets were 12-20, too few).

| Variant | d LL 25-26 | d LL 26-27 | #1 hit 25-26 / 26-27 | Play list 26-27 | ROI #1 26-27 |
|---|---|---|---|---|---|
| Chain (baseline) | 2.2561 | 2.2641 | 15.0% / 15.6% | 21/95 22.1% (exp 20.5%) | +14% |
| 1a make rate shrunk to his OPENING make rate, k 150 | +.0000 (.0003) | +.0005 (.0004) | 15.2% / 16.0% | 20/95 | +22% |
| 1a same, k 20 | +.0008 (.0014) | +.0037 (.0021) | 16.2% / 17.5% | 20/94 | +18% |
| 1b scale by his FIRST-SHOT make rate, k 40 | +.0004 (.0012) | +.0026 (.0021) | 15.0% / 17.0% | 20/94 | +6% |
| 1b same, k 5 | +.0086 (.0049) | +.0181 (.0069) | 14.8% / 16.4% | 18/98 | +13% |
| 1c shot mix shrunk to his opening mix, k 20 | -.0002 (.0006) | -.0000 (.0009) | 15.0% / 15.0% | 21/93 | +4% |
| 2 OREB rate x0.85 | +.0001 (.0003) | -.0003 (.0004) | 15.4% / 14.8% | 21/93 | +0% |
| 2 all make rates x0.9 | +.0005 (.0004) | +.0006 (.0006) | 15.1% / 15.8% | 21/95 | +2% |
| 3 fade (4+ first shots, shrunk make < 36%) x0.9 | +.0006 (.0011) | +.0001 (.0015) | 15.8% / 16.6% | 20/97 | +25% |
| 3 fade x0.8 | +.0026 (.0024) | +.0015 (.0032) | 16.0% / 17.3% | 23/105 | +25% |
| 3 fade 3-point first shooters x0.8 | +.0018 (.0018) | +.0034 (.0025) | 15.2% / 15.8% | 21/99 | +22% |
| Combined 1a k150 + 1c k20 | -.0002 (.0007) | +.0004 (.0011) | 15.5% / 15.4% | 20/94 | +13% |
| Combined + fade x0.9 | +.0006 (.0015) | +.0007 (.0020) | 15.6% / 16.2% | 22/99 | +15% |

SE of a #1 hit rate is about 1.2 pts (25-26) and 1.7 pts (26-27); play list about 4 pts; ROI on 77 bets about +-45 pts.
- No variant beats the chain on log loss in either season by more than noise; the stronger the first-shot term, the
  worse it gets (1b k5 is 2.6 SE worse out of sample). A player's first-shot history is 5 to 30 shots: mostly noise. The
  chain already carries shot mix, make rates and FT trips from full games.
- The #1 hit gains (fade x0.8 17.3% vs 15.6%) are 8 games of 481, under 1 SE, and come with a worse log loss.
- Fade list: a first run looked good (-.008) but it read the whole season's first shots (lookahead). Fixed to a
  walk-forward snapshot: it is flat to worse. 1,895 flagged starter-games.
- Idea 2 (after a miss): model says the other team scores first 55.4% / 55.0% after the tip team's first shot misses;
  actual 56.4% (404 games) / 60.7% (219, SE 3.3). Shooter still scores first: model 9.2% / 9.3%, actual 10.1% / 12.8%.
  Fine in 25-26; 26-27 leans the other team's way (1.7 SE). Bigger: with the ACTUAL tip winner the chain says the tip team
  scores first 68.6% / 68.7%, actual 65.7% (933) / 62.2% (481, 2.9 SE). Make rates x0.8 brings it to 65.7% but costs log
  loss (+.0016); the gap is about who scores, not when. Same signal as the 12/10 and 12/26 tip tests: the tip team's
  conversion is over-stated this season. No change now; recheck the tip-team conversion at 800 games (about mid-February).
- Team first basket (team chain share shrunk 0.1 to 1/5, as live) is calibrated: 2026-27 quintiles pred / hit 13.8/14.4,
  17.3/17.2, 19.8/20.9, 22.4/23.1, 26.7/24.4 (959 each); top quintile 2.3 pts high (about 1.4 SE).
- Side note: the backtest's raw tip (pseudo 3 of 6) scored a little better than the same tip calibrated (-.0017, 0.6 SE);
  that raw formula is not the live one, so this says nothing against the 12/13 calibration.
- Recommendation: keep the default chain. Keep first-shot miss % as a card fact only (Klay 0/8), not a model input. The
  `fs_*` knobs live in backtest_firstshot.py only; `chain_model.py` is unchanged.

## Model test 12/30/26 (tip-team overrate). NOT ADOPTED, no flag added

Tim approved a fix test for the chain over-rating the tip winner (with the ACTUAL tip winner: model 68.6% / 68.7% scores
first, actual 65.7% of 933 in 2025-26, 62.2% of 481 in 2026-27). Script `python3 analysis/nba/backtest_tipconv.py` (same
walk-forward games as backtest_firstshot.py, tune 2025-26, check 2026-27; all fixes post-hoc, chain_model.py unchanged).

Where the excess comes from (tip winner's first possession, model vs actual from the chain_data opening sequence):

| Step | 2025-26 model / actual (n) | 2026-27 model / actual (n) |
|---|---|---|
| Tip winner has the first event | 100% / 99.8% (933) | 100% / 99.8% (481) |
| First possession a turnover | 12.3% / 13.1% (931) | 12.6% / 14.2% (480) |
| First event an FT trip | 10.7% / 4.4% (809) | 11.0% / 7.0% (412) |
| First FGA goes in | 47.6% / 47.7% (773) | 47.8% / 42.8% (383) |
| Offensive rebound after that miss | 31.6% / 25.7% (404) | 32.3% / 24.7% (219) |

The tip-to-possession mapping is fine. The excess comes from FT trips (the model uses full-game trip rates; there is no
bonus at the opening) and offensive rebounds (about 6 points high both seasons, 2.7 SE each), plus this season's cold
first shots (5 points, 2 SE; the 11/15 test). Turnovers are 1-2 points low.

| Fix (deltas vs chain, paired SE) | Tip team 1st 25-26 / 26-27 | d LL 25-26 | d LL 26-27 | #1 hit 26-27 | Play list 26-27 hit / games |
|---|---|---|---|---|---|
| Chain (baseline) | 68.6 / 68.7 (actual 65.7 / 62.2) | 2.2561 | 2.2641 | 15.6% | 21/95 (22.1%, exp 20.5%) |
| Tip winner gets first possession 90% | 64.9 / 65.0 | +.0008 (.0005) | +.0011 (.0007) | 15.2% | 19/91 |
| Shrink tip-team conversion 0.7 toward 50% | 63.0 / 63.1 | +.0020 (.0008) | +.0020 (.0013) | 15.0% | 19/87 |
| First possession make rates x0.8 | 66.3 / 66.3 | +.0008 (.0005) | +.0000 (.0009) | 15.8% | 20/89 |
| Opening FT trips x0.5 + OREB x0.8 | 66.9 / 67.0 | +.0003 (.0005) | -.0005 (.0007) | 15.6% | 19/91 |
| Same + tip slope b 0.75 (backtest tip) | 66.9 / 67.0 | -.0009 (.0008) | -.0021 (.0012) | 15.6% | 23/103 |
| Tip slope b 1.0 only (backtest tip) | 68.6 / 68.7 | -.0009 (.0019) | -.0017 (.0028) | 16.0% | 24/119 |

Team first basket LL moved under .0005 in every fix (under 1.5 SE). ROI on the 77 priced #1 picks was +12% to +14% for
every fix, against +14% for the chain (noise, +-45 pts).
- Every fix that pulls the tip team down makes first basket log loss WORSE on both seasons. The reason: with the
  calibrated tip, the chain's team-scores-first calls are too flat, not too sharp. Favored side, top quartile: model 56.7%
  / 58.0%, actual 63.7% / 66.1%. Over-rating the conversion and under-rating the tip edge cancel, so lowering one alone hurts.
- The opening FT and OREB fix is the principled one. It moves the components toward the real rates with no cost, but it
  gains nothing (-.0005, under 1 SE). The only gains come from a sharper tip slope, and those are on the backtest's own tip
  formula (pseudo 3 of 6). That formula is not the live jump_rate, so they do not argue for undoing the 12/13
  calibration. The 12/13 fit on live tips stands.
- Play list: "tip 60%+ calibrated" is P(win the tip) only (`tip_cal`, b 0.5); P(scores first) is a separate number
  (pfirst). The fixes leave the tip % alone but move #1 chances, so the games that qualify change (87 to 103 vs 95).
- Recommendation: keep the default. Recheck at about 800 2026-27 games (mid-February) with the opening FT x0.5 + OREB
  x0.8 fix and a joint refit of the live tip slope (both together, not one alone).

## Model test 12/30/26 (role-aware injury ripple). NOT ADOPTED, no flag added

Tim: "Do we factor in how out players affect game play, pace, and our top 2?" Today a missing regular's shooter share goes
to the other four starters in proportion to their own shares (the chain sees only tonight's five); the replacement is
rated on his own history. Test (`python3 analysis/nba/backtest_rolerip.py`, full table in `role_ripple_test_2026-12-30.md`):
does a specific teammate's share rise more than proportional? Same walk-forward games; tune 2025-26 (933), check 2026-27
(490). Regular = 20+ starts in the team's last 60, still on the roster, started 70%+ of his last 10 games played. A
regular was missing in 778 / 405 games; a 25%+ usage starter in 430 / 162.
- Ideas: 1a pair on/off first 3 FGA, 1b pair on/off usage (both shrunk to proportional, kap pseudo games), 2a same
  position gets part w of the vacated share, 2b the replacement starter, 2c the highest-usage remaining guard when a guard
  sits, 3 vacated share spread by usage instead of shooter share.
- 2025-26 (fit): every variant worse, monotone in strength (1b kap10 +.0054, 2.6 SE; 2a w0.5 star out +.025, 3 SE). CV
  picks the weakest setting = the current rule. 2026-27: 1b usage kap10 -.0018 (0.7 SE) and 2c ball handler w0.25 -.0022
  (0.7 SE, #1 18.0% vs 15.5%) lean better but lost on 2025-26. Noise. 3 usage: within .0007 everywhere.
- Examples of bumps the usage on/off would make: DEN Peyton Watson with Jokic out about 19% -> 27%; PHX Jalen Green with
  Booker out 33% -> 41%; MIL Ousmane Dieng with Giannis out 21% -> 30%. Real usage jumps, no first basket gain.
- Keep the proportional ripple. Recheck 1b kap30 and 2c w0.25 at about 800 2026-27 games (mid-February).

## Tip calibration 12/13/26 (Tim approved). ADOPTED

Problem (12/13 grading): teams we made 70%+ tip favorites won the tip 53 of 85 (62%) 11/4-12/12 while we priced them
near 80%; our #1 first basket picks hit 30 of 235 (13%) vs 17% expected. #2, #3 and method longshots were calibrated.

Fix: `tip_cal` in build_nba_tab.py. logit(calibrated) = b x logit(raw jumper-vs-jumper log5 tip %), b = 0.5 (same as
sqrt odds). Raw 60% -> 55%, 70% -> 60%, 80% -> 67%, 90% -> 75%. Applied where the tip is computed (slate games and the
7-day "Next NBA games" list), so the chain's first points chances, team first %, fair, take-at, fb_candidates.json,
shortlist.md, method_longshots.py (reads p_v2) and parlays all use it. fb_candidates.json carries `p_tip_team`
(calibrated) and `p_tip_team_raw`; make_fb_chart.py and make_combo_chart.py take the tip from there over the AWAYTIP
argument (stderr "tip check" when they differ). shortlist.md Tip-off lines end with "raw tip X%" so tip_calib.py keeps
refitting on the raw number. `--tip-b 1` rebuilds with the old raw tip.

Fit (`python3 analysis/nba/tip_calib.py`): live = the tip % we published (last committed shortlist.md per slate, git
history) vs the real tip winner, 237 games 11/4-12/12; walk-forward = actual jumpers, same rate formula, no lookahead,
2,820 games 2024-25 to 2026-27. Log loss of the tip (coin flip .6931):

| Check | Raw | Calibrated |
|---|---|---|
| Live, leave-one-date-out (b refit without each date: 0.41-0.50) | .6971 | .6740 |
| Live, fit before 11/29 (b 0.50), test 11/29-12/12 (68 games) | .7241 | .6833 |
| Walk-forward, leave-one-season-out (b about 0.68) | .6540 | .6481 |

Best b: live 0.45, live with the right jumpers only 0.48 (so not only jumper errors), walk-forward 2026-27 0.57, all
seasons 0.68. b 0.5 is the out-of-sample live fit; live log loss is flat from 0.45 to 0.55. Our published jumper pair
was wrong in 44 of 237 games (19%), which adds to the overconfidence the walk-forward does not see.

Last 2 weeks (11/29-12/12), favorite side, model % vs won the tip:

| Bucket | Before: games, model, won | After (b fit on games before 11/29 only): games, model, won |
|---|---|---|
| 50-55 | 12, 52%, 50% | 26, 52%, 50% |
| 55-60 | 14, 57%, 50% | 20, 58%, 55% |
| 60-65 | 10, 61%, 60% | 8, 63%, 50% |
| 65-70 | 10, 68%, 50% | 7, 67%, 71% |
| 70-75 | 6, 72%, 33% | 2, 72%, 100% |
| 75-80 | 5, 78%, 80% | 4, 76%, 75% |
| 80+ | 11, 87%, 73% | 1, 80%, 0% |

Since 11/4 raw: 70-75 priced 72% won 45% (31 games), 75-80 77% / 62% (16), 80+ 87% / 76% (38). Walk-forward raw 80+
priced 86% won 79% (446 games); calibrated 80+ priced 84% won 83%.

What it does NOT fix: the tip moves a player's first points chance only through his team's (about 0.31 per point of
tip), so #1 picks drop about half a point on average (max 2.5). Live #1 expected 16.8% -> 16.2% vs 12.8% hit: most of
the #1 gap is not the tip (selection on the highest of noisy estimates, projected fives, variance). Walk-forward first
scorer log loss is flat to slightly worse with the calibration (25-26 2.2552 -> 2.2561, 26-27 2.2584 -> 2.2613, actual
jumpers), so the gain is in the tip % and the play-list filter, not in player ranking.

Play-list re-test (`python3 analysis/nba/tip_calib_bt.py`; live = published top 3 picks rescaled to the calibrated
tip through the team first %; walk-forward = exact chain at the calibrated tip, actual fives). #1 pick per game.
Paper ROI = every bet paid at take-at (fair x1.2), so it assumes FanDuel offered take-at; real prices are often shorter.

| Rule (#1 pick) | Live 11/4-12/12: bets, hit, expected, ROI | WF 2025-26 | WF 2026-27 |
|---|---|---|---|
| All games (before, published %) | 235, 12.8%, 16.8%, -12% | | |
| All games (after) | 237, 13.5%, 16.2%, -3% | 933, 15.0%, 15.4%, +16% | 363, 14.9%, 16.0%, +9% |
| Old rule raw tip 70%+ (before) | 84, 13.1%, 19.7%, -27% | | |
| Same games, calibrated % | 84, 13.1%, 18.4%, -23% | | |
| Calibrated tip 60%+ (same games as raw 70) | 85, 15.3%, 18.4%, -4% | 268, 20.1%, 16.4%, +44% | 121, 18.2%, 18.1%, +19% |
| Chance 16%+ only | 90, 18.9%, 19.8%, +15% | 298, 17.1%, 17.9%, +12% | 146, 20.5%, 19.0%, +31% |
| **NEW: tip 60%+ AND chance 16%+** | **50, 20.0%, 21.2%, +14%** | **114, 23.7%, 18.9%, +47%** | **77, 23.4%, 20.2%, +44%** |
| Tip 55%+ AND chance 16%+ | 69, 18.8%, 20.3%, +12% | 200, 19.0%, 18.2%, +21% | 117, 23.9%, 19.5%, +52% |

Last 2 weeks: play-list #1 (raw 70%+) 2 of 22 (9%) vs 19.9% published, 18.6% calibrated.
#2-#3 picks are unchanged in effect: 61 of 467 (13.1%) vs 12.4% published, 12.2% calibrated.

New play-list rule (12/13, Tim approved): calibrated tip favorite 60%+ AND the game's #1 pick at 16%+ chance; straight
only at take-at or longer. About 1.3 straights a night (50 in 38 slates). The only rule that held in all three samples;
neighbors (15%, 17%, tip 55%) give the same picture, so it is not a knife-edge fit. Samples are small (50 live bets: one
SE on the hit rate is about 6 points). Recheck at 100 live bets.

## Top 3 tracking 12/13/26 (Tim approved). Tracking only

Goal: keep testing and tuning the first basket model on every #1/#2/#3 pick, with the real FanDuel price.
`out/top3_log.csv` (one row per game and rank) now has, after the old date, game, rank, player, p, result, odds, pnl_1:
tip_raw and tip_cal (the player's team's raw and calibrated tip-win %), team, p_raw (his chance on the uncalibrated
tip; the build writes it as `p_v2_tipraw` in fb_candidates.json), rule_pass (Y/N: the game's calibrated tip favorite
60%+ AND its #1 pick 16%+, unrounded), fd_odds (FanDuel first basket price at plan time from Tim's board; blank
otherwise), first_scorer (first points incl FT) and tip_winner. Script: `analysis/nba/top3_track.py`.

- STEP 1 and STEP 2: `python3 analysis/nba/top3_track.py plan --date <today>` after the build. Replaces that date's
  ungraded rows (fd_odds kept for the same player, graded games never touched) and prints each game's rule result:
  the "Rule pass" games are the play-list games.
- Tim's FanDuel board: `python3 analysis/nba/top3_track.py odds --date <today> "Victor Wembanyama=+350" ...` (or
  `--csv file` with player,odds). Fills fd_odds; pnl_1 ($1 straight) uses fd_odds once graded.
- Next morning: `analysis/reports/top3_coverage.py` (after the COMMITS entry) grades result and fills first_scorer and
  tip_winner, keeping the plan-time columns (`top3_track.merge`).
- Report (weekly, or any time): `python3 analysis/nba/top3_track.py report [--since 2026-12-13]`: hit vs expected and
  ROI at fd_odds, by rank and by rule_pass. RECHECK THE 12/13 RULE AT 100 LIVE RULE BETS (rule_pass Y, #1, since 12/13).
- Backfill 12/13 (`top3_track.py backfill`): tip_raw / tip_cal / rule_pass for 11/4 to 12/12 from the shortlist git
  history (tip_calib.live_rows, b 0.5, calibrated chances as in tip_calib_bt.py); p_raw = p there (the published chance
  used the raw tip); first_scorer / tip_winner from first_events/log.csv (games json fallback), 0 disagreements with
  result; fd_odds blank (the 17 old prices stay in `odds`). 3 rows have no tip data.
- Backfill read (11/4 to 12/12, expected = published p, which ran hot before 12/13): rank #1 30 of 235 (12.8%) vs 16.8%
  expected; #2 31 of 234 (13.2%) vs 13.1%; #3 30 of 234 (12.8%) vs 11.7%. rule_pass Y: #1 10 of 50 (20.0%, the
  tip_calib_bt.py back-test), all ranks 24 of 151 (15.9%); rule_pass N #1 20 of 185 (10.8%).
- Readers checked: hotcold.py now skips ungraded rows; tip_calib_bt.py reads only graded pre-12/13 rows.

## Combo test 12/24/26: Main vs Tip 60%+ vs Lower-tip (Tim: "the tip favored combo as a test, keep main for now")

From the tip calibration check (`tip-calibration-check-2026-12-24.md`): 55-60% tip favorites ran near coin flips since
12/13, and the 12/23 tip-favored combos took legs from them. Tim kept the MAIN combo build as the default, unchanged, and
added a test in two separate lists that never mix legs.
- Main: `make_combo_chart.py` as before (top 2 of each game's tip-favored team, 60%+ games first, then best leg; every
  player covered). Chart `combos_fb_<date>.png`. Checked on 12/23: identical combos to the published ones.
- Tip 60%+ test: legs only from games whose calibrated tip favorite is 60%+ (rounded, as on the cards). Lower-tip test:
  legs only from tip favorites under 60%. Top 2 of the favored team, one leg per game, 2/3/4-leg, up to 4 per size,
  each player at most twice per size, first pass forces a new game per combo for variety. Chart `combos_fbtest_<date>.png`
  (green = Tip 60%+, orange = Lower-tip). `combos_<date>.json` rows carry group main / tip60 / lowtip.
- `combo_links.py links <date>`: FanDuel price per leg (Unabated feed), ONE Gambly parlay link per combo (tagged), FD
  product vs take-at (TAKE / SHORT), `out/combo_links_<date>.json`, rows in `out/combo_test_log.csv` (date, group, size,
  legs, games, teams, leg_p, leg_tip, combined_p, fair, take, fd_legs, fd_product, vs_take, link, status, stake, placed,
  result, leg_results, pnl_paper, pnl_real). `placed`, `grade` (first points incl FT, void legs drop out) and `report`.
- Backfill 12/23: main = 13 combos (11 placed, -$1.10; 2 Holiday combos had no FD line). The 12 ad hoc tip-favored
  combos: tip60 1, lowtip 1, mixed 10 (history only; Tim's 3 placed TAKE combos are all mixed, -$0.30). All 25 lost.
  The 12/23 main combos were in effect all Tip 60%+ legs (SA, ORL, POR, LAC).
- Read at about 30 nights: hit vs expected and paper ROI at the FD product by group. Expect 0 hits most nights (combined
  chances 0.02-5%); the comparison needs the full sample.

## Team first basket model switch 12/24/26 (Tim approved). ADOPTED (`team-fb-recheck-2026-12-24.md`)

Logged team FB % (team_share = his game first chance / his team's chance to score first) conditions on the team scoring
first and runs hot: 501 graded, 22.0% vs 25.7%; live since 12/16 18.4% vs 25.6%, worst when the team lost the tip /
scored second. Not lineups (9 non-starters, bench first scorer 0.1-0.2%). `backtest_teamfb.py`: the chain's own
team_first(), shrunk 0.1 to 1/5, beats it out of sample (2026-27 LL -0.0080, SE 0.0025; #1 priced 26.1% hit 24.8% vs
current 28.0% / 22.5%); top 2 hit unchanged (48%). Tim approved 12/24 ("Team FB: switch to the team chain %"):
`build_nba_tab.py` now sets team_share (top 2, %, fair, shortlist, team_chart.py) from the team chain shrink 0.1 (also
written as team_share_tf); the old number is `team_share_old` (log "old=" in props_track inputs for a few weeks);
`--team-fb old` rebuilds the old way. 12/23 test: 4 of 30 teams get a different top 2 (NY Brunson 28% now ahead of Towns
27%; old Towns 31, Brunson 29); SA Wembanyama 40 -> 34, MIA Adebayo 39 -> 33, HOU Sengun 31 -> 28. Recheck at 150 live rows.

## Diagnostic 11/19/26 (Tim: "What's missing?")

Full write-up: `analysis/nba/reports/diagnostic-2026-11-19.md`. Scripts: `analysis/nba/reports/diagnostic.py` (live
published picks), `diagnostic_bt.py` (walk-forward, actual fives, out-of-sample fix tests), `jumper_test.py`.
- The model is calibrated: live top 3 hit about what it predicted; with actual fives it is calibrated by bucket and rank.
- The slump is mostly variance plus lineups: projected fives wrong in 1 of 3 team-games, jumpers wrong 12%.
- No tested model change beat the chain out of sample (tip shrink, tip-winner edge, flatten/sharpen, recency weight 1/6/10,
  first-shot share k 20/100, jumper boost 1.0/1.4, team-first share). Recency weight 6 or 10 is worse.
- The tip 70%+ filter works (top 3 57% vs 38% in 2026-27, actual fives). The model-accuracy exception does not: a team's
  past top-2 hit rate does not predict its next game (51% at 55%+, 51% under 45%).
- Tim's prices matched our fair within 3% on average; first basket at book prices is about break-even by our own numbers.

## Hot/cold meter (Tim approved 11/22/26; tracking only)

`analysis/nba/hotcold.py <date>` runs after each night's grade (after `top3_coverage.py` and the COMMITS entry). Same rule
as StarTool: it never changes a pick, rank, fair price or the play list. It says whether a run is more than luck.
- Model level: hits vs expected (sum of our model chances) for top 3, rank 1/2/3, the play list (top 3 in play-list games;
  `PLAY_GAMES` in the script through 11/21, later dates parsed from the "Play list (tip 70%+):" line (since 12/13 "Play list (tip 60%+ calibrated):"; any "tip N%+" header parses), games "off the play
  list" dropped), team first basket top 2 (team_share in the committed fb_candidates), method longshots (picks in
  `out/method_longshots_<date>.json`, graded on `data/fdmethod_<season>.json`). Windows: last 7 days and since 11/4.
- Player level: every starter, 2026-27 season. The published fb_candidates only hold our projected fives, so per-starter
  chances are rebuilt walk-forward with `backtest_chain.run` (actual fives and jumpers, no lookahead; `KEEP_BENCH`
  keeps games whose first scorer came off the bench). Also team first-shot attempts vs the model's first-shot share.
- Tag: two-sided Poisson-binomial p-value. real = p < 0.05 and 20+ starts; watch = p < 0.10 (or p < 0.05 under 20
  starts); luck otherwise. With about 275 starters, about 14 show p < 0.05 by chance.
- Outputs: `out/charts/hotcold_<date>.png`, `out/hotcold_<date>.json`, `out/hotcold_players.csv`. About 20 seconds.
- First run through 11/21: top 3 53 vs 52.0; rank 1 16 vs 21.0, rank 2 17 vs 16.5, rank 3 20 vs 14.5; play list 10 vs 10.9;
  team FB top 2 116 vs 126.1; method 1 vs 1.1. No player "real"; watch: Mara, Traore, Markkanen, P. George, Fox (all hot).

## Double-double model (built 12/6/26, Tim: "lock in on the double double picks")
- `dd_data.py` caches ESPN box scores (pts / reb / ast / min, team pace inputs, spread) to `data/box_<season>.json`.
- `dd_model.py picks --date D --log`: top 2 DD per game from a correlated simulation (shared minutes, correlated game
  multipliers), lineup / injury / pace / opponent / blowout aware, calibrated with his same-role DD rate. Writes
  `out/dd_picks_<D>.csv` and the date's rows in `out/dd_log.csv`. `grade --date D --final` fills results.
- Backtest and betting rules: `dd_backtest.md` (2026-27 out of sample Brier 0.167 vs 0.174 season rate; well calibrated).
- Bet rule: bigs, confirmed starters, model 35%+, spread under 10, take-at (fair x1.2) or longer; max 2 a night, $0.25.

## Sources

- ESPN `site.api.espn.com/apis/site/v2/sports/basketball/nba`: scoreboard, summary
  (boxscore starters and play-by-play), teams, rosters, injuries. Works from the container.
- `cdn.nba.com` (403) and `stats.nba.com` (times out) are blocked here and not used.

## Lessons log

- 10/20/26 (opening night): the value first-basket picks hit (Collins +1000, Vassell +800); the book
  favorites (Wembanyama, Embiid) missed; Queta was projected but did not start. Prefer confirmed
  starters priced well past the fair line over short favorites. Tim bets $0.20 to $1 and likes longer shots.
- 10/21/26: model v2 (accuracy, defense by position, injury ripple). Jumper choice now follows this
  season's tips (Hayes for UTAH, Edey for MEM, Kessler for LAL) instead of last season's team counts.
  Game cache gained FG made/attempted per player and first-shot make (`v` 2); old caches are refetched.
- 10/21/26 results: first basket 1-10 (Ty Jerome +560 fair hit); props 4-1 (Curry 3+ threes missed with 2).
  First FGs went mostly to non-picks (Jalen Johnson, Jaquez, Randle, Missi, Clingan): role starters again.
- Fixed 10/21: the schedule cache now refetches any day with games not yet final, so finished games
  (like opening night) load into the 26-27 numbers on the next run.

- 10/22 lesson (applied from 10/23): a questionable big who is confirmed starting keeps his full first-basket
  share. Do not discount him for the tag; recheck lineups about 30 min before tip and rerun if he is in.
- 11/5 team-change rule (Tim asked: score Giannis on Miami only): tested in `backtest_teamchange.py` (starts with other teams count `prior` x, optional ramp). Every setting made 26-27 log loss worse (base 2.2417; prior 0.5 2.2447, 0.25 2.2473, 0.25 ramp 10 2.2438) and 25-26 was flat (2.2679 vs 2.2678 best). Not adopted. Giannis with MIA: 4 of 8 MIA first points (2 FT, rim, jumper), 3 of 8 game first points, 1 of 8 MIA first FGA; the model has him at 19% of MIA's first points because he rarely takes the first shot. Watch it; revisit after 15+ MIA starts.
- 11/5 grading rule: FanDuel settles first basket on the first points, free throws included (Bam 11/4 graded L when Giannis hit a FT first). Grade Tim's FB bets on `first_points_any` in analysis/first_events/log.csv. A free throw came first in 13 of 121 logged games (11%), 10/20 to 11/4. Regrade flipped row 286 (Sabonis 10/23) to W.
- 10/22 CLE @ PHI: Jarrett Allen (day-to-day, knee) started, won the tip and scored the first basket on CLE's first shot. A day-to-day center who jumps should keep his full first-basket share once he is confirmed in the lineup; recheck starters about 30 min before tip and rerun if a questionable big is in.

- 10/23: Jaquez Jr. got 36% of MIL's first FG and the CHI@MIL pick off one 26-27 start (1/1) at weight 3,
  with 1 start in 25-26. Fix: 26-27 weight ramps 1x to B3 over his first 5 starts with his current team, and
  players with under 10 starts get extra shrink toward 1 in 5. Jaquez fell to 27% share (fair +643 from +462)
  but still edges Rollins (22%): CHI allows forwards more often (x1.06 vs x0.93 for guards) and Jaquez shoots
  51%. Picks that changed tonight: LAC@LAL Doncic over Kessler, POR@SAC Morant over Sabonis, TOR@WSH Leonard
  over Barrett.

- 10/23 CHI @ MIL: Jalen Smith (CHI's jumper) won the tip and scored the first basket on CHI's first shot, the second straight game a tip-winning center scored first (Allen 10/22). Turner, MIL's jumper, scored MIL's first basket. Check whether the model underrates centers who win the tip on the first possession.

- 10/23 full slate: first basket 1-12 for our picks (Barrett +800 hit, pre-fix pick; the post-fix picks Leonard, Doncic,
  Morant all missed). StarTool stars 1 of 24 (Tatum); bombs 3 (Barrett, Sengun, Reaves). Starting centers scored
  5 of the 12 first baskets: Jalen Smith CHI, Diabate CHA, Gafford DAL, Sengun HOU, Edey MEM (Smith, Gafford and
  Diabate are listed F by ESPN but play the 5). Only Edey and Smith were on a tip-winning team; Sengun and Gafford
  scored after the other side won the tip and missed. Our center picks (Adebayo, Kessler, Zubac, Wembanyama) all missed.
  Check the center share in the build against these 13 games (Allen 10/22 + 5 of 12 on 10/23) before the next slate.

- 10/24 center check (`python3 analysis/nba/center_check.py`, walk-forward, current model, 1,922 jumper-games 25-26 + 26-27):
  the jumper (almost always the starting center) is underrated when his team wins the tip. Won tip: model 14.1%, actual
  17.0% (163 of 961, about 2.5 standard errors); his share of his team's first FG when the team scores first is 26.5%
  actual vs 21.8% model. Lost tip: model 7.6%, actual 7.3% (fine). Before the tip (what we price): 10.9% model vs 12.1%
  actual. Other starters are slightly overrated after a tip win (12.3% vs 11.7%). 26-27 so far: jumpers 9 of 56 (16.1%)
  vs 10.8% model. Likely cause: the model treats share as independent of the tip, but a tip win gives the jumper the
  first possession's lob or post-up. Candidate fix (not applied): a jumper-specific share boost x about 1.2 when his
  team wins the tip (and x about 0.95 when it loses), fit in backtest_fb.py before switching. 10/24 picks flag the center
  option with that adjustment as "center check".

- 10/24: center pattern cooled. Only 1 of 8 first baskets was a starting center (Adebayo). Running total 7 of 22 (10/22-10/24). StarTool bombs hit 4 of 16 (Adebayo, Young, Fox, Lendeborg); stars 0 of 16. Hold the 1.2x jumper fix until it's backtested.

- 10/28: our first basket picks 2 of 7 graded (Adebayo, Murray; Doncic DNP, void). StarTool stars 3 of 24 (Siakam, Herro,
  Flagg); bombs 4 (Adebayo, C. Wilson, Murray, Fox). Starting centers scored 2 of 12 (Adebayo, Carter). 5 of 12 first baskets
  came on the game's first shot. Tim's round robin cashed one combo: Adebayo + Murray with the Doncic leg voided.
- 10/29: first basket method added (see section above). Logged 5 player + method picks for 10/29 (Bets rows 506-510).
- 10/29 rule (Tim): skip props priced shorter than about -300; offer the next line up (25+ points instead of 20+,
  3+ threes instead of 2+, 3+ SOG instead of 2+).
- 10/30 (Tim approved the 10/30 report): jumper split x1.2 / x0.95 and top-end shrink (power 0.8) applied; StarTool
  blend rejected (side by side plus an agree flag only); daily parlays only from 3+ threes, 3+ SOG, receptions and soccer
  SOT; NHL anytime goal x0.77 and only at +150 or longer. See "Model changes 10/30/26".

- 10/30 results: first basket 1-6 plus Sengun void (Adebayo +416 fair hit); points 2-1; threes 3-1 (Doncic 6, Curry 8,
  Miller 3; MPJ 2); method props 0-4. StarTool stars 2 of 20 (Porter Jr., LaMelo), bombs 1 (Adebayo). Tip jumpers scored
  1 of 10 first baskets (Adebayo); 6 of 10 first baskets came from the tip-winning team. Our tip favorites lost twice at
  90%+ (LAL 96% vs Green, DAL won with Gafford vs Capela, a jumper change). Tim had no first basket picks logged.
- 10/31 to 11/2: Jarvis offline Fri evening to Mon noon; no picks logged for 10/31 or 11/1, first events logged only.
- 11/2: daylight saving ended 11/1 (ET = UTC-5). The NBA build already uses America/New_York; the NHL build had a fixed UTC-4 and now uses zoneinfo too. 11/2 picks: Bets rows 544-574.
- 11/2: first-3-FGA share added (w3 = 0.5, see "Model change 11/2/26"). Rebuilt the 11/2 tab: first basket top 8 swaps
  Jokic and Jalen Green (logged rows 549 and 551) for Ty Jerome (fair +519) and LaMelo Ball (+551); game top picks changed
  in CHA@DET (Reed to Collins), CHI@PHI (Smith to Embiid), DAL@SAC (Sabonis to Hunter). Bets rows left as logged.
- 11/2 results: first basket 0-13 (Paul George void). 11/3 no games.
- 11/4: 14-game slate, tab rebuilt (107 26-27 games). Bets rows 642-657: 8 first basket, 5 threes, 3 points. Top FB picks are mostly
  tip-favorite centers and stars (Wembanyama, Adebayo); after 0-13 on 11/2 keep stakes at $0.20 to $0.50 and bet only past fair.

- 11/5: first points model (fix 1 + 3 above) is the default. Tested and dropped the recent opening-play share (fix 2).
- 11/5 evening: chain model (Tim's idea) replaces it as the default, and reports use the two-slot picks (1st-shot pick, 2nd-chance pick per team). See "Model change 11/5/26 (chain)". Giannis moves to MIA's 2nd-chance pick (16%, fair +514 tonight vs 12% before).

- 11/5 results: placed 10-19, net -$0.48 on $0.20 stakes. Wiggins FB hit at +750 (fair +835, below fair); Bam, Carter, Wagner missed. Booker scored ORL@PHX's first points on FTs (the FT rule again). NHL 3+ SOG 2-2 plus DeBrincat 4+ hit, both SOG parlays hit; NFL JAX@BAL receptions 0-4 with a 3rd-string QB.

- 11/7 (7 games): StarTool cards logged 7:55 AM; chain model with RotoWire expected lineups. Bets rows 704-714 (7 first basket, one per game, plus Curry 4+ threes, Porter Jr. 3+ threes, NAW 3+ threes, Brunson 25+). The 10:07 AM daily refresh should rebuild the tab only and NOT re-log these picks.

- 11/8 (7 games): StarTool cards logged 8:10 AM; chain model with RotoWire expected lineups (CHI J. Smith over Claxton, NO D. Murray over DeAndre Jordan, SAC Achiuwa over K. Murray). Bets rows 761-772 (745-760 left for NFL): 7 first basket, Doncic 4+ threes, Porter Jr. 3+, LaMelo 3+, Maxey 25+, Giannis 25+. Charts `out/charts/fb_2026-11-08.png` and `fb_tipteam_3way_2026-11-08.png` (cheat sheet not sent yet). The 10:07 AM refresh should rebuild the tab only and NOT re-log these picks.

- 11/9 results (all "Pick", nothing placed; graded 11/11 catch-up): game first basket 2-6 (Allen W on CLE's first shot; Zubac W on FTs, the FT rule again; Reed did not start, came off the bench, graded L). Team first basket 4-6 (Fox, Murray on FTs, Booker, Sarr W; Wemby, Jokic, Barrett, Poeltl, Brooks, Davis L; TOR's first points went to Ja'Kobe Walter). Props 2-2 (Curry 4 threes W, Booker 32 W; Doncic 3 threes L, Durant 23 L). Tips: our favorite won 5 of 8 (missed MEM, NO, and DET where Collins jumped vs Davis, not Reed vs Sarr); tip winner scored first 6 of 8. NHL 6-1 (Celebrini 6, Draisaitl 4, Horvat 7 SOG; Draisaitl 2 G; McDavid first goal W; SOG parlay W; Horvat goal L).
- 11/10: no picks logged (session down). First events logged only.

- 11/11 (10 games, catch-up run): RotoWire expected fives 10:40 AM plus ESPN (Hart NY and Demin BKN out; Shamet and Wolf start). Chain model. Bets rows 802-833: 10 game first basket, 12 team first basket (UTAH, SA, MIL, DEN, TOR, WSH top 2), Doncic and Curry 4+ threes, Brunson 25+, NHL 3 SOG, 2 anytime goal, 1 first goal, 1 SOG parlay. Charts `out/charts/fb_2026-11-11.png`, `fb_tipteam_3way_2026-11-11.png`. New source: "Tip-off Projections" sheet (tipproj), logged per game in `out/cheatsheet/tipproj_log.csv` to grade its tip calls against actual tip winners. NBA tab rebuilt locally (`out/sheet_values.json`) but NOT pushed to the sheet this run.

- 11/11 results (all "Pick", graded 11/12): game first basket 0-10 (first points went to role players: Oubre, Brunson, D. White, Fox, Braun, Herro, Zion, K. George, Jabari Smith, Mara FTs). Team first basket 3-9 (K. George, Fox, Barrett W). Props 2-1 (Doncic 5 threes, Brunson 27 W; Curry 1 three L). Tips: ours and tipproj both 6 of 10 (missed NY, NO, DEN, OKC); tip winner scored first 7 of 10. Expected jumpers right in 7 of 10 (WSH used Davis not Sarr, GS Horford not Green, OKC Mara not Hartenstein).
- 11/12 (4 games): RotoWire expected fives plus ESPN (Barnes, Embiid, LeBron Q; Diabate probable; Edwards, Duren, Miller, Knueppel, Lively out). Chain model. Bets rows 834-857: 4 game first basket, 16 team first basket (top 2 for all 8 teams; DET and CHA flagged skip list), LaMelo and D. Robinson 3+ threes, Maxey and Brown 25+. New source "fbsheet" (@NBAFirstBasket First Basket Cheat Sheet: 1st Shot, 1st Bsk, 1st Gm per starter) logged in `out/cheatsheet/fbsheet_log.csv` for grading. No tipproj sheet today (the tip sheet was the @NBAFirstBasket last-season one). Charts `out/charts/fb_2026-11-12.png`, `fb_tipteam_3way_2026-11-12.png`. Tab built locally, not pushed.
- 11/12 results (all "Pick", graded 11/13): game first basket 0-4 (first points Poeltl layup, Jenkins 3, Kuminga layup, Green 3 ft shot); longshots 0-4 (Embiid, Collins, Flagg, Brooks). Kuminga was our #2 in DAL @ MIN. Team first basket 4-12 (Brown FT, Davis, Gafford FT, Kuminga W): top 2 hit 4 of 8 teams vs StarTool 2 of 6 (DET @ WSH card missing) and fbsheet 3 of 8. Props 3-1 (LaMelo 6 threes, D. Robinson 3 threes, Maxey 27 W; Brown 18 L). Tips: ours 1-3 (missed PHI, DET, CHA), StarTool 2-1, tip sheet 1-3, TipProj 2-2; expected jumpers right 4 of 4; tip winner scored first 2 of 4. Charts `out/charts/results_2026-11-12_game.png`, `results_2026-11-12_team.png`. Source scorecard now through 11/12 (fbsheet read from `fbsheet_log.csv`).

- 11/13 (9 games): StarTool cards (all 9) and @NBAFirstBasket tip cheat sheet logged 10:40 AM (`out/startool/2026-11-13.md`, `out/cheatsheet/2026-11-13.md`; StarTool tips, model % and the sheet's tip calls added to `analysis/reports/source_scorecard.py` for tonight's grading). RotoWire expected fives plus ESPN (Out: Curry, Mobley, Edey, Caleb Wilson, Markkanen, Banchero; T. Murphy doubtful; Suggs Q but in RotoWire five). Chain model. Bets rows 858-906: 9 game first basket, 36 team first basket (top 2 all 18 teams; skip-list teams flagged), NAW and Harden 3+ threes, Giannis and Brunson 25+. NBA tab pushed and reformatted. Chart `out/charts/fb_2026-11-13.png`. `fb_candidates.json` now also has `team_share` and `p_team_first`.
- 11/13 results (all "Pick", graded 11/14): game first basket 1-8 (Zion W; first points Nembhard, F. Wagner, Giannis, J. Johnson, Okogie, Castle, Cissoko, Garland). Our top 3 held the scorer 5 of 9 (longshots Giannis and Castle hit at #3). Team first basket 6-24, 2 void (Achiuwa, Ajay Mitchell DNP): Towns, Turner, F. Wagner, Giannis, Zion, Garland W. Props 2-2 (Giannis 37, Brunson 33 W; NAW 1 three, Harden 2 L). NHL 6-6 (Lafreniere goal; Eichel 6, Dorofeyev 4, Josi 3, DeBrusk 3 SOG W). Tips: ours 6-3, StarTool 5-4, tip sheet 4-5, TipProj 5-3 (1 even); expected jumpers 6 of 9 (Bridges/Oubre, D. Jordan, Mara jumped); tip winner scored first 7 of 9. Our 1st-shot pick took his team's first shot only 2 of 17; 14 of 18 teams missed their first shot; the 2nd-chance pick scored 4 times. StarTool team top 2 10 of 18 vs ours 6. Charts `out/charts/results_2026-11-13_game.png`, `_team.png`, `_firstshot.png`; scorecard `analysis/reports/source-scorecard-2026-11-13.md`.
- 11/14 (5 games, 10:07 refresh): no StarTool or cheat sheet yet. RotoWire expected fives (`data/lineups_2026-11-14.json`) plus ESPN; ESPN injury tags are Friday's (Murphy, Klay, Larsson, Edey show Out; RotoWire has them Q / probable and starting). Chain model. Bets rows 919-947: 5 game first basket, 20 team first basket (top 2 all 10 teams), MPJ and LaMelo 3+ threes, Giannis and D. Mitchell 25+. NBA tab pushed and reformatted. Recheck lineups about 30 min before tip (Mobley, J. Smith hand, Klay, Larsson, Murphy, Edey).
- 11/14 1 PM: StarTool (5 cards), Tip-off Projections, @NBAFirstBasket tip and first basket cheat sheets logged (`out/startool/2026-11-14.md`, `out/cheatsheet/2026-11-14.md`, tipproj/fbsheet logs, scorecard inputs). RotoWire rerun: Murphy OUT (Zion and Missi start, Missi jumps), Larsson doubtful (Myron Gardner starts). Game picks unchanged; Bets E919, E921, E924-E927, E934-E935 updated (Jokic +355, Adebayo +386, NO team rows Bey and Zion). NBA tab rows 7-41 updated (player-prop and lower sections left from the 10 AM push). All sources agree on every tip side; StarTool agrees with our pick only in DEN @ NO.
- 11/14 3:45 PM injury rerun (ESPN, RotoWire, NBA official report 3 PM): Mobley OUT (Jaylon Tyson starts), Ty Jerome OUT (Cam Spencer starts), Murphy OUT; Allen, Mitchell, Harden, Watson, Edey, J. Smith, Powell, Claxton, Grant Q; Christie and Larsson doubtful; Klay, Giannis, Missi, Traore probable. Allen to 20% (+398, take +498), Edey to 15% (+561, take +693, now MEM 1st-shot pick); team rows CLE Allen/Watson, MEM Edey/Coward. Full NBA tab re-pushed with corrected injury cells; tipproj_log gained an injury_flags column.
- 11/14 Tim's combo set: every cross-game combo of the top 2 game FB picks per game (Jokic/Murray, Allen/D. Mitchell, Adebayo/Giannis, Kuminga/LaMelo, Edey/Coward) logged as Bets rows 963-1204 ("Pick"): 10 straights $1, 40 doubles $0.50, 80 trebles, 80 four-leg, 32 five-leg at $0.10; $49.20 total. List in `out/parlays_2026-11-14.csv`. These break the standing parlay rule (no first basket legs, $0.10-0.20 stakes); logged on Tim's request. Note: a values.append to Bets detected the table at G761:I962 and wrote to G:N; cleared at once and rewritten to A:H with update_values. Do not use append on the Bets tab.
- 11/14 evening: Tim narrowed to tip edge 70%+ games (DEN 75, CLE 71, MIA 70, MIN 78); BKN @ MEM (66%) dropped. 163 rows (every Edey / Coward leg, all 5-legs, Edey, Coward, Porter Jr. straights) set to Placed "Dropped", stake 0; live set 84 bets, $28.80 (`out/play_list_2026-11-14_tip70.md`, `dropped` column in the CSV).
- 11/14 6:30 PM recheck (NBA report 6:30, ESPN, RotoWire): CLE rested Allen, Mitchell, Harden, Watson (plus Mobley); five Porter Jr., M. Thomas, Tyson, Hezonja, Bryant (Bryant jumps, CLE tip 71%, model CLE top Bryant 15.8% +532). VOID notes on Bets E920, E930, E931, E947, E965, E966, E1206 and the CLE leg of 160 parlays (findReplace regex on E). MPJ newly Q (RotoWire). DEN @ NO unchanged (Missi available). Chart `out/charts/parlays_2026-11-14.png`.
- 11/14 6:45 PM CLE swap (Tim's final play list `out/play_list_2026-11-14.md`): Bryant replaces Allen (#1), Meleek Thomas replaces D. Mitchell (#2), Flagg replaces Watson (#3 straight). Bets E963-E1209 rewritten with the new legs and fair / take-at prices; VOID notes cleared. `out/parlays_2026-11-14.csv` matches.
- 11/14 results (graded 11/15; nothing priced yet, all odds blank): morning game first basket 0-3, 2 void (Allen, Edey DNP). Team first basket 4-11, 5 void (Allen, Watson, MPJ, Edey, J. Smith DNP): Jokic (FT), Flagg, Randle, LaMelo W. Props 2-0, 2 void (LaMelo 4 threes, Giannis 34 W; MPJ DNP, D. Mitchell rested). Tim's tip-70 set (84 live rows): straights 2-10 (M. Thomas #2 +675, LaMelo #2 +591), parlays 1-71 (M. Thomas + LaMelo 2-leg, fair +5,249 at $0.50). At fair odds the set is about +$12.60 on $28.80. First points: Fears (NO), M. Thomas (CLE), A. Thompson (DET), Randle (BKN), LaMelo (MIN). Top 3 held the scorer 2 of 5 (both #2); running 30 of 75 (40%). Tips: all sources same side; ours 3-2 (missed MIA vs DET, MEM vs BKN), StarTool 3-1, tip sheet 3-2, TipProj 3-2; expected jumpers 3 of 5 (Stewart for Edey, Zach Collins for J. Smith); tip winner scored first 4 of 5. 6 of 10 teams made their first shot; 1st-shot pick took it 3 of 8. Charts `out/charts/results_2026-11-14_game.png`, `_tip.png`, `_firstshot.png`; scorecard `analysis/reports/source-scorecard-2026-11-14.md`. College 11/14: CFB 5-4, 1 void (spreads 4-1; TDs 1-3, Sellers DNP); CBB 2-3.

- 11/15: cold-opening test (Tim, 11/14): current-season league make rates, an opening make-rate scale and a 6x / 10x player make-rate weight, walk-forward, tuned 10/20-10/31, tested 11/1-11/14 (100 games). No variant better than noise; #1 calibration (16.6% pred, 13% hit on test) and the #1 vs #3 gap unchanged. Not adopted; details in "Test 11/15/26" above (`backtest_cold.py`).

- 11/15 (9 games, 10:07 refresh): RotoWire expected fives 10:10 AM (`data/lineups_2026-11-15.json`) plus ESPN. Differences from the estimate: IND Oubre for Braden Smith, HOU Reed Sheppard for Smart (suspended), ATL McCollum for Dort, TOR Barnes in (ESPN Out from 11/14, RotoWire Q and starting). DAL: Gafford and Lively out, Moussa Cisse jumps (RotoWire still listed Gafford). Chain model. Bets rows 1214-1262: 9 game first basket, 36 team first basket, Doncic 4+ threes, NAW 3+ threes, Maxey and Brunson 25+ (SGA 25+ is 83%, shorter than -300, skipped). Play list (first run of the model-accuracy exception): LAL@PHX 80%, CHA@LAC 73%, SA@UTAH 93% by tip; ATL@MIL (tip 62%) by exception, team top-2 hit ATL 3/5, MIL 4/5 (season 72/150, 48%, from `analysis/reports/source_scorecard.py` 't2' rows 11/4-11/14). Near misses: HOU@WSH (WSH 4/6 but HOU 2/5, below average), NY@TOR (NY 3/4, under 5 games). Rows 1263-1346: 12 straights $1, 24 two-leg $0.50, 32 three-leg and 16 four-leg $0.10, $28.80; exception rows tagged "EXCEPTION" in E and `exception` column in `out/parlays_2026-11-15.csv`. NBA tab pushed and reformatted. Chart `out/charts/fb_2026-11-15.png`. Build note: a lineup player ESPN lists Out shows twice in the starters table (Barnes); harmless, fix later.

- 11/15 12 PM: StarTool (9 cards), Tip-off Projections, @NBAFirstBasket tip and first basket cheat sheets logged (`out/startool/2026-11-15.md`, `out/cheatsheet/2026-11-15.md`, star_bomb.txt, tipproj/fbsheet logs, ST_TIP / ST_PCT_1115 / SH_TIP in the scorecard). RotoWire 12:03 PM rerun: Nembhard OUT (Quenton Jackson starts), PHI Jabari Walker for Wade (LeBron still jumps), UTAH Okogie and Mo Bamba (Bamba jumps, SA tip 89%), Gafford Q but back in DAL's five (DAL @ BOS flips to BOS 57%, game pick Tatum), BOS Scheierman for Walsh. Play-list picks unchanged; SA prices moved (Wembanyama +295, Fox +677, Castle +831); Bets E1214-E1242 and E1269-E1346 rewritten, play list and CSV regenerated. NBA tab NOT re-pushed after the rerun (still the 10:10 build). Source tip disagreements on play-list games: StarTool has CHA 54 (all others LAC 63-73) and MIL 53 (others ATL 58-65).

- 11/15 3:25 PM recheck (NBA report 3 PM, ESPN, RotoWire) for the play-list games: no starter or jumper changes; Fox Q (left hip tightness) but in RotoWire's five, so Fox rows (Bets E1236, E1270, 26 parlays) marked void if he sits, `void_if_sits` set in the CSV, Fox legs tagged (Q) in the play list and solid parlays list. Landale (ATL) and Rollins (MIL) Q, bench. No model rerun.

- 11/15 4:40 PM: Fox OUT (RotoWire, Tim's FanDuel board has no Fox); Julian Champagnie starts. SA rerun: Wembanyama 27.6% (+263), Castle 11.6% (+761) moves to #2, Vassell 10.5% (+850) new #3; SA tip 89%. Bets E1217, E1235-E1236, E1269-E1346 rewritten (Fox legs now Castle, void notes cleared), F1269-F1271 = FanDuel 3:38 PM prices (+300, +650, +700; Castle and Vassell below fair). Play list, CSV and solid parlays regenerated; SA@UTAH solid again.

- 11/15 5:18 PM rerun (ESPN 4:17 PM, RotoWire): Kyrie OUT on RotoWire (ESPN day-to-day), replacement not posted, Walter Clayton Jr. used as estimate; Gafford probable, jumps. Barnes OUT, Murray-Boyles starts. Sarr off the report. Ajay Mitchell Q. Game picks unchanged (Tatum +582, Barrett +638, Davis +463, Sabonis +656); team #2 changes: DAL Gafford for Kyrie (E1240), TOR Murray-Boyles for Poeltl (E1246). Tips unchanged, so none of the 4 games qualifies for the play list (no 70%, exception hit rates unchanged). NBA tab rows 29-37 (tip table) updated.
- 11/15 8:40 PM OKC @ SAC rerun (RotoWire confirmed both fives, ESPN 8:38 PM): SAC Acuff, Monk, Keegan Murray, Sabonis, Dylan Cardwell (Hunter, LaVine, Achiuwa, Raynaud, Simmons out); OKC SGA, McCain, Ajay Mitchell (off report), Kenrich Williams, Hartenstein (Mara not starting; Hartenstein jumps). Sabonis assumed SAC jumper. Tip OKC 51% (was 57%). Game top 3: Sabonis 15% +564, Hartenstein 12% +762, Mitchell 11% +776. Team: OKC Hartenstein +347, Mitchell +354; SAC Sabonis +220, Acuff +366. Bets E1222, E1258-E1261 rewritten. Not on the play list (tip under 70%). NBA tab not re-pushed.
- 11/16 (8 games, 10:07 refresh): RotoWire expected fives 10:15 AM (`data/lineups_2026-11-16.json`) plus ESPN. Q: Watson and Tyson (CLE), Jalen Smith (CHI jumper), Edey (MEM), Larsson (MIA); Embiid and VanVleet probable. Chain model. Bets rows 1418-1545 (Bets grid extended 300 rows): 8 game first basket, 32 team first basket, MPJ and LaMelo 3+ threes, Giannis and Maxey 25+, then the play list. Play list: ORL@BOS (ORL 76%), CHI@CLE (CLE 87%), HOU@MIA (MIA 73%), PHX@DEN (DEN 71%); no exception games (closest MEM@WSH: WSH 5/7 but MEM 2/6). First day on Tim's $100 budget: 12 straights at $6 ($72), 24 two-leg $0.50 ($12), 32 three-leg and 16 four-leg $0.10 ($4.80), total $88.80, $11.20 held back. Solid parlays: ORL@BOS, HOU@MIA, PHX@DEN (CHI@CLE out, Watson Q). NBA tab pushed and reformatted (a stale 18th gradient rule removed). Chart `out/charts/fb_2026-11-16.png`. 11/15 graded: Bets I1214-I1262, first events, tipproj and fbsheet actuals, scorecard COMMITS 11/15 = ae974ef, 11/15 FanDuel prices added to `out/top3_odds.csv`.
- 11/16 longshot 3+ threes parlay (Tim asked; Bets row 1546, $1, Pick): Podziemski (GS@NO) + Tatum (ORL@BOS) + Kyshawn George (MEM@WSH). Leg est = half model blend, half 26-27 rate shrunk ((hits+2)/(n+4)), nudged for matchup (ESPN box scores, 197 games): 47% / 44% / 43%, parlay 8.9%, fair +1,024, take +1,137+. Backups Lillard (POR@MIN, 45%), Powell (CHI@CLE, 49%). Skipped as favorites: MPJ, LaMelo, Bane, VanVleet, Murray, P. George, Maxey, Harden. Grade with the slate.
- 11/16 12:30 PM: StarTool (8 cards) and @NBAFirstBasket tip cheat sheets logged (`out/startool/2026-11-16.md`, `out/cheatsheet/2026-11-16.md`, star_bomb.txt, ST_TIP / ST_PCT_1116 / SH_TIP in the scorecard); no fb sheet or TipProj. StarTool's CLE card had the 11/14 rest five; NBA 12 PM report, ESPN and RotoWire show no CLE rest (no back-to-back), so no rerun or swap. RotoWire now has Tyson doubtful (not in our top 3). All sources agree on the tip side in the 4 play-list games; DEN softest on the sheet (58).
- 11/16 6:30 PM recheck (NBA 6:15 PM report, ESPN, RotoWire): Queta OUT (rest), Mitchell Robinson starts and jumps; ORL @ BOS tip flips to BOS 69%, so ORL@BOS DROPPED from the play list (Bets 1462-1464 and every Carter/Wagner parlay set Dropped, stake 0). CLE confirmed Harden, Mitchell, Proctor, Watson, Allen (Tyson OUT, Watson available); MIA Larsson OUT, Myron Gardner starts; PHI LeBron OUT, Wade starts, Embiid Q; HOU Amen Thompson Q. Rerun on `data/lineups_2026-11-16.json`; play-list picks unchanged in CLE, MIA, DEN (prices updated). Plan resized to 3 games inside $100: 9 straights at $10, 12 two-leg $0.50, 8 three-leg $0.10 = $96.80, plus the $1 threes parlay. Charts fb, plan and team_fb re-rendered; NBA tab not re-pushed.
- 11/17 (5 games, 10:07 refresh): RotoWire expected fives 10:10 AM (`data/lineups_2026-11-17.json`, jumpers set: TOR Murray-Boyles, DET Collins, LAL Mamukelashvili since Kessler OUT). Chain model. StarTool (5), Tip-off Projections, @NBAFirstBasket tip and first basket cheat sheets logged (`out/startool/2026-11-17.md`, `out/cheatsheet/2026-11-17.md`, star_bomb.txt, tipproj/fbsheet logs, ST_TIP / ST_PCT_1117 / SH_TIP). Bets rows 1550-1588: 5 game first basket, 20 team first basket, Doncic 4+ threes, LaMelo 3+ threes, Brunson 25+, Wembanyama 20+, then the play list. Play list: DET@SA (SA 85%), UTAH@LAC (LAC 77%); no exception games (NY 4/5 but TOR 2/6; MIN 4/6 but POR 2/6; LAL 5/6 but CHA 2/5). $100 budget: 6 straights at $16 ($96), 4 two-leg $0.50 ($2), total $98. Outside sources favor LAL 62-72 in CHA@LAL (new jumper, no tip history); ours CHA 52. NBA tab pushed and reformatted (17 old gradient rules removed). Charts `out/charts/fb_2026-11-17.png`, `plan_2026-11-17.png`, `team_fb_2026-11-17.png`. 11/16 graded: Bets I1418-I1546 (Dropped rows left blank), first events, tipproj actuals, scorecard COMMITS 11/16 = e332b63. 11/16 top 3: 5 of 8 (#1 1, #2 2, #3 2); play-list games 2 of 3 (Mitchell #3, Adebayo #1; DEN missed, Miles Bridges). 3s parlay L (K. George 2 threes). 11/4 to 11/16: 41 of 92 (45%).
- 11/17 4:50 PM injury rerun (RotoWire, NBA 4:45 PM report, ESPN): MIN Kuminga OUT, Terrence Shannon Jr. starts (MIN team #2 now McDaniels, game #2 LaMelo); CHA RotoWire starts Sion James over Grayson Allen (not on the report; CHA team #2 Coby White, game #2 Naz Reid); Barnes (TOR) and Avdija (POR) questionable, still in the fives (team rows void if sits); Isaiah Joe OUT (not starting). No jumper changes, so tips and the play list are unchanged (DET@SA, UTAH@LAC); their picks and prices are unchanged. Bets E1551, E1554, E1557, E1560-E1562, E1571-E1572 rewritten; straights 1579-1584 cut to $5 (FanDuel $39.41, $36 plan). New: first basket METHOD longshots (Tim): `rim_split.py` (dunk vs layup from ESPN play text, caches `data/rimsplit_<season>.json`; league first points 3PT 28%, layup 25%, dunk 10%, jump shot 28%, FT 9%; dunks are 29% of rim first points) and `method_longshots.py` (half team model, half chain-weighted player shot mix, 25% shrink to league). Bets 1589-1593: DET@SA dunk $1 (14.8%, +577), DET@SA FT $0.50 (14.3%, +600), Wembanyama FB by dunk $1 (8.0%, +1,146), UTAH@LAC dunk $0.50 (10.8%, +830), Bamba FB by dunk $0.50 (4.2%, +2,303); take at fair x1.2. Plan $35.50: straights $30, method $3.50, 2-leg $2. NBA tab rows 8-14, 30-33, 38-41, 45-68 updated. Charts fb, plan (method block added), team_fb re-rendered.
- 11/18 (12 games, 10:07 refresh): RotoWire expected fives 9 AM (`data/lineups_2026-11-18.json`; jumpers MIL Sims per TipProj and 11/15, GS Horford (Q), TOR Murray-Boyles, DET Collins, UTAH Bamba, LAL Looney as on 11/17). Sources saved in `data/sources/2026-11-18/` (12 StarTool cards, 2 tip cheat sheets, TipProj) and logged (`out/startool/2026-11-18.md`, `out/cheatsheet/2026-11-18.md`, star_bomb.txt, tipproj_log, ST_TIP / ST_PCT_1118 / SH_TIP). Tip 70%+: PHI@ORL 72, CHI@BKN 76, DET@NO 77. Exception games MIL@MIA (MIL 4/6, MIA 3/6) and BOS@DEN (BOS 4/6, DEN 3/6) qualify but were trimmed: FanDuel balance $9 (Tim 8:47 AM), plan $8.95 = 9 straights $0.75, 12 two-leg $0.10, 4 method longshots $1.00. Bets rows 1596-1684. Scenarios: Kessler starts and jumps -> LAL 88% (Doncic 28%, Kessler 16%); Turner jumps -> MIA 81%. Charts `out/charts/fb_2026-11-18.png`, `plan_2026-11-18.png`, `team_fb_2026-11-18.png`, `method_2026-11-18.png` (new `out/charts/method_chart.py`). NBA tab not re-pushed. 11/17 graded: Bets I1550-I1593, first events, tipproj actuals, COMMITS 11/17 = 5ac9192. 11/17 top 3: 0 of 5 (Vassell, Josh Green, Looney, Bridges, McDaniels); play-list straights and 2-legs all lost; DET@SA dunk hit (Vassell driving dunk). Team FB hits: Murray-Boyles, McDaniels, Garland. Props 4-0. Tips 4 of 5 (missed CHA@LAL: Looney, not Mamukelashvili, jumped). 11/4 to 11/17: 41 of 97 (42%).
- 11/18 results (graded 11/18 about 9 PM, 9 of 12 games; BOS@DEN, UTAH@LAL, PHX@SAC pending): $4 plan all lost (-$4.00): straights 0-9, 2-legs 0-6, method longshots 0-3 (Randle Other, Embiid Other, Jenkins 3PT). Play-list games: first points LeBron 3 (PHI@ORL), Traore running dunk (CHI@BKN), Huerter 3 (DET@NO); our tip favorite lost the tip in ORL and BKN, won it in DET. Game first basket 1-8 (Davis W on FTs at #1; first points Boozer, Q. Jackson, Klay, LeBron, Traore, Huerter, Mara, Podziemski). Top 3 held the scorer 2 of 9 (Davis #1, Podziemski #3); 11/4 to 11/18 about 43 of 106 (41%) once the build caches the finals (COMMITS 11/18 = 92b0ac4 added; top3_log fills at the next refresh). Team first basket 7-25, 4 void (Maxey, Cade, Barrett, Nembhard DNP): Burries (FT), Carter, Powell, Davis (FT), Zion, Podziemski, Flagg W. Props: Maxey 25+ void (DNP); Doncic, Giannis, Jokic pending. Tips: ours 4 of 9 (missed IND, ORL, BKN, TOR, OKC); TipProj 5 of 9; expected jumpers 7 of 9 (Mara for Hartenstein, Bassey for Horford); tip winner scored first 5 of 9. Tim's MIL@MIA looks (Adebayo, Burries game FB) lost: Klay 3. First events logged with --live (rerun 11/18 after finals to refresh).
- 11/18 late games (graded 11/19 10:07): first points Tatum 3 (BOS@DEN, our #3 after DEN won the tip), Doncic driving layup (UTAH@LAL, #1), Brooks floater (PHX@SAC, missed). Game FB Doncic W, Jokic and Sabonis L: day 2-10. Team FB Tatum and Doncic W (Murray, Jokic, George, Bamba, Bailey, Kessler, Booker, Green, Sabonis, Hunter L): day 9-35, 4 void. Props: Giannis 27 W; Jokic 24 (25+) L; Doncic 2 threes (4+) L; Maxey void. Full day top 3: 4 of 12 (#1 Davis, Doncic; #3 Podziemski, Tatum). 11/4 to 11/18: 45 of 109 (41%). Tips: ours 6 of 12 (DEN, LAL right; SAC wrong, PHX won); tip winner scored first 7 of 12; Kessler started and jumped. first_events rerun with finals; game caches refreshed without a tab build (schedule, refresh, chain/first3/opening caches) so top3_log.csv and the scorecard include all 12 games. Scorecard all logged: tip ours 69/106 (65%), team top 2 104/218 (48%) vs StarTool 92/214 (43%).
- 11/20 results (graded 11/21; no slips sent, Placed still "Pick", Tim's actual $ unknown): Bets I1746:I1818 (Dropped 1758-1760, 1791, 1810, 1812 left blank), no voids. Play list: ORL@BKN Bane 3 (#3, fair +805) W; NO@OKC SGA fadeaway (#2, +751) W and SGA - Other W ($0.10, fair +1,463); IND@CLE Oubre layup and SAC@LAL Thybulle 3 missed; Doncic Other, Kessler Dunk, Mara Dunk L. At take-at prices the $4.60 plan nets about +$3.60 (Bane +$2.96, SGA +$2.76, SGA Other +$1.78, $3.90 lost). Game first basket 3-21 plus WSH@CHI rerun tracking 1-2 (Powell W). Top 3 held the scorer 4 of 9 (#1 Barnes, #2 SGA, Powell, #3 Bane); 11/4 to 11/20: 50 of 122 (41%). Team first basket 7-29 (Reid, Barnes, Cade, Powell, SGA, J. Green, Sabonis W; 7 of 18 teams) vs StarTool 6 of 18. Tips: ours 5 of 9 (play list 2 of 4: BKN beat ORL, IND beat CLE; also missed ATL, PHX), StarTool 5 of 9, TipProj 5 of 9; expected jumpers 9 of 9; tip winner scored first 5 of 9 (ORL scored first after losing the tip). Caches refreshed without a tab build; COMMITS 11/20 = 53e3069; ST_TIP 11/20 added; tipproj actuals filled.
- 11/21 results (graded 11/22; no slips sent, Placed still "Pick"): Bets I1828:I1874, I1877:I1880 (Dropped 1831, 1845, 1846, 1852, 1867 blank), no voids. First points: LeBron cutting dunk (MIL@PHI), Brunson 3 (POR@NY), Flagg 3 (LAC@DAL), Dosunmu floater (MEM@MIN), Champagnie 3 after Vassell missed (NO@SA), Pritchard driving layup (BOS@SAC). Play list: Flagg W (#3, take +854); Lopez, Garland, Wembanyama, Fox, Vassell L; method Wemby Dunk, Lopez Other, Flagg Other (it was a three), Fox Other L. At take-at prices the $3.40 plan nets about +$0.42. Game first basket 3-15 (LeBron, Brunson, Flagg). Top 3 held the scorer 3 of 6 (#2 Brunson, #3 LeBron, Flagg); 11/4 to 11/21: 53 of 128 (41%). Team first basket 5-19 (Avdija, Brunson, Lopez, Flagg, Sabonis; 5 of 12 teams); StarTool star/bomb 1 of 4 on its 2 cards (ours 2 of 4 on the same teams). Tips: ours 3 of 6 (missed LAC: Gafford beat Lopez; POR; MEM), StarTool 3 of 5, TipProj 3 of 6, tip sheet 3 of 6; expected jumpers 5 of 6 (Drummond jumped for NY, not Bridges); tip winner scored first 6 of 6. Caches refreshed without a tab build; COMMITS 11/21 = fb634e3; ST_TIP 11/21 added; tipproj actuals filled. fbsheet not transcribed for 11/21.
- 11/22 results (graded 11/23; no slips sent, Placed still "Pick"): Bets I1883:I1935, no voids. First points: Jalen Johnson FT (DET@ATL; Collins made the first FG after it), Adebayo jumper (OKC@MIA), Davis 3 (ORL@WSH), Hield 3 (DEN@CHI), Keyonte George floater (DAL@UTAH), Zubac dunk (IND@NY), Draymond Green 3 (BOS@GS). Play list: Adebayo W (#1, take +424); Portis, Klay, Jokic, Murray, J. Smith, Bassey, Podziemski, Lendeborg L; method Jokic Other, Bassey Other, Cam Johnson 3PT, Podziemski 3PT L. At take-at prices the $4.70 plan nets about -$3.13. Game first basket 4-17 (Adebayo, Davis, K. George, Zubac). Top 3 held the scorer 4 of 7 (#1 Adebayo, Davis; #3 George, Zubac); 11/4 to 11/22: 57 of 135 (42%). Team first basket 10-17 (Collins, J. Johnson FT, Ajay Mitchell, Adebayo, Wagner, Davis, Hield, K. George, Zubac, Tatum; 10 of 14 teams; GS #2 row missing, grid full); StarTool star/bomb 2 of 6 on its 3 cards (ours 4 of 6 on the same teams). Tips: ours 5 of 7 (missed DEN 77%: Jalen Smith beat Jokic; DET), StarTool 3 of 7; expected jumpers 7 of 7; tip winner scored first 6 of 7 (WSH scored first after ORL won it). Bets rows 1931-1934 have B:D labels shifted (Jokic Other row says BOS@GS Team first basket, etc.); graded on column E. Caches refreshed without a tab build; COMMITS 11/22 = 9a9019e; ST_TIP 11/22 and star/bomb (3 play-list cards) added; PLAY_GAMES 11/22 includes OKC@MIA. Hot/cold through 11/22: top 3 57 vs 55.0, rank 3 22 vs 15.3 (p 0.10), play list 11 vs 12.2; no "real"; new watch Jalen Johnson (4 vs 1.4).
- 11/23 and 11/24 catch-up (graded 11/25; Jarvis offline 11/23 evening to 11/25 morning): no Bets rows for either date (grid full at 1935; 11/23 picks only in `out/play_list_2026-11-23.md`; 11/24 never ran), nothing graded in column I. 11/23 first points: Coby White jumper (MEM@CHA), Maxey 3 (POR@PHI), SGA jumper (OKC@IND), Poeltl (MIL@TOR), Kuminga FT (BKN@MIN; Gobert first FG), Watson FT (CLE@CHI; Merrill first FG), Herb Jones 3 (PHX@NO), Amen Thompson (LAC@HOU), Darryn Peterson (UTAH@LAL), De'Andre Hunter (SA@SAC; Wembanyama and Fox DNP). Play list on paper: Watson W (#3, take +835); Wemby and Fox void; rest L; method longshots L (Wemby Dunk void). Top 3 held the scorer 3 of 10 (#2 SGA, Maxey; #3 Watson); 11/4 to 11/23: 60 of 145 (41%). Tips 11/23 (SA@SAC counted SA from the play text; ESPN tip field empty): ours 6 of 10 (play list 3 of 5: Turner beat Poeltl, so TOR missed; Missi beat Ighodaro, so PHX missed), StarTool 4 of 10, TipProj 8 of 10, tip sheet 7 of 10. Expected jumpers 17 of 20 (Jabari Walker for LeBron, Poeltl for Murray-Boyles, Wemby DNP). Tip winner scored first 6 of 10. 11/24 (3 games) first points: Isaiah Joe (DET@ORL), Dybantsa (BOS@WSH), Cam Johnson 3 (DAL@DEN). Caches refreshed without a tab build; COMMITS 11/23 = b8bf3ed; ST_TIP, ST_PCT_1123 (from the cards' model %), SH_TIP 11/23 added; tipproj_log 11/23 filled; scorecard tolerates a null tip field. Hot/cold through 11/24: top 3 60 vs 58.8, rank 3 23 vs 16.5, play list 12 vs 14.2; no 'real'; watch unchanged (Mara, Traore, Markkanen, Jalen Johnson, Fox, P. George).
- 11/25 results (graded 11/26; no NBA 11/26, Thanksgiving): no Bets rows (grid full at 1935; plays only in `out/play_list_2026-11-25.md`), nothing graded in column I. First points: Buzelis layup (CHI@CHA), Shamet 3 (CLE@NY), Bassey layup (SAC@GS), Champagnie FT (SA@POR; Lillard first FG), Giannis layup (MIA@PHI), Gobert layup (MIN@OKC), Jaylen Wells 3 (LAC@MEM), Jaquez FT (BKN@MIL; Sharpe first FG), Durant FT (PHX@HOU). Play list: Bassey W (#1, take +561, +$2.81); all others L incl. method (Bassey Other was a layup; Wemby Dunk, Allen Other, Merrill 3PT L). $4.70 plan nets about -$1.40 at take-at prices. Top 3 held the scorer 3 of 9 (#1 Bassey; #2 Giannis, Durant); 11/4 to 11/25: 63 of 154 (41%). Team first basket top 2: 9 of 18 teams. Tips: ours 4 of 9 (play list 2 of 4: Towns beat Allen, Clingan beat Wembanyama; also missed MIA, MEM, MIL); expected jumpers 9 of 9; tip winner scored first 8 of 9. No outside sources logged for 11/25. Caches refreshed without a tab build (games, chain, first3, opening, methods, fdmethod); COMMITS 11/25 = e1f8cbb; PLAY_GAMES 11/25 adds CHI@CHA (6:35 PM add). Hot/cold through 11/25: top 3 63 vs 62.5, rank 1 19 vs 25.2, rank 3 23 vs 17.6, play list 13 vs 15.9; no 'real'; new watch Jaime Jaquez Jr. (4 vs 1.2).

- 11/22 2:30 PM (step 1): 7 games; NBA daily lineups feed expected fives (same as RotoWire), co-start jumper rule. Play list DEN@CHI (DEN 77%) and BOS@GS (GS 84%); skipped OKC@MIA 69, UTAH 58, IND 55, DET 56, ORL 54. Straights $0.50 x6 + method $1.00 = $4.00. Bets rows 1883-1935 (21 game FB, 28 team FB, 4 method). Charts fb/plan/team_fb/method_2026-11-22. StarTool and cheat sheets saved for comparison only.
- 11/22 6:35 PM (step 2, 7:00 games): NBA lineups feed still "Expected" for DEN@CHI, DAL@UTAH, ORL@WSH, IND@NY, BOS@GS. CHI Hield for Essengue, BOS Hauser for George. Tips unchanged (DEN 77, GS 84, UTAH 58, IND 55, ORL 54); no pick changes; Bets E1892-E1894, E1901-E1903, E1918-E1919, E1928-E1929, E1931-E1934 rewritten with new prices. Charts fb/plan/team_fb/method re-rendered.
- 11/22 3:05 PM (step 2, DET@ATL): official fives match step 1; Collins vs Okongwu, DET 56%. Skip, no Bets changes, no chart changes.
- 11/25 4:15 PM (step 1): 9 games; NBA daily lineups feed expected fives (`data/lineups_2026-11-25.json`), co-start jumper rule. Play list CLE@NY (CLE 73), SAC@GS (GS 90, Bassey small tip sample), SA@POR (SA 88, Wemby Q). Skipped MIA@PHI 56, CHI@CHA 59, MIN@OKC 54, LAC@MEM 65, BKN@MIL 62, PHX@HOU 54. Straights $3.00 ($0.50/$0.30/$0.20 x3) + method $1.00 = $4.00. Bets tab still full at 1935: logged only in `out/play_list_2026-11-25.md`. NBA tab rebuilt (494 rows) and reformatted. Charts fb/plan/team_fb/method_2026-11-25.
- 11/27 6:00 PM (step 1): 11 games; NBA daily lineups feed expected fives (`data/lineups_2026-11-27.json`), co-start jumper rule. Play list MIA@NY (MIA 74), NO@LAC (LAC 82), GS@POR (GS 82); skipped LAL@SA (SA 69.9, just under 70), DEN 58, TOR 61, rest 50-55. Straights $6 ($1/$0.50/$0.50 x3) + method $0.75 = $6.75 of the $8 NBA cap. Bets full at 1935: logged only in `out/play_list_2026-11-27.md`. NBA tab rebuilt (504 rows) and reformatted. Charts fb/plan/team_fb/method_2026-11-27. StarTool, TipProj, cheat sheets comparison only.
- 11/27 6:30 PM (step 2, 7:00-8:30 games): feed and RotoWire still Expected, fives unchanged; Towns cleared, Embiid and Edey Q but starting and jumping, Giannis off the report. Tips unchanged, nothing crosses 70%, MIA@NY plan unchanged ($6.75). No chart changes.

- 11/28 4:00 PM (step 1): 5 games; NBA daily lineups feed expected fives (`data/lineups_2026-11-28.json`, none confirmed), co-start jumper rule. PHI: Embiid, LeBron, Barlow, Wade OUT; Bona starts, Jabari Walker jumps (cheat sheet's Barlow five was wrong). Play list IND@CHI only (IND 70.5, Zubac vs Jalen Smith, Smith probable illness); skipped PHI 67, OKC 58, ORL 57, BKN 55. NBA cap $2: straights Zubac, J. Smith, Nembhard $0.50 each + method Zubac - Other $0.25, Hield 3PT $0.10 = $1.85. Bets full at 1935: logged only in `out/play_list_2026-11-28.md`. NBA tab rebuilt (484 rows) and reformatted. Charts fb/plan/team_fb/method_2026-11-28. StarTool, TipProj, cheat sheets comparison only.
- 11/18 10:30 AM (Tim): FanDuel "Method of First Basket" is player + method only. Game-level method picks
  (Bets 1681-1683) were unbettable. Rebuilt `method_longshots.py` (player + method, FanDuel's 5 methods, new
  `fd_method.py` cache) and rewrote Bets A1681:H1684: Randle - Other $0.50 (fair +1,430), Embiid - Other $0.20
  (+1,525), Sharpe - Layup $0.20 (+1,710), Cunningham - Other $0.10 (+1,825). Charts method and plan re-rendered.
- 11/18 PM: @NBAFirstBasket first basket cheat sheet (2 cards, 12 games) saved to `data/sources/2026-11-18/` and
  transcribed to `cheatsheet_firstbasket.csv` (shot / bsk / gm % plus method split); 1st Bsk / 1st Gm added to
  `out/cheatsheet/fbsheet_log.csv` for the scorecard. Light check (20% sheet method split, ranking only): Randle,
  Embiid, Sharpe hold; Cade - Other fell to #10 (sheet Oth 21%), Daniss Jenkins - 3PT (sheet 3P 60%) rose to #4 and
  replaced it in Bets A1684:H1684 ($0.10, est 5.0%, fair +1,883, take +2,280). Sheet note: Horford's method split sums to 120%.
- 11/29 2:30 PM (step 1): 10 games; NBA daily lineups feed expected fives (`data/lineups_2026-11-29.json`, accents stripped), co-start jumper rule. Edey OUT, Stewart (Q) jumps for MEM. Play list LAL 89, SA 91, UTAH 80, ORL 78, POR 83; skipped MIN 69, GS 67, TOR 60, NY 54, MIA 52. NBA cap $4: 6 straights $0.50 + method $0.70 = $3.70. Bets full: logged only in `out/play_list_2026-11-29.md`. NBA tab rebuilt (485 rows) and reformatted. Charts fb/plan/team_fb/method_2026-11-29. Graded 11/28: top 3 1 of 5 (Zubac #1, also Zubac - Other hit).
- 11/30 6:00 PM (step 1): 7 games; NBA daily lineups feed expected fives (`data/lineups_2026-11-30.json`; DET J. Green for D. Robinson, OUT), co-start jumper rule. Wembanyama OUT (Kornet jumps), Cunningham OUT, LaVine OUT, Gafford DTD, Zion off the report. Play list WSH 74 (Davis), LAL 78 (Doncic); skipped DEN 69.5, BOS 58, OKC 55, MIL 55, SAC 50. NBA cap $1 (FD $7.84): Davis and Doncic $0.50 each; method longshots tracking only. Bets full: logged only in `out/play_list_2026-11-30.md`. NBA tab rebuilt (477 rows) and reformatted. Charts fb/plan/team_fb/method_2026-11-30. Graded 11/29: top 3 5 of 10; play-list tip favorites 5 of 5; Wembanyama W on a FT (Dunk L).
- 12/2 6:00 PM (step 1): 11 games; NBA daily lineups feed expected fives (`data/lineups_2026-12-02.json`), co-start jumper rule. Play list ORL 79, LAL 90, SA 85; skipped IND 61, DEN 60, MEM 58, rest 51-55. NBA cap $1: Doncic and Wembanyama $0.50 each; ORL no money; method tracking only. Bets full: logged only in `out/play_list_2026-12-02.md`. NBA tab rebuilt (472 rows) and reformatted. Charts fb/plan/team_fb/method_2026-12-02. Graded 11/30: both plays L (play-list tip favorites 0 of 2), top 3 2 of 7; COMMITS 11/30 = 2ae531b. 12/1 first scores logged (no plays).
- 12/3 6:30 PM (step 1): 3 games; NBA daily lineups feed expected fives (`data/lineups_2026-12-03.json`), co-start jumper rule. Play list CLE 84 (Allen vs J. Smith); skipped UTAH 62, MIA 59. NBA cap $1: Allen $0.50, D. Mitchell $0.25; method tracking only. Harden Q (illness). Bets full: logged only in `out/play_list_2026-12-03.md`. NBA tab rebuilt (438 rows) and reformatted. Charts fb/plan/team_fb/method_2026-12-03.
- 12/4 6:00 PM (step 1): 2 games; NBA daily lineups feed expected fives (`data/lineups_2026-12-04.json`), co-start jumper rule. Embiid not on the report, in the five (StarTool's Bona stale). Play list SA 94 (Wembanyama vs Gafford); skipped PHI 63. NBA cap $1: Wembanyama $0.50, Fox $0.25; method tracking only. Bets full: logged only in `out/play_list_2026-12-04.md`. NBA tab rebuilt (427 rows) and reformatted. Charts fb/plan/team_fb/method_2026-12-04.
- 12/10 6:35 PM (step 2): NBA lineups feed: NY confirmed (Shamet for Diawara), the rest Expected and unchanged. Tips unchanged (ORL 83, BKN 74, DEN 77, MIN 71); no pick, Streaks 2 or DD changes. Barrett, Markkanen kept as Q in fb_candidates. fb chart re-rendered.
- 12/13 2:35 PM (step 2): NBA 2:30 PM injury report + RotoWire (all fives still Expected). Hartenstein OUT (back), Mara starts and jumps: TOR@OKC tip TOR 59 -> 53, Barnes 16.3% +515, Mara 15.0% +567. Other fives unchanged. Play list unchanged (LAC@SA Wembanyama, Q). Combos (Barnes legs repriced; Mara Dunk + Durant Other replaces SGA Other combo), method, fb cards, team FB, plan charts re-rendered; top3 plan and DD reran (no eligible change: Zubac, Tatum).
- 12/7 6:00 PM (step 1): 4 games; RotoWire expected fives (`data/lineups_2026-12-07.json`; MIA Larsson for Giannis (doubtful), GS Melton for Curry (OUT), TOR Graves for Barrett (OUT)), co-start jumper rule. Play list GS 91 (Bassey vs Missi), BKN 73 (Sharpe vs J. Smith); skipped MIA 65, TOR 65. NBA cap $1: Bassey $0.50, Sharpe $0.25, $0.25 left for Zubac DD (bet-eligible, take +171). Method tracking only. Bets full: logged only in `out/play_list_2026-12-07.md`. NBA tab rebuilt (466 rows) and reformatted. Charts fb/plan/team_fb/method_2026-12-07.
- 12/5 6:30 PM (step 1): 2 games; NBA daily lineups feed expected fives (`data/lineups_2026-12-05.json`), co-start jumper rule. DET without Cunningham, Duren; POR without Holiday, Lillard. Tips BOS 54, POR 58: no play list, $0 first basket. Method and team FB tracking only. First 1Q tracking picks in `out/q1_log.csv` (proxy lines). Bets full: logged only in `out/play_list_2026-12-05.md`. NBA tab rebuilt (427 rows) and reformatted. Charts fb/plan/team_fb/method_2026-12-05.
- 11/29 8:00 PM (step 2, late games): RotoWire expected; SAC Sharp for LaVine (OUT), Gobert Q still in and jumping. Tips GS 67, MIN 69: no plays. Day $2.70 of the $4 cap.
- 11/29 5:30 PM (step 2, 6:00 games): Morant back for POR (FanDuel board lists him, not Holiday); reran POR with Morant for Holiday, NO Queen for Zion (OUT), NY Shamet for Hart (OUT). Tips unchanged (POR 83, ORL 78). Holiday plays dropped; no POR straight at take-at vs FanDuel (Clingan +650 vs take +689). Final: Carter $0.50 (+661), Morant - Other $0.10 (+1,784) if he starts.
- 12/25 results (graded 12/26, 5 games): first points Towns (NY), P. George (BOS), Grimes (LAL), SGA (OKC), Gui Santos (GS). Play list #1 straights 0-4 (Wemby, Bam, Reaves, Jokic); top 3 covered 3 of 5 (Towns #2, George #3, SGA #3). Tips: our favorite won 3 of 5 (SA 72% and LAL 64% lost); only NY's tip win led to the first points. Team FB top 2: 6 of 20 (#1 hit for BOS George, PHI Brown, OKC SGA, MIN LaMelo, DEN Jokic; #2 Towns), $1 flat +1.00 at FD. Method 1 of 10 (SGA - Other), method combos 0-6. Points 25+ 4-1 (Giannis 21 L), Curry 4+ threes W. DD: Kessler L (15 reb, 7 pts). Streaks 0-2 (Towns 11 reb, Mitchell 2 ast in a 46-pt blowout, 20 min). Main combos 0-13, tip60 test 0-12. Tim placed 12 tip-team top 2 combos at $0.10 (all had a Bam leg; George hit first for BOS): 0-12, -$1.20. Lesson: blowout minutes risk on assist Streaks picks; a 65% tip edge still loses the first points about half the time.
- 12/26 results (graded 12/27, 8 games): first points Clingan (POR@WSH), Alexander-Walker 3 (CHA@ATL), Oubre tip (IND@UTAH), Trey Murphy III 3 (NO@BKN), Bane FT (TOR@ORL), Powell (DET@CHI), Gafford dunk (PHX@DAL), Ingram FT (MEM@LAC; Gordon first FG). No play list. Top 3 held the scorer 4 of 8 (#1 Clingan, Powell; #3 Gafford, Bane). Team FB top 2: 9 of 16 teams (9-22, 2 void). Method 1-14 (NAW 3PT W), method combos 0-6. Threes 3-1 (Robinson, Markkanen, Bane W; NAW L), Booker 25+ W. DD bet-eligible 3-1 (Clingan, Reid, Zubac W; Vucevic L). Streaks: Flagg AST W (15), Ingram REB Lower W (1, Tim's). Combos: main 0-13, lowtip 0-12, tipteam 0-72, top2all 0-72; tip65 groups none. 2-leg Bane + Powell hit (about +3500, placement unknown). Tips: ours 4 of 8; expected jumpers 13 of 16 (Poeltl played and jumped despite the ESPN Out tag; DeAndre Jordan for NO; Konan Niederhauser for LAC); tip winner scored first 6 of 8. Tim's placed: about +$14.41 (CHA@ATL +$9.94, two team-FB SGPs -$2, MEM@LAC +$6.47 on Ingram team FB and the Coward + Ingram SGP). Lesson: ESPN Out tags at tip time can be wrong (Poeltl); team FB SGPs both-team legs hit 2 of 5 tonight.
- 12/27 results (graded 12/28, 12 games): first points J. Smith Jr. 3 (OKC@HOU), Mobley (WSH@CLE), Larsson (CHA@MIA; FanDuel paid Klay, then reversed it, ESPN and FD now agree), Bridges (BKN@NY), Suggs (MIL@ORL), Hunter 3 (UTAH@SAC), Camara 3 (POR@DET), Flemings (ATL@SA), Jokic (IND@DEN), LaMelo (MIN@GS), Embiid 3 (PHI@LAC; doubtful, played, not in our build), Cam Spencer (MEM@LAL). Play list Bam and Reaves L. #1 2 of 12 (Jokic, LaMelo; expected 1.9); top 3 3 of 12 (Mobley #3); 11/4 to 12/27: 121 of 316 (38%). Team FB top 2: 10 of 22 teams (10-36, 2 void), -8.20 flat at FD. Method 1-22 (Jokic - Other W). Threes 4-1, Brunson 25+ W. DD bet-eligible 6-3. Top guard 1 of 11. Combos 0 hits in every group (main 0-13, tip60 0-12, lowtip 0-12, tip65mix 0-4, tip65pair 0-4, tipteam 0-72, top2all 0-72, set_fav 0-8, set_best 0-16). Streaks 3-1, 1 void. Tips: ours 4 of 11; expected jumpers 10 of 12; tip winner scored first 5 of 12. rule_pass #1 since 12/13: 13 bets, 1 hit (7.7% vs 20.7%), -6.70 on 12 priced. Tim's money and Jason tails: out/high-stakes-review-2026-12-27.md (about +$47 by balance). Lesson: count a first basket win only when FanDuel has settled and ESPN agrees (Klay reversal); a late doubtful star (Embiid) can score first while outside the build.
- 12/28 results (graded 12/29, 4 games): first points Poeltl hook (NO@TOR), Mobley FT (CLE@BOS; George 3 first FG), Dejounte Murray layup off a GS turnover (GS@PHX; our 8.6%), McDaniels pullup (MIN@DEN; our 10.8%, DEN won the tip, Jokic bad pass). No play list (TOR 58%). #1 0 of 4; top 3 2 of 4 (#2 Mobley, #2 Poeltl); 11/4 to 12/28: 123 of 320. Team FB top 2: 7 of 8 teams covered (7-9), +8.60 flat at FD. Method 0-8. Tim variation combos 0-8; main combos 1-12 (Mobley + Poeltl 2-leg paid about +4700 paper; Tim had it at +4540 $1, WON $46.40), lowtip 0-8; no tipteam build (no play-list game; all-game tip-team legs would have hit 3 of 4). Top guard 1 of 12 (Podziemski GS team). Streaks AST Lowers 1-3 (C. Johnson W; Fears 6, Quickley 10, Goodwin 3 L; live Ingram/mag1k3Y/Zubac streak ended on Fears), Streaks points est. Lowers 2-0 (Tatum 22, Quickley 23). Tim props 0-5 (Shead 5 ast vs 6+/8+/10+, Gillespie 13 PTS+AST vs 20+/25+). DD 2-6 (Quickley, Gobert W). Tips: ours 2 of 4 (StarTool and the tip projections also 2 of 4); expected jumpers 4 of 4; tip winner scored first 1 of 4 (CLE). Tim's FB: Poeltl +700 $5 W, Mobley +500 $5 W, Poeltl + Mobley $1 W, McDaniels +1000 boosted $5 W (Jason tail); Murray-Boyles, Quickley, Allen, LaMelo, Bassey, Booker straights and 4 pairs L. FD $95.87 (12/27 10:19 PM) to $185.79, about +$90. Lesson (Tim): compare FanDuel profit boosts to our fair before picking straights; a boosted #2 (McDaniels +1000 vs fair +826) can beat a short-priced favorite.
- 12/29 results (graded 12/30, 9 games): first points Okoro layup (CHI@ATL; not in our CHI top 2), Brandon Miller jumper (ORL@CHA), Gordon dunk (LAC@IND), Flagg 2pt (MIA@DAL; DAL won the tip), Wembanyama FT (SA@MEM; Wells first FG), Burries floater (MIL@OKC), Lillard 3 (BKN@POR), Barlow dunk (PHI@SAC), VanVleet 3 (HOU@LAL). Play list 1-1 (Wemby W at FD +390, Bam L), +$2.90 flat. #1 1 of 9; top 3 3 of 9 (#2 Flagg, #2 Burries); 11/4 to 12/29: 126 of 329 (38%). rule_pass #1 since 12/13: 15 bets, 2 hits (13.3% vs 20.9%), -3.80 on 14 priced. Team FB top 2: 7 of 18 teams (B. Miller, Zubac, Flagg, Wemby, Burries, McCain, Sabonis). Method 0-18, method combos 0-6. Threes 1-0 (Luka 6), points 25+ 2-3 (SGA, Wemby W). Streaks 1-1 (Giannis REB W, Boozer REB L). DD bet-eligible 5-3. Top guard 3 of 26. Combos 0 hits in every group (main 0-13, tip60 0-12, lowtip 0-12, tip65mix 0-4, tip65pair 0-4); tip-team legs hit 2 of 9 games (SA, MIL), top 2 overall 3 of 9. Tips: ours 6 of 9 (lost MIA 65%, ORL 60%, LAL 59%), outside tip table 7 of 9; expected jumpers 18 of 18; tip winner scored first 9 of 9. Game Script top FB list held Flagg and Wemby. Grids (out/grid_3leg_2026-12-29.md): no grid hit; Tim's 2x2x2 0-8, missing 19 0-19, 2-leg 21 0-21, MIL/MIA/SA 0-8, model grids 0-8 each (MIA leg killed every MIA grid). Tim's money: 9 FB straights at $5 (-$45) plus 56 FB parlays at $1 (-$56) = -$101; 11-leg SGP+ $1.03 ungraded (legs unknown). Lesson: one tip loss kills a whole 3-leg grid; 56 parlays plus $45 of straights on one night is 5x the $20 budget, and the two straights that won (Wemby, Burries) were not placed. Stick to play-list straights at $0.50-1.
- 12/30 results (graded 12/31, 6 games, ESPN, FT counts): first points Ausar Thompson rim (NO@DET; NO won the tip), Jamal Shead 2pt (WSH@TOR; not in our TOR top 2), Paul George 2pt (BOS@CHI; BOS won the tip vs our CHI 62% favorite), Booker 2pt (PHI@PHX), Josh Hart rim (NY@UTAH; not in our NY top 2), Podziemski 3 (HOU@GS). Play list none (no straight). #1 1 of 6 (Booker, FD +500); top 3 2 of 6 (#2 George, FD +600); 11/4 to 12/30: 128 of 335 (38%). rule_pass #1 still 15 bets since 12/13. Team FB top 2: 5 of 12 teams (Ausar Thompson, Jalen Green, Sarr, George, Booker). DD: Sengun (only bet-eligible) W 17/10/9, not placed. Combos 0 hits in every group (main 0-13, lowtip 0-12). Tips: ours 5 of 6 (lost CHI 62%); expected jumpers 5 of 6 (GS: Jabari Smith Jr. jumped, not Sengun); tip winner scored first 5 of 6. Jason (not tailed): George FB W, 1-6 on straights. Tim's money: 22 x $1, 0-22, -$22 (Powell, Towns straights; 8 fallback 3-legs died on TOR (Shead) and NY (Hart); late grid 12 died on PHI (Booker scored for PHX)). Lesson: the two non-top-2 scorers (Shead, Hart) sank every grid; Booker and George, our model's top-3 hits, were not straights Tim placed.
- 12/31 results (STEP 0 for 12/31 DONE 1/1 morning by the bets agent; 10:07 routine: do not regrade 12/31, only the morning build). 9 games, ESPN, FT counts: first points Diabate (SA@CHA; SA won the tip), Burries FT (MIL@ATL), Mobley (LAC@CLE), Bane (ORL@IND), Cam Johnson FT (DEN@MIN), Sabonis (BKN@SAC), Jalen Green (LAL@NO), Giannis jumper (MIA@OKC), Dadiet layup (NY@PHX). Play list 0-2 (Wemby, Bam L; Giannis #2 W). #1 1 of 9 (Sabonis); top 3 6 of 9 (#2 Burries, Mobley, Bane, Giannis; #3 Jalen Green); 11/4 to 12/31: 134 of 344 (39%). Tip winner scored first 3 of 9; expected jumpers missed in LAL@NO (Cooper vs Queen) and OKC (Mara). Combos 0 hits in every group (37). DD graded (Luka, Giannis, Towns W). Tim's money: known stakes 53 bets 6-47, $68.80 staked, $64.42 back, -$4.38 (wins Burries, Mobley, Bane, Giannis x2 straights, Bane+Giannis $0.10); Groups A and C 0-20, stake unconfirmed; team FB 3-legs 0-4. COMMITS 12/31 = 8b534e4; caches refreshed without a tab build. Lesson: our #2 picks carried the night as straights; parlay groups sharing one leg (LAL, SA, MIN) all died together.
- 12/31 12:31 PM (step 2, SA@CHA 1:00): NBA lineups feed and RotoWire still Expected, both fives unchanged, no questionable starters. Wembanyama jumps vs Diabate, tip SA 72% unchanged; top 3 Wembanyama / Vassell / Castle unchanged. No rebuild, no chart changes. Tim placed Wemby $2, Vassell $2 and 6 two-legs on them: all stand.
- 12/31 7:35 PM (step 2, LAL@NO and MIA@OKC 8:00): Kessler OUT (Mamukelashvili jumps), MPJ and Zion OUT (McGowens, Bey Q start), Jordan jumps for NO: tip flips LAL 57 -> NO 60.0%, LAL@NO meets the play-list rule at the line (#1 Luka 18.2% +448, was 22.1%). Fears #2 13.5%, Green #3 12.4%; Reaves 12.2 -> 10.1%. MIA@OKC unchanged (Hardaway OUT, bench). DEN@MIN first points Cameron Johnson FT (MIN won tip): LaMelo/McDaniels straights and all Wolves 2-legs dead.
- 1/1 10:10 AM (STEP 0, morning build only; 12/31 already graded): 6 games (SA@WSH 5:00, ORL@DET 7:30, LAC@TOR 7:30, PHI@MIL 8:00, DAL@HOU 8:30, BOS@UTAH 9:30). ESPN estimate fives, no lineups file yet. Tips calibrated: SA 74 (Wemby vs Sarr), ORL 62, HOU 56, TOR 52, MIL 51, BOS 50. Early play list SA@WSH only (Wemby 25%, fair +301); ORL 62 but #1 Reed 14% (under 16%). OUT: Fox, Barnes, Jaquez, Kyrie, Collins; Flagg DTD. Tab not pushed (STEP 1 at 4:00, STEP 2 at 4:30 already scheduled by Jarvis).
- 1/1 4:05 PM (step 1): 6 games; NBA lineups feed expected fives (SA Harper/Bryant/Barnes/Vassell/Wemby: Castle, Champagnie rest). Tips cal: SA 74, ORL 61, TOR 52, MIL 51, HOU 51, BOS 50. Play list SA@WSH only (Wemby 26.0% +284; Tim placed Wemby $10 +300, Vassell $5 +650). ORL 61 but #1 Duren 15.2%. Tim grid outline out/grid_2027-01-01.md: early / late / early+late combo 2x2x2 sets, pools = top 2 per game, 68 x $0.10. Q: Sarr, Riley, Poeltl, Quickley, Rollins (not on FD board). HellRaiser/Jason ranks filled. Tab built locally, not pushed.

## Tim vs model log (first basket)

Tim's picks come from his own read of the StarTool card (not just its star), so the Tim column tests how he uses StarTool's data; the StarTool column is its star/bomb as printed.

On game days Tim sends the StarTool Analytics "Game Script" card for each game (tip %, player model %, star/bomb). Save it to out/startool/<date>-<game>.jpg, note the numbers in that day's run file, and when grading add a row per game here: who scored first, Tim's picks, StarTool's top, our model's picks, hits.

| Date | Game | Scored first | Tim | StarTool top | Our model | Tim hit | Model hit |
|---|---|---|---|---|---|---|---|
| 10/22 | CLE @ PHI | Jarrett Allen (CLE won tip; first shot Allen, made) | Mobley, Mitchell | Mitchell | Mobley, Brown, Mitchell | No | No |
| 10/22 | DEN @ OKC | Cason Wallace (OKC won tip; first shot Wallace three, made) | Gordon, Murray | SGA (Jokic for DEN) | Murray, Jokic, Wallace | No | Yes (Wallace +1100) |
| 10/23 | CHI @ MIL 4:00 | Jalen Smith CHI (CHI won tip; first shot Smith layup, made). MIL first: Myles Turner | Rollins, Kuzma (changed from Herro, Turner) | Powell / Herro | Jaquez Jr. | No | No |
| 10/23 | NY @ BOS | Jayson Tatum BOS (NY won tip; first shot Bridges, missed) | (none sent) | Brunson / Tatum | Paul George | - | No (StarTool star hit) |
| 10/23 | ATL @ CHA | Moussa Diabate CHA, center (ATL won tip; Diabate first shot, made) | (none sent) | Alexander-Walker / Miller | Brandon Miller | - | No |
| 10/23 | DAL @ IND | Daniel Gafford DAL, center (IND won tip; first shot Nembhard, missed) | (none sent) | Flagg / Haliburton | Zubac | - | No |
| 10/23 | MIN @ ORL | Jaden McDaniels MIN (ORL won tip; first shot F. Wagner, missed) | (none sent) | Edwards / Banchero | Bane | - | No |
| 10/23 | TOR @ WSH | RJ Barrett TOR (WSH won tip; first shot Young, missed) | (none sent) | Leonard / Davis (bomb Barrett hit) | RJ Barrett (pre-fix; post-fix top was Leonard) | - | Yes, Barrett +800 |
| 10/23 | DET @ MIA | John Collins DET (MIA won tip; first shot Klay Thompson, missed) | (none sent) | Cunningham / Giannis (bombs Duren, Adebayo missed) | Adebayo | - | No |
| 10/23 | HOU @ SA | Alperen Sengun HOU, center (SA won tip; first shot Harper, missed) | (none sent) | Durant / Wembanyama (bomb Sengun hit) | Wembanyama | - | No |
| 10/23 | NO @ UTAH | Ace Bailey UTAH (UTAH won tip; first shot Bailey, missed; scored on UTAH's second shot) | (none sent) | Murphy / Markkanen (bombs Zion, K. George missed) | Jaren Jackson Jr. | - | No |
| 10/23 | MEM @ GS | Zach Edey MEM, center (MEM won tip; Edey first shot, dunk off Jerome assist) | (none sent) | Jerome / Curry (bombs Coward, Podziemski missed) | Ty Jerome | - | No |
| 10/23 | LAC @ LAL | Austin Reaves LAL (LAL won tip; first shot Kessler, blocked) | (none sent) | Garland / Doncic (bomb Reaves hit) | Kessler, Doncic | - | No |
| 10/23 | POR @ SAC | Keegan Murray SAC (POR won tip; first shot Lillard, missed) | (none sent) | Lillard / LaVine (bombs Avdija, Sabonis missed) | Sabonis (pre-fix), Morant (post-fix) | - | No |
| 10/24 | MIA @ CHA 6:00 | Bam Adebayo MIA (center) | Giannis, Adebayo (from StarTool allow ranks) | Giannis / Miller (bombs Adebayo, Knueppel) | Adebayo | Yes (Adebayo) / StarTool star No (bomb Adebayo hit) | Yes |
| 10/24 | BKN @ CLE 7:30 | Peyton Watson CLE | Mitchell, Allen (from StarTool allow ranks) | Porter Jr. / Mitchell | Mobley (center: Allen) | No / StarTool star No | No |
| 10/24 | MIL @ PHI 7:30 | Dean Wade PHI | (none sent) | Herro / Maxey | Jaylen Brown | - / StarTool star No | No |
| 10/24 | WSH @ CHI 8:00 | Trae Young WSH | Kyshawn George, Sarr, Powell (from StarTool allow ranks) | Davis / Powell | Jalen Smith | No / StarTool star No (bomb Young hit) | No |
| 10/24 | SA @ DAL 8:00 | De'Aaron Fox SA | Wembanyama, Fox (from StarTool allow ranks) | Wembanyama / Flagg (out) | Wembanyama | Yes (Fox) / StarTool star No (bomb Fox hit) | No |
| 10/24 | HOU @ ATL 8:30 | Dyson Daniels ATL | Okongwu, Jabari Smith, Sengun (from StarTool allow ranks) | Durant / Alexander-Walker | Sengun | No / StarTool star No | No |
| 10/24 | NO @ DEN 9:00 | Aaron Gordon DEN | Murray, Jokic (from StarTool allow ranks) | Murphy / Jokic | Murray (center: Jokic) | No / StarTool star No | No |
| 10/24 | GS @ PHX 10:00 | Yaxel Lendeborg GS | Booker, Miles Bridges (from StarTool allow ranks) | Curry / Booker | Jalen Green | No / StarTool star No (bomb Lendeborg hit) | No |
| 10/25 | LAL @ UTAH | Luka Doncic (first shot, made) | Doncic, Ziaire Williams | Doncic / Markkanen | Kessler, Doncic | Yes (Doncic) | Yes (Doncic) |
| 10/25 | IND @ BKN | Ivica Zubac IND, center (first shot Siakam, missed) | Siakam, Nembhard, Randle | Siakam / Porter Jr. | Porter Jr., Zubac | No | Yes (Zubac) |
| 10/25 | ORL @ NY | Jalen Brunson NY (first shot W. Carter, missed) | F. Wagner, Suggs | Banchero / Brunson (StarTool star hit) | - | No | - |
| 10/25 | TOR @ MIN | Rudy Gobert MIN, center (first shot Barnes, missed) | Leonard (DNP), Barrett | Leonard / Edwards | Edwards | No | No |
| 10/25 | LAC @ OKC | Isaiah Jackson LAC, center (first shot, made) | SGA, Jalen Williams, Hachimura | Garland / SGA | Cason Wallace | No | No |
| 10/25 | DET @ PHI | John Collins DET (first shot Robinson, missed) | Ausar Thompson, Edgecombe, Jaylen Brown | Cunningham / Embiid | Jaylen Brown | No | No |
| 10/25 | MEM @ SAC | Zach LaVine SAC (first shot, made; StarTool bomb hit) | Sabonis, Hunter | Jerome / Acuff Jr. | Ty Jerome | No | No |
| 10/28 | MIA @ ATL | Bam Adebayo MIA, center (first shot, made) | Adebayo (placed our list) | Giannis / Alexander-Walker (bomb Adebayo hit) | Adebayo | Yes | Yes |
| 10/28 | WSH @ CLE | Alex Sarr WSH (first shot Watson CLE, missed) | - | Davis / Mitchell | - | - | - |
| 10/28 | CHA @ DET | Naz Reid CHA (first shot Collins DET, missed) | Miller, Reed | Miller / Cunningham | Miller, Reed | No | No |
| 10/28 | PHI @ IND | Pascal Siakam IND (first shot Edgecombe, missed) | - | J. Brown / Siakam (StarTool star hit) | - | - | - |
| 10/28 | ORL @ TOR | Wendell Carter Jr. ORL, center (first shot, made) | - | Bane / Barrett | - | - | - |
| 10/28 | NY @ CHI | Caleb Wilson CHI (first shot Brunson, missed) | - | Brunson / Powell (bomb C. Wilson hit) | - | - | - |
| 10/28 | HOU @ MIL | Tyler Herro MIL (first shot VanVleet, missed) | - | Durant / Herro (StarTool star hit) | - | - | - |
| 10/28 | GS @ MIN | Jaden McDaniels MIN (first shot Green, missed) | - | Curry / LaMelo | - | - | - |
| 10/28 | DEN @ NO | Jamal Murray DEN (first shot, made) | Murray | Jokic / Murphy (bomb Murray hit) | Murray | Yes | Yes |
| 10/28 | SA @ UTAH | De'Aaron Fox SA (first shot, made) | Wembanyama | Wembanyama / Markkanen (bomb Fox hit) | Wembanyama | No | No |
| 10/28 | OKC @ DAL | Cooper Flagg DAL (first shot A. Mitchell, missed) | Ajay Mitchell | SGA / Flagg (StarTool star hit) | Ajay Mitchell | No | No |
| 10/28 | LAL @ LAC | Matisse Thybulle LAL (first shot, made); Doncic DNP | Doncic (void), Kessler | Doncic / Garland | Doncic (void), Kessler | No | No |
| 10/29 | CLE @ ATL | James Harden CLE, driving layup (rim) at 10:27 (first shot Watson three, missed; first points Mobley FTs) | (none sent) | Mitchell / NAW (bomb Harden hit) | Allen, Mobley; method Allen rim | - | No |
| 10/29 | SAC @ NO | Trey Murphy III NO, running dunk (rim) (first shot Hunter, missed) | (none sent) | Acuff / Murphy (StarTool star hit) | Sabonis, LaVine; method Sabonis rim, Zion rim | - | No |
| 10/29 | MEM @ POR | Zach Edey MEM, center, dunk (rim) off Boozer (first shot Camara three, missed) | (none sent) | Jerome / Avdija | Jerome, Coward; method Jerome j2, Coward 3 | - | No |
| 10/30 | CHA @ WSH | Dennis Schroder CHA, 3 (CHA won tip; first shot Schroder, made) | - | Miller / Davis | Anthony Davis | - | No |
| 10/30 | CHI @ BOS | Jayson Tatum BOS, rim (BOS won tip; first shot Tatum, made) | - | Powell / Tatum (StarTool star hit) | Paul George | - | No |
| 10/30 | DET @ BKN | Michael Porter Jr. BKN, rim (BKN won tip; first shot, made) | - | Cunningham / Porter Jr. (StarTool star hit) | Paul Reed | - | No |
| 10/30 | NY @ PHI | OG Anunoby NY, 3 (NY won tip; first shot Towns, missed; first points Embiid FTs) | - | Brunson / J. Brown | Tyrese Maxey | - | No |
| 10/30 | ORL @ TOR | Scottie Barnes TOR, j2 (TOR won tip; Barnes missed first shot, scored next) | - | Bane / Barrett | Wendell Carter Jr. | - | No |
| 10/30 | IND @ MIA | Bam Adebayo MIA, center, rim (MIA won tip; first shot, made) | - | Siakam / Giannis (bomb Adebayo hit) | Bam Adebayo | - | Yes (fair +416) |
| 10/30 | HOU @ DAL | Fred VanVleet HOU, j2 (DAL won tip; Capela jumped for HOU, Sengun out) | - | Durant / Flagg | Kevin Durant (Sengun void) | - | No |
| 10/30 | LAC @ MIN | LaMelo Ball MIN, 3 (MIN won tip; first shot, made) | - | Garland / LaMelo (StarTool star hit) | Jaden McDaniels | - | No |
| 10/30 | LAL @ GS | Brandin Podziemski GS, rim (GS won tip, our LAL 96% missed; first shot, made) | - | Doncic / Curry | Walker Kessler | - | No |
| 10/30 | DEN @ PHX | Miles Bridges PHX, j2 (PHX won tip; first shot Brooks, missed) | - | Jokic / Booker | Nikola Jokic | - | No |
| 11/5 | ORL @ PHX | Devin Booker PHX, free throws (first shot Brooks, missed; first FG Bane) | Carter, Wagner (our list) | Bane / Booker (StarTool star Booker hit) | Carter, Wagner | No | No |
| 11/5 | MIA @ GS | Andrew Wiggins MIA, j2 (first shot, made) | Bam, Wiggins (+750) | Giannis / Curry | Bam, Giannis (Wiggins third, fair +835) | Yes (Wiggins) | No |
| 11/6 | WSH @ ATL | Nickeil Alexander-Walker ATL, 3 (first shot K. George, missed) | - | Davis (OUT) / NAW (StarTool star hit) | Sarr (row); two-slot ATL NAW 1st-shot | - | No (two-slot yes) |
| 11/6 | BOS @ CHA | Jayson Tatum BOS, 3 (first shot C. White, missed) | - | Tatum / Miller (StarTool star hit) | Tatum | - | Yes (fair +686) |
| 11/6 | PHI @ CLE | VJ Edgecombe PHI, rim (first shot Merrill, missed) | - | Brown / Mitchell | Allen | - | No |
| 11/6 | UTAH @ DAL | Lauri Markkanen UTAH, 3 (first shot Flagg, missed) | - | Markkanen / Irving (StarTool star hit) | Markkanen | - | Yes (fair +713) |
| 11/6 | OKC @ MEM | Jared McCain OKC, j2 (first shot Edey, missed) | - | SGA / Jerome | Jerome | - | No |
| 11/6 | TOR @ MIL | Jaime Jaquez Jr. MIL, rim (first shot Barrett, missed) | - | Barrett / Herro (bomb Jaquez hit) | Barrett (row); two-slot MIL Jaquez 1st-shot | - | No (two-slot yes) |
| 11/6 | MIN @ NO | Karlo Matkovic NO, 3 (first shot D. Murray, missed) | - | LaMelo / Zion | Kuminga | - | No |
| 11/6 | POR @ LAL | Luka Doncic LAL, j2 (Luka missed first shot, scored next) | - | Avdija / Doncic (StarTool star hit) | Doncic | - | Yes (fair +407) |
| 11/6 | SA @ SAC | De'Aaron Fox SA, rim (first shot, made) | - | Wembanyama / Acuff (bomb Fox hit) | Wembanyama (row); two-slot SA Fox 2nd-chance | - | No (two-slot yes) |
| 11/7 | DEN @ IND | Pascal Siakam IND, 3 (IND won tip; first shot Nembhard, missed) | - | Jokic / Siakam (StarTool star Siakam hit) | Jokic (row); two-slot IND Nembhard / Zubac | - | No |
| 11/7 | BKN @ ATL | Nolan Traore BKN, j2 (ATL won tip; first shot Flemings, missed) | - | Porter Jr. / NAW | Porter Jr. | - | No |
| 11/7 | NY @ CLE | Evan Mobley CLE, free throws (CLE won tip; Towns shooting foul; first FG Brunson) | - | Brunson / Mitchell | Mobley | - | Yes (fair +492, FT rule) |
| 11/7 | WSH @ OKC | Aday Mara OKC, j2 putback (OKC won tip, Mara jumped, not Hartenstein; first shot SGA, missed) | - | Young / SGA | A. Mitchell | - | No |
| 11/7 | ORL @ GS | Stephen Curry GS, rim (ORL won tip; first shot Black, missed) | - | Bane / Curry (StarTool star hit) | Carter (row); two-slot GS Curry 2nd-chance | - | No (two-slot yes) |
| 11/7 | HOU @ PHX | Alperen Sengun HOU, j2 (HOU won tip; Sengun blocked, scored next) | - | Durant / Booker (bomb Sengun hit) | Brooks (row); two-slot HOU Sengun 1st-shot | - | No (two-slot yes) |
| 11/7 | SA @ POR | Victor Wembanyama SA, 3 (SA won tip; Wemby missed first shot, scored next) | - | Wembanyama / Avdija (StarTool star hit) | Wembanyama | - | Yes (fair +317) |
- 11/6: 10:07 refresh. Injury recheck at 10:10 AM ET: no changes (Davis, Jalen Johnson, Diabate, Allen, Watson, Barnes still questionable and in RotoWire's expected fives; Knueppel out). Rebuilt with the 6:25 AM lineups file, chain model; picks unchanged. Bets rows 690-703 (9 first basket, 3 threes, 2 points), all "Pick".
- 11/6 5:40 PM: WSH @ ATL rerun. Davis and Jalen Johnson off the FanDuel board (ESPN: Johnson out, Davis questionable), treated OUT. WSH five Young, George, Dybantsa, Sarr, Ayton (Ayton jumps); ATL five Flemings, NAW, Daniels, Dort, Okongwu. Tip WSH 70%. Top Sarr 14% (+619). Board check: all 10 SKIP (none at take-at = fair x1.2). Bets row 692 changed from Davis to Sarr.
- 11/6 5:50 PM: TOR @ MIL rerun. Barnes off the FanDuel board, treated OUT; Collin Murray-Boyles starts. Tip TOR 78% (Poeltl vs Turner). Top Barrett 16% (+528), Murray-Boyles 16% (+529). Board check: all 10 SKIP (Barrett and Murray-Boyles +650 beat fair, miss take-at +654/+655). Bets row 693 changed from Barnes to Barrett.
- 11/7 4:30 PM: DEN @ IND recheck. RotoWire and ESPN: both fives unchanged (Oubre starts, no tag; IND out Haliburton, Furphy, Sheppard; DEN out Strawther). No rerun. Tip DEN 55%. Bets row 704 (Jokic) note updated.
- 11/7 7:00 PM recheck (RotoWire + ESPN): ATL Jalen Johnson off injury list, starts for Dort; CLE Meleek Thomas starts for Proctor (Allen OUT, Watson in); ORL Bane OUT, da Silva starts; IND confirmed Braden Smith for Oubre (after 5 PM tip). Sharpe, Draymond, Santos DTD but in RotoWire five; WSH Ayton (Davis OUT); OKC Kenrich Williams. Reran chain: MPJ +662, Mobley +492, Carter +387. Rows 705, 706, 708, 713 updated. PHX: RotoWire lists Ighodaro, not Maluach (not rechecked at 7).
- 11/7 8:30 PM recheck: PHX Ighodaro starts and jumps (RotoWire; also started 11/6), not Maluach. Tip PHX 70% -> 57%. Brooks +629 -> +716 (row 709). SA @ POR unchanged (row 710 note).
- 11/6 6:30 PM recheck (ESPN + RotoWire): Davis officially OUT. BOS @ CHA: Diabate OUT, Kalkbrenner starts and jumps; tip flips to CHA 57%; Reid top 14% (+607); Tatum +615 -> +686 (row 695). OKC @ MEM: Caruso starts for Aday Mara; Jerome +620 -> +606 (row 696). PHI @ CLE (Allen, Watson still questionable, in RotoWire five), UTAH @ DAL, MIN @ NO (Murphy off injury list): no change. RotoWire lists Coulibaly, not Ayton, for WSH; kept the FanDuel board five.
- 11/6 9:30 PM recheck (ESPN + RotoWire, expected lineups): POR @ LAL no change. SA @ SAC: De'Andre Hunter OUT, Malik Monk starts; Wembanyama +296 -> +297 (row 690); SAC chances up slightly (LaVine +1279, Sabonis +1152).
- 11/6 results: nothing placed (all "Pick"). First basket picks 3-6 (Doncic +407, Tatum +686, Markkanen +713 fair; all 3 were their team's 1st-shot pick). Props 2-3: Doncic 4+ threes W (5), LaMelo 3+ threes W (3), Miller 3+ L (0), Maxey 25+ L (17), Brown 25+ L (20). 3-way first-scorer check, top 2 per team (4 names per game): chain two-slot 6/9 (NAW, Tatum, Markkanen, Jaquez, Doncic, Fox), @NBAFirstBasket cheat sheet by 1st Bsk 5/9 (NAW tied 2nd), StarTool star 4/9 (plus bombs Jaquez, Fox). No free-throw first points; 6 of 9 first shots missed. Missed: Edgecombe, McCain, Matkovic (0% on the cheat sheet), all role players. NHL shortlist: anytime goal 2-2 (Kaprizov, Gauthier), first goal 1-2 (Quinn hit), 3+ SOG 6-1, SOG parlays 4-1.
- 11/7 results: nothing placed (all "Pick"). First basket picks 2-5 (Wembanyama +317; Mobley +492 won on FTs: Towns fouled him on CLE's first trip, Brunson had the first FG, so the FT rule decided it). Props 3-1: Curry 4+ threes W (5), MPJ 3+ W (3), NAW 3+ L (2), Brunson 25+ W (31). 3-way first-scorer check, top 2 per team (two-slot after rechecks): chain 4/7 (Mobley, Curry, Sengun, Wembanyama), @NBAFirstBasket cheat sheet by 1st Bsk 5/7 (Siakam, Mobley, Curry, Sengun, Wembanyama), StarTool star 3/7 (Siakam, Curry, Wembanyama; plus bomb Sengun). Tips: our favorite won 4 of 6 (missed DEN 55%, PHX 57%; BKN @ ATL 50/50); expected jumpers 4 of 4 (Mobley, Ighodaro, Draymond, Sarr); OKC started Aday Mara over Caruso and Mara jumped and scored first (we had Hartenstein jumping); tip winner scored first 5 of 7. 1 FT first points; 6 of 7 first shots missed. Missed scorers: Siakam, Traore (bench-level role player), Mara (not in our five). Parlays (shortlist): NBA 1-3 (Curry + MPJ hit), NHL 1-3 (3-leg Kaprizov / Tkachuk / Caufield hit). NHL: SOG 6-2, anytime goal 1-3 (Draisaitl 2 G), first goal 0-3. Soccer 9-4-1 (Guirassy did not play, Void).

- 11/8 (Tim): add Team first basket scorer picks (FanDuel market) to every slate; see bets.md.
- 11/8 results (all "Pick", nothing placed): first basket 0-6 plus Doncic Void (DNP). Scorers: Okoro (CHI), Reaves (LAL), LaMelo (MIN), C. Martin (DAL), Burries (MIL), Murphy (NO), Acuff (SAC). Props 4-0 (MPJ 4 threes, LaMelo 4, Maxey 27, Giannis 29), Doncic 4+ threes Void (DNP). Rows 761-772. Top 2 per team scorers: chain 3/7 (LaMelo, Burries, Murphy), @NBAFirstBasket sheet 2/7 (Reaves, LaMelo), StarTool star/bomb 4/7 (Reaves, LaMelo, Murphy, Acuff). Tips: our favorite won 5 of 7 (missed LAL 80% and MIA 83%: Reed beat Kessler; Cardwell, not Sabonis, jumped for SAC); tip winner scored first 2 of 7 (SAC, MIN). Expected jumpers 6 of 7 (SAC Cardwell).
- 11/9 (8 games): RotoWire expected fives at 1:50 PM ET (`data/lineups_2026-11-09.json`), chain model. StarTool cards and cheat sheets (tip card 1 of 2 not sent) logged. Bets rows 773-801: 8 game first basket, 10 team first basket (SA, DEN, TOR, PHX, WSH top 2), Doncic and Curry 4+ threes, Booker and Durant 25+, plus NHL 3 SOG, 2 anytime goal, 1 first goal, 1 SOG parlay. Charts `out/charts/fb_2026-11-09.png`, `fb_tipteam_3way_2026-11-09.png`. Day-to-day: Doncic/Reaves, Davis, Allen, Jokic, Barnes, Quickley. StarTool CHA star B. Miller is OUT.
- 11/11 6:25 PM recheck (RotoWire + ESPN): OUT Markkanen (hand fracture), Turner (rest; Kel'el Ware jumps), Vassell (Champagnie starts), Powell (Okoro), Murphy III doubtful (Bey), Traore (Demin), Ajay Mitchell (Caruso), Paul George (Scheierman); NY Hart starts (confirmed) for Shamet; UTAH five Keyonte George (Q), Peterson, Green, Bailey, Hayes. Quickley, Murray-Boyles, Herro (Q) start. Reran chain: Wemby 29% +249, Luka 22% +351 (tip LAL 66% vs Ware). Bets rows 803-817 updated; team FB Markkanen -> Keyonte George, Turner -> Jaquez.
- 11/22 5:50 PM OKC@MIA rerun on official fives: Giannis, SGA, Mara OUT; Hartenstein vs Adebayo MIA 71%, added Adebayo $0.30, Portis $0.20, Klay $0.20 (Bets 1886-1888, team FB 1908-1911). Bets grid is full at row 1935: extend it before the next new rows.
- 11/27 results (graded 11/28; Bets tab full, graded in `out/play_list_2026-11-27.md` only): Tim placed MIA@NY only (Adebayo $1, Giannis $0.50, Towns $0.50, Adebayo Other $0.25), all L: Klay Thompson 3 scored first after NY won the tip (-$2.25). 9:30 games cancelled by Tim; tracking: NO@LAC (Zion layup) and GS@POR (Holiday 3) straights and method L; Klay - Three Point Field Goal W on paper (not placed, $0.10 at take +1,893). Top 3 held the scorer 3 of 11 (#1 Barnes, Jokic; #2 Doncic); 11/4 to 11/27: 66 of 165 (40%). Play-list games 0 of 3. Team first basket top 2: 10 of 22 teams. Tips: ours 5 of 10, PHI@IND a 50/50 no call (play list 1 of 3: Towns beat Adebayo at 74%, Clingan beat Bassey at 82%); StarTool 3 of 4 on its play-list cards (POR and SA right); expected jumpers right in the 3 play-list games; UTAH used Nurkic (listed OUT) and won the tip; tip winner scored first 6 of 11. Caches refreshed without a tab build; COMMITS 11/27 = 8824f4e; ST_TIP 11/27 added from the play list comparison line. Hot/cold through 11/27: top 3 66 vs 67.1, rank 1 21 vs 27.0, rank 3 23 vs 18.9, play list 13 vs 17.3 (7 days 4 vs 7.3); no 'real'; watch unchanged (Mara, Traore, Markkanen, Jaquez, Fox).
- 12/4 results (graded 12/5; Bets tab full, graded in `out/play_list_2026-12-04.md` only): play list SA@DAL Wembanyama $0.50 and Fox $0.25 L (DAL won the tip, Gafford over Wembanyama at our 94%; Castle 2-pt jumper first). Method longshots 0-2. Streaks 2: Maxey 15 pts (Higher 23.5) L, Castle 3 threes (Higher 1.5) W. Top 3 held the scorer 1 of 2 (Maxey #2, FT first points; Edgecombe made the first FG); 11/4 to 12/4: 79 of 203 (39%). Tips: ours 1 of 2; expected jumpers 2 of 2; tip winner scored first 0 of 2. Caches refreshed without a tab build; COMMITS 12/4 = 5e8bf99.
- 12/5 results (graded 12/6; files only, Bets tab full): no first basket money (no 70% tip game). First points George jumper (BOS@DET, our #2) and Coward fadeaway (MEM@POR, not top 3). Top 3 1 of 2; 11/4 to 12/5: 80 of 205 (39%). Method longshots 0-4. Team first basket top 2: 2 of 4 (George, Avdija). Tips: ours 0 of 2 (DET, MEM won); expected jumpers 2 of 2; tip winner scored first 1 of 2. Streaks 2: Avdija 23 (Higher 22.5) W, Clingan 6 reb (Higher 11.5) L; Tim's Avdija U26.5 W. 1Q tracking (first night, proxy lines): BOS -1.5 L, Tatum O6.5 W (12), Morant O3.5 W (5): 2-1. Caches refreshed without a tab build; COMMITS 12/5 = f84d2d0.
- 12/6 results (graded 12/7; files only, Bets tab full): play list LAL@OKC Doncic $0.50 and Reaves $0.25 L (LAL won the tip at our 77% and scored first, LaRavia 3). Top 3 2 of 7 (Jokic #1, Durant #2); 11/4 to 12/6: 82 of 212 (39%). Method longshots 1-3 (Durant Other W). Team first basket top 2: 5 of 14. Tips: ours 5 of 7; expected jumpers 6 of 7 (Maluach for PHX); tip winner scored first 4 of 7. Streaks 2: Durant 15 (Higher 17.5) L, Ware 9 reb (Higher 10.5) L. DDs 5-9 (first night of the log). 1Q tracking 3-5, running 5-6. Caches refreshed without a tab build; COMMITS 12/6 = bb410d4 (final 7 PM rerun).
- 12/10 results (graded 12/11; files only, Bets tab full; no NBA 12/8-12/9): play list Carter L (CHI won the tip at our ORL 83%; Bane 3 first), Jokic W (fair +399); on paper +$1.00 at take-at. Method longshots 2-2 (Jokic Other, Bane 3PT W). Top 3 5 of 13 (#1 Adebayo, Jokic, Clingan; #2 Bane, Brooks); 11/4 to 12/10: 90 of 229 (39%). Team first basket top 2: 13 of 26. Tips: ours 7 of 13 (play list 2 of 4); tip winner scored first 7 of 13. Streaks 2: Towns reb L (10), Zion pts W (31). DDs 11-15, bet-eligible 4-4. 1Q 4-3 (12/7 graded 3-3), running 12-12. No combos (rule from 12/11). Caches refreshed without a tab build; COMMITS 12/7 = a8f3198, 12/10 = 0488941.
- 12/12 results (graded 12/13; files only, Bets tab full): play list Adebayo L (NY won the tip at our MIA 72%). Top 3 0 of 8; 11/4 to 12/12: 91 of 238 (38%). Tips: ours 3 of 8; tip winner scored first 8 of 8; expected jumpers 7 of 8 (PHI Barlow). Team first basket top 2: 7 of 16. Method 0-4, method combos 0-6, FB combos 0-13 (first night). Top guard 1 of 8 (G. Allen). Streaks 2 1-1 (Towns W, Trae L). DDs 8-8, bet-eligible 5-1. Tim's parlays: core 6-leg W (+$4.36), 15-leg L 13 of 15 (Maxey 2 ast, J. Johnson 1 reb in 9 min; -$5.00). REVIEW 12/13: 70%+ tip favorites won the tip 53 of 85 (62%) 11/4-12/12 vs about 80% priced (15 of 24 in the last 2 weeks); rank 1 first basket 30 of 235 (13%) vs 39.4 expected (17%). The top-end tip % is overconfident; candidate fix (not made, Tim to decide): shrink tip % above 60 toward 50 and re-test the 70% filter. COMMITS 12/12 = 3085b1d. Fix adopted 12/13 (Tim approved): "Tip calibration 12/13/26" above; play list now calibrated tip 60%+ and #1 chance 16%+.
- 12/16 results (graded 12/17; files only, Bets tab full): play list Bam Adebayo L (TAKE at FD +550, $0.50; MIA won the tip, Jaylen Wells 3 first), Wembanyama W at FD +430 (SHORT, not bet), Towns and Zubac L; rule bets 1 of 4. Top 3 7 of 13 (#1 Flagg, Doncic, Wembanyama; #2 Durant; #3 Mobley, G. Allen, Markkanen); 11/4 to 12/16: 99 of 257 (39%). Tips: play list 4 of 4; tip winner scored first 2 of 4. FB combos 0 of 13; method Doncic - Other W, combos 0 of 6. Team FB top 2: 9 of 52 picks (3 void). DD 9-17, Kessler bet L (FD -102). Streaks 2-0 (Towns 11 reb, SGA 27). rule_pass #1 since 12/13: 5 bets, 1 hit (20.0% vs 19.4%), +32% ROI on 4 priced. Caches refreshed without a tab build; COMMITS 12/16 = a861093.
- 12/18 6:35 PM (step 2, 7:00/7:30 games): NBA lineups feed all Expected. Davis OUT (Riley starts, Sarr jumps): NY@WSH tip WSH 52 -> NY 52. Carter OUT (Black starts, Bitadze jumps): ORL@BKN ORL 61 -> 56, off the 60%+ list. Play list unchanged (CHI@SA Wembanyama, SHORT). 4-leg FB combos rebuilt (Bam/Giannis for Carter). DD bets Diabate (+230 vs +142) and Kessler (+118 vs +103) TAKE. Streaks unchanged. Charts fb/combos/plan/team_fb re-rendered.
- 12/17 results (graded 12/18; files only, Bets tab full; no play list, no NBA bets placed): first points Ja Morant 11-ft fadeaway (POR@IND), Cooper Flagg FT (DAL@PHI), Nikola Jokic driving layup (ATL@DEN). Top 3 2 of 3 (#1 Flagg at FD +650, past take-at; #1 Jokic at FD +430, SHORT); 11/4 to 12/17: 101 of 260 (39%). Tips: ours 2 of 3 (POR, PHI right; ATL beat DEN); tip winner scored first 1 of 3. FB combos 0 of 8 (POR@IND legs lost), method 0 of 4 (Jokic scored on a layup, not Other), method combos 0 of 6. Team FB top 2: 3 of 12 (Flagg, Brown, Jokic). Top guard: Morant game W (FD +550, fair +811), 1 of 3. DD 4-2, no bets. Streaks 1-1 (Edgecombe 4 ast W; Morant 13 ast L), backup Barlow 2 pts L, Morez Johnson dropped (3 pts). No live parlays. rule_pass #1 since 12/13 unchanged: 5 bets, 1 hit. Caches refreshed without a tab build; COMMITS 12/17 = 78383e6.
- 12/18 results (graded 12/19; files only, Bets tab full): first points Ajay Mitchell, Kyshawn George, Poeltl FT, Markkanen, Bitadze, Merrill 3, Ingram, Sengun 3, Ware, Reaves FT, Jalen Green 3, Giddey. Top 3 5 of 12 (#1 Sengun, Bitadze, Markkanen; #2 Poeltl, Reaves; Duren DNP); 11/4 to 12/18: 106 of 272 (39%). Tim placed 8 three-leg FB parlays at $1 and 2 four-leg at $0.10, all L: -$8.20 (logged in props_track as placed Yes). Paper: FB combos 0 of 13, method 0 of 4, method combos 0 of 6, live parlays 0 of 4, team FB top 2 10 of 44, top guard 0 of 12. DD 11-13, Diabate and Kessler L (paper). Streaks 0-2 (Zion 20, Kessler 8 reb); backups SGA L, Garland W. Tip winner scored first 8 of 12. Tip-underdog #1 test (48 games): 12.5% vs 14.5% expected; best tip-favored swap 8.5% vs 12.7%. rule_pass #1: 56 graded, 19.6% vs 22.4%, since 12/13 6 bets 1 hit. Caches refreshed without a tab build; COMMITS 12/18 = a48224c.
- 12/23 results (graded 12/24; files only, Bets tab full; no NBA 12/24): play list Wembanyama L (SA won the tip, Danny Wolf 3 first; SHORT, not bet). Top 3 3 of 15 (#1 Booker, #2 J. Allen, #3 Reaves); 11/4 to 12/23: 111 of 291 (38%). Tips: ours 5 of 15 (P of 5 or fewer 5%); 60%+ 2 of 3 plus POR at 59.95% L; tip winner scored first 10 of 15. Tim's 14 placed $0.10 combos 0 of 14 (-$1.40). Method 1 of 28 (Booker - Other), method combos 0 of 6, FB combos 0 of 13, team FB top 2 8 of 58, top guard 1 of 15. Props 5-1. Streaks 1-1 (Towns W, Wemby 25 L). DD 9-20, bet-eligible 3-6, no bet. Gemini composite #1 0 of 15 vs ours 1 of 15. rule_pass #1: 57 graded, 19.3% vs 22.4%; since 12/13 7 bets 1 hit. Tip calibration check 12/24 (`tip-calibration-check-2026-12-24.md`): season calibrated 57.2% won vs 58.9% priced, no change to b; proposal: tip-favored combo legs from 60%+ teams only. Caches refreshed without a tab build; COMMITS 12/23 = 538d001.
- 12/24 (Tim): combo TEST split adopted (main unchanged; Tip 60%+ and Lower-tip lists, `combo_links.py`, `out/combo_test_log.csv`, 12/23 backfilled). Team FB recheck: logged % runs hot because it conditions on the team scoring first; fix team chain shrink 0.1 (`team-fb-recheck-2026-12-24.md`), Tim approved and switched the same day (`team_share`; old kept as `team_share_old`).
- 12/25 STEP 0: no NBA games 12/24 (ESPN 0 events); nothing ungraded (12/23 graded 12/24). rule_pass #1 57 graded, 19.3% vs 22.4% expected, ROI -12% at fd_odds. Combo test log: 1 night (12/23), 25 combos 0 hits (main 0 of 13, tip60 0 of 1, lowtip 0 of 1, mixed 0 of 10); too early, compare at about 30 nights. Christmas slate 5 games, first tip SA@NY 12:00 PM.
- 12/5 7:00 PM (step 2, BOS@DET, MEM@POR): feed and RotoWire still Expected, fives unchanged, no starter injuries. Tips BOS 54, POR 58: no plays. No pick, Streaks 2 or 1Q changes; charts not re-rendered.
- 11/29 3:00 PM (step 2, MIA@CLE, LAL@MEM, BOS@SA): feed still "Expected", fives unchanged; Stewart Q (if out, Hendricks jumps, LAL 84%). Tips MIA 52, LAL 89, SA 91. No pick or price changes; charts not re-rendered.
