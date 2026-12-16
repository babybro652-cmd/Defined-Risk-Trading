# NFL Week 14 picks (Saturday recheck 12/12/2026)

Week check: Sunday 12/13 is Week 14 (TNF MIN @ NE was Week 14; Week 15 starts Thu 12/17). The incentives sheet
(`analysis/nfl/inputs/2026-12-11-incentives-milestones.md`) is labeled Week 15 but covers this Sunday's games.

Runs: `build_tracker.py --week 14 --slate 14` (TNF stats in), `first_td_data.py --download` (nflverse lines, rosters,
depth were stale since 11/28; Week 14 lines were blank in the Thursday first TD run), `first_td_week.py --week 14`,
then `build_tracker.py --week 14 --slate 14 --injuries-only` with the fresh roster (fixed Kenneth Walker III and
Josh Jacobs being dropped as "roster inactive"). Pushed Injuries, Week Shortlist, Notes, Defense to the NFL Scorer
Tracker. Game-day inactives: not posted (Sunday 11:43 run sees them).

Bet Tracker Bets tab is full at row 1935 (last row 11/22), so no 12/13 Pick rows exist there. This file is the log.

## Anytime TD shortlist (TD model v2; RB/QB only per the 11/8 rule)
Opp rank = 2026 TDs allowed to the position, #1 softest.
| Player | Game | Opp rank | Chance | Fair | Take-at | Note |
|---|---|---|---|---|---|---|
| Christian McCaffrey SF | LAR @ SF 4:25 | 32 | 69.6% | -229 | -191 | Play; 115 career TD milestone |
| James Cook III BUF | BUF @ GB 8:20 | 4 | 57.9% | -138 | -115 | Play |
| Derrick Henry BAL | TB @ BAL 1:00 | 23 | 57.5% | -135 | -113 | Play; 12th rush TD milestone |
| Kenneth Walker III KC | KC @ CIN 1:00 | 23 | 55.4% | -124 | -103 | Play |
| Omarion Hampton LAC | LAC @ LV 4:05 | 7 | 55.1% | -123 | -102 | Play; Vidal out |
| Bucky Irving TB | TB @ BAL 1:00 | 10 | 50.9% | -103 | +116 | Play |
| Jonathan Taylor IND | IND @ PHI 1:00 | 16 | 47.3% | +112 | +134 | Play; Richardson at QB (cut applied) |
| Jahmyr Gibbs DET (Q) | TEN @ DET 1:00 | 9 | 68.1% | -213 | -178 | Q ankle; confirm active Sunday |
| Josh Jacobs GB (Q) | BUF @ GB 8:20 | 13 | 63.1% | -171 | -143 | Q finger/ankle |
| D'Andre Swift CHI (Q) | CHI @ MIA 1:00 | 7 | 52.9% | -113 | +107 | Q knee |

## Receptions shortlist (2026 catches per game; opp = WR/TE catches allowed rank, #1 softest)
| Player | Game | Opp rank | Avg | Over 4.5 | Over 5.5 | Note |
|---|---|---|---|---|---|---|
| Amon-Ra St. Brown DET | vs TEN | 1 | 6.9 | 10/12 | 9/12 | Best matchup; 7 rec to 90 for season |
| Jaxon Smith-Njigba SEA | vs NYG | 17 | 7.3 | 11/12 | 9/12 | 72 yds to 5,000 career |
| Chris Olave NO | at CAR | 2 | 6.3 | 8/12 | 8/12 | Floor 1; Shough out |
| Matthew Golden GB | vs BUF | 19 | 5.4 | 9/12 | 7/12 | |
| Brock Bowers LV (Q) | vs LAC | 16 (TE) | 6.2 | 6/8 | 6/8 | Q ankle, expected to play; Mendoza at QB |
Pass: Ja'Marr Chase vs KC (rank 32, floor 1); DeVonta Smith (Milton at QB).

## Drop / do not bet (injury)
Puka Nacua (season over; ESPN feed still shows Active, sheet hand-fixed), Quinshon Judkins Out (Sampson / Sanders lead),
Dallas Goedert Out (Stowers TE1), Rashod Bateman Doubtful, Ollie Gordon II Doubtful (Jaylen Wright lead), Colston Loveland Out,
Kimani Vidal Out, Kayshon Boutte Out. Check Sunday: Gibbs, Swift, Jacobs, Tuten (Mon), Bowers, Deebo, Mike Evans, Malik Nabers (DNP Fri, no designation).
QB changes: Dalton (ATL), McCord (MIA), Milton (PHI), Richardson (IND), Mendoza (LV), Rudolph (PIT, Mon).

