---
name: drt-trade-post
description: Turn Tim's real trade screenshots or screen recordings (DRT Phone Drive folder) into one clean reel plus separate captions for DRT TikTok, Instagram, Facebook, Tim's personal TikTok and an optional YouTube Short. Reads the fills, hides private info, does the P&L math, builds the 30 fps reel with music, runs media and audio QA, then HOLDS for Tim's go. Triggers on "run skill drt-trade-post", "post this trade", "new trade in DRT Phone", a trade screenshot or recording, or "make the trade reel".
argument-hint: "[Drive file names or 'latest'] [date]"
---

# DRT trade post (screenshots / recordings -> reel + captions)

Built from the 12/23 (paper, recording) and 12/24 (eval, screenshots) runs:
`posts/2026-12-23-trade.md`, `posts/2026-12-24-trade.md`, `posts/media/2026-12-23-trade/cut.py` (video),
`posts/media/2026-12-24-trade/make.py` (screenshots). Copy the closest one and adjust boxes.

Where it overlaps, follow `.claude/skills/drt-content-engine/SKILL.md` (platform shapes, fact-check, grader,
uniqueness script, media QA, approval gate) and `.claude/agents/drt.md` (accounts, rules, music, Skool). This skill
adds the trade-specific steps and the order. Voice and verified facts: `brand-brief.md`.

**A trade post NEVER schedules or posts without Tim's explicit go.** Build everything, then hold.

## 1. Find the media

- Drive folder DRT Phone `1AhC1ehSV-m9XCLbpt0n6oE_cb0WgJ7zX` (support@ Drive, shared to babybro652@, anyone-with-link).
- Take only files added since the last trade post's source list (check the newest `posts/*-trade*.md`).
  Names: `Screen_Recording_<date>_<time>_TradingView.mp4`, `Screenshot_<date>_<time>_TradingView.jpg`,
  CapCut `lv_0_<timestamp>.mp4`.
- Download with `https://drive.usercontent.google.com/download?id=<ID>&export=download&confirm=t` into
  `posts/media/<date>-trade/src/`. Connector download stops at 10 MB. Never change sharing.
- CRT tracker sheets log indicator signals, not Tim's fills. They add no trades.

## 2. Read the fills (never invent)

- Read every screenshot / frame (contact sheet at 2 fps for video). Per trade: instrument, contracts ("2 @"),
  buy/sell arrows (blue up = buy, red down = sell), entry, exit, stop / target labels if drawn, chart timeframe.
- Put a table in the post file: #, bar, fills, points, $. Anything not visible = **unknown**, written as such
  (direction on a same-bar scalp, stop size, whether an exit was a stop). Never fill a gap with a guess, and never
  write reasoning Tim didn't give in his own words ("Never invent how Tim trades", drt.md).
- Earlier fills visible on the chart that aren't part of this post: list them and ask.

## 3. Account label

PAPER, EVAL or LIVE goes on every slide overlay and in every caption. Not visible = ask Tim. Never name the prop
firm, resets, PA-01 / PA-02, or any lost or blown account in public copy (internal notes only).

## 4. P&L math

- ES $50 per point, tick 0.25 = $12.50. MES $5 per point. Points x contracts x $ per point.
- Multi-trade: sum of sells minus sum of buys x contracts x $50 (holds whatever the pairing, if flat at the end).
- Say "before fees" until Tim gives the net; use his number when he does (12/24: +$1,300 gross, +$1,265 per Tim).
- Every number on screen and in captions must match the fills exactly.
- Internal-only check (never public): trades before 10 AM, count vs 1-2 a day, stop vs 3.5-4 pts, $1,000 day max.
  More than 2 trades is not a rule break while the day max holds. Don't call anything a rule break in copy.

## 5. Hide list (crop, blur or cover every frame)

- Account names / numbers, balances that identify an account
- Phone status bar (clock, notifications, app icons, music app titles)
- Chart time axis and crosshair date/time label; any clock time on screen
- Home screen, app switcher, baby photo, profile avatar, watchlist
- Indicator names and legends (CRT, filter panels, the top volume-map panel), order buttons, qty, toolbars,
  bottom nav, Android nav bar
- No "AMD" or "CRT" anywhere, on screen or in copy.

12/24 layout (1080x2340): keep rows 96..1812, blur the panel box (440,110,895,490) and filter (610,1598,895,1800).
Recordings: `cut.py` crops the status bar, blurs both panels, fills the time axis box. Recheck boxes each time;
layouts shift.

## 6. Build the reel

- 1080x1920, **30 fps CFR**, H.264 + AAC, under 100 MB, under 60 s if it may go to YouTube.
- Frame 0 = chart plus text, no black frame. Overlay text: Inter Bold ~48-50 px, white on a dark box, centered.
- Per trade: account label, direction (only if known), entry > exit, "+X pts x N = +$Y". Video: real-time around
  entry and exit, speed up the middle (6x-10x), short holds on key moments.
