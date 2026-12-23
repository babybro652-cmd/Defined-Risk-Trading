# Indicator review, 12/23/2026

Private analysis (indicator names are fine here; never in public posts). Read-only: no sheet was edited.
Script: `indicator_review_2026_12_23.py` (reuses `indicator_analysis.py` scoring). Full tables:
`out/indicator-review-tables-2026-12-23.md`. Sheet exports used: `data/crt_pro_trades_2026-11-19_to_12-23.csv`,
`data/crt_pro_vmap_new_settings_2026-11-24_to_12-23.csv`, `data/forward_test_log_566_to_1134.txt`. ES bars merged
into `data/es_bars_{1m,2m,5m}.csv.gz` (1m now covers 10/20-12/23).

Builds on `indicator-analysis-2026-11-18.md` and `fvg-ifvg-tag-2026-11-18.md`.

## Question: do we have enough trades?

**Yes for CRT Pro and VMap, nearly for Div, no for the rest.**

Rule used: a slice needs **about 100 trades in NY 10:00-16:00** before we judge it. Why: on the 4 pt stop / 8 pt
target, one trade swings about 1.45R, so the noise on the average is 1.45 / sqrt(n). At 100 trades that is
0.145R a trade, so an edge of +0.3R a trade (the size that matters on 1 ES) shows up at 2 standard errors.
Under 30 trades is marked thin and not judged. A slice also has to hold the same sign in both halves of the window.

| Indicator | New since 11/18 (11/19-12/23) | NY 10-4 scored | Pooled NY 10-4 season | Enough? |
|---|---|---|---|---|
| CRT Pro ES (primary) | 357 trades, 24 days | 348 | 636 (313 long / 323 short) | Yes |
| CRT Pro VMap, new settings (scored from 11/19 only) | 161 closed (+1 open), 22 days, first row 11/24 | 157 | 157 (old rows not mixed) | Yes, for a first read |
| Div label (Forward Test Log) | 381 Div rows, 85 in NY 10-4 | 81 | 164 | Close: 81 of the 100 asked for on 11/18 |
| CRT tag (Forward Test Log) | 133 rows, 38 in NY | 37 | 78 | No |
| Forward Test BUY/SELL | 55 rows, 42 with a result, 17 in NY | 16 | 27 | No (and mostly before 10 AM) |
| Volume Bubbles tag | 101 rows, 12/15-12/23 only (plus 11/19-11/25) | not joined yet | | No, about 7 days of data |
| CRT Setups | nothing since 9/28 | 0 | 0 | Retired in practice |

Column H: blank on all 514 new Div and CRT rows (reminder paused since 11/11). **It doesn't block this
analysis**: every signal is scored on real 1m/2m ES bars, so H is not needed for outcomes. 294 of 351 CRT
Pro trades scored on 1m bars, the rest on 2m.

## Logging gaps

- **12/20-12/23: no gap.** Sunday 12/20 evening rows came in, and 12/21, 12/22 and 12/23 all logged on every
  tracker. Newest rows at the pull (12/23 about 11:40 AM ET): CRT Pro 11:29 ET, VMap 11:30 (still open),
  Forward Test 9:30 CT (10:30 ET), Volume Bubbles 9:54 ET. The alerts were set on 11/23 to expire 12/23, so
  tomorrow's rows are the check that the renewal took. No rows on 12/24 = re-create the alerts.
- Real gaps in the window: **11/20** (all trackers; alerts had expired), **11/23 before 2:25 PM** (alerts reset
  that day), **VMap 11/19-11/23** (first new-settings row is 11/24), **Volume Bubbles 11/26-12/14**.
- CRT Pro now only fires 10:00-12:00 and 14:00-16:00 ET (no rows 12-2 PM, none outside NY since 11/19). Its
  "NY PM" numbers below are really 2-4 PM.

## What the new window says (4 pt stop / 8 pt target, 1 ES, $5 round trip, NY 10-4)

