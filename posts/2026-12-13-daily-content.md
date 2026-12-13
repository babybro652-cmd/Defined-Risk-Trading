# Daily DRT content, Sun 12/13

Run by the drt agent, fired 5:02 AM ET. Credits 3329 start and end (0 used).
Nothing was scheduled for today at the start. No new DRT Phone footage since the 12/11 trade recordings (approved, already posted), so no TikTok 12 PM / 8 PM, no night review, no YouTube Short.

7:00 AM TikTok MISSED again: the reused Friday-last-price card (QA re-passed, hosted copy sha256 matches) was sent at ~5:04 AM, but the create call stalled ~3 h and Blotato refused it ("Cannot schedule a post in the past", ~8:03 AM). Not moved to another slot (reset rule: text card at 7 AM only). Second day running the TikTok create call has stalled for hours.

| Time (ET) | Platform | Theme | Hook | Media | Music | Schedule id |
|---|---|---|---|---|---|---|
| 12:30 PM | Instagram 68887 reel | A Friday's last price before the reopen | audience callout | 2026-12-12-daily/fridayline-music.mp4 (20.0 s, reused) | soft_as_a_dry_pillow | 8500476 |
| 5:00 PM | Facebook 50185 / page 993318963868124 | C new week, same 5 rules | number first | 2026-12-13-daily/rules-music.mp4 (22.8 s) | one_cool_minute | 8500539 |

- Captions: posts/media/2026-12-13-daily/caps.json. Questions: "above Friday's last price, below it, or flat?", "the stop, the wait, or the daily cap?"
- Facts: ES stops Fri 5 PM ET, reopens Sun 6 PM ET, Asia first; primarily NY session, no early entry, 3.5-4 pt stop from entry, 1-2 good trades, $1,000 daily risk.
- Uniqueness: check_unique.py OK for new captions (FB reworded twice vs 12/9 IG and 12/11 IG/FB). Only remaining hit is old 12/10 IG vs 12/11 FB, both already published.
- Media QA: contact_rules.png, first_rules.png, sheet_rules.png, contact_fridayline_recheck.png. Frame 0 = candles printing + hook, no dates, prices or P&L. AUDIO QA: PASS. Blotato copies sha256 match.
- Comments: no new IG/FB comments. SKOOL automations 34586/34587 inactive. No failed posts 12/12.

## Update 8:15 AM ET (Jarvis)
Tim: "On Saturdays and sundays wait till 9am." Weekend TikTok text card slot is now 9:00 AM ET (weekdays stay 7:00 AM); added as an override in the Jarvis daily content routine, which also now creates the TikTok post first.
The reused Friday-last-price card was scheduled for TikTok 58063 at 9:00 AM ET today (submission c9d2f5e2-be4c-4846-a4eb-0e6e2fe2c5e6), caption from posts/media/2026-12-12-daily/caps.json.