- End card: "N trades: W green, L red / Net +$X on ES / <Account> account" (add "after fees" if Tim's net).
- Music: `python3 drt/audio/add_audio.py IN.mp4 -o OUT_music.mp4 --music NAME --sheet audio_sheet.png`. CC0 track
  from `drt/audio/music/`, not used by the last few TikToks. Must print `AUDIO QA: PASS`, then Read the sheet.
  Tim's voice memo, if sent: `--voice MEMO --captions`. No AI voice.

## 7. Media QA (mandatory before upload)

1 fps contact sheet of the full reel (`qa_sheet_full.png`), plus `frame0.png` and `endcard.png`. Read them and check:
every hide-list item gone, text spelled right, numbers match fills, no dates / years / clock times, label correct.
Any failure: fix and re-render, never ship as is. Upload the final `_music.mp4` with
`blotato_create_presigned_upload_url` + curl PUT; md5 the hosted copy against local. Any re-render = new upload;
mark the old URL superseded in the post file.

## 8. Captions (each written from scratch)

| Platform | Account | Shape |
|---|---|---|
| DRT TikTok | `58063` | Under 150 chars before hashtags, keyword in first 30; max 5 tags incl. `#definedrisktrading`; PUBLIC_TO_EVERYONE, isAiGenerated false, isBrandedContent false, isYourBrand false. **Ends with the question, blank line, "Education only. Not financial advice.", blank line, then hashtags** (rule since 12/28 TikTok violation; disclaimer not counted in the 150, shorten the text instead) |
| Instagram | `68887` reel | Hook in first 125 chars, short lines, 3-5 tags incl. `#MyHobbyismyFREEDOM` `#definedrisktrading` |
| Facebook | `50185`, **pageId `993318963868124`** | Story-first, longer, no hashtags, reel |
| Personal TikTok | `59764` | Tim's casual first person, under 150 chars, 2-4 tags incl. `#MyHobbyismyFREEDOM`; same rules as DRT TikTok |
| YouTube Short (optional) | `48727` | Only if Tim OKs this video for YouTube (footage only; screenshot reels usually skip). Title under 60 chars; description + question + "Education only. Not financial advice." + `#shorts`; public, notify false, isMadeForKids false, containsSyntheticMedia false |

Every caption:
- Ends with one easy question (2-3 choices when possible). The question invents nothing about how Tim trades.
- No em dashes; no filler (actually, really, just, simply, truly, genuinely); no hype or promises; no "comment
  below" / "tag"; **never "link in bio"**.
- **"Comment SKOOL" line only on IG trade reels, from Mon 12/28/2026 on** (IG automation 34586 active), placed
  before the question. Not on FB, TikTok, YouTube or non-trade posts.
- No clock times; day-job mentions only per drt.md "Day job facts".
- Both TikToks (`58063` and personal `59764`, Tim 12/28): "Education only. Not financial advice." on its own line between the question and the
  hashtags (blank line before and after). Strip it before the 5-gram uniqueness check.
- Fact-check every claim against "Verified Market Facts"; run `post-grader` (8+/10).

Uniqueness: save `captions.json` (`tiktok`, `instagram`, `facebook`, `personal`, `youtube`) and run
`python3 .claude/skills/drt-content-engine/scripts/check_unique.py captions.json` (no shared 5-word runs). Then the
same check against past captions: merge the last 30+ days of `posts/media/*/captions.json` and
`blotato_list_posts` text into one JSON with the new ones, and fix any flag that involves a new caption (strip the
fixed YouTube disclaimer first). Scan for banned words / em dashes / placeholders (`Post Text`, `[`, `TODO`, `TEST`).

## 9. Times and the approval gate

Evening slots (12/23 social review: TikTok trade reels at 6:40 PM median 571 vs 140-214 earlier):
TikTok DRT 6:40 PM, YouTube 6:12 PM (if OK'd), IG 7:15 PM, personal TikTok 30-60 min after DRT TikTok, FB 8:15-8:30 PM
(30+ min from any routine post, e.g. Thu 7:52 PM FB reel). Re-check `blotato_list_schedules` first; respect daily
caps (TikTok 4, FB 3, IG 2). Offer 2-3 date options when the trade is from today's work hours.

Write `posts/<date>-trade.md` (sources with Drive IDs, fill table, math, media notes, hosted URL, captions, times,
questions), commit, then send Jarvis the compact block: all captions by platform, reel link, proposed times, and:

**Questions for Tim** (ask only what's open):
1. Fills and pairing right? Any trades not shown?
2. Direction on any trade I marked unknown? (or "fine to leave out")
3. Paper, eval or live?
4. OK to show dollar amounts? Net after fees?
5. Off work at the time of the trade? (only when it was 6 AM-4:30 PM on a weekday)
6. Time option? YouTube Short yes or skip?

Jarvis pushes Tim once (`Approve trade post: ES +$X (TT/IG/FB/personal). Reply "go" or send edits.`). Wait.
On his answers: update overlays / captions, re-render, redo QA + checks, re-upload. On "go": schedule or post now.

## 10. Log it

- Post file: Tim's answers, final hosted URL (md5), submission / schedule ids per platform, links after
  `blotato_get_post_status` shows published. Report failures with the exact error and ship the rest.
- Top of the post file: **"Friday recap: include these trades"** with the account label and net (Tim: all trades
  go in the Friday recap; the recap reads `posts/*-trade*.md` Mon-Fri).
- Commit and push to `claude/custom-jarvis-claude-8t99na` (`git add` only your files; other agents share the tree).
