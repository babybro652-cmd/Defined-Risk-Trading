# College basketball (CBB): full D1 slate (since 12/13; was big games only)

Tim, 11/14/26: college picks are CFB every Saturday and CBB big games only. Routine: "CBB big games only", daily 8:43 AM ET (skips days with none). No model yet; research picks from ESPN data, same idea as `analysis/ncaaf/`.

## What counts as a big game
- A Top 25 team (AP) against another Top 25 team or a power-conference team (ACC, Big Ten, Big 12, SEC, Big East), or
- A national TV game (ESPN, ESPN2, ABC, CBS, FOX, FS1, TNT, TBS, truTV, Peacock, NBC). ESPN+ and conference streams do not count.
- Skip Top 25 vs small-school buy games even on TV.

## Method
1. Slate: ESPN scoreboard `.../basketball/mens-college-basketball/scoreboard?dates=YYYYMMDD&groups=50&limit=400` (groups=50 is all D1; the default returns only Top 25). Rankings from `.../rankings`.
2. For each big game, pull `summary?event=<id>`: `predictor` (ESPN BPI matchup win %) and `pickcenter` (DraftKings spread, total, moneyline).
3. Fair spread from BPI win %: fair home spread = -11 x z(home win %), normal with sd 11 points (CBB margins). Examples: 60% = -2.8, 70% = -5.8, 76% = -7.8, 86% = -11.9.
4. Gap = line minus fair. Lean only at a gap of 3+ points; best 4 games at most per day.
5. Skip games where a key injury is unresolved (starter questionable, or out in the last box score with no update). ESPN's injury feed is often empty, so check the last box score for who started and played minutes.
6. Early season caution until mid-December: BPI leans on preseason priors, and teams have only played 2 to 4 games, many against buy-game opponents. Smaller stakes, and treat a 3 to 5 point gap as a lean, not an edge. From mid-December the gaps get more trustworthy.

## Player props
None. Tim, 11/15/26: CBB is sides and totals only, no player props.

## Logging and grading
- Log picks as Bets rows, Sport "NCAAB", Placed "Pick", with line, fair and a short reason. Never write J:K.
- Save `analysis/ncaab/picks-YYYY-MM-DD.md` per slate.
- Grade from the ESPN summary (final score and box score) in column I only (W, L, Void).
- Tracking (12/13): every pick, ML included, also goes in `out/cbb_track.csv` via `analysis/reports/model_track.py add` (BPI %,
  fair line, gap, model cover chance = Phi(gap / 11), ML chance = BPI win %); grade with `model_track.py grade`. Backfill from the
  picks files: `python3 analysis/ncaab/cbb_track.py backfill` (54 picks; spreads 32-19 vs 65% claimed through 12/12).