| Group | n | Win | R | $ net | vs 11/18 report (NY 10-4, 4/8) |
|---|---|---|---|---|---|
| CRT Pro, all | 348 | 31% | -20.2R | -$5,790 | -9.0R central on 288 |
| **CRT Pro longs** | 172 | 36% | **+14.8R** | **+$2,090** | +10.4R conservative on 141 |
| **CRT Pro shorts** | 176 | 27% | **-35.0R** | **-$7,880** | -43.3R on 147 |
| VMap new settings | 157 | 34% | +2.0R | -$385 | old settings -13.8R on 75 |
| VMap longs / shorts | 77 / 80 | 39% / 29% | +13.0R / -11.0R | +$2,215 / -$2,600 | |
| **Div from label** | 81 | 37% | **+9.0R** | **+$1,395** | +9.8R on 83 |
| Div Bull / Bear | 46 / 35 | 37% / 37% | +5.0R / +4.0R | +$770 / +$625 | +6.0R / +3.8R |
| CRT tag (thin) | 37 | 41% | +8.0R | +$1,415 | +1.0R on 41 |
| Fwd BUY/SELL (thin) | 16 | 19% | -7.0R | -$1,480 | +1.0R on 11 |

3.5 pt stop instead of 4 (same 8 pt target): CRT Pro longs +22.6R / +$3,090, shorts -38.0R; Div +11.0R / +$1,520;
VMap +10.6R / +$1,065. Small differences, both sizes are inside Tim's rule.

Indicator's own exits (logged R): CRT Pro +10.3R on 354 in NY (26% win), VMap +1.8R on 161, Forward Test
BUY/SELL -5.0R on 42.

### Pooled season to date (NY 10-4, 4/8, 11/18 scores + this window, ambiguous bars = loss)

| Group | n | Win | R | Per trade | Standard errors from zero | $ net 1 ES |
|---|---|---|---|---|---|---|
| CRT Pro longs | 313 | 36% | +25.2R | +0.08R | +1.0 | +$3,472 |
| **CRT Pro shorts** | 323 | 25% | **-78.3R** | -0.24R | **-3.3** | **-$17,278** |
| Div from label | 164 | 37% | +18.8R | +0.11R | +1.0 | +$2,942 |
| CRT tag | 78 | 37% | +9.0R | +0.12R | +0.7 | +$1,410 |

Only one result is proven: **CRT Pro shorts lose** (3.3 standard errors, negative in every window and both halves
of this one, including the 11/19-11/25 sell-off). The two keepers (CRT Pro longs, Div label) are positive in
both reports but at about +0.1R a trade, which is about 1 standard error. Proving an edge that small would take
several hundred more trades, so treat them as "positive so far", not proven.

### By time of day (4/8)

| Group | NY AM 10-12 | NY PM 12-4 |
|---|---|---|
| CRT Pro longs | 93: +6.8R | 79: +8.0R |
| CRT Pro shorts | 80: -20.0R | 96: -15.0R |
| VMap | 73: +2.0R | 84: 0.0R |
| Div | 30: -3.0R | 51: **+12.0R** |
| Div Bull | 19: -4.0R | 27: +9.0R |

Div flipped again: on 11/18 NY AM was the strong half (+10R) and NY PM flat; now it's the reverse. Same lesson as
11/18: no time-of-day filter holds up. Outside NY, Div is +1.0R in Asia (146) and +6.4R in London (104).

### Halves (11/19-12/4 vs 12/7-12/23, 4/8, NY 10-4)

| Group | First half | Second half |
|---|---|---|
| CRT Pro longs | 73: -1.0R | 99: +15.8R |
| CRT Pro shorts | 85: -16.0R | 91: -19.0R |
| VMap new | 57: +9.0R | 100: -7.0R |
| Div | 27: +3.0R | 54: +6.0R |
| CRT tag | 14: -2.0R | 23: +10.0R |

CRT Pro longs made their money in the 12/7-12/23 rally (ES about 6,960 to 7,400); flat in the first half.
Some of the long edge may be trend.

### Tim's day (NY 10-4, 4/8, 1 ES, one position at a time, stop before -$1,000)

| Indicator | Variant | Days | Trades | Win | R | $ net | Worst day |
|---|---|---|---|---|---|---|---|
| Div from label | first 2 a day | 21 | 41 | 37% | +4.0R | +$595 | -$410 |
| Div from label | every signal | 21 | 74 | 34% | +1.0R | -$170 | -$820 |
| CRT Pro longs | every signal | 23 | 134 | 35% | +7.8R | +$880 | -$820 |
| CRT Pro longs | first 2 a day | 23 | 46 | 26% | -10.0R | -$2,230 | -$410 |
| CRT Pro | first 2 a day | 23 | 46 | 22% | -16.0R | -$3,430 | -$410 |
| VMap | first 2 a day | 21 | 42 | 31% | -3.0R | -$810 | -$410 |
| CRT tag (thin) | every signal | 19 | 37 | 41% | +8.0R | +$1,415 | -$205 |