## Week 18 rest rule
Not in force (Week 14). No team has announced resting starters.

## Incentives tiebreakers (comparison only)
Henry 1 rush TD / 106 rush yds (proj about 60, no), McCaffrey 1 TD, Taylor 1 rush TD, Gibbs 1 TD (Q), Pollard 1 rush TD (34%, small stake tier),
Watson 16 rec yds (low bar, already priced), Ty Johnson 8 rec yds (0.8 touches a game, no).

## First TD either pairs, top-2 combo per game (Saturday run)
TB@BAL Henry or Irving 32.2% (fair +211, take +273); TEN@DET Gibbs (Q) or St. Brown 34.0% (+194, +253); CHI@MIA Swift (Q) or Monangai 33.4% (+199, +259);
IND@PHI Taylor or Barkley 29.6% (+238, +305); NO@CAR Hubbard or McMillan 28.9% (+246, +316). Full list `analysis/nfl/out/first_td_either_wk14.csv`.

## Tim slips 12/12 (Week 14 Sunday, FanDuel, Bet Protect+)
- 12-leg SGP+ $1 (+$0.03) at +25041, pays $251.42: Cook ATD, Jacobs ATD, Golden 6+ rec, Hampton ATD, Bowers 6+ rec, Gibbs ATD, St. Brown 5+ rec, Henry ATD, K. Walker ATD, Olave 6+ rec, McCaffrey ATD, JSN 5+ rec.
- 7-leg SGP+ $1 at +2679, pays $27.79: Cook ATD, Jacobs ATD, Henry ATD, K. Walker ATD, Gibbs ATD, Hampton ATD, McCaffrey ATD (bet id us-nc:01m9nnw6zye7ssf5k8crpg9syt).
- 5-leg $1 at +1046, pays $11.46: St. Brown 5+ rec, Olave 6+ rec, Bowers 6+ rec, JSN 5+ rec, Golden 6+ rec.
- FanDuel balance after: $11.46. Gibbs and Jacobs questionable: confirm at Sunday inactives rerun.
- KYM: Hampton rush yds line is 70.5, past our 69.5 cutoff -> SKIP (underdog lesson). Use backup McCaffrey Lower only at 61.5 or higher.
- KYM girlfriend pick 2: Cook rush yds Higher 93.5 (cutoff 95.5, proj 110) -> GOOD. McCaffrey line 56.5 (cutoff 61.5) -> skip; Tim needs a new pick from the board.

## Saturday 4 PM rerun (12/12): first TD cards, combos, 2+ TDs (new format)
Runs: `first_td_data.py --download` (fresh lines/rosters), `first_td_week.py --week 14 --out "Puka Nacua"` (ESPN still lists
Nacua Active), `build_tracker.py --week 14 --slate 14 --injuries-only`, then `make_ftd_cards.py --week 14` and
`make_ftd_combos.py --week 14`. Game-day inactives: not posted. Bet only off the Sunday 11:43 run.
Charts: `out/charts/ftd_cards_wk14_p1..p4.png`, `ftd_combos_wk14.png`, `td2_combos_wk14.png`, `first_td_wk14.png`,
`first_td_either_wk14.png`. Tables: `out/td2_wk14.csv`, `out/ftd_combos_wk14.csv`, `out/first_td_either_wk14.csv`.

Top first TD (chance, fair, take-at): Swift (Q) 21.6% +362 / +454; Gibbs (Q) 21.6% +363 / +455; Hubbard 19.1% +424 / +529;
Taylor 17.3% +477 / +592; Henry 17.2% +482 / +599; McCaffrey 16.8% +494 / +613; Charbonnet 16.8% +495 / +614; Irving 15.0% +565 / +698.
Either pair (top): Gibbs (Q) or St. Brown 34.0% take +253; Swift (Q) or Monangai 33.4% take +259; Henry or Irving 32.2% take +273 (best with no Q).
First TD combos ($0.10, tracking-size): 2-leg Swift + Gibbs 4.7% take +2465; Hubbard + Taylor 3.3% take +3526; Henry + McCaffrey 2.9% take +4055.
2+ TDs (Poisson x0.90 from anytime chance): McCaffrey 30.1% fair +233 take +299; Gibbs (Q) 28.5% +251 / +321; Jacobs (Q) 23.7% +322 / +407;
Charbonnet 20.5% +387 / +485; Cook 19.3% +417 / +521; Henry 19.0% +426 / +531. 2-leg: McCaffrey + Gibbs 8.6% take +1301; McCaffrey + Cook 5.8% take +1965.