## Log
- 11/14/26: first slate. Thin Saturday (football day, no Big Ten games). Two big games: LSU @ #14 Gonzaga, Colorado @ Providence (Peacock).
- 11/15/26: 11/14 went 2-3 (sides 0-2, props 2-1). Six big games checked; only Louisville @ Memphis reached a 3-point gap (Memphis +8.5). Three props. Tim dropped the props the same morning: CBB is sides and totals only from 11/15.
- 11/17/26: 11/15 went 1-0 (Memphis +8.5 W); no big games 11/16. Seven big games checked; three reached a 3-point gap: Rutgers +18.5, Indiana +2.5, UNLV +18.5. Two are big-dog leans against BPI early-season priors; watch whether BPI underrates the top teams this early.
- 11/18/26: 11/17 went 2-1 (Rutgers +16.5 W placed, Indiana +2.5 W, UNLV +18.5 L). Five big games checked; two reached a 3-point gap: Rutgers +4.5, West Virginia +9.5 (both teams in each game on a back-to-back).
- 11/19/26: 11/18 went 1-1 (Rutgers +4.5 L, WVU +9.5 W; Tim passed after the lines moved). First pre-game run (1 hr before first tip, with chart in `out/`). Eight big games checked; picks NC State -2.5 (gap 6.4), VCU +2.5 (gap 5.0), $1.50 each from the $3 CBB budget. Kansas +3.5 (gap 4.8) skipped: Stokes DNP last night, Council out 3 games.
- 11/20/26: 11/19 went 3-0, all placed (NC State -3.5 W 93-83, VCU +1.5 W 83-77, VCU ML +104 W; $4.50 staked, +$4.40). Thirteen games checked (eight real matchups, five buy games skipped); one reached a 3-point gap: Oklahoma St +1.5 (gap 6.0). Northwestern +11.5 just missed (2.9). Tim then asked for the ranked buy games too: added Loyola MD +41.5 ($1), MVSU +38.5 ($0.50), Manhattan@Miami under 150.5 ($0.50); passed Coastal and EIU (4-game cap). BPI fair spread is compressed above about 97% win, so buy-game gaps also checked against season scoring averages.
- 11/21/26: 11/20 went 0-4 (none placed; Loyola lost by 42 on +41.5; buy-game side/total adds went 0-3). Season 9-9 (sides/totals 7-8). Two big games: Villanova +3.5 (gap 2.8) and Wright St +25.5 (gap 2.7) both just under 3, logged as conditional $0.25 picks (only at +4 / +26 or longer).
- 11/22/26: 11/21 went 2-0 (Villanova +3.5 W outright 79-73, Wright St +25.5 W lost by 4; both conditional, not placed). Season 11-9 (sides/totals 9-8). Four big games all under 3 (OKST +1.5 gap 2.8 logged conditional at +2); three ranked buy games, Delaware +28.5 (gap 5.7) as a $0.25 lean.
- 11/23/26: 11/22 went 1-1 (OKST +1.5 W outright 106-80, Delaware +28.5 L by 37). Season 12-10 (sides/totals 10-9); buy-game leans now 0-4, pass on them unless the case is strong. Four big games plus two ranked buy games; one pick: App State +4.5 (gap 4.5), $0.50. Bets tab full at row 1935, so the pick lives in the picks file only.
- 11/25/26: 11/23 went 0-1 (App State +4.5 L, lost by 6). Season 12-11 (sides/totals 10-10). 11/24 skipped (Jarvis offline). Fifteen big games checked; three reached a 3-point gap: Marquette +5.5 (4.1), Duke +2.5 (3.9), BYU -2.5 (3.5), $0.50 each; Ole Miss +6 conditional (2.7 at +5.5). Bets tab still full at row 1935: picks file only.
- 11/26/26: 11/25 went 2-2 (Duke +2.5 W outright, BYU -2.5 W by 3, Marquette +5.5 L by 6, Ole Miss +6 conditional L). Season 14-13 (sides/totals 12-12). Eighteen Thanksgiving games checked; picks Texas -7.5 (gap 6.5), Miami -1.5 (4.2), $0.50 each; BC +2 conditional (2.9). Skipped SMU +6.5 (3.5) on a starter DNP, UCLA and Tennessee (under 3 plus starter DNPs). Bets tab still full: picks file only.
  v2 (11:25 AM, Tim asked for more plays): all 21 D1 games; full plays Texas -7.5, Miami -2.5, Pacific -7.5 ($0.50); smaller leans (2-3 pt gap, $0.25) Army +11.5, SDSU +4.5, BC +1.5, South Carolina +4.5, Tennessee +3.5. Total $2.75.
