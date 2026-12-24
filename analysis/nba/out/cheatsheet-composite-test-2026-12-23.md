# Cheat sheet "Composite Score" test (Gemini method), 12/23/26

Tim (12/23): another AI ranked first basket picks from the @NBAFirstBasket Tip-Off and First Basket cheat sheets.
"Can you analyze this and test it." Comparison only: our model still decides every pick (Tim 10/30, 11/20).

Script: `analysis/nba/reports/cheatsheet_composite_test.py`. Data (hand transcribed from the archived sheet images):
`out/cheatsheet/composite_test/tip.csv` (tip %, team 1st score, C/F/G scored and allowed), `fb.csv` (Dec slates and
12/23), plus November rows from `out/cheatsheet/fbsheet_log.csv`. Truth = first points incl FT (`out/top3_log.csv`).
Full output: `out/cheatsheet/composite_test/results_2026-12-23.txt`.

## Verdict: ignore it (do not use as a tiebreak either)

It ranked worse than our model on the same 87 games, its percentages run far too high, and the matchup term adds nothing.

## The method and its problems

Composite = Team 1st Score rate x Player 1st Bsk % x positional matchup edge.

1. **Double counts.** "1st Bsk" is a share of the team's first baskets, so Team 1st Score x 1st Bsk is the sheet's own
   "1st Gm" column rebuilt by hand. "Adjusted for tip %" counts the tip twice: Team 1st Score already includes every tip
   that team won.
2. **Not a probability.** The product is not normalized. 1st Bsk shares on one team add to 111% (DET 12/23) or 179%
   (POR 12/23) because each player's rate uses only his own games. A game's ten scores do not add to 100%.
3. **Tiny samples.** 1st Bsk rests on 1-30 starts: Jrue Holiday 100/100/100 (POR 12/23), Payton Pritchard 100% (12/16),
   Kobe Sanders 67% (12/18), Ryan Dunn 50/50/50, Aday Mara 63%. The method ranks these first.
4. **Position splits are from last season**, team level, on rosters that have changed (Davis WSH, Holiday POR, LaMelo MIN).
5. **Weights are not stated**: Gemini never says how tip, H2H and first-shot FG% adjust the team rate, so its numbers
   cannot be reproduced. I tested three versions (below).
6. **Fact check.** Gemini's examples (TOR @ WAS, DET @ OKC) are from a 12/22 slate we never got sheets for. "Davis 3-0 H2H
   vs Poeltl": our tip data has Davis 2-0 in 2024-25 and 1-0 in 2026-27, so 3-0 over three seasons, but only 1-0 in the
   "last 2 seasons" the sheet prints. Teams and dates should be checked before using anything it says.

Ours instead: a possession chain (tip, who shoots, make or FT trip, rebound, putback) on multi-season data, with
calibrated tip and shrinkage. Each game's chances add to 100%. On this sample our #1 expected 16.6% and hit 18.4%.

## Backtest: 87 games, 12 slates (11/12-11/18, 12/10-12/19)

Same games for every method. All 2026-27 slates where we have both sheets, a graded game and our logged picks.

| Method | #1 hit | top 2 hit | #1 expected | top 2 expected |
|---|---|---|---|---|
| Composite, Gemini version (team rate = average of normalized 1st score and tip %) | 12 (14%) | 24 (28%) | 23% | 39% |
| Composite, printed Team 1st Score | 11 (13%) | 17 (20%) | 22% | 38% |
| Composite, no matchup term | 14 (16%) | 23 (26%) | 21% | 38% |
| Sheet 1st Bsk alone | 10 (11%) | 19 (22%) | n/a | n/a |
| Sheet 1st Gm alone | 14 (16%) | 18 (21%) | 24% | 41% |
| **Our model** | **16 (18%)** | **26 (30%)** | 17% | 30% |

- Composite minus ours: top 2 -2.3 pts (95% range -11.5 to +8.0); #1 -4.6 pts (-12.6 to +3.4). Not significant either way.
- Overconfident: its #1 claims 23% on average and hits 14%. Players it puts at 15-20% scored 8% of the time.
  Ours is about right (12.5% predicted vs 13.3% hit in the 10-15% bucket).