### Risk to Tim's placed parlays
- Gibbs ATD (12-leg, 7-leg): Questionable (ankle). Jacobs ATD (12-leg, 7-leg): Questionable. Bowers 6+ rec (12-leg, 5-leg): Questionable (ankle), Mendoza at QB.
  If one is inactive FanDuel normally voids that leg and reprices the parlay; check the slip Sunday. If he plays limited, the leg is live and weaker.
- No other leg touched by today's injury news (Nacua, Judkins, Goedert, Bateman, Gordon, Loveland, Vidal are not legs). Vidal out helps Hampton; Reed out helps Golden.

## Sunday inactives rerun (12/13, 11:45 AM ET)
Runs: `first_td_week.py --week 14 --out "Puka Nacua"`, `build_tracker.py --week 14 --slate 14 --injuries-only`,
`make_ftd_cards.py --week 14`, `make_ftd_combos.py --week 14`. Game-day roster: 1 PM games POSTED (final); 4 PM and SNF
NOT posted (preliminary).
Fix: ESPN pre-fills 4 PM / SNF game rosters hours early with stale didNotPlay flags (Bowers flagged though Pelissero
reports he plays). `availability.fetch_game_roster` now treats a game roster as posted only within 100 min of kickoff.

Inactive (1 PM): Jahmyr Gibbs (ankle), D'Andre Swift (knee). Next up: DET Sione Vaki / Isiah Pacheco, CHI Kyle Monangai.
Late games: Bowers expected to play, Jacobs "good to go" (Pelissero); confirm at about 2:35 PM and 6:50 PM.

Changes: TEN@DET top now Vaki 16.1% (+521 / take +646), Pacheco 12.0%, St. Brown 11.4%; pair Vaki or Pacheco 28.0% take +328.
CHI@MIA top now Monangai 21.1% (+373 / take +467), Odunze 14.3%, Burden 12.2%; pair Monangai or Odunze 35.4% take +239.
Small bumps elsewhere (Chase 9.1 -> 11.0%, McMillan 9.8 -> 11.1%). Combos lead: Monangai + Hubbard 4.1% take +2831.
2+ TDs: Gibbs leg gone; top 2-leg now McCaffrey + Jacobs (Q) 7.3% take +1548.

Tim's slips: Gibbs ATD leg (12-leg, 7-leg) inactive -> FanDuel normally voids the leg and reprices. All 1 PM legs active
(Henry, Walker, St. Brown, Olave). Late legs preliminary, no new injury news. KYM: Drake London active (1 PM);
James Cook no injury designation (SNF, roster not posted).

## Tim's real-money slips 12/13 (FanDuel), vs our model
Logged in `analysis/nfl/out/nfl_track.csv` (legs as "Parlay leg", parlay as placed $1). Edge = our chance x real decimal price - 1.

Either Player first TD, 5-leg parlay, $1 at +27204 (pays $273.04):
| Leg | Price | Ours | Fair | Take-at | Edge |
|---|---|---|---|---|---|
| Meyers or Tuten (PIT@JAX Mon) | +245 | 20.1% | +397 | +496 | -31% |
| Jacobs or Cook (BUF@GB SNF) | +200 | 25.7% | +289 | +367 | -23% |
| JSN or Charbonnet (NYG@SEA) | +150 | 28.1% | +255 | +327 | -30% |
| McCaffrey or Kittle (LA@SF) | +215 | 24.7% | +304 | +385 | -22% |
| Jeanty or Hampton (LAC@LV) | +235 | 26.7% | +274 | +349 | -10% |
Parlay: ours 0.096% (fair about +103,800) vs +27,204 paid: about -74% EV. Every leg shorter than fair; Jeanty/Hampton closest.