- 11/27/26: 11/26 went 8-0 on the v2 list (full 3-0, leans 5-0). Season 22-13 (sides/totals 20-12). New $20/day budget; CBB capped at $8. Fifteen big games plus six power matchups checked; four full plays: Iowa St +2.5 (4.2) $2, UCLA -7.5 (4.1) $2, Tennessee +2.5 (6.6) $2.50, Texas Tech -7.5 (3.1) $1.50. Bets tab still full: picks file only. ESPN pickcenter swapped home/away odds on SDSU/TTU; trust the details string.
- 11/28/26: 11/27 went 1-4 (UCLA -7.5 W by 12; Iowa St +2.5 L by 5, Tennessee +2.5 L by 20, Texas Tech -7.5 L by 3, Georgia -5.5 L outright). Est. -$5.26 on $9. Season 23-17 (sides/totals 21-16). Back-to-back event games: our biggest gap (Tennessee 6.6) lost by 20.
  v2 (9:30 AM, Tim: "double down on cbb"): all 76 D1 games (63 priced). 16 reached 3+; six buy games and five others passed. Full plays Radford -1.5 (5.2) $2, Furman -6.5 (5.8) $2, NC Central +1.5 (3.8), Portland St +7.5 (3.6), Bethune-Cookman +10.5 (3.9) $1.50 each; leans Liberty +5.5 (2.8), Creighton +4.5 (2.5, lineup recheck) $0.75 each. Total $10. Picks file only.
