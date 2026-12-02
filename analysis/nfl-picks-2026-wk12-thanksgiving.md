# NFL Week 12 Thanksgiving picks (Thu 11/26/26)

Built 11:30 AM ET with `python3 analysis/nfl/build_tracker.py --week 11 --slate 12 --injuries-only` (TD model v2),
`python3 analysis/nfl/first_td_week.py --week 12` (chain model, backup RB 85% rule) and `python3 analysis/nfl/first_score_week.py --week 12`.
Lines patched to ESPN (CHI -1.5 / 56.5, DAL -8.5 / 49.5, BUF -3 / 45.5). Sides: ESPN FPI win % to fair spread (sd 13.5),
cover chance shrunk halfway to 50%; lean at a 3+ point gap. No totals model: totals are a pass.
Charts: `analysis/nfl/out/charts/thanksgiving_{chi_det,phi_dal,kc_buf}.png` (`analysis/nfl/thanksgiving_charts.py`).
Bets tab full at row 1935, so picks are logged here only. Budget about $5 total; BET only at take-at (fair x1.2) or longer.

Injuries: CHI Roschon Johnson OUT. DAL Jake Ferguson OUT. KC Kenneth Walker OUT (Emmett Johnson RB1), Noah Gray Q.
BUF Dalton Kincaid Q. PHI Dontayvion Wicks IR; depth chart lists Joe Milton at QB (backup QB cut applied to PHI).

## CHI @ DET 1:00 PM

| Pick | Chance | Fair | Take-at | Stake | Note |
|---|---|---|---|---|---|
| DET +1.5 | 55% | -122 | -110 ok | $0.50 | FPI DET by 1.9, 3.4 pt gap, lean |
| D'Andre Swift anytime TD | 56% | -126 | -105 | $0.50 | RB Play 45%+ |
| Kyle Monangai anytime TD | 41% | +142 | +170 | $0.20 | Roschon Johnson out |
| Jahmyr Gibbs anytime TD | 65% | -188 | -156 | $0.50 | FanDuel usually shorter: likely skip |
| Swift first TD | 12.1% | +726 | +891 | $0.20 | |
| Gibbs first TD | 13.1% | +664 | +816 | $0.20 | |
| First scoring play | CHI TD 34.9% | +186 | +244 | pass | model = spread-only (x1.00) |
| Total 56.5 | - | - | - | pass | no model |

## PHI @ DAL 4:30 PM

| Pick | Chance | Fair | Take-at | Stake | Note |
|---|---|---|---|---|---|
| DAL -8.5 | 56% | -127 | -110 ok | $0.50 | FPI DAL by 12.5, 4.0 pt gap, lean; PHI backup QB |
| Javonte Williams anytime TD | 63% | -171 | -143 | $0.50 | GL share 47%, PHI implied 20.5 |
| Javonte Williams first TD | 16.0% | +524 | +649 | $0.20 | top first TD chance of the day |
| DAL TD first scoring play | 41.5% | +141 | +189 | $0.20 | x1.03 vs spread, thin |
| Saquon Barkley anytime TD | 39% | +158 | +190 | $0.20 | QB cut applied |
| Total 49.5 | - | - | - | pass | no model |

## KC @ BUF 8:20 PM

| Pick | Chance | Fair | Take-at | Stake | Note |
|---|---|---|---|---|---|
| Side | - | - | - | pass | FPI BUF by 0.9 vs -3: 2.1 pt gap, under 3 |
| James Cook anytime TD | 55% | -124 | -103 | $0.50 | KC RZ TD% allowed rank 32 |
| BUF TD first scoring play | 35.9% | +179 | +235 | $0.30 | x1.10 vs spread, best first score edge today |
| James Cook first TD | 12.1% | +725 | +890 | $0.20 | |
| Emmett Johnson first TD | 8.7% | +1046 | +1275 | $0.20 | Walker out, gets 85% of his usage |
| Total 45.5 | - | - | - | pass | no model |

