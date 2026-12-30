# Paper trades Wed 12/30. PAPER (sim, no real money). 3 trades, 2 green 1 red, +$700 before fees. FINAL v3, APPROVED by Tim ("Go", about 11:50 AM ET 12/30) and SCHEDULED.

**Friday recap (week of 12/28): include these 3 trades as PAPER** (-$425, +$125, +$1,000 = +$700 before fees, sim account). Tim: paper because his eval is already up and he doesn't want a big day to raise the profit target (consistency rule).

Source: DRT Phone (Drive 1AhC1ehSV-m9XCLbpt0n6oE_cb0WgJ7zX), files added since Screenshot_20261228_104532 (last posted):
- Screen_Recording_20261230_102540_TradingView.mp4 (Drive 1mPDBAERWVhhm0zPqnDvIDPj1AaW5ql-k, 1080x2340, 255.0 s) -> posts/media/2026-12-30-paper-trade/src/
- Screen_Recording_20261230_103630_TradingView.mp4 (Drive 1OvCiliCJ52SKKeP21ZfObswi270QN4tR, 1080x2340, 483.4 s) -> src/

## Fills (read from the recordings; ES1!, 2 contracts on every fill)
| # | Fills | Points | $ |
|---|---|---|---|
| 1 | LONG: buy 2 @ 7,454.25 (blue up arrow, entered before rec 1 starts), sell 2 @ 7,450.00 (red down arrow, between the recordings) | -4.25 | -4.25 x 2 x $50 = **-$425** |
| 2 | SHORT: sell 2 @ 7,440.25 (rec 2 ~176 s), buy 2 @ 7,439.00 (rec 2 ~318 s; Tim: trailed his stop too close and got taken out) | +1.25 | +1.25 x 2 x $50 = **+$125** |
| 3 | SHORT RE-ENTRY: sell 2 @ 7,437.25 (rec 2 ~364 s), buy 2 @ 7,427.25 (rec 2 ~481 s) | +10.00 | +10.00 x 2 x $50 = **+$1,000** |
| | **Day** | +7.00 pts x 2 | **+$700 before fees** (sells 22,327.50 - buys 22,320.50 = 7.00 x 2 x $50) |

Visible orders (facts, not in copy): trade 1 had a 2-lot sell stop at 7,450.25 (-$400 tag = 4 pts) and a limit at 7,467.00; the 7,450.00 exit (1 tick past the stop) was not recorded, so exit type is unknown. Trade 2: stop dragged to 7,444.25 (4 pts), later moved to 7,439.25 (in profit), filled 7,439.00; limit at 7,430.25. Trade 3: stop placed at 7,441.25 (4 pts), later moved to 7,435.00, then 7,432.75; limit at 7,427.25 (+$1,000 tag) filled. Copy: Tim's words only (12/30): "I trailed my sl to close, so i rentered for trade 3." Nothing else about stops, targets or entry reasons.
On-screen "Entry 7450.25 / SL 7446.25 / Target 7458.25" and the bottom panel are DRT One's own signal, not Tim's fills (panel blurred; the chart labels stay, as in the 12/28 video).
Account: PAPER per Tim. Internal only (never public): about 10:15-10:36 AM ET Wed, inside work hours (lunch break is about 10 AM); after 10 AM; 3 trades, worst case well inside $1,000; initial stops 4 pts. Not a rule break. Copy has no time words.

