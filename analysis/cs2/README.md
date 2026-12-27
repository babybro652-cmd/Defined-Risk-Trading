# CS2 player props v1 (Tim 12/4/26)

For Underdog Streaks: kills and headshots on **maps 1+2**, Higher / Lower.

## Run
```
python3 analysis/cs2/fetch_data.py --days 150          # refresh (incremental, ~1 min per 50 new matches)
python3 analysis/cs2/project.py --match "FUT vs Spirit" --player magixx --prop kills --line 25.5
python3 analysis/cs2/project.py --match "FUT vs Spirit" --player dem0n --prop hs --line 19.5 --odds 2.40 1.55
python3 analysis/cs2/backtest.py                       # walk-forward check
python3 analysis/cs2/grade.py                          # fill ledger actuals from data/, print record
```

## Tracking (12/5)
- `ledger.csv`: one row per model pick (rank 1-5) plus Tim's own picks (rank "Tim"); played_by_tim Y/N, actual, result W/L/void.
  12/13: added cutoff ("Higher at 23.5 or lower"), streak ("12/11 B"), streak_pos (1, 2, ...) and map_scope (maps 1+2).
  Fill them when Tim places a pick. Streak B (12/11) ended 3-1: nafany 18 HS W, nitzie 17 HS W, DYLAN 28 K W, Aleksib 19 K L.
  The weekly `analysis/reports/model_scorecard.py` reads the ledger.
- Add each board's top picks ungraded; after the match run `fetch_data.py` then `grade.py` (maps 1+2, first match on the pick date or next day).
- `grade.py` prints all / model / Tim-played / top-2 records, by prop, Over vs Under, tier, calibration and current streak (slump at 3+ L).
- `project.py` prints Form: last-5 vs last-20 per-map avg (HOT / COLD at 15%) and straight maps under the line's per-map pace (SLUMP at 3+).
- `--odds A B`: decimal match odds in `--match` order (FanDuel / any book). Best input for team strength.
- Without `--odds`: bo3.gg upcoming-match odds if listed, else our Elo (seeded from bo3.gg rank).
- `--p 0.62` sets the player's team win prob directly. `--before YYYY-MM-DD` limits player history (testing).
- Output: projection, 80% range, P(higher) at the line, and Higher-at / Lower-at cutoffs (58% needed).

## Data
- Source: free bo3.gg API (`api.bo3.gg/api/v1`): `matches`, `games?filter[games.match_id]`, `games/<id>/players_stats`
  (kills, headshots, deaths, ADR, rating per player per map). No key. HLTV 403, Liquipedia 429, PandaScore needs a key.
- `data/maps.csv` (player-map rows), `data/matches.csv`. Tier S and A only (`--tiers s,a,b` widens).
- Checked against Tim's 12/4 slip: magixx 14+19 = 33 kills, dem0n 16+5 = 21 HS. Matches.
- bo3.gg `bet_updates` odds on finished matches are live/closing (favorites "won" 90%), so history never uses them.

## Model
1. Team win prob p (odds, else Elo built from results in matches.csv; Elo favorites win 62%).
2. KPR from the last 20 maps, each divided by 1 + 0.17 x (p - 0.5) for that match (strong side frags more), shrunk to
   league KPR (0.652) with 60 rounds of weight.
3. Rounds per map drawn from real maps with a similar p gap (close match = more rounds).
4. Kills per map: negative binomial (mean KPR x rounds, r about 87). Headshots: binomial(kills, HS%), HS% from last 30
   maps shrunk to league 51% (60 kills weight). 20,000 sims over 2 maps.

## Backtest (12/4, 150 days of S/A tier, walk-forward from 8/23, 3,119 player-matches)
- Calibration is good for kills (pred 27/40/50/60/72% vs real 26/39/49/58/72%). HS runs hot at the top
  (pred 72% real 66%): treat HS P above 65% as about 65%.
- Error: kills MAE 5.97 vs naive last-10 avg 6.40; HS 3.76 vs 3.94.
- Hit rate at 58%+ vs a naive line (last-10 avg x2 at the .5 above): kills 68%, HS 65%. Vs a last-20 line: 67% / 63%.
  These overstate real edge: Underdog lines are sharper than a raw average, and the .5-above rounding favors Lower.
  Only real Underdog lines graded over time will show the true hit rate.

## Limits
- No map-pool / veto data (maps 1+2 unknown until veto), no role or stand-in checks, no LAN vs online split.
- Players with under ~10 maps in tier S/A are shaky (shrinks to league average).
- Elo uses all results in the file; Bo1 matches have no "maps 1+2".
- Overtime adds rounds; the round sampler includes OT maps, so it is priced in on average.

## Log
- 12/4: v1 built. Tim's 12/4 entry (pre-match, Elo only): magixx O25.5 kills, model 25.1 (PASS, lean Lower), hit 33.
  dem0n O19.5 HS, model 19.8 (PASS), hit 21. Both coin flips by the model.
- 12/4 (Streaks board, 1 PM): LT = Lunacy, WBT, HT = Hype Tech, JS = Johnny Speeds, APOGEE = Betclic, B8 are tier B/C;
  added 131 of their matches (any tier) to data/. Picks in `picks-2026-12-04.md`: S1zzi U30.5 K, Alex666 U25.5 K. Grade here.
- 12/4 (Streaks board, 5 PM): ShindeN/BARCA, paiN/Galorys, Isurus/REDA (tier B, Brazil); added 145 matches. Picks in
  `picks-2026-12-04-5pm.md`: tom1jed U28.5 K, RivoCS O28.5 K. Note: bo3.gg slugs do not follow team1/team2 order; read ids.
- 12/5 (1 AM board): NiP/Vitality, Legacy/Nemiga. bo3.gg 403 (no refresh, data through 12/4). Picks in `picks-2026-12-05.md`:
- 12/11 (9 PM NA tier C): Villainous/LAG, Overtake Sector/NuTorious. 3 maps each, hand projections. Ledger: DYLAN O26.5 K, backup Bwills O28.5 K.
  sjuush O25.5 K (pick 4); backups ksloks U27.5 K, KaiR0N- U32.5 K. Names in data: SYPH0, KaiR0N-.
- 12/12 (Sat 4 AM): DYLAN W (from Tim's streak checks). G2/NAVI picks in `picks-2026-12-12.md`: Aleksib O22.5 K, backup r1nkle O9.5 HS.
  Data fix: removed matches 135519, 134443, 135520 (bo3.gg attached other teams' player stats; duplicates of 134451, 134431, 135449).
  Check for duplicate stat lines after each fetch. NAVI "Wonderful" = w0nderful in data.
- 12/27 (Sun 12 AM BEA vs WXM, 7 AM LUN vs Nemesis): bo3.gg 403, data through 12/4; opponents not in data (--p assumed). Picks in `picks-2026-12-27.md`; ledger streaks "12/27 A" / "12/27 B".