- 11/29/26: 11/28 went 4-3 (Radford, Liberty, Portland St, Bethune-Cookman W; NC Central, Furman, Creighton L). Est. +$0.88 on $10. Season 27-20 (sides/totals 25-19). CBB cap now $5 (full $1.50, lean $0.75). All 50 D1 games; four big games all under 3 (Memphis -5.5 at 2.7). Picks UMass +2.5 (3.6), Utah St +1.5 (4.6), JMU -5.5 (6.6), American -7.5 (4.6), $1.50 each. Skipped Sacred Heart and USC Upstate on starter DNPs. Picks file only.
- 11/30/26: 11/29 went 2-2 (UMass +2.5 W outright, American -7.5 W by 17; Utah St +1.5 L by 6, JMU -5.5 L by 4). Est. -$0.40 on $6. Season 29-22 (sides/totals 27-21). Budget now $2/day (FD $7.84): CBB $1 max. 19 D1 games; big game Rider +42.5 at UConn (gap 10.8) passed as a buy game. Picks Montana +21.5 (6.6), Lindenwood +8.5 (5.3), $0.50 each. Skipped Montana St -5.5 (3.7) on two starter DNPs, FAMU +24.5 (buy game). Picks file only.
- 12/2/26: 11/30 went 2-0 (Lindenwood +8.5 W outright 84-61, Montana +21.5 W lost by 15). 12/1 skipped (outage). Season 31-22 (sides/totals 29-21). Eight big games; MSU -7.5 (gap 3.2) $0.50; Miami -5.5 (2.7) lean $0.25 only at -5. Skipped Kentucky +13.5 (3.0) on a Moreno DNP, Central Ark +31.5 (buy game). Picks file only.
- 12/4/26: no big games 12/3. Two big games: #16 UConn vs #4 Illinois (neutral, ILL -4.5, fair -6.2, gap 1.7) and Harvard at #13 Duke (DUKE -32.5, fair -27.6, gap 4.9, buy game). No plays. Season stays 33-22.
- 12/5/26: 12/4 no plays (ILL covered, Harvard +32.5 covered by 0.5). Twelve listed big games plus three TNT games; one play: Cincinnati -3.5 vs Xavier (gap 4.8), $0.75. Skipped Oregon +5.5 (3.3) on two starter DNPs; Drake +23.5 (3.1) and Texas St +23.5 (5.0) passed as buy games. Picks file only.
- 12/6/26: 12/5 went 1-0 (CIN -3.5 W, 95-81). Season 34-22 (sides/totals 32-21). Five big games; none reached 3 points. UNC -6.5 (gap 2.8) logged as a $0.25 conditional lean at -6 or better. Kansas pass also on Stokes DNP. Picks file only.
- 12/7/26: 12/6 went 0-1 (UNC -6.5 conditional L, won 84-80 by 4; not placed). Season 34-23 (sides/totals 32-22). One big game: #15 Indiana at Iowa (FS1). Pick IOWA -1.5 (BPI 70.6%, fair -6.0, gap 4.5), $0.75, take at -2.5 or better. Same fives both teams. Picks file only.
- 12/9/26: 12/7 went 0-1 (IOWA -1.5 L, Indiana won 91-71). Season 34-24 (sides/totals 32-23). Three big games (WVU at #23 Pitt, #4 MSU at Maryland, #25 Utah St at #19 BYU); all gaps under 1.5 (max MSU 1.3). No plays. Picks file only.
- 12/10/26: 12/9 no plays. One big game: Iowa St at Iowa (FS1); BPI Iowa 51.4% (fair IOWA -0.4) vs ISU -1.5, gap 1.9. No AP Top 25 teams on the slate. No plays. Season stays 34-24.
- 12/11/26: 12/10 no plays. Two big games: #17 Tennessee at Purdue (FOX; TENN -3.5, fair -2.9, gap 0.6) and Wichita St vs Kansas St (TNT, neutral; WICH -6.5, fair -8.7, gap 2.2). No plays. Season stays 34-24.
- 12/12/26: 12/11 no plays. Fourteen big games (Jarvis list plus Villanova vs Wisconsin on FOX). Picks UNC +2.5 (gap 4.7) $0.75, Wisconsin +4.5 (4.1) $0.75, Marquette -8.5 (3.5) $0.50. Passed PSU +29.5 (5.6) as BPI-compressed. Season 34-24 entering. Picks file only.
- 12/13/26: 12/12 went 2-1 (UNC +2.5 W, Marquette -8.5 W, Wisconsin +4.5 L). Season 36-25 (sides/totals 34-24). Tim: screen the WHOLE D1 slate, up to 8 best edges. 36 games, 27 priced; 11 reached 3+, 7 were buy games or BPI-compressed (passed), GRAM -4.5 (5.0) skipped on a starter DNP. Picks RAD +19.5 (4.3) $0.75, APP -5.5 (3.9) $0.75, HOU -10.5 (3.1) $0.50. Totals screen from scoring averages runs about +4 high; no totals model yet. Picks file only.
- 12/16/26: delayed run (pause; 12/14-12/15 not run here, grading handled by a separate pass). 53 D1 games, 44 priced; 20 reached 3+, 13 buy games passed, COLU -10.5 (5.9), CHSO +3.5 (3.2) and LIP +14.5 (3.1) skipped on starter DNPs. Picks UWF -4.5 (8.0, small: BPI thin), TOL -5.5 (5.5), TXST -8.5 (3.2), UVU +16.5 (3.6); ML edges TOL -239, BALL +171, USF +276, TROY +128. Total $3.50. Picks file only.
- 12/17/26: 12/16 went 1-7 (Toledo ML W; TOL -5.5 L by 1, UWF, TXST, UVU spreads L; Ball St, USF, Troy MLs L). None placed. Season 38-34 (sides/totals 35-30). 18 D1 games, 13 priced; one spread at 3+ outside buy games: WAG -1.5 (4.4) $0.75 plus WAG ML -135 (+22.7% EV) $0.50; ILST ML +334 at Murray (+27.6% EV, spread gap 2.5) $0.25. Four buy games passed. Total $1.50. Picks file only.

- 12/18/26: 12/17 went 0-3 (ILST ML, WAG -2.5, WAG ML; all placed, -$1.50). Season 38-37 (sides/totals 35-31). 41 D1 games, 32 priced; FD lines via Unabated. One spread at 3+ outside buy games: RICH -6.5 (5.1) $0.75 plus RICH ML -275 (+16.6% EV) $0.50; ML edges UIC -122 (+17.9%) $0.50 at noon, HPU +260 at LSU (+20.6%) $0.25. Passed FDU ML (+8.8%, starter DNP) and NHVN +1060 (BPI tail). Total $2.00. Picks file only.
- 12/17: Unabated feed DOES cover CBB (league key "cbb", FanDuel book 2). Pull FD prices + Gambly links (?utm_campaign=timwilliams) for every pick via analysis/odds/unabated.py odds("cbb").