If every price qualifies the total is $5.90; drop the Gibbs, Barkley and DAL first-score plays first to stay near $5.
First TD and first scoring play are mostly noise (top first TD pick hits about 1 in 6). No promises.

## Tim's placed slip (FanDuel, logged 11/26 8:15 PM ET)
3-leg parlay, "either player" first TD scorer (slip: analysis/nfl/slips/2026-11-26-first-td-either-parlay.jpg)
| Game | Leg | Odds | Result |
|---|---|---|---|
| CHI@DET | Gibbs or Loveland first TD | +322 | W (Gibbs) |
| PHI@DAL | CeeDee Lamb or Javonte Williams first TD | +202 | W |
| KC@BUF | James Cook or Emmett Johnson first TD | +253 | W (BUF TD in 2nd) |
Combined about +4400 (4.22 x 3.02 x 3.53 = 45.0x). Stake: TBD from Tim. All 3 legs show green on the slip: WIN.
Not on the Bets tab: tab is full at row 1935.

## Fri DEN@PIT 3:00 PM (Prime, built 11/27 10:30 AM ET)

Reran `build_tracker.py --week 11 --slate 12 --injuries-only`, `first_td_week.py --week 12 --q "Tyler Badie"`, `first_score_week.py --week 12`.
Fixed `first_td_week.py`: ESPN status "Suspension" was not dropped (Dobbins had 6.0% first TD); his share now goes to Coleman / Harvey.
Line ESPN DEN -4.5 / 37.5. Chart: `analysis/nfl/out/charts/blackfriday_den_pit.png` (`analysis/nfl/blackfriday_chart.py`).

Injuries: PIT released Aaron Rodgers (cleared waivers 11/26); Mason Rudolph starts (backup QB cut applied to PIT). Michael Pittman Jr.
activated off IR (in the model, 3.8% first TD). PIT LB Alex Highsmith OUT, LB Cole Holcomb Q, WR Ben Skowronek IR.
DEN J.K. Dobbins suspended (out), RB Tyler Badie Q, S Taylor Rapp OUT, TE Caleb Lohner IR. Recheck inactives at 1:30 PM.

| Pick | Chance | Fair | Take-at | Stake | Note |
|---|---|---|---|---|---|
| Side PIT +4.5 | 57% | -132 | - | pass | FPI PIT by 0.3 (4.8 pt gap), but QB change on PIT side and FPI may predate the Rodgers release |
| Jonah Coleman anytime TD | 49% | +105 | +126 | $1.00 | RB1, Dobbins out; TD model did not shift Dobbins usage, so slightly conservative |
| RJ Harvey anytime TD | 34% | +192 | +230 | $0.50 | |
| Coleman first TD | 11.7% | +758 | +929 | $0.50 | top first TD pick |
| Harvey first TD | 8.0% | +1143 | +1391 | $0.25 | |
| Jaylen Warren first TD | 7.6% | +1213 | +1476 | $0.25 | PIT top |
| Either: Coleman or Harvey (top-2 combo, best DEN pair) | 19.7% | +407 | +509 | $0.50 | same team |
| Either: Warren or Dowdle (best PIT pair) | 14.1% | +611 | +754 | $0.25 | |
| Next pairs | Coleman or Warren 19.3% (+419, take +523); Coleman or Dowdle 18.1% (+452, take +563) | | | tracking | |
| First scoring play | DEN TD 30.6% | +227 | +293 | pass | x0.92 to x1.04 vs spread-only: no edge |
| Total 37.5 | - | - | - | pass | no model |

If every price qualifies the total is $3.25 (cap $4). FanDuel usually prices Coleman ATD and the either pairs short: skip anything under take-at.
First TD and first scoring play are mostly noise. No promises.