Anytime TD, 4-leg parlay, $1 at +889 (30% boost from +683, pays $9.89):
| Leg | Price | Ours | Fair | Edge |
|---|---|---|---|---|
| Charbonnet | -145 | 58.9% | -143 | 0% |
| McCaffrey | -195 | 69.6% | -229 | +5% |
| Jeanty | -110 | 42.7% | +134 | -18% |
| Cook | -165 | 58.4% | -140 | -6% |
Parlay: ours 10.2% (fair +878) vs +889 boosted: about +1% EV (break-even); unboosted +683 would be -20%. Jeanty is the weak leg (backup QB cut).

## 4 PM inactives check (12/13, 2:35 PM ET)
Run: `first_td_week.py --week 14 --out "Puka Nacua"`. LAC@LV game roster now inside the 100 min window and still flags
Bowers, Tre Harris, Thornton, Benson, Davis didNotPlay. Not trusted: the same list also flags LV starters Adam Butler and
Tonka Hemingway (both reported set to play) and repeats several Week 2 inactives (O'Connell, D. Johnson). Pelissero 12/13:
Bowers expected to play. Reran with `--no-inactives`: late-game rows identical to the 11:45 run, so the 11:45 outputs,
cards and combos stand (committed files kept). 4:25 rosters (NYG@SEA, LA@SF) not posted yet.
Tim's legs: Bowers Q (expected active, official list not confirmed), Hampton, Jeanty, McCaffrey, Kittle, JSN, Charbonnet:
no injury designation, active. Jacobs (Q) / Cook: SNF, check about 6:50 PM. Meyers / Tuten (Q): Monday.
Lesson: ESPN core game roster didNotPlay is unreliable even inside 90 min; confirm a star's inactive with a news source.

## RESULTS (graded 12/16 catch-up; Tuesday routine missed, system paused 12/13 night to 12/16)
Runs: `build_tracker.py --week 14` (all 14 Week 14 games incl. MNF), `first_td_data.py --download`, `nfl_track.py grade --week 14`.
Fix: `nfl_track.nm()` now strips "[Tim parlay leg]" tags; before the fix every Tim leg graded Void/L by name mismatch.

First TDs: CLE R. Sanders, BUF J. Cook (rec), CHI K. Raymond, DEN P. Bryant, HOU X. Hutchinson, IND Q. Watkins, CIN Burrow (rush),
LAC McConkey, SF Kittle, MIN J. Mason, CAR Tremble, SEA Charbonnet, JAX Dobbins (MNF), BAL Cuevas, DET Goff (rush).

Tim's slips (all $1, all lost, -$5.00 plus $0.03 Bet Protect+):
- 12-leg +25041: L. Gibbs void (inactive). Missed: K. Walker 0 TD, McCaffrey 0 TD, Golden 4 rec (6+), Bowers 3 rec (6+). 7 of 11 live legs hit.
- 7-leg ATD +2679: L. Gibbs void; K. Walker and McCaffrey 0 TD (Cook 2, Jacobs 1, Henry 1, Hampton 1 hit).
- 5-leg receptions +1046: L. St. Brown 10, Olave 7, JSN 7 hit; Golden 4, Bowers 3 missed.
- Either-pair 5-leg +27204: L, 3 of 5 (Jacobs/Cook W via Cook, CMC/Kittle W via Kittle, JSN/Charbonnet W via Charbonnet; Jeanty/Hampton L McConkey; Meyers/Tuten L Dobbins). Our top MNF pair was Tuten or Dobbins (W).
- Anytime 4-leg +889 boosted: L. Cook 2 TD, Charbonnet 1 TD hit; McCaffrey 0, Jeanty 0.
KYM: Tim London Higher 56.5 rec yds W (126 yds); entered OVER $44,000 / UNDER $66,000 (reversed), so he keeps $44,000 of $110,000 (planned split would keep $66,000).
Girlfriend Cook Higher 93.5 rush yds W (96 yds), keeps $130,000 of $200,000.

Model (nfl_track.csv): first TD top 2 per game 3 of 30 (Cook, Charbonnet, Dobbins) vs 3.9 expected; either top pair 3 of 15;
anytime TD Play/Small 18 of 35 (51%) vs 43% expected; 2+ TD 3 of 28 (Cook, Hubbard 3, JSN 3); first TD combos 0 of 20.
