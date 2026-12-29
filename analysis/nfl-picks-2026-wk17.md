# NFL Week 17 first look (Tue 12/29/2026). Not Week 18: no rest rule yet.
Early read from the Week Shortlist (build_tracker.py, 239 rows, pushed to the NFL Scorer Tracker). Final first TD / either / anytime picks come on game day after inactives. Price rule: bettable at any FanDuel price except -300 or shorter; take-at and value tag are info only.

## Schedule
- Thu 1/1: BAL @ CIN 8:15
- Sat 1/2: WSH @ JAX 4:30, KC @ LAC 8:00
- Sun 1/3 1 PM: NYG @ DAL, BUF @ MIA, IND @ CLE, SEA @ CAR, LAR @ TB, MIN @ NYJ, PIT @ TEN, NO @ ATL
- Sun 4:05 LV @ ARI; 4:25 PHI @ SF, DET @ CHI; 8:20 DEN @ NE
- Mon 1/4: HOU @ GB 8:15

## Anytime TD Play list (RB/QB 40%+; chance / fair)
| Player | Game | Chance | Fair |
|---|---|---|---|
| Christian McCaffrey | PHI @ SF (SF implied 29.5) | 71% | -249 |
| D'Andre Swift | DET @ CHI | 66% | -198 |
| Javonte Williams | NYG @ DAL | 61% | -157 |
| James Cook | BUF @ MIA (30.5 vs 13.0) | 60% | -152 |
| Kenneth Walker III | KC @ LAC (Sat) | 57% | -130 |
| Josh Jacobs | HOU @ GB (Mon) | 56% | -125 |
| Derrick Henry | BAL @ CIN (Thu; CIN RZ TD% rank 31) | 55% | -125 |
| Bhayshul Tuten | WSH @ JAX (Sat) | 53% | -113 |
| Ashton Jeanty | LV @ ARI | 50% | +101 |
| Jonah Coleman | DEN @ NE | 47% | +114 |
| Chuba Hubbard | SEA @ CAR | 46% | +119 |
| Cam Skattebo | NYG @ DAL | 45% | +121 |
| Jonathan Taylor | IND @ CLE (backup QB Richardson) | 45% | +122 |
Small stake: Gibbs 62% (Q, hip), Kittle 46%, Chase 45%, Hampton 44%, Higgins 43%, Kyren 43%, Josh Allen 42%.
Any McCaffrey / Swift price at -300 or shorter = SKIP (price rule); offer 2+ TDs instead.

## Softest defenses
- RB TD/g allowed: DAL, NO, LAC 1.5. WR TD/g: DAL, PHI 1.3. TE: ARI 1.0.
- Red zone TD% allowed: LV 71%, TEN 69%, NYJ 67%, DAL 67%.
- Spots: NYG backs (Skattebo, Tracy) at DAL face 1.5 RB TD/g allowed; Jeanty at ARI (ARI allows 1.0 TE TD/g); Kamara / Estime at ATL.

## Injuries and QB flags (Tuesday; recheck Sat and Sun inactives)
- Out / IR / Doubtful: Bucky Irving Out, Monangai Doubtful, Adams IR.
- "Roster inactive" from Week 16 (may clear by Sunday): Bijan, Charbonnet, Chase Brown, Deebo, Evans, London.
- Questionable: CeeDee Lamb (concussion), Gibbs (hip).
- QB: Lamar IR, Maye Out, Shough Out, Willis Out (McCord starts), Rudolph Out, Penix IR. Backups: IND Richardson, PIT Drew Allar, ARI Carson Beck. Q: NYG J.J. McCarthy, NYJ Geno Smith.

## Week 16 recap (graded 12/29, nfl_track.csv)
- First TD 4-28 (Hubbard +370, Tuten +410, Jeanty +440, Gibbs +250). Either pairs 4-12. Anytime 11-15. 2+ TD 1-19 (Gibbs +155). FTD combos 2-24 (Gibbs + Hubbard, Gibbs + Tuten). Receptions 8-11-1. Live parlays 0-2.
- Game first TDs: Estime, Kincaid, Hubbard, Gesicki, Justice Hill, Odunze, Moreau, Tuten, Ollie Gordon, Corum, Isaiah Williams, Gibbs, Rashee Rice, Egbuka, Jeanty, Cousins.
- 2+ TD games: Gibbs, Pickens, Swift, Perine, Estime.
- Tim's placed NFL slips, all lost: Henry FTD +380 $2, Hampton FTD +450 $2, CMC ATD -165 $2, CMC 2+ TD +350 $2, 5-leg RB core ATD $1, JAX@DAL SGP $1.03 (P. Washington no TD), 8 Christmas value parlays (stake not stated, $0.10-0.25 suggested). Known: -$10.03 plus the parlays.
- KYM MNF: Skattebo O44.5 L (16 yds), Gibbs O103.5 L (94 yds). Tim $650 -> $270; girlfriend $1,050 if her entry was $2,500.

## Model checks (td_model_test.py, model_audit.py, 12/29)
- First TD live: 29 hits vs 23.2 expected (z +1.3). 0-10% bucket z +2.3 (n=34; low picks hit more than priced, small sample).
- Anytime RB/QB 40%+: 52.2% vs 50.8% (z +0.6). 2+ TD 4-8% bucket z +2.0; top-2 published z +1.8.
- Receptions proxy back-test z -3.8 (overs hit 43% vs 53%): receptions stay track only.