### Update 11/27 ~11:00 AM ET: RJ Harvey not on FanDuel (treated OUT)
No injury listed for Harvey; ESPN depth chart now has him 5th at RB (Coleman, Dobbins (suspended), Tyler Badie Q, Cody Schrader, Harvey),
so likely a healthy scratch. Coleman takes most of his work; Badie (Q) / Schrader are the backups.
Reran `first_td_week.py --week 12 --out "RJ Harvey" --q "Tyler Badie"`. The anytime TD model does not move usage, so Coleman's anytime
chance is hand-adjusted from 49% to about 55% (his team first TD share rose x1.31 with Dobbins and Harvey out; scaled at x1.2 to stay conservative).
Harvey rows above are void. New plays:

| Pick | Chance | Fair | Take-at | Stake | Note |
|---|---|---|---|---|---|
| Jonah Coleman anytime TD | 55% | -123 | -102 | $1.00 | hand-adjusted, see above |
| Coleman first TD | 13.6% | +633 | +780 | $0.50 | |
| Jaylen Warren first TD | 7.6% | +1213 | +1476 | $0.25 | |
| Courtland Sutton first TD | 6.8% | +1373 | +1667 | $0.25 | WR, small |
| Either: Coleman or Warren (new top-2 combo) | 21.3% | +370 | +465 | $0.50 | different teams |
| Either: Coleman or Sutton (best DEN pair) | 20.4% | +389 | +487 | $0.25 | same team |
| Either: Warren or Dowdle (best PIT pair) | 14.1% | +611 | +754 | $0.25 | |

Side, first scoring play and total: still pass. Max $3.00 if every price qualifies (cap $4).

### Placed (Tim, 11/27 ~11:30 AM ET): "All played"
All 7 DEN@PIT plays above (Harvey-free rerun) placed, $3.00 total: Coleman ATD $1, Coleman FTD $0.50, Warren FTD $0.25, Sutton FTD $0.25, Coleman/Warren either $0.50, Coleman/Sutton either $0.25, Warren/Dowdle either $0.25. Prices not sent (no slip).

### Graded 11/28 (ESPN box score and play-by-play): PIT 27, DEN 5
First TD: T.J. Watt fumble recovery in the end zone (1Q 6:03, defense). Then DK Metcalf 22-yd catch, Jalen Ramsey pick-six. DEN never scored a TD (safety, FG).
- Coleman anytime TD: L (15 car, 26 yds; 8 rec, 46 yds; 0 TD)
- Coleman first TD: L | Warren first TD: L (20 car, 46 yds) | Sutton first TD: L (1 rec, 4 yds)
- Either Coleman/Warren: L | Either Coleman/Sutton: L | Either Warren/Dowdle: L
All 7 lost: -$3.00 (no payout to estimate, so the missing prices do not matter). Coleman's workload held (23 touches) but DEN's offense scored 0 TD vs Rudolph's PIT. A defensive TD first is the noise first TD carries (no model covers it).

## Sat 11/28 recheck: Sunday + MNF slate (11 games)

Built 10:48 AM ET: `build_tracker.py --week 12 --slate 12 --injuries-only`, `first_td_week.py --week 12` (availability.py, backup fix).
Sheet: Injuries + Week Shortlist pushed (shortlist trimmed to Sunday/MNF rows, 137 players). Game-day rosters: not posted yet.
No Sunday picks were logged before this run, so nothing to drop. Thu/Fri picks above are all played.

QB changes in the lines: SF Mac Jones (Purdy OUT, SF -1.5 to +1.5), LAC Uiagalelei (Herbert OUT) and NE DeVito (Maye OUT), total 45.5 to 34.5;
IND Richardson (line IND -2.5 to +5.5), MIA McCord (MIA -1.5 to +5.5), ARI Josh Johnson, LV Mendoza. Other moves: JAX -5.5 to -14, HOU -1.5 to -6.5, CIN -6.5 to -9.5.