- The matchup term does not help: removing it gives 14 #1 hits vs 12.
- Tiebreak test (our top 3 re-ordered by the composite): #1 18 vs 16 as ranked, top 2 25 vs 26. Noise.
- Agreement: same #1 in 22 games, and that #1 hit 8 of 22 (36%). When they differ, ours hit 8 of 65 and the composite
  4 of 65. The agreement split looks interesting, but 22 games cannot prove it. Track it; don't bet on it.
- FanDuel: prices logged only for our top 3 since 12/13 (97 rows, 33 games). Hits 16 vs 13.9 FD implied. The composite's #1
  had a logged price in 16 games (only when he was also in our top 3), so there is no fair market test of the composite.

## Sample size

87 games. First basket hit rates are 15-30%, so one game moves a rate by 1.1 pts. Separating a 5-point gap in top 2 hit
rate (30% vs 25%) needs about 500-600 games of paired results. The agreement filter (36% on 22) needs about 100 agree-games,
roughly 400 slate games. Until then, the honest read is "not better, and badly calibrated."

## Tonight 12/23 (pending; games tip 7 PM ET)

Composite (Gemini version, normalized) vs our 4:56 PM build (the model's own lineup estimate, before official lineups; the routine's
plan and lineup rerun are what count). * = differs.

| Game | Composite top 2 | Our top 2 |
|---|---|---|
| DET @ ATL* | Daniels 22%, I. Joe 15% | Collins 14%, Okongwu 13% |
| CHA @ ORL* | C. White 23%, Bane 18% | Carter 13%, Bane 13% |
| CLE @ WSH* | Mobley 22%, Allen 19% | Davis 16% (DTD), Mobley 14% |
| POR @ BOS* | Holiday 26% (1-game sample), Tatum 16% | George 14%, Clingan 13% |
| CHI @ MIA* | Klay 22%, Giannis 17% | Adebayo 21%, Powell 13% |
| SA @ BKN* | Wembanyama 29%, Champagnie 24% | Wembanyama 24%, Vassell 11% |
| UTAH @ NY* | Markkanen 35%, Jackson Jr. 14% | Towns 16%, Brunson 15% |
| HOU @ PHI* | Durant 26%, Maxey 18% | Sengun 17%, J. Brown 13% |
| OKC @ NO* | J. Green 18%, Zion 15% | Mara 13%, SGA 12% |
| MIN @ MIL* | Herro 17% (Q), Kuminga 16% | Ware 12%, Burries 12% |
| TOR @ MEM* | Edey 28%, Coward 16% | Edey 15%, Poeltl 14% |
| IND @ PHX* | Ryan Dunn 21% (tiny sample), Booker 21% | Booker 16%, Zubac 14% |
| DEN @ LAL* | Doncic 17%, Thybulle 16% | Doncic 21%, Jokic 16% |
| DAL @ SAC (same two, order flipped) | Sabonis 25%, Flagg 16% | Flagg 16%, Sabonis 15% |
| GS @ LAC* | Kobe Sanders 18% (tiny sample), Garland 14% | Curry 13% (DTD), Bassey 12% |

Same #1: SA (Wembanyama), TOR @ MEM (Edey). Grade after tomorrow's 10:07 refresh fills top3_log for 12/23:
`python3 analysis/nba/reports/cheatsheet_composite_test.py` (12/23 joins the backtest automatically).

## Graded 12/24

12/23: composite #1 0 of 15, top 2 2 of 15 (Allen, Booker both at #2). Ours #1 1 of 15 (Booker), top 2 2 of 15 (Booker, Allen).
Composite listed Herro (OUT) and Holiday (did not start). Running, 102 games: composite #1 12 (12%), top 2 26 (25%); ours #1 17
(17%), top 2 28 (27%). Composite minus ours, top 2: -2.0% (95% -9.8% to +5.9%). Still not better, still overconfident.
