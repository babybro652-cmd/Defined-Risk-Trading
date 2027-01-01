---
name: nfl-first-td
description: Tim's weekly NFL process for the bets agent. TUESDAY tracker update + grading + model checks, GAME-DAY runs (Thu/Fri/Sat/Sun/Mon, preliminary then final after inactives about 90 min before kickoff) for first TD, either pairs, anytime TD, 2+ TDs and combos, the SATURDAY injury recheck, the SUNDAY inactives rerun with the backup shift, HALFTIME checks, and the Week 18 rest rule. Triggers on "run skill nfl-first-td", the Tue 9:52 / Thu-Sat 3:23 / Sat 10:47 / Sun 11:43 NFL routines, "NFL first TD", "inactives rerun", or any NFL picks / grading request.
argument-hint: "[tuesday | gameday <prelim|final> | saturday | sunday | halftime AWAY@HOME | week18] [week N]"
---

> PRICE RULE (Tim 12/31): never hold back, skip or pass a pick because of odds. Fair, take-at and TAKE/SHORT are info only. Only the NFL -300-or-shorter cutoff stays.

# NFL first TD: weekly process

Who runs what: Jarvis runs the schedule checks and the `send_later` calls; the **bets agent**
(`.claude/agents/bets.md`) does the builds, grading and charts. Detail lives in `analysis/nfl/README.md` (models,
backup fix, TD model test), `analysis/nfl/model-audit-2026-12-24.md` (verdicts) and `analysis/odds/README.md`.
This skill is the run order. If a rule here and bets.md disagree, bets.md wins; fix this file.
N = the NFL week being played (Week Shortlist week). Season 2026.

## Rules (read every run)

1. **NFL price rule (Tim 12/24, NFL only):** a model pick is BETTABLE at any FanDuel price EXCEPT **-300 or
   shorter** (-300, -350, -500 = SKIP). Tim: "If the bet is -300 or less on FanDuel then lets not take it."
   Take-at no longer blocks a bet. Other sports keep their take-at rules.
2. **Every pick shows:** our %, fair, take-at (fair decimal profit x1.2), FanDuel price, TAKE / SHORT, a value tag
   (VALUE = at or past take-at; FAIR = past fair, short of take-at; BELOW FAIR = shorter than fair) and a tagged
   Gambly link. Say plainly that BELOW FAIR prices expect to lose over time (audit: FD sits 11-23% under our fair).
3. **Share every link, TAKE or SHORT** (Tim 12/23). Tagged `?utm_campaign=timwilliams` (`unabated.tracked_link()`;
   `log_prices.py` and `ftd_combo_links.py` do it). Never hold a link back.
4. **Every combo gets ONE parlay link** with all legs: `analysis/odds/unabated.py` `parlay_link([line_ids], points)`
   (`ftd_combo_links.py` builds them). FanDuel only. Show it as a parlay only when status = `full_support`; else say
   which legs failed. Keep per-leg prices and links beside it.
5. **Stakes** inside the $20/day budget (bets.md, `analysis/bankroll.md`): first TD / either / anytime straights
   $0.50-1, 2+ TD $0.25, combos $0.10-$0.25. First TD is mostly luck; never promise wins.
6. **Bets tab is full** (row 1935). Log to files only (`analysis/nfl-picks-2026-wk<N>.md`, `out/nfl_track.csv`).
   If rows ever open: explicit `update_values` on A:H, **never J:K** (ARRAYFORMULA), **never append**, re-read the
   last ~80 rows first.
7. **Odds feed key:** scripts send `X-Api-Key: placeholder`; the proxy adds the real key. Never write a key.
8. **Unabated is slow** (about 37 s a call, 1 call per 5 s queued). Run `log_prices.py`, `ftd_combo_links.py`,
   `rec_shortlist.py`, `live_parlay.py` and `live_check.py` with `timeout: 600000` or `run_in_background`; never loop
   calls by hand, never kill it at 2 minutes. Either pairs are NOT on the free feed: Tim's app price is the check.
9. **Before every commit:** `git checkout -- analysis/nhl/out/shortlist.md` (`analysis/parlays.py` overwrites it)
   unless the NHL job made it today. `git add` only your files; never `git add -A` (shared tree).
10. No em dashes or filler words in anything Tim reads. Phone-friendly, short.

## Models and verdicts (audit 12/24, Tim approved)

