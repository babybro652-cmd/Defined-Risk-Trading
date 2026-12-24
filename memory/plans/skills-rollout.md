# Skills rollout (built 12/24/2026, Tim approved turning recurring tasks into skills)

Status: 3 skills built and wired into the agents. **Applied 12/24 (Tim OK):** NBA routine trig_01RziLDjexK575ckWe7fgmNN now runs skill nba-first-basket; daily DRT wrapper trig_018iVyyt2hxJYqeCxqrn3DHU runs skill drt-trade-post for new trade media. Schedules unchanged, run without asking.

## Built

| Skill | File | Used by |
|---|---|---|
| nba-first-basket | `.claude/skills/nba-first-basket/SKILL.md` | bets.md (Skills section) |
| drt-trade-post | `.claude/skills/drt-trade-post/SKILL.md` | drt.md (Read first) |
| excel-office-scripts | `.claude/skills/excel-office-scripts/SKILL.md` | personal.md (Skills section) |
| nfl-first-td | `.claude/skills/nfl-first-td/SKILL.md` | bets.md (Skills section), built 12/24 after the NFL audit |

## 1. NBA first-basket refresh (daily 10:07 AM ET), `trig_01RziLDjexK575ckWe7fgmNN`

Proposed prompt (replaces the long one; every step now lives in the skill):

```
Routine: NBA daily. Run skill nba-first-basket, STEP 0.
As Jarvis: check the ESPN NBA schedule for today. No regular-season games: reply with nothing and stop.
Otherwise spawn the bets agent to grade yesterday per the skill (STEP 0), then set the two send_later
messages from the skill (first tip minus 1 hour: "NBA: run the full pre-game job now (STEP 1). Run skill
nba-first-basket step1."; first tip minus 30 min: "NBA: official lineup rerun now (STEP 2). Run skill
nba-first-basket step2."), and post Tim the short STEP 0 line.
Tim's standing rules (11/20, 12/13): OUR MODEL only; play list = calibrated tip 60%+ AND #1 pick 16%+;
always share every Gambly link (TAKE or SHORT); one parlay link per combo. Halftime checks only for games
Tim bet in (skill HALFTIME). No push notification.
```

Why it is safe: the send_later messages no longer need "plus this whole prompt"; the skill file carries the steps.
Check after the first run: STEP 1 and STEP 2 fired at the right times, charts sent, grading line had `rule_pass #1`.

## 2. DRT trade posts (no routine of their own)

Trade uploads come in through the Jarvis chat or the daily DRT content run (prompt store
`trig_01NkNxxc7neQATLrTifB42kv`, disabled; the routine fires into Jarvis). Proposed one-line addition to that
prompt's trade-media step, replacing any inline trade-post steps there:

```
New trade screenshots or recordings in DRT Phone since the last posts/*-trade*.md: run skill drt-trade-post
(build reel + captions, hold for Tim's go; never schedule a trade post without it).
```

Friday recap (`trig_01CgC1RonbscetrWJhFAWLZp`, disabled store): no change needed now; the skill writes the
"Friday recap: include these trades" line it reads. Candidate for its own skill (below).

## 3. Excel Office Scripts (no routine)

Nothing to change. Jarvis hands PIT / work Excel tasks to the personal agent, which reads the skill.

## 4. NFL routines -> skill nfl-first-td (built 12/24, Tim approved the audit fixes; NOT applied yet)

Jarvis applies these with `update_trigger` (prompt only; schedules unchanged; each runs on schedule without asking Tim).
Fixes folded in (audit 4): Tuesday adds the data refresh, `nfl_track.py grade`, `td_model_test.py`, `model_audit.py`,
`live_parlay.py grade`; Saturday 10:47 compares against the picks file, not the full Bets tab; the old "BET only at
take-at or longer" line is replaced by the 12/24 price rule.

**Tue 9:52 AM, `trig_01QRV4U9rmQGLwzAHUzmAxP9` (NFL tracker weekly update)**
```
Routine: NFL Tuesday. Run skill nfl-first-td, TUESDAY step (.claude/skills/nfl-first-td/SKILL.md holds every step and rule).
As Jarvis: if the NFL regular season is over (after Week 18 grades), tell Tim once and disable this routine.
Otherwise spawn the bets agent for the week just finished (incl. MNF): first_td_data.py --download, build_tracker.py and
push all 6 NFL Scorer Tracker tabs, nfl_track.py grade, live_parlay.py grade for each game date, model_track.py grade for
Tim's slips, td_model_test.py and model_audit.py (flag any z beyond +-2), first-look picks file for next week, commit and
push. Run on schedule without asking Tim first. Send Tim the short TUESDAY report. No push notification.
```