Hand checks (ESPN athlete pages):
- Michael Wilson ARI: IR (neck) since 11/10, not on the injuries feed. Drop correct.
- James Conner ARI: IR (foot), "working to return". Drop correct.
- Demarcus Robinson SF: active, WR6, inactive Wk 11, 4 games all year. Drop correct.
- Ja'Tavion Sanders CAR: active, TE5, inactive Wks 8, 10, 11. Drop correct.
- Kyle Juszczyk SF: active FB (11 games, 23-38 snaps); the RB top-3 rule drops him. False drop, no betting impact (FB, about 2% TD share).
- Also confirmed: De'Von Achane (IR knee 9/28) and Terry McLaurin (IR, knee surgery 10/30) are off the feed but correctly dropped.

Anytime TD (Play 45%+ RB): McCaffrey 63% (fair -168, take -140), Henry 54% (-119 / +101), Charbonnet 49% (+105 / +126), J. Taylor 49% (backup QB cut),
Skattebo 47%, Bucky Irving 46% (CAR #1 vs RB TDs, #1 RZ TD%). Small: C. Rodriguez 42% (Tuten OUT), Chase 42%, Bijan 42%, Collins 40%.
Receptions: McBride 5+ vs WSH (TE rec rank #1; 11/11 at 5+, backup QB), JSN 5+ @ SF (WR #5; 10/10), Jefferson 4+ vs ATL (WR #5), Chase 5+ vs NO (#24, 8/10).
First TD top: Irving 16.2% (+518), McCaffrey 13.3%, Judkins 13.2%, Stevenson 12.3%, Hubbard 11.5%. Size only after the Sunday 11:43 AM inactives rerun.

## Sat 11/28 3:24 PM first TD run: Saturday final, recheck Sunday 11:43 after inactives

`first_td_week.py --week 12` (availability.py, backup fix) + Either Player pairs. Game-day rosters: not posted (Sunday/MNF).
Charts: `analysis/nfl/out/charts/first_td_wk12.png`, `analysis/nfl/out/charts/first_td_either_wk12.png`.
Changes since 10:47: CLE Raheim Sanders back on the board (IR return window, Q; Jaleel McLaughlin now off the CLE RB depth chart);
CLE TE Zaire Mitchell-Paden promoted from practice squad (back in pool); CAR McMillan, Tremble, Waller no longer Questionable.
Judkins 13.2% to 12.8%. Every other Sunday/MNF top 5 unchanged.
Top-2 either pairs (take-at): CIN Brown/Chase +305, IND/NYG Taylor/Skattebo +320, TB/CAR Irving/Hubbard +333, ATL/MIN Bijan/Jones +388,
JAX Meyers/Rodriguez +401, SF/SEA CMC/JSN +436, CLE/LV Judkins/Jeanty +437, BAL/HOU Henry/Collins +460, NE/LAC Stevenson/Hampton +465,
NYJ Hall/Wilson +471, ARI/WAS McBride/Croskey-Merritt +511. No bets until the Sunday inactives rerun.

## Sun 11/29 11:43 AM inactives rerun (1 PM games)

`first_td_week.py --week 12` (availability.py) and `build_tracker.py --week 12 --slate 12 --injuries-only`. Game-day rosters: posted for all 1 PM games.
Charts: `analysis/nfl/out/charts/first_td_wk12.png`, `analysis/nfl/out/charts/first_td_either_wk12.png`.

New drops since Sat 3:24 PM (game-day inactives): HOU Woody Marks RB (59% snaps) and Marvin Harrison Jr. WR (62%); CIN Tee Higgins WR (Out, 80%),
Cam Grandy TE; NO CJ Donaldson RB; NYG Theo Johnson TE (57%); NYJ Isaiah Williams WR; BAL Elijah Sarratt WR; TEN Nicholas Singleton RB.
Moves: Chase 14.6% to 17.1% first TD (Higgins out), Gesicki into CIN top 3; Collins 9.7% to 12.0%, Tank Dell 10.2% and Montgomery 9.9% (Marks out);
Skattebo 13.9% to 15.0%, Nabers 10.5% to 11.4% (Theo Johnson out). JAX, NYJ/MIA, ATL/MIN unchanged (Bijan 12.5% to 11.7%).
Anytime TD: Montgomery 58.7% (fair -142, take -118), Henry 54.3% (-119 / +101), J. Taylor 49.4% (+102 / +123), Skattebo 46.6% (+114 / +137).

| Game | First TD top 3 (take-at) | Top either pair (take-at) |
|---|---|---|
| NO@CIN | Chase 17.1% (+603), C. Brown 14.8% (+710), Gesicki 7.0% (+1622) | Chase or Brown 31.9% (+276) |
| BAL@HOU | Collins 12.0% (+903), Henry 12.0% (+904), Dell 10.2% (+1073) | Collins or Henry 23.9% (+402) |
| NYG@IND | Skattebo 15.0% (+698), J. Taylor 14.6% (+720), Nabers 11.4% (+955) | Skattebo or Taylor 29.7% (+304) |
| TEN@JAX | Meyers 12.3% (+878), C. Rodriguez 11.7% (+926), Strange 10.3% (+1068) | Meyers or Rodriguez 24.0% (+400) |
| NYJ@MIA | B. Hall 11.3% (+964), G. Wilson 10.6% (+1036), McCord 7.5% (+1493) | Hall or Wilson 21.8% (+449) |
| ATL@MIN | A. Jones 12.1% (+896), Bijan 11.7% (+924), Jefferson 11.0% (+993) | Jones or Bijan 23.8% (+405) |

PrizePicks 1 PM legs: Henry, Nabers, Skattebo, Olave all active, no designation. Theo Johnson out helps Nabers; Tyrone Tracy is RB4, helps Skattebo.
Later legs (McBride, JSN, Jeanty): not dropped, preliminary until their own inactives.

Suggested NFL plan ($3.75, cap $4; BET only at take-at or longer):
Skattebo ATD $0.50, Henry ATD $0.50, Montgomery ATD $0.50, J. Taylor ATD $0.50, Chase or Brown either $0.50, Skattebo or Taylor either $0.50,
Chase first TD $0.25, Skattebo first TD $0.25, Collins or Henry either $0.25. First TD is mostly noise. No promises.

## Week 12 graded (Tue 12/1, ESPN box scores and scoring plays)

Thanksgiving singles (picks, not placed; only the 3-leg either parlay was placed and won):
- DET +1.5: L (CHI 39-35). DAL -8.5: L (PHI 39-38).
- Swift ATD W (1), Monangai ATD W (2), Gibbs ATD W (3), Javonte ATD W (3), Cook ATD W, Barkley ATD L (5 car).
- First TD: Gibbs W, Javonte W, Cook W; Swift L, Emmett Johnson L.
- First scoring play: DAL TD W, BUF TD W (CHI TD was a pass, DET FG first).
- Record 13-5 on the Thanksgiving pick list.

Sunday 1 PM final plays (suggested $3.75; Tim's fills and prices not sent):
- ATD: J. Taylor W (2 TD, 133 yds); Montgomery L (13 car, 35 yds); Henry L (20 car, 0 TD; Justice Hill scored); Skattebo L (13 car).
- Either: Skattebo or Taylor W (Taylor 30-yd run, 1Q 11:59); Chase or Brown L (Burrow 5-yd run first); Collins or Henry L (Justice Hill first).
- First TD: Chase L (1 catch), Skattebo L.
- Record 2-7. At take-at prices the 2 wins return about $1.12 (Taylor ATD $0.50 at +123) + $2.02 (pair $0.50 at +304) = $3.14 on $3.75, about -$0.61.

Either-player model, Week 12 (all 16 games, Sunday rerun file): top-2 combo hit 8 of 16 (50%, model avg 25.2%);
pair #2 5/16, pair #3 4/16; best same-team pairs 10/32. Misses: two non-offense first TDs (Watt fumble return, Myles Price KR TD)
and three QB/backup first TDs (Burrow, Cam Ward, Justice Hill). First TD singles: our #1 scored first in 5 of 16, top 3 in 8 of 16.
