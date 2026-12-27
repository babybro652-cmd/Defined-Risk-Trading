# DRT One Tracker (Google Sheet)

Logs every DRT One ES trade (`pine/drt-one-es.pine`, the ONE combined indicator, v1 built 12/23) into its own
sheet, **DRT One Tracker**. The old trackers (CRT Pro, Forward Test Log, Volume Bubbles) and their alerts are not
touched; keep them running through January so DRT One can be checked against them.

## What DRT One v1 does

- **Entries:** CRT long signals (CRT Pro rules, longs only) and Div labels (Bull Div = long, Bear Div = short).
  No CRT shorts. Entry = close of the signal bar (the Div label bar, 5 bars after the pivot). No repainting.
- **Window:** first entry on a bar that opens 10:00 ET or later, none after 15:30, flat at 16:00. CRT longs
  also skip 12:00-1:59 PM by default (CRT Pro's tested signals only came 10-12 and 2-4).
- **Risk:** hard stop 4 pts from entry (setting allows 3.5-4 only), target 8 pts, one position at a time,
  max 2 trades a day, daily stop at 2 losses or -$410 (1 ES, $5 round trip). The stop never moves. A 1R
  touch (4 pts) is logged for testing only.
- **Volume Map:** drawn exactly like CRT Pro VMap (developing map from 19:00 ET, POC, shelves, thin zones,
  Asia map, labels, table). **Display and logging only.** It does not change entries or exits.
- **Weekly high / low lines** (display + logging only): built from 1 hour bars, so they match on every
  timeframe. Previous week high = red dashed, low = green dashed; 2 weeks ago high = red dotted, low = green
  dotted, with small price labels at the right edge. A week runs Sunday 14:00 ET to Sunday 14:00 ET (settings
  group 10). Globex is closed at 14:00 Sunday, so the new lines appear on the first bar after (18:00). Old
  weeks' lines stay on the chart (last 4 weeks by default).
- If two signals print on the same bar, Div goes first; the other one is logged in **Also Signal**.

## Events (one JSON alert each, on bar close, times ET)

| Event | When | Sheet |
|---|---|---|
| `ENTRY` | A trade opens | New row (Result OPEN) with entry, SL, target and every tag |
| `TP` level `1R` | Price reached 4 pts in favor (tracking only) | **1R Hit** = TRUE, **1R Time** |
| `TP` level `TARGET` | Target hit | Fills the exit columns, closes the row |
| `STOP` | Stop hit (if stop and target touch on one bar, the stop counts first) | Closes the row |
| `EXIT` reason `EOD` | Flat at 16:00 ET, or a session gap (early close) | Closes the row |

Every payload has `"source":"drt-one"` and `"version":"drt-one-v1"` (v1.1 from 12/27: `"drt-one-v1.1"`, same fields).

## Columns (tab DRT One Trades)

- **Trade:** Trade ID, Date, Entry Time, Session (NY 10-12 / 12-2 / 2-4), Setup (CRT_LONG, DIV_BULL, DIV_BEAR),
  Side, Chart TF, Trade # of the day, Entry, SL, Target, 1R Level, Risk, Target pts, Contracts, Day P&L Before,
  Also Signal, Signal Price + Time (Div pivot, or the CRT sweep wick), Ref High / Low (CRT only), RSI.
- **Volume Map tags:** Map Active, Map Session, POC, POC Dist (entry minus POC, pts), At POC (within 0.5 pt),
  POC Side (above / below / at), POC Ahead (pts to the POC in the trade direction; negative = behind),
  Entry Zone (poc / shelf / thin / none), Zone Status (the VMap table's words), Shelf Pos (top_edge,
  bottom_edge, middle, inside, none), In Thin, Signal Zone (CRT: what the sweep wick traded through; Div: zone
  at the pivot), Asia POC and distance.
- **Profile levels (added 12/23):** Profile High / Low and Profile Start (the main map's range and start at
  entry), Asia High / Low. Shelf In / Above / Below (low and high of the shelf the entry is in, the nearest
  shelf fully above and fully below; blank if none). Same three for Thin. **All Shelves** and **All Thin** list
  every current zone as `lo-hi;lo-hi` (low to high). Cap: 20 zones per list (setting "Log: max zones per
  list", group 7). Levels sit on the 1 pt row grid, so no rounding is needed. Lists keep the full ENTRY alert
  around 2.5k characters; if TradingView ever cuts an alert short (Log shows `NOT JSON`), lower the cap.
- **Weekly levels (added 12/23):** PW High / Low (previous week), 2W High / Low (2 weeks ago) and each one's
  distance from entry (entry minus level, pts; negative = entry below the level).
- **VMap tag:** VMap Long (bar) = VMap's Setup A or B long condition on the entry bar, its setup letter, bars
  since the last one (within 30 bars) and **VMap Long Recent** yes/no.
- **Volume Bubbles tags:** VB Pivot Vol (strong / weak / none, at the pivot confirmed on the entry bar; for
  Div entries that's the Div pivot), its z-score and held flag, bars since a Vol hold in the trade direction
  and since a bubble (within 30 bars), FVG and IFVG at entry.
- **Close:** 1R Hit, 1R Time, Exit Time, Exit, Exit Reason (TARGET / STOP / EOD), P&L pts, R (P&L / stop),
  P&L $ (net of the round-trip cost), MFE / MAE pts (bar based), Bars Held, Result, Day Trades After,
  Day P&L After, Day Stopped, Version, Entry JSON.

**DRT One Summary** has the totals and win rate / avg R / total R / total $ by setup, session, trade # of the
day, and by every tag (At POC, POC side, entry zone, shelf position, thin, signal zone, VMap long, VB pivot
volume, Vol hold, FVG, IFVG). Those tag tables are the late-January test.

## Install (Tim, about 15 minutes at the desk)

**A. Sheet and script (5 min)**
1. Google Sheets > new blank sheet. Name it **DRT One Tracker**.
2. Extensions > Apps Script. Delete what's there, paste all of `Code.gs` (GitHub Raw view). Save.
3. Function dropdown > **setup** > Run > approve permissions. Tabs DRT One Trades, DRT One Summary and Log
   appear.
4. Optional: run **addTestTrade** to see a sample row (ID TEST-1). Delete that row after.
5. Deploy > New deployment > gear > **Web app**. Execute as **Me**, Who has access **Anyone** > Deploy.
   Copy the URL ending in `/exec`. Open it in a browser: it says "DRT One tracker is live." Send it to Jarvis.

**B. Indicator (5 min)**
1. TradingView desktop > Pine Editor > Open > **New indicator**. Select all, paste `pine/drt-one-es.pine`
   (GitHub Raw view; phone copy `pine/drt-one-es.txt`). Save as **DRT One ES** > **Add to chart**.
2. Chart: **ES1! 1 minute** (2 minutes also works). Essential allows 5 indicators per chart; if it's full,
   take one of the old ones off the chart. Its alert keeps running on TradingView's servers.
3. Check the settings now (alerts keep the settings they were made with). Defaults are the spec.

**C. Alert (3 min)**
1. Create Alert > Condition **DRT One ES** > **Any alert() function call** > Once per bar close.
2. Expiration: open-ended, or the longest TradingView offers (put the date on the to-do list).
3. Notifications: tick **Webhook URL**, paste the `/exec` URL. Name: **LOG DRT One**. Create.
   Make exactly **one** such alert.
4. Keep the old alerts (CRT Pro, Div, VMap, Volume Bubbles) on through January.

## Checks and troubleshooting

- First NY trade after install: a row in DRT One Trades. Nothing? Check the Log tab and Apps Script > Executions.
- `NOT JSON` in Log = the alert used a named condition ("DRT One Entry") instead of "Any alert() function call".
- `(duplicate)` = two alerts point at the sheet. Delete one.
- `no matching entry` = a close arrived for a trade opened before the alert existed. Harmless.
- To change the code later: paste the new version, Save, Deploy > Manage deployments > pencil > Version
  **New version** > Deploy. The URL stays the same.

## Deployed 12/27
Web app URL (Tim deployed 12/27): https://script.google.com/macros/s/AKfycbwn1tqT37pEtpPLqk5GDfEFXuJU-5hM3P3WIImvG7UKvN1goezpY1Oht_3AgRps3Yan/exec
Sheet: DRT One Tracker (1UXtTLcmEJ7IQ2fc34fSFV5kpPNvW7OrQcGUOSkx5ctw). Tested 12/27: GET live, non-drt-one POST logged as OTHER SOURCE.
