# Indicator execution plan (12/23/2026)

Based on `indicator-review-2026-12-23.md`. Goal stays the same: ONE combined DRT indicator that keeps only
what tests well (drt.md, Tim 11/18).

## What the data says
- CRT Pro shorts: proven loser (-78R / -$17,278 on 323 NY trades this season). Drop.
- CRT Pro longs (+25R on 313) and Div label (+19R on 164): keepers, about +0.1R a trade. Positive, not proven.
- VMap new settings: flat (+2R on 157). Longs +13R on 77, shorts -11R on 80. Keep logging (Tim 12/23).
- Volume Bubbles, FVG/IFVG, CRT tag, BUY/SELL: too thin. Re-test late January.

## Phase 1: this week (Tim, about 10 minutes)
1. Thu 12/24: Jarvis checks the trackers at 4:45 PM. If no rows came in, Tim re-creates the alerts (CRT Pro, Div, VMap, Volume Bubbles).
2. Starting now: skip every CRT Pro SHORT signal. Longs and Div labels only, NY 10 AM-4 PM, fixed 3.5-4 pt stop from entry, 8 pt target, max 2 trades a day.
3. Leave VMap and Volume Bubbles alerts on. Logging only, no trades off them.
4. Nothing to fill in column H. It's retired: bar scoring replaces it.

## Phase 2: build "DRT One" v1 (Jarvis builds, Tim installs)
Jarvis builds (target Sun 12/27):
- `pine/drt-one-es.pine`: CRT Pro LONG signals + Div labels (bull and bear), NY 10:00-16:00 ET only, wait for the label,
  fixed 4 pt stop from entry (input 3.5-4), 8 pt target, max 2 trades a day, daily stop well inside $1,000,
  one alert() JSON payload. VMap longs and the Vol/FVG tags ride along as tags in the payload (logged, not used to filter).
- One tracker: Apps Script + sheet "DRT One Tracker", same pattern as the existing trackers.
- A phone copy of the script in Drive "1 - TradingView indicators (Pine)".
Tim does (about 15 minutes at the desk):
1. TradingView: Pine Editor > new > paste drt-one-es > Save > Add to chart (ES1!, 1m/2m as now).
2. Create ONE alert on it: condition "Any alert() function call", webhook = the new tracker URL Jarvis sends.
3. Deploy the tracker Apps Script (steps in its README) and send Jarvis the /exec URL.
4. Keep the old indicators' alerts on through January so the new one can be checked against them.

## Phase 3: forward test and review (late January, about 1/25)
Review DRT One plus the old trackers on the same 4/8 bar scoring. Decide:
- Div: at 100+ NY trades, does it stay positive in both halves? If yes, it's the core.
- CRT Pro longs: still positive outside the 12/7-12/23 rally?
- VMap: keep only if VMap LONGS stay positive in both halves over about 100 more NY longs. If flat or negative, switch it off (the "worthless" test).
- Volume Bubbles and FVG/IFVG: does either filter Div or CRT Pro longs at 2 standard errors? If yes, add as a filter in v2.
- Break-even after TP1 on longs: mixed so far, re-check.
- Then: DRT One v2, and retire the old alerts.

## Reminders already set
- Jan 11: TradingView webhook alerts expire Jan 12, re-create them (trig_01QMgdkAv4xypCWNhmuBkCma).