## Tim 12/30 answers
1. No other trades (3 total). 2. Keep dollar amounts, TikTok included. 3. Blur the indicator labels ("just indicator stuff"). 4. Post today, as soon as he approves the final. YouTube Short: not answered, stays optional. Lunch break: not answered, so copy keeps no time words.
Correction (Tim): "I trailed my sl to close, so i rentered for trade 3." Added to the trade 2/3 cards and every caption, with a plain definition of a trailing stop. Not written: any claim that the setup was "still valid" (Tim didn't say it).

## Media v3 (FINAL; posts/media/2026-12-30-paper-trade/: cut.py, segments.json, t1-t11.txt, blur_labels.py)
paper1230_v3_music.mp4: 56.2 s, 1080x1920, 30 fps CFR, H.264 + AAC, 8.4 MB. Music sugar_and_coffee (CC0; not used 12/28-12/30). AUDIO QA: PASS (true peak -3.1 dBFS, length 56.20 s).
Cards: "PAPER TRADE / Sim account, no real money / Trade 1: Long 2 ES @ 7,454.25"; "Trade 1 working" (50x); "Closed 2 @ 7,450.00 / -4.25 pts x 2 = -$425"; "Flat. Watching." (60x); "PAPER TRADE / Trade 2: Short 2 ES @ 7,440.25"; "Trade 2 working" (30x); "Trailed my stop too close, out / Covered 2 @ 7,439.00 / +1.25 pts x 2 = +$125"; "PAPER TRADE / Trade 3: re-entered / Short 2 ES @ 7,437.25"; "Trade 3 working" (25x); "Covered 2 @ 7,427.25 / +10.00 pts x 2 = +$1,000"; end "PAPER TRADES, no real money / 3 trades: 2 green, 1 red / -$425, +$125, +$1,000 / Net +$700 on ES before fees".
Indicator blur (blur_labels.py, per frame, color-matched boxes held +-4 frames): DRT One Target / Entry / SL label boxes and the STOP tag. Candles, Tim's fill labels/arrows, TradingView order and position tags and the price axis stay visible. Where the SL box and STOP tag sit on top of Tim's "2 @ 7440.25" fill label, that label is blurred too; the trade 2 card shows the price. The thin unlabeled indicator lines stay.
Privacy: status bar cropped (clock, app icons, battery); time axis and everything below cropped (order buttons, qty, toolbar, Android nav); top volume panel and bottom DRT One panel blurred. Skipped rec 2 93-99 s (interval menu). No account number, balance, home screen, baby photo, watchlist, dates or clock times. No AMD/CRT on screen.
QA: qa_sheet_full_v3.png (1 fps), frame0_v3.png (chart + PAPER TRADE text at frame 0, labels blurred), blurred_labels_v3.png (trade 2 exit card, Entry/SL/STOP blurred), endcard_v3.png, audio_sheet_v3.png. Numbers match fills.
Hosted v3 (md5 76617f66ff94e67c084f1fe91f1a4f74, identical to local): https://database.blotato.io/storage/v1/object/public/public_media/246c6cef-6cbe-4b5b-81a9-7bb84481df9c/dc12e6eb-7169-4180-add0-8ece20a467c1.mp4
SUPERSEDED, do not use: v1 fe223ed0-f440-4447-b859-1c8c27d648ca.mp4 (no trailing-stop text, labels unblurred). v2 (paper1230_v2_music.mp4) was never uploaded.

## Captions v3 (captions.json). 5-gram clean vs each other and 143 past captions*.json entries (disclaimer stripped); TikTok 149 chars, personal 145 (before disclaimer); no em dashes, filler, AMD/CRT, link in bio, time words; every one says paper/sim; each ends with a question; IG has the Comment SKOOL line.
TikTok DRT 58063 (PUBLIC_TO_EVERYONE, isAiGenerated false):
```
Paper trade, sim, 2 ES: -$425, then I trailed my stop too close and got out at +$125, so I re-entered for +$1,000. Do you trail stops tight or loose?

Education only. Not financial advice.

#definedrisktrading #papertrading #esfutures #daytrading
```
Instagram 68887 reel:
```
Paper trades. None of this is real money.

My eval (a test account from a prop firm where you must hit a profit goal without breaking its loss limits) is already up. Some evals have a consistency rule: one huge day can push your profit target higher. So I took these setups on a simulated account instead.

Trade 1: long 2 ES at 7,454.25, out at 7,450.00. -4.25 pts = -$425
Trade 2: short 2 at 7,440.25. Moved my stop in too tight and it closed me at 7,439.00. +1.25 pts = +$125
Trade 3: re-entry, short 2 at 7,437.25, covered 7,427.25. +10 pts = +$1,000

Trailing a stop means moving your stop loss behind price as it goes your way. Trail it too tight and a normal wiggle closes the trade early.

Net +$700 on paper, before fees. ES moves $50 per point for each contract.

Want the community? Comment SKOOL and check your DMs.

When your stop gets clipped and price keeps going, do you re-enter or let it go?

#MyHobbyismyFREEDOM #definedrisktrading #ESfutures #papertrading
```
Facebook 50185 / page 993318963868124 reel:
```
My eval account is already up, and I didn't want a big day to raise my profit target. So I took my setups on a paper account instead. Paper trading means a simulated account: live prices, fake money.

Quick background for anyone new. A prop firm eval is a test account. Hit the profit goal without breaking the loss rules and the firm lets you trade its money. Many evals also have a consistency rule. If a single day makes up too much of your total profit, the target can move up, and one great day turns into more days of work.

Here is how the 3 sim trades went, 2 ES contracts each:
Long at 7,454.25, out at 7,450.00, down 4.25 points, -$425.
Short at 7,440.25. I trailed my stop loss too close, and a small bounce took me out at 7,439.00, up 1.25 points, +$125.
So I re-entered short at 7,437.25 and covered at 7,427.25, up 10 points, +$1,000.
Total +$700 in sim before fees. None of it hit a real account.

The lesson from trade 2: a trailing stop follows price as it moves in your favor. Pull it in too tight and ordinary back and forth stops you out of a good move.

If you trade around a full-time job, your screen time is short. Knowing when to keep real risk off the table is part of the plan.

Have you ever trailed a stop so close that it cost you the move?
```
Personal TikTok 59764 (PUBLIC_TO_EVERYONE, isAiGenerated false):
```
Sim day, no real money since my eval's up. Trailed my stop too tight on trade 2, jumped back in and caught 10 pts. Ever get shaken out like that?

Education only. Not financial advice.

#MyHobbyismyFREEDOM #papertrading #ES
```
YouTube 48727 (optional, only on Tim's yes): title "Paper trading ES: 3 trades, +$700 in sim"; public, notify false, isMadeForKids false, containsSyntheticMedia false.
```
Three ES trades on a simulated account with 2 contracts. A 4.25 point loser, then a short where my trailing stop sat too tight and closed it for 1.25 points, so I got back in and caught 10. Eval was already up, so no real risk today. Tight trailing stop or room to breathe?

Education only. Not financial advice.

#shorts #ESfutures #papertrading
```

## Times: today Wed 12/30, starting about 30 min after Tim's go (A = approval time)
Queue today: IG 12:30 PM (prop series part 2), FB 5:00 PM, Wed TikTok commentary routine 7:22 PM. Caps: IG 2 (12:30 + this), FB 2, TikTok well under 4.
| Platform | Time |
|---|---|
| TikTok DRT | A + 30 min |
| YouTube Short (if yes) | A + 30 min |
| Instagram | A + 45 min, and 30+ min from the 12:30 PM IG |
| Facebook | A + 60 min, and 30+ min from the 5:00 PM FB |
| Personal TikTok | A + 75 min (30-60 min after DRT TikTok), and 30+ min from 7:22 PM |
Example, go at 12:00 PM: TikTok 12:30, IG 1:05, FB 1:30, personal 1:45. Re-check blotato_list_schedules before scheduling.

## SCHEDULED (Tim's "Go" about 11:50 AM ET Wed 12/30; v3 media, v3 captions verbatim)
| Time ET | Platform | Schedule id | Submission id |
|---|---|---|---|
| 12:25 PM | TikTok DRT 58063 (PUBLIC_TO_EVERYONE, isAiGenerated false) | 9473267 | 95960b6c-39e5-4381-b961-2d6df39076bd |
| 12:55 PM | Facebook 50185 / page 993318963868124, reel | 9473276 | b2de1fcc-cf4d-451d-9dd7-c39a5a4edc62 |
| 1:00 PM | Instagram 68887 reel (30 min after the 12:30 IG) | 9473274 | f8e5c734-4cb1-4053-a3eb-bb109ab77be5 |
| 1:10 PM | Personal TikTok 59764 (PUBLIC_TO_EVERYONE, isAiGenerated false) | 9473278 | fa7ac84a-171d-43fe-8a35-c83b31a90903 |
YouTube: skipped (Jarvis). All 4 confirmed in blotato_list_schedules; Blotato re-hosted the media per post and every copy has md5 76617f66ff94e67c084f1fe91f1a4f74 (= v3). Credits after: 3,329.