**Thu + Sat 3:23 PM, `trig_01QCBaqc6vLtu9KvsVKHG2rA` (NFL first TD rerun)**
```
Routine: NFL game-day run. Run skill nfl-first-td, GAME-DAY step (Thursday: TNF final if inactives are out, else
preliminary, rest of the week preliminary; Saturday: Saturday games final per their inactives, Sunday / MNF preliminary).
As Jarvis: if the NFL regular season is over, tell Tim once and disable this routine. Otherwise spawn the bets agent
for the current week, then set the skill's send_later for every game not yet final (about 90 min before kickoff:
"NFL final for <AWAY>@<HOME>: run skill nfl-first-td gameday final week N (only that game).").
Tim's standing rules (12/24): NFL picks bettable at any FanDuel price EXCEPT -300 or shorter; show take-at and TAKE/SHORT
as info on every line; every pick a tagged Gambly link (?utm_campaign=timwilliams), TAKE or SHORT; every combo ONE parlay
link; 2+ TD and combos small; receptions tracking only. Halftime checks only for games Tim bet in (skill HALFTIME).
Run on schedule without asking Tim first. Send Tim the cards and the short list. No push notification.
```

**Sat 10:47 AM, `trig_01AVJwStpYJySYzzoeNMQeBc` (NFL Saturday injury recheck)**
```
Routine: NFL Saturday injury recheck. Run skill nfl-first-td, SATURDAY step.
As Jarvis: if the NFL regular season is over, tell Tim once and disable this routine. Otherwise spawn the bets agent:
build_tracker.py --injuries-only for the remaining games and push Injuries / Week Shortlist / Notes, rec_shortlist.py
(receptions, tracking only), compare against the picks in analysis/nfl-picks-2026-wk<N>.md (not the Bets tab, it is
full) and flag drops. NFL price rule (12/24): bettable unless -300 or shorter. Run on schedule without asking Tim first.
Send Tim the short SATURDAY report. No push notification.
```

**Sun 11:43 AM, `trig_012HcpwcXaTkbGX9sqzyxBuS` (NFL Sunday inactives rerun)**
```
Routine: NFL Sunday inactives. Run skill nfl-first-td, SUNDAY step.
As Jarvis: if the NFL regular season is over or there are no Sunday games, reply with nothing and stop. Otherwise spawn
the bets agent for the 1 PM games once the ESPN inactives post (FINAL run, backup shift), list changes since Saturday,
flag any of Tim's placed legs now inactive, then set the skill's send_later for the 4 PM, SNF and MNF games (about 90 min
before each kickoff: "NFL final for <AWAY>@<HOME>: run skill nfl-first-td gameday final week N (only that game).").
Tim's standing rules (12/24): bettable at any FanDuel price EXCEPT -300 or shorter; take-at and TAKE/SHORT shown as info;
every pick a tagged Gambly link, TAKE or SHORT; every combo ONE parlay link; small stakes. Halftime checks only for games
Tim bet in. Run on schedule without asking Tim first. Send Tim the cards and the short list. No push notification.
```

Check after the first runs: Tuesday graded receptions (`nfl_props`) and printed the td_model_test / audit flags;
Saturday did not read the Bets tab; game-day finals came after "posted" inactives.

## Proposed next skills (ask Tim which first)

1. `cbb-daily-slate`: the 8:43 AM CBB slate (schedule check, picks 1 hr before first tip, injuries, chart).
2. `drt-daily-content`: the 5:02 AM DRT content run (Shorts footage-only, TikTok cards, comment-reply drafts, posted/skipped log).
3. `drt-friday-recap`: week's trades from posts/*-trade*.md + Blotato, labels (paper / eval / live), recap reel, hold for Tim.
4. `nhl-weekly-refresh` and `ucl-matchday`: weekly NHL tab + matchday UCL refreshes and grading.
5. `morning-brief` (personal): the weekday 5:27 AM brief format and sources.
6. `bet-slip-logging`: logging Tim's FanDuel slips across sports (model_track placed / odds, Bets rows, budget check).
