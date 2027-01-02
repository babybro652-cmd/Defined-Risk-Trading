# bets memory

Dated bullets. Newest first. Keep under ~150 lines.

- 2026-12-04 · Built CS2 model (analysis/cs2). bo3.gg API works without a key; HLTV 403, Liquipedia 429. bo3.gg odds on finished matches are live (leak): use Elo or typed odds.

- 2026-12-05 · Tim: DAL (Gafford) won the 12/4 tip vs SAS (Wemby, our 94%). Treat as chance; NO model change. Monitor DAL tips (7/21 = 33% before 12/4; last 6 = 3/6) and Flagg as DAL team first scorer (4 of last 10). Revisit only if DAL keeps winning tips.
- 12/5: DAL won 12/4 tip again (Gafford over Wemby, model 94% Wemby). DAL tips now 8/22, last 7 = 4/7. Still monitor only (Tim 12/5).
- 12/6 DONE (sent 11:50, analysis/underdog/picks-2026-12-06.md): with the Sun 11:43 NFL inactives rerun, also build (1) an Underdog 6-pick pick'em, overs and unders, today's games (NFL props from our models, can mix NBA/CS2), and (2) 2 NEW Underdog Streaks entries (2 picks each to start). Send all together with the NFL results.
- 12/6 lesson (Underdog): if the app line is past our Higher-at/Lower-at cutoff, SKIP the pick and use a backup. Gibbs (103.5 vs 100.5) and Irving (93.5 vs 89.5) both lost; picks inside cutoffs went 3-0 on unders. Always tell Tim when a line is past the cutoff.
- 2026-12-07 · Built tested NBA DD model (analysis/nba/dd_model.py, dd_backtest.md). Bet only bigs, confirmed starters, model 35%+, spread under 10, take-at+; max 2 at $0.25. Backtest ROI uses ESTIMATED prices; DK 12/6 prices were all shorter than our fair. Tim's 12/6 DK DD parlay (Sengun+Ware+Kessler, $2) lost on Ware (8/9/1).
- Keep Your Million (Underdog, started 12/7): one pick at a time, next unlocks after that game; 20 picks within 60 days. Use our single best edge each time, split ~our chance (80/20 at 70%). Log: analysis/underdog/keep-your-million-2026-12-07.md
- 2026-12-09 · KYM pick 1 lost on both accounts (Barner 34 rec yds on 1 catch; Charbonnet 14 vs 13.5). Both at $200K. Lesson: low-target receiving unders die on one catch; use volume lines for big splits. Pick 2 proposed: Mason O47.5 rush (acct 1), Stevenson O59.5 rush (acct 2), 60/40 each.
- 12/9 NFL sheet push was partial to save usage: Notes, Defense, Week Shortlist (top 60). Scorers, Red Zone, Injuries tabs still show the prior push; push them on the next full run.

## 1/1/27 lessons (NBA first basket misses)
- Fading first-shot missers (Vassell type): worse in every walk-forward test (1,438 games). Don't re-test before the All-Star break.
- Backup pairs: two from the tip team (36% one scores first) beat tip #1 + other team #1 (28%). Keep same-team pools.
- Tip-team score-first bump: gain under 1 SE; live picks show no gap. Not adopted. Live log started (tipteam_live_log.csv); retest ~June 2027.
- Spurs: not overrated (scored first 67% vs 59% modeled); recent cold run is variance (~7%).
- Set tracking started 1/1 (data/set_track.csv): Early / Late / Combo, 2 and 3 legs.
