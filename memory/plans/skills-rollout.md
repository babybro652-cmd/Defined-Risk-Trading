# Skills rollout (built 12/24/2026, Tim approved turning recurring tasks into skills)

Status: 3 skills built and wired into the agents. **Applied 12/24 (Tim OK):** NBA routine trig_01RziLDjexK575ckWe7fgmNN now runs skill nba-first-basket; daily DRT wrapper trig_018iVyyt2hxJYqeCxqrn3DHU runs skill drt-trade-post for new trade media. Schedules unchanged, run without asking.
prompts below with `update_trigger` (prompt field only) after Tim says OK. Keep the old prompt text in this file's
"Old prompt" notes or the trigger history before replacing, so it can be rolled back.

## Built

| Skill | File | Used by |
|---|---|---|
| nba-first-basket | `.claude/skills/nba-first-basket/SKILL.md` | bets.md (Skills section) |
| drt-trade-post | `.claude/skills/drt-trade-post/SKILL.md` | drt.md (Read first) |
| excel-office-scripts | `.claude/skills/excel-office-scripts/SKILL.md` | personal.md (Skills section) |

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

## Proposed next skills (ask Tim which first)

1. `nfl-first-td`: Thu/Sat/Sun inactives first TD runs (cards, either-player, backup shift, nfl_track, log_prices). Three routines share it.
2. `cbb-daily-slate`: the 8:43 AM CBB slate (schedule check, picks 1 hr before first tip, injuries, chart).
3. `drt-daily-content`: the 5:02 AM DRT content run (Shorts footage-only, TikTok cards, comment-reply drafts, posted/skipped log).
4. `drt-friday-recap`: week's trades from posts/*-trade*.md + Blotato, labels (paper / eval / live), recap reel, hold for Tim.
5. `nhl-weekly-refresh` and `ucl-matchday`: weekly NHL tab + matchday UCL refreshes and grading.
6. `morning-brief` (personal): the weekday 5:27 AM brief format and sources.
7. `bet-slip-logging`: logging Tim's FanDuel slips across sports (model_track placed / odds, Bets rows, budget check).