The 11/18 headline (Div first 2 a day, +$3,178 on 37) did not repeat: +$595 on 41 this window. Still positive
and still never near the $1,000 cap (worst day -$410). For CRT Pro longs the first two signals of the day are the
weak ones; the later ones carry the gain.

### CRT Pro exit rules, replayed on bars

| Group | n | (a) actual | (b) BE after TP1 | (c) half at TP1 + BE | (d) full at TP1 |
|---|---|---|---|---|---|
| All | 317 | +12.7R | +9.2R | -3.5R | -16.1R |
| Longs | 163 | +11.3R | **+34.9R** | +22.1R | +9.2R |
| Shorts | 154 | +1.4R | -25.7R | -25.5R | -25.3R |

New this time: on longs, stop to break-even after TP1 beat the actual exits (+34.9R vs +11.3R). On 11/18 BE after
TP1 was worse (-10.3R vs -5.0R on 211). Mixed across windows, so no change yet; re-check next review.

### CRT Pro's own stop size (NY 10-4)

| Own stop | n | Actual R | At 4/8 |
|---|---|---|---|
| 1 pt or less | 8 | 0.0R | +8.0R |
| 1.25-2 pts | 49 | +7.0R | -6.2R |
| 2.25-3.25 pts | 86 | -4.6R | -9.0R |
| 3.5-4 pts (Tim's size) | 38 | -2.9R | -2.0R |
| 4.25-6 pts | 85 | +20.4R | -1.0R |
| over 6 pts | 88 | -9.7R | -10.0R |

The sub-1 pt stops nearly disappeared (8 trades vs 195 season to date before 11/18). Now the wide ones are the
problem: 88 of 354 had a stop over 6 pts (up to 27 pts on 12/9 14:56), well outside the 3.5-4 pt rule. Tim's
fixed 4 pt stop from entry is the fix for those.

## Recommendations

1. **Lock in: no CRT Pro shorts** in the combined indicator. It's the one proven result (-78R pooled, -3.3 SE).
   VMap shorts lean the same way (-11R on 80).
2. **Keep the two keepers, but size the expectation down.** CRT Pro longs (+25R pooled on 313) and the Div label
   (+19R pooled on 164) are positive in both reports, about +0.1R a trade. The 11/18 "+$3,178 a month" Div number
   was the high end; this window was +$595 with the 2-a-day cap.
3. **VMap new settings: flat** (+2R on 157 at 4/8, +1.8R on its own exits). Not worth a slot in the combined
   indicator unless long-only proves out (+13R on 77, thin evidence). Tim can turn it off or leave it logging longs.
4. **Fixed 3.5-4 pt stop from entry stays built in**; CRT Pro's own stops now run wide (25% over 6 pts).
5. **Column H: retire the reminder for good.** Bar scoring replaces it, and nothing in this review needed it.
6. **Volume Bubbles and FVG/IFVG filters: wait.** Bubbles has about 7 logging days; re-test in late January.

## What still needs Tim

- Confirm the TradingView alerts renewal took: rows should keep coming 12/24 and after. If not, re-create them.
- Decide on VMap: keep logging (longs only is the open question) or switch it off.
- Volume Bubbles alert: it has been logging since 12/15. Leave it on.

## Method notes

- Same scoring as 11/18: entry = logged tracker entry; Div from the label close (pivot + 5 1m bars); CRT tag at the
  close of the bar before the tag; 120 min cap; ambiguous 2m/5m bars count as losses (28 CRT Pro, 1 VMap, 3
  Forward Test signals).
- Forward Test times are Central, +1 hour to ET. Sessions are by ET time of the entry (Div: of the label).
- 12/23 trades had less than the full 2 hours of bars at the pull (bars end 11:27 ET), so open ones are scored at the
  last bar.
- VMap's TP levels aren't 1R/2R/3R, so the (b)-(d) exit replay was run on CRT Pro only.
