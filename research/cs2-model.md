# CS2 player prop model (Underdog Streaks)
Researched: 2026-12-04 · Recheck by: 2027-03-04 · By: bets
## Bottom line
- Free data: bo3.gg API gives per-map kills/headshots for every pro match, no key. HLTV blocks (403), Liquipedia rate limits (429), PandaScore needs a key.
- v1 model in `analysis/cs2/` (kills, HS maps 1+2). Well calibrated on kills in a 3,119-row walk-forward backtest; HS slightly overconfident above 65%.
- Real edge vs Underdog lines unknown until we grade real lines. Use at 58%+ only.
## Details
- Endpoints: `/api/v1/matches` (sort=-start_date, filter[matches.tier][in]=s,a), `/api/v1/games?filter[games.match_id][eq]=ID`, `/api/v1/games/ID/players_stats`.
- bo3.gg `bet_updates` odds on finished matches are live/closing (leak); history uses our Elo instead. Type real pre-match odds with `--odds`.
- League (S/A, Jul-Dec 2026): KPR 0.652, HS% 51%, about 21 rounds per map (first to 13).
## Sources
- api.bo3.gg (tested 12/4/26), Tim's 12/4 Underdog slip
## Update 12/5
- Tracking: `analysis/cs2/ledger.csv` (every model pick + Tim's own) and `grade.py` (fills actuals from data/maps.csv, prints record by prop / side / tier, calibration, streak). Record after 12/4: model 5-2, avg prob 68% vs hit 71% (tiny sample).
- Form flags in `project.py`: last-5 vs last-20 per-map average (HOT +15%, COLD -15%), SLUMP = 3+ straight maps under line/2.
- 12/5 1 AM: api.bo3.gg returned 403 to the fetcher (data current through 12/4). Elo gave Nemiga 72% over Legacy (#10 vs #9), so ran 50/50 instead; Vitality vs NiP Elo only 62%, ran 80/20 as the check.