| Model | Script | Verdict |
|---|---|---|
| First TD chain (#1, #2 per game) | `first_td_week.py` (`first_td_model.py`) | KEEP. Position multipliers (RB x1.09, WR x0.91, TE x1.11, QB x0.86) HELD OFF until the Week 18 recheck |
| Either pair (A or B) | `first_td_week.py` (P = pA + pB) | KEEP. App price only |
| Anytime TD v2 | `build_tracker.py` Week Shortlist (Play / Small stake) | KEEP. RB / goal-line QB first; WR/TE TDs small stake (+250 or longer per the 11/8 rule) |
| 2+ TDs | `make_ftd_cards.py` (Poisson, x0.90 WR/TE only) | SHOW + small bets ($0.25) |
| First TD and 2+ TD combos | `make_ftd_combos.py`, `ftd_combo_links.py` | SMALL ($0.10-$0.25). FD leg product averages 0.77x our fair |
| Receptions | `rec_shortlist.py` (shrunk Poisson since 12/24) | FIXED, TRACK ONLY. Not a parlay leg category |
| First scoring play | `first_score_model.py` | TRACK ONLY |
| Sides / totals | none | DROPPED (no model) |
| Tim's TD parlays over 2 legs, SGPs | n/a | NO MONEY (3-17, -72%) |
| Keep Your Million | Tim's boxes | Keep as is; wording rule below |

## TUESDAY 9:52 AM: tracker update + grading (week N-1 just finished incl. MNF)

1. `python3 analysis/nfl/first_td_data.py --download` (nflverse pbp, rosters, snaps, depth; rebuilds data/).
2. `python3 analysis/nfl/build_tracker.py --week <N-1>` (Week Shortlist = week N). Push all 6 tabs of NFL Scorer
   Tracker 2026 `1VPYeOtn3BGq4JYPiwkI_XfvVXCGyvg7nMhGGOzl2VTM`: `batch_clear_values` A2:AD500 per tab, then
   `update_values` A1 from `out/sheet_values.json`.
3. Grade (long timeout for live_parlay):
   ```bash
   python3 analysis/nfl/nfl_track.py grade --week <N-1>     # first TD, either, anytime, 2+ TD, combos, receptions
   python3 analysis/odds/live_parlay.py grade --date <D>     # each game date of week N-1
   python3 analysis/reports/model_track.py grade --sport NFL --model <model> --date <D> "Pick=W:actual" ...  # slips
   ```
   Results "W" / "L" / "Void" only. Healthy scratch / did not play = Void.
4. Model checks: `python3 analysis/nfl/td_model_test.py` and `python3 analysis/nfl/model_audit.py`. Flag any z beyond
   +-2 or any "RECHECK NOW" to Tim. After Week 18 grades: run the position multiplier recheck (audit fix #3).
5. Write the first-look file `analysis/nfl-picks-2026-wk<N>.md` (shortlist, softest defenses, injuries, last week's
   record and P&L on Tim's placed bets). Commit and push.
6. Tim: who scored among tracked players, risers / fallers, new injuries, softest defenses, first look, last week's
   record. "Final picks come on game day after inactives."

## GAME-DAY RUN (Thu 3:23 PM, Sat 3:23 PM, plus Fri / Sat / Mon / holiday games by send_later)

PRELIMINARY = before the game's inactives post. FINAL = after ESPN game-day inactives post, about 90 min before
kickoff (`out/first_td_status_wk<N>.csv` says the roster was "posted"). **Bet only off a FINAL run.**

1. `python3 analysis/nfl/build_tracker.py --week <N-1> --slate N --injuries-only` (Week Shortlist + injuries for the
   remaining games; push Injuries, Week Shortlist, Notes tabs).
2. `python3 analysis/nfl/first_td_week.py --week N` (chain model + `availability.py` + either pairs). Read
   `out/first_td_status_wk<N>.csv` (Hand check = yes: one soft reason for a 30%+ snap player, verify his team before
   betting it) and `out/anytime_status_wk<N>.csv`. Confirm starting QBs and any Questionable RB1 / WR1 by hand.
3. Cards and combos (all phone cards, 2 x 2 grid):
   ```bash
   python3 analysis/nfl/make_ftd_cards.py --week N        # first TD top 2 per team + 2 best 2+ TD; writes td2_wk<N>.csv
   python3 analysis/nfl/make_either_cards.py --week N     # either pairs + first TD table cards
   python3 analysis/nfl/make_ftd_combos.py --week N       # 2/3/4-leg first TD + 2-leg 2+ TD combos
   python3 analysis/nfl/ftd_combo_links.py --week N       # ONE parlay link per combo + FD leg prices (long timeout)
   ```
4. `python3 analysis/nfl/nfl_track.py plan --week N`, then `python3 analysis/odds/log_prices.py --sport nfl --date <D>`
   for each game date in the week (long timeout). Writes FD prices, market flags and bet links.
5. Report per game (tip: kickoff order): top 3 first TD and top either pair, anytime Play / Small stake, 2+ TD, each
   with %, fair, take-at, FD price, TAKE/SHORT, value tag, market flag (AGREE / DISAGREE / MKT HIGHER), link; SKIP
   anything -300 or shorter. Then combos (combined %, fair, take-at, FD product, ONE parlay link each; say the hit
   chance plainly) and injury changes. Mark PRELIMINARY or FINAL per game. Send all cards (SendUserFile via Jarvis).
6. Scheduling (Jarvis): for every game not yet FINAL, one `send_later` about 90 min before kickoff (after inactives):
   `NFL final for <AWAY>@<HOME>: run skill nfl-first-td gameday final week N (only that game).`
   Thursday run: TNF final, the rest preliminary. Saturday 3:23 run: final Sunday / MNF lists are still
   preliminary until Sunday inactives; Saturday games get their own send_later.
7. Commit and push.

## SATURDAY 10:47 AM: injury recheck

1. `python3 analysis/nfl/build_tracker.py --week <N-1> --slate N --injuries-only`; push Injuries, Week Shortlist, Notes.
2. `python3 analysis/nfl/rec_shortlist.py --week N` (receptions at FanDuel lines; logs every row to nfl_track as
   `nfl_props`, track only; long timeout).
3. Compare against the picks in `analysis/nfl-picks-2026-wk<N>.md` (NOT the Bets tab: it is full and stale). Flag
   drops: Out / Doubtful, QB changes, a starter's role change (teammate injury the market may price before us).
4. Tim: final TD shortlist with matchup and defense rank, receptions list (tracking only, not a bet), drops. Remind:
   bettable unless -300 or shorter, small stakes, Tim's TD parlays 2 legs max.

## SUNDAY 11:43 AM: inactives rerun (1 PM games; 4 PM / SNF by send_later)

1. Wait for the ESPN game-day inactives (about 90 min before kickoff). Run GAME-DAY steps 1-4 (FINAL). The backup
   shift (bets.md "NFL player status + backup shift") moves vacated usage on its own: RB next-up 85%; WR out 75% WR /
   25% TE; TE out 50% / 50%. No hand `--out` edits unless a source names a late scratch (`--out "Name"`).
2. List changes since Saturday: players dropped and why, picks that moved, new top picks.
3. Flag any leg of a slip Tim placed whose player is now inactive (voids refund).
4. 4 PM and SNF games stay PRELIMINARY: Jarvis sets their send_laters (GAME-DAY step 6). MNF: send_later Monday.

## HALFTIME (only games Tim bet in)

- When Tim sends a slip: log it (`model_track.py placed --sport NFL --model <model> --date D "Pick=0.50"` and his
  price with `model_track.py odds --model <model> ...`; always pass `--model`, see Name gotchas). Jarvis sets one
  `send_later` per game at kickoff + 95 min:
  `Halftime check: run python3 analysis/odds/live_parlay.py --sport nfl --games "<AWAY>@<HOME>" --with-check and send Tim the short result.`
- Legs and stakes: bets.md "HALFTIME LIVE PARLAYS"; never loosen them. Push Tim only if a hedge is worth it, a line
  is past take-at, or a live parlay qualifies. Skip games that end before it fires.

## WEEK 18

- Rest rule at the TOP of every Week 18 report: teams clinched with the seed locked get NO picks on QB / RB1 / WR1 /
  TE1 (first TD, anytime, either, props, Keep Your Million) until the rest plan is announced; then use the backups via
  the backup shift. Starters confirmed for a full game = normal.
- After Week 18 grades (Tuesday): position multiplier recheck with `td_model_test.py` + `model_audit.py`; report to Tim
  before turning anything on. If the season is over, the routines tell Tim once and disable themselves.

## Name-matching gotchas

- `model_track.py odds / grade / placed` match by substring across models: "Kyren Williams=+450" hits his first TD,
  anytime, 2+ TD, either and combo rows (it prints a WARNING). **Always pass `--model`.**
- Fixed pairs to watch: Javonte vs Jameson Williams, Kyren vs Chase Brown, D'Andre Swift (apostrophe), Bijan vs Brian
  Robinson. Check a new name's FD price against 4-5 other books in `market_check.csv` before trusting it.
- Team codes: ESPN LAR / WSH vs nflverse LA / WAS (`TEAM_FIX` / `ALIAS` in the scripts); JAC, LVR, OAK, SD aliases.
- `nfl_track.nm()` strips "(Q)" / "(D)" tags, "[Tim parlay leg]" tags, Jr / Sr / II / III suffixes and punctuation.
  2+ TD combo legs read "Name 2+ TDs (Q)" (grading fixed 12/24).
- Receptions rows read "Name Over 4.5 receptions"; graded from `data/games_<season>.json` catches.

## Keep Your Million

Lead with the side, one line per box, in dollars: "PICK: OVER. Over box: $27,300. Under box: $16,700." Never lead
with the split pair alone (reversed three times). Add "double-check Over shows the bigger number before you lock it."

## Commit

```bash
git checkout -- analysis/nhl/out/shortlist.md   # rule 9
git add analysis/nfl/out analysis/nfl/data analysis/odds/out analysis/nfl-picks-2026-wk<N>.md <files you changed>
git commit -m "NFL wk<N> <run>: <one-line result>"   # with the session trailers
git fetch origin main && git merge origin/main && git push origin claude/custom-jarvis-claude-8t99na
git push origin HEAD:main
```

## Report to Tim (via Jarvis)

Outcome first: per game the picks with price and link, then combos, then changes and what needs him (slips for
halftime checks, Keep Your Million boxes, balance). No push notification except a halftime hedge / line past take-at.
