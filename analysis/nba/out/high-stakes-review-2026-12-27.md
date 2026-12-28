# High-stakes day review, Sun 12/27/26 (written ~9:20 PM ET)

Plan: memory/plans/high-stakes-sun-2026-12-27.md. One night of results: almost all of this is noise. No model code changed.

## Money by bucket (Tim's messages + slips; parlay stakes not on slips assumed $0.10)
| Bucket | Bets | Net |
|---|---|---|
| High-stakes rule, NBA (tip 65%+, tip-team top 2): MIN@GS LaMelo +500 $5 W, Kuminga +700 $5 L | 1-1 | +$20.00 |
| High-stakes rule, NFL (team 55%+ first TD, #1 15%+): Henry +420 $2 L, Hampton +480 $2 L | 0-2 | -$4.00 |
| Our model, other NBA: Jokic IND@DEN +400 $2 W | 1-0 | +$8.00 |
| Our NBA combos: Brown+Reaves $1 L (Embiid and Cam Spencer scored first), Bam+Reaves 2-leg L, Bam 4-leg L, $0.10 MEM@LAL L | 0-4 | about -$1.30 |
| NFL value plays: CMC anytime TD -165 $2 L, CMC 2+ TD +350 $2 L (SF scored 0 TDs at KC) | 0-2 | -$4.00 |
| Jason tails: Klay +900 $5 L (reversed), Mobley +480 $5 W, Bridges +750 $5 W | 2-1 | +$56.50 |
| NFL Vele / RB parlays | L | stakes unknown |
| JAX@DAL live next-drive bets | open | unknown |
| Known total | | about +$75 before the unknowns |

Balance check: $61.68 at 11:35 AM. $80.10 at 8:35 PM + LaMelo $30 - Brown/Reaves $1 = about $109.10. That is about +$47
on the day. The gap to the +$75 above (about $28) is stakes we have no slip for: NFL parlays, JAX@DAL live bets, and
possibly the second BKN@NY $5 straight from the 6:22 PM screenshot. Ask Tim for a final balance.

Our model alone (high-stakes NBA + Jokic + combos + NFL high-stakes + CMC): about +$18.70. Jason tails: +$56.50.

## Results, all 12 NBA games (ESPN play-by-play, first points incl FT)
| Game | Tip fav (cal %) | Tip won by | First scorer | His rank in our game list | Our #1 |
|---|---|---|---|---|---|
| OKC @ HOU | 50/50 | HOU | Jabari Smith Jr. (3) | 8 | Mara 16.2% |
| WSH @ CLE | CLE 54 | WSH | Evan Mobley (rim) | 3 | Davis 16.2% |
| CHA @ MIA | MIA 63 | CHA | Pelle Larsson (rim) | 10 | Bam 22.0% |
| BKN @ NY | NY 53 | BKN | Mikal Bridges (j2) | 7 | Towns 16.8% |
| MIL @ ORL | ORL 54 | MIL | Jalen Suggs (j2) | 7 | Bane 12.5% |
| UTAH @ SAC | UTAH 57 | SAC | De'Andre Hunter (3) | 7 | Sabonis 16.1% |
| POR @ DET | POR 57 | POR | Toumani Camara (3) | 6 | Clingan 13.6% |
| ATL @ SA | SA 51 | ATL | Kingston Flemings (j2) | 6 | Okongwu 12.4% |
| IND @ DEN | DEN 53 | IND | Nikola Jokic (j2) | 1 | Jokic 17.2% |
| MIN @ GS | MIN 66 | MIN | LaMelo Ball (j2) | 1 | LaMelo 12.9% |
| PHI @ LAC | LAC 55 | LAC | Joel Embiid (3) | not in build (doubtful, played) | Brown 15.3% |
| MEM @ LAL | LAL 61 | LAL | Cam Spencer (j2) | 10 | Reaves 17.0% |

- Our #1: 2 of 12 (expected 1.9). 0 for 6 at 6:00, 2 of 6 later. Right on expectation.
- Our top 3: 3 of 12 (expected 5.0). About 1 SE low.
- $1 on every #1 at the FD price: 2 wins (+$9), 10 losses, -$1 on $12 (-8%).
- Tip favorites won 4 of 11 (expected 6.2). Tip winner scored first 5 of 12. But the tip-favored team still scored first
  7 of 11 (NY, MIA, DEN, ORL, MIN, POR, CLE scored first after LOSING or winning the tip).
- Tip-team top 2 (tipteam_track.csv, now with 12/27): 3 of 11 games hit (Jokic, LaMelo, Mobley). Top 2 overall: 2 of 12.
  Running since 12/25 (unique games): tip-team legs 4 of 20, top-2-overall 4 of 20 (tiny sample).
- Jumpers: 10 of 12 as expected. MIN@GS Lendeborg jumped (not Draymond); PHI@LAC Barlow jumped (not Bona) and Embiid played.
- First points: 9 of 12 by players ranked 6th or lower, mostly role wings on jumpers and threes. Expected about 7. Noise.

## Jason ("First Basket King") vs our model
| Pick | FD | Our % / fair | Our rank (game / team) | Price vs our fair | Result |
|---|---|---|---|---|---|
| Klay Thompson MIA | +900 | 11.0% / +806 | 4 / 3 | past fair | L (FD reversed) |
| Evan Mobley CLE | +480 | 14.0% / +616 | 3 / 2 | below fair | W |
| Mikal Bridges NY | +750 | 7.8% / +1186 | 7 / 3 | well below fair | W |
All three were his team's #2 or #3 in our list, never our game #1. Expected hits by our model 0.33 of 3; he got 2.
Two hits at those chances happen about 3% of the time for these three picks: unusual, not proof. Our model's EV on his three at
FD prices: about -14% per dollar. The 12/27 missing-data tests (fb-missing-data-2026-12-27.md) found no variant beating
our chain in either season. Started analysis/nba/data/jason_picks.csv. Log EVERY pick he posts (not only the ones Tim tails,
or we only see the winners), with our rank, % and the FD price. Judge at 50+ picks: hit rate vs our expected and ROI.

## What worked
- The 65% high-stakes gate: MIN@GS was the one qualifier and hit (LaMelo, our #1). It also SKIPPED PHI@LAC once the LAC
  five changed (tip 65.6% to 54.6%); LAC won the tip but Embiid scored for PHI, so the skip saved $10.
- Betting only off the final run: Ingram/Garland OUT would have been dead money from the preliminary list.

## What did not
- NFL first TD 0 for 3 (Henry, Hampton, CMC lines) and both CMC value plays: SF scored no TD. First TD hits about 1 in 6.
- Tip favorites lost 7 of 11 tips.
- FanDuel paid Klay and then reversed it: the 6:22 PM balance ($136.36) overstated the day by $50.

## Lessons and recommended changes (Tim to approve; nothing changed tonight)
1. Settlement risk (process): count a first basket win only after FanDuel settles AND ESPN PBP agrees. When ESPN and FD
   differ, report it as "pending" and quote the balance minus that payout. No more FD overrides before the next morning.
2. Late-status stars (process, high-stakes only): if a doubtful/questionable starter or jumper is unresolved at the STEP 2
   rerun, skip that game for high-stakes money. Embiid (doubtful) played and scored PHI@LAC's first points; he was not in
   our build. The gate already caught the LAC change this time.
3. Tails in the budget: count Jason tails inside the day's budget and at normal sizing ($0.50-1) until his log shows an
   edge over 50+ picks. Tonight's $15 on tails was 30% of the $50 high-stakes cap.
Not changing: model weights, the 65% threshold, value-vs-rank. One night (12 games, 1 high-stakes NBA game, 2 NFL) cannot
move any of them; our #1 hit exactly its expected rate. Recheck the 65% rule at about 30 qualifying games.

## Still open
- Final FD balance and the unknown stakes (NFL parlays, JAX@DAL live bets, second BKN@NY straight).
- STEP 0 tomorrow: grade top3_log, combo_test_log, props_track, guard/DD/team FB rows for 12/27 (PHI@LAC, MEM@LAL finals).
- Back to the $20 daily budget from Monday 12/28.
