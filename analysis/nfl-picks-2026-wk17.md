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

## Game-day run Thu 12/31 3:23 PM (PRELIMINARY, all 16 games; inactives not posted)
Price rule: bettable unless -300 or shorter. TAKE/SHORT and VALUE / FAIR / BELOW FAIR are info; BELOW FAIR expects to lose over time. Either pairs are not on the free feed: check the app price vs take-at. Bet only off a FINAL run (about 90 min before each kickoff).

### BAL @ CIN (Thu 12/31 8:15 PM ET) PRELIMINARY
- FTD Ja'Marr Chase: 15% | fair +564 | take +696 | FD +450 SHORT | BELOW FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31018830793/_?utm_campaign=timwilliams
- FTD Samaje Perine: 12% | fair +747 | take +916 | FD +850 SHORT | FAIR | DISAGREE | https://www.gambly.com/deeplink/odds/2/31018830799/_?utm_campaign=timwilliams
- Either Ja'Marr Chase or Samaje Perine: 27% | fair +272 | take +346 | FD - | app price only | NO MARKET | (not on free feed; check the app)
- ATD Derrick Henry: 54% | fair -118 | take +101 | FD +120 TAKE | VALUE | DISAGREE | https://www.gambly.com/deeplink/odds/2/31251206759/0.500?utm_campaign=timwilliams
- ATD Ja'Marr Chase: 46% | fair +118 | take +142 | FD -155 SHORT | BELOW FAIR | MKT HIGHER | https://www.gambly.com/deeplink/odds/2/31018830737/0.500?utm_campaign=timwilliams
- ATD Mike Gesicki: 32% | fair +217 | take +261 | FD +250 SHORT | FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31018830747/0.500?utm_campaign=timwilliams
- ATD Samaje Perine: 39% | fair +154 | take +185 | FD +120 SHORT | BELOW FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31018830742/0.500?utm_campaign=timwilliams
- ATD Tee Higgins: 44% | fair +125 | take +150 | FD -115 SHORT | BELOW FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31018830738/0.500?utm_campaign=timwilliams
- 2+TD Derrick Henry: 18% | fair +443 | take +552 | FD +850 TAKE | VALUE | DISAGREE | https://www.gambly.com/deeplink/odds/2/31251206777/1.5?utm_campaign=timwilliams
- 2+TD Ja'Marr Chase: 11% | fair +785 | take +962 | FD +410 SHORT | BELOW FAIR | MKT HIGHER | https://www.gambly.com/deeplink/odds/2/31018830761/1.5?utm_campaign=timwilliams

### BAL @ CIN (Thu 12/31 8:15 PM ET) FINAL (inactives posted, run 6:47 PM ET)
Inactives / out: CIN Chase Brown (game-day inactive; Perine RB1), Colbie Young; BAL Rashod Bateman (not on game-day roster), Lamar Jackson (IR, Brissett/Huntley QB). Hand check: BAL WR Chris Moore (36% snaps, not on depth chart, dropped). Gage Larvadain back in the BAL WR pool. Model numbers unchanged vs prelim.
- FTD Ja'Marr Chase: 15% | fair +564 | take +696 | FD +450 SHORT | BELOW FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31018830793/_?utm_campaign=timwilliams
- FTD Samaje Perine: 12% | fair +747 | take +916 | FD +800 SHORT | FAIR | DISAGREE | https://www.gambly.com/deeplink/odds/2/31018830799/_?utm_campaign=timwilliams
- FTD Tee Higgins 11% fair +796 take +975; Derrick Henry 11% fair +821 take +1006 (no feed price pulled; check app)
- Either Chase or Perine: 27% | fair +272 | take +346 | app price only (not on free feed)
- Either Chase or Higgins 26% fair +281 take +357; Chase or Henry 26% fair +286 take +363; Henry or Flowers 17% fair +487 take +605 (app only)
- ATD Derrick Henry: 54% | fair -118 | take +101 | FD +125 TAKE | VALUE | DISAGREE | https://www.gambly.com/deeplink/odds/2/31251206759/0.500?utm_campaign=timwilliams
- ATD Ja'Marr Chase: 46% | fair +118 | take +142 | FD -155 SHORT | BELOW FAIR | MKT HIGHER | https://www.gambly.com/deeplink/odds/2/31018830737/0.500?utm_campaign=timwilliams
- ATD Tee Higgins: 44% | fair +125 | take +150 | FD -115 SHORT | BELOW FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31018830738/0.500?utm_campaign=timwilliams
- ATD Samaje Perine: 39% | fair +154 | take +185 | FD +120 SHORT | BELOW FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31018830742/0.500?utm_campaign=timwilliams
- ATD Mike Gesicki: 32% | fair +217 | take +261 | FD +220 SHORT | FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31018830747/0.500?utm_campaign=timwilliams
- 2+TD Derrick Henry: 18% | fair +443 | take +552 | FD +850 TAKE | VALUE | DISAGREE | https://www.gambly.com/deeplink/odds/2/31251206777/1.5?utm_campaign=timwilliams
- 2+TD Ja'Marr Chase: 11% | fair +785 | take +962 | FD +400 SHORT | BELOW FAIR | MKT HIGHER | https://www.gambly.com/deeplink/odds/2/31018830761/1.5?utm_campaign=timwilliams
- Combos: no week 17 combo uses a BAL@CIN leg (top legs are Sun games, still PRELIMINARY).
- Changes vs prelim: Henry ATD +120 -> +125, Perine FTD +850 -> +800, Chase 2+TD +410 -> +400, Gesicki ATD +250 -> +220. No pick changed.

### WAS @ JAX (Sat 1/2 4:30 PM ET) PRELIMINARY
- FTD Bhayshul Tuten: 12% | fair +719 | take +883 | FD +430 SHORT | BELOW FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31309065324/_?utm_campaign=timwilliams
- FTD Parker Washington: 9% | fair +989 | take +1208 | FD +650 SHORT | BELOW FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31309065314/_?utm_campaign=timwilliams
- Either Bhayshul Tuten or Parker Washington: 21% | fair +368 | take +461 | FD - | app price only | NO MARKET | (not on free feed; check the app)
- ATD Bhayshul Tuten: 52% | fair -107 | take +113 | FD -125 SHORT | BELOW FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31305690331/0.500?utm_campaign=timwilliams
- ATD J.K. Dobbins: 35% | fair +183 | take +220 | FD +290 TAKE | VALUE | DISAGREE | https://www.gambly.com/deeplink/odds/2/31305690325/0.500?utm_campaign=timwilliams
- ATD Jacory Croskey-Merritt: 34% | fair +190 | take +228 | FD +115 SHORT | BELOW FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31306810875/0.500?utm_campaign=timwilliams
- ATD Jakobi Meyers: 30% | fair +231 | take +277 | FD +170 SHORT | BELOW FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31305690324/0.500?utm_campaign=timwilliams
- ATD Parker Washington: 30% | fair +228 | take +273 | FD +135 SHORT | BELOW FAIR | MKT HIGHER | https://www.gambly.com/deeplink/odds/2/31305690328/0.500?utm_campaign=timwilliams
- 2+TD Bhayshul Tuten: 16% | fair +506 | take +627 | FD +500 SHORT | BELOW FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31309110942/1.5?utm_campaign=timwilliams
- 2+TD J.K. Dobbins: 7% | fair +1308 | take +1590 | FD +2500 TAKE | VALUE | DISAGREE | https://www.gambly.com/deeplink/odds/2/31309110936/1.5?utm_campaign=timwilliams

### KC @ LAC (Sat 1/2 8:00 PM ET) PRELIMINARY
- FTD Kenneth Walker III: 18% | fair +458 | take +570 | FD +290 SHORT | BELOW FAIR | MKT HIGHER | https://www.gambly.com/deeplink/odds/2/31271868069/_?utm_campaign=timwilliams
- FTD Travis Kelce: 9% | fair +1043 | take +1271 | FD +700 SHORT | BELOW FAIR | MKT HIGHER | https://www.gambly.com/deeplink/odds/2/31271868067/_?utm_campaign=timwilliams
- Either Kenneth Walker III or Travis Kelce: 27% | fair +275 | take +350 | FD - | app price only | NO MARKET | (not on free feed; check the app)
- ATD Kenneth Walker III: 57% | fair -134 | take -112 | FD -230 SHORT | BELOW FAIR | MKT HIGHER | https://www.gambly.com/deeplink/odds/2/31271866792/0.500?utm_campaign=timwilliams
- ATD Omarion Hampton: 44% | fair +127 | take +153 | FD +145 SHORT | FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31271866785/0.500?utm_campaign=timwilliams
- 2+TD Kenneth Walker III: 21% | fair +376 | take +471 | FD +250 SHORT | BELOW FAIR | MKT HIGHER | https://www.gambly.com/deeplink/odds/2/31271866579/1.5?utm_campaign=timwilliams
- 2+TD Omarion Hampton: 12% | fair +770 | take +943 | FD +1100 TAKE | VALUE | DISAGREE | https://www.gambly.com/deeplink/odds/2/31271867046/1.5?utm_campaign=timwilliams

### NYG @ DAL (Sun 1/3 1:00 PM ET) PRELIMINARY
- FTD Javonte Williams: 18% | fair +464 | take +577 | FD +420 SHORT | BELOW FAIR | DISAGREE | https://www.gambly.com/deeplink/odds/2/31434973173/_?utm_campaign=timwilliams
- FTD CeeDee Lamb: 10% | fair +888 | take +1086 | FD +650 SHORT | BELOW FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31434973172/_?utm_campaign=timwilliams
- Either Javonte Williams or CeeDee Lamb (Q): 28% | fair +259 | take +331 | FD - | app price only | NO MARKET | (not on free feed; check the app)
- ATD Cam Skattebo: 45% | fair +121 | take +145 | FD +130 SHORT | FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31434930827/0.500?utm_campaign=timwilliams
- ATD George Pickens: 36% | fair +177 | take +212 | FD -140 SHORT | BELOW FAIR | MKT HIGHER | https://www.gambly.com/deeplink/odds/2/31434930837/0.500?utm_campaign=timwilliams
- ATD Isaiah Likely: 35% | fair +182 | take +219 | FD +110 SHORT | BELOW FAIR | MKT HIGHER | https://www.gambly.com/deeplink/odds/2/31434930816/0.500?utm_campaign=timwilliams
- ATD Javonte Williams: 61% | fair -156 | take -130 | FD -210 SHORT | BELOW FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31434930836/0.500?utm_campaign=timwilliams
- ATD Malik Nabers: 31% | fair +222 | take +266 | FD +110 SHORT | BELOW FAIR | MKT HIGHER | https://www.gambly.com/deeplink/odds/2/31434930823/0.500?utm_campaign=timwilliams
- 2+TD Javonte Williams: 24% | fair +312 | take +394 | FD +250 SHORT | BELOW FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31434971574/1.5?utm_campaign=timwilliams
- 2+TD Cam Skattebo: 12% | fair +720 | take +884 | FD +800 SHORT | FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31434971898/1.5?utm_campaign=timwilliams

### BUF @ MIA (Sun 1/3 1:00 PM ET) PRELIMINARY
- FTD James Cook: 21% | fair +385 | take +483 | FD +270 SHORT | BELOW FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31646398785/_?utm_campaign=timwilliams
- FTD DJ Moore: 11% | fair +790 | take +968 | FD +800 SHORT | FAIR | DISAGREE | https://www.gambly.com/deeplink/odds/2/31646398790/_?utm_campaign=timwilliams
- Either James Cook or DJ Moore (Q): 32% | fair +214 | take +277 | FD - | app price only | NO MARKET | (not on free feed; check the app)
- ATD James Cook III: 60% | fair -149 | take -124 | FD -230 SHORT | BELOW FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31556650619/0.500?utm_campaign=timwilliams
- ATD Josh Allen: 41% | fair +143 | take +172 | FD -130 SHORT | BELOW FAIR | MKT HIGHER | https://www.gambly.com/deeplink/odds/2/31556650621/0.500?utm_campaign=timwilliams
- ATD Khalil Shakir: 31% | fair +223 | take +267 | FD +165 SHORT | BELOW FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31556650618/0.500?utm_campaign=timwilliams
- 2+TD James Cook III: 23% | fair +329 | take +415 | FD +250 SHORT | BELOW FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31556650538/1.5?utm_campaign=timwilliams
- 2+TD Josh Allen: 10% | fair +910 | take +1112 | FD +500 SHORT | BELOW FAIR | MKT HIGHER | https://www.gambly.com/deeplink/odds/2/31556650925/1.5?utm_campaign=timwilliams

### IND @ CLE (Sun 1/3 1:00 PM ET) PRELIMINARY
- FTD Jonathan Taylor: 14% | fair +590 | take +728 | FD - | FD not posted | DISAGREE | (not on free feed; check the app)
- FTD Quinshon Judkins: 12% | fair +766 | take +939 | FD - | FD not posted | DISAGREE | (not on free feed; check the app)
- Either Jonathan Taylor or Quinshon Judkins: 26% | fair +284 | take +361 | FD - | app price only | NO MARKET | (not on free feed; check the app)
- ATD Denzel Boston: 31% | fair +219 | take +263 | FD +190 SHORT | BELOW FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31570817610/0.500?utm_campaign=timwilliams
- ATD Jonathan Taylor: 44% | fair +126 | take +151 | FD -115 SHORT | BELOW FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31570817617/0.500?utm_campaign=timwilliams
- 2+TD Jonathan Taylor: 12% | fair +755 | take +926 | FD +600 SHORT | BELOW FAIR | MKT HIGHER | https://www.gambly.com/deeplink/odds/2/31570817724/1.5?utm_campaign=timwilliams
- 2+TD Quinshon Judkins: 8% | fair +1090 | take +1329 | FD +1200 SHORT | FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31570817713/1.5?utm_campaign=timwilliams

### SEA @ CAR (Sun 1/3 1:00 PM ET) PRELIMINARY
- FTD Chuba Hubbard: 15% | fair +550 | take +680 | FD +470 SHORT | BELOW FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31280522920/_?utm_campaign=timwilliams
- FTD Jaxon Smith-Njigba: 13% | fair +683 | take +839 | FD +430 SHORT | BELOW FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31280522949/_?utm_campaign=timwilliams
- Either Chuba Hubbard or Jaxon Smith-Njigba: 28% | fair +255 | take +326 | FD - | app price only | NO MARKET | (not on free feed; check the app)
- ATD Chuba Hubbard: 45% | fair +121 | take +145 | FD -150 SHORT | BELOW FAIR | MKT HIGHER | https://www.gambly.com/deeplink/odds/2/31280521086/0.500?utm_campaign=timwilliams
- ATD Jaxon Smith-Njigba: 40% | fair +151 | take +181 | FD -145 SHORT | BELOW FAIR | MKT HIGHER | https://www.gambly.com/deeplink/odds/2/31280521119/0.500?utm_campaign=timwilliams
- 2+TD Chuba Hubbard: 12% | fair +713 | take +876 | FD +420 SHORT | BELOW FAIR | MKT HIGHER | https://www.gambly.com/deeplink/odds/2/31280521005/1.5?utm_campaign=timwilliams
- 2+TD Emanuel Wilson: 9% | fair +1036 | take +1264 | FD +2700 TAKE | VALUE | DISAGREE | https://www.gambly.com/deeplink/odds/2/31280521490/1.5?utm_campaign=timwilliams

### LA @ TB (Sun 1/3 1:00 PM ET) PRELIMINARY
- FTD Kyren Williams: 13% | fair +645 | take +794 | FD +950 TAKE | VALUE | DISAGREE | https://www.gambly.com/deeplink/odds/2/31372449993/_?utm_campaign=timwilliams
- FTD Blake Corum: 12% | fair +733 | take +899 | FD +380 SHORT | BELOW FAIR | MKT HIGHER | https://www.gambly.com/deeplink/odds/2/31372449996/_?utm_campaign=timwilliams
- Either Kyren Williams or Blake Corum: 25% | fair +293 | take +372 | FD - | app price only | NO MARKET | (not on free feed; check the app)
- ATD Blake Corum: 33% | fair +206 | take +247 | FD -150 SHORT | BELOW FAIR | MKT HIGHER | https://www.gambly.com/deeplink/odds/2/31372041027/0.500?utm_campaign=timwilliams
- ATD Kyren Williams: 43% | fair +131 | take +157 | FD +175 TAKE | VALUE | DISAGREE | https://www.gambly.com/deeplink/odds/2/31371992328/0.500?utm_campaign=timwilliams
- ATD Sean Tucker: 30% | fair +230 | take +276 | FD +100 SHORT | BELOW FAIR | MKT HIGHER | https://www.gambly.com/deeplink/odds/2/31371450992/0.500?utm_campaign=timwilliams
- 2+TD Kyren Williams: 11% | fair +801 | take +981 | FD +1300 TAKE | VALUE | DISAGREE | https://www.gambly.com/deeplink/odds/2/31371992388/1.5?utm_campaign=timwilliams
- 2+TD Blake Corum: 6% | fair +1567 | take +1900 | FD +410 SHORT | BELOW FAIR | MKT HIGHER | https://www.gambly.com/deeplink/odds/2/31371992389/1.5?utm_campaign=timwilliams

### MIN @ NYJ (Sun 1/3 1:00 PM ET) PRELIMINARY
- FTD Aaron Jones: 12% | fair +734 | take +901 | FD +700 SHORT | BELOW FAIR | DISAGREE | https://www.gambly.com/deeplink/odds/2/31593843609/_?utm_campaign=timwilliams
- FTD Justin Jefferson: 11% | fair +825 | take +1010 | FD +500 SHORT | BELOW FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31593843614/_?utm_campaign=timwilliams
- Either Aaron Jones or Justin Jefferson: 23% | fair +339 | take +426 | FD - | app price only | NO MARKET | (not on free feed; check the app)
- ATD Aaron Jones Sr.: 32% | fair +208 | take +249 | FD +170 SHORT | BELOW FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31409759023/0.500?utm_campaign=timwilliams
- ATD Jordan Mason: 30% | fair +228 | take +273 | FD +190 SHORT | BELOW FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31409759031/0.500?utm_campaign=timwilliams
- 2+TD Aaron Jones Sr.: 6% | fair +1567 | take +1900 | FD +1300 SHORT | BELOW FAIR | MKT HIGHER | https://www.gambly.com/deeplink/odds/2/31408111221/1.5?utm_campaign=timwilliams
- 2+TD Jordan Mason: 5% | fair +1823 | take +2208 | FD +1600 SHORT | BELOW FAIR | MKT HIGHER | https://www.gambly.com/deeplink/odds/2/31408111224/1.5?utm_campaign=timwilliams

### PIT @ TEN (Sun 1/3 1:00 PM ET) PRELIMINARY
- FTD Tony Pollard: 14% | fair +622 | take +766 | FD +480 SHORT | BELOW FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31640356009/_?utm_campaign=timwilliams
- FTD Jaylen Warren: 11% | fair +846 | take +1036 | FD +550 SHORT | BELOW FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31640356033/_?utm_campaign=timwilliams
- Either Tony Pollard or Jaylen Warren: 24% | fair +310 | take +391 | FD - | app price only | NO MARKET | (not on free feed; check the app)
- ATD Tony Pollard: 31% | fair +226 | take +271 | FD -105 SHORT | BELOW FAIR | MKT HIGHER | https://www.gambly.com/deeplink/odds/2/31587173821/0.500?utm_campaign=timwilliams
- 2+TD Tony Pollard: 5% | fair +1787 | take +2164 | FD +650 SHORT | BELOW FAIR | MKT HIGHER | https://www.gambly.com/deeplink/odds/2/31584421347/1.5?utm_campaign=timwilliams
- 2+TD Jaylen Warren: 4% | fair +2122 | take +2567 | FD +900 SHORT | BELOW FAIR | MKT HIGHER | https://www.gambly.com/deeplink/odds/2/31584421358/1.5?utm_campaign=timwilliams

### NO @ ATL (Sun 1/3 1:00 PM ET) PRELIMINARY
- FTD Brian Robinson: 13% | fair +677 | take +832 | FD - | FD not posted | DISAGREE | (not on free feed; check the app)
- FTD Travis Etienne: 10% | fair +950 | take +1160 | FD - | FD not posted | DISAGREE | (not on free feed; check the app)
- Either Brian Robinson or Travis Etienne: 22% | fair +346 | take +436 | FD - | app price only | NO MARKET | (not on free feed; check the app)
- 2+TD Travis Etienne Jr.: 7% | fair +1289 | take +1567 | FD +1300 SHORT | FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31611441392/1.5?utm_campaign=timwilliams
- 2+TD Brian Robinson Jr.: 6% | fair +1438 | take +1746 | FD +4000 TAKE | VALUE | DISAGREE | https://www.gambly.com/deeplink/odds/2/31609902364/1.5?utm_campaign=timwilliams

### LV @ ARI (Sun 1/3 4:05 PM ET) PRELIMINARY
- FTD Ashton Jeanty: 16% | fair +541 | take +669 | FD +340 SHORT | BELOW FAIR | MKT HIGHER | https://www.gambly.com/deeplink/odds/2/31585426254/_?utm_campaign=timwilliams
- FTD Brock Bowers: 12% | fair +733 | take +899 | FD +550 SHORT | BELOW FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31585426253/_?utm_campaign=timwilliams
- Either Ashton Jeanty or Brock Bowers: 28% | fair +262 | take +335 | FD - | app price only | NO MARKET | (not on free feed; check the app)
- ATD Ashton Jeanty: 50% | fair +101 | take +121 | FD -210 SHORT | BELOW FAIR | MKT HIGHER | https://www.gambly.com/deeplink/odds/2/31467552792/0.500?utm_campaign=timwilliams
- ATD Brock Bowers: 40% | fair +151 | take +182 | FD -115 SHORT | BELOW FAIR | MKT HIGHER | https://www.gambly.com/deeplink/odds/2/31467552788/0.500?utm_campaign=timwilliams
- 2+TD Ashton Jeanty: 15% | fair +562 | take +695 | FD +270 SHORT | BELOW FAIR | MKT HIGHER | https://www.gambly.com/deeplink/odds/2/31465780362/1.5?utm_campaign=timwilliams
- 2+TD Brock Bowers: 8% | fair +1105 | take +1346 | FD +550 SHORT | BELOW FAIR | MKT HIGHER | https://www.gambly.com/deeplink/odds/2/31465780935/1.5?utm_campaign=timwilliams

### DET @ CHI (Sun 1/3 4:25 PM ET) PRELIMINARY
- FTD D'Andre Swift: 23% | fair +332 | take +419 | FD +400 SHORT | FAIR | DISAGREE | https://www.gambly.com/deeplink/odds/2/31394045793/_?utm_campaign=timwilliams
- FTD Jahmyr Gibbs: 17% | fair +496 | take +615 | FD +420 SHORT | BELOW FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31394045812/_?utm_campaign=timwilliams
- Either D'Andre Swift or Jahmyr Gibbs: 40% | fair +151 | take +201 | FD - | app price only | NO MARKET | (not on free feed; check the app)
- ATD Amon-Ra St. Brown: 40% | fair +149 | take +179 | FD +125 SHORT | BELOW FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31394044214/0.500?utm_campaign=timwilliams
- ATD D'Andre Swift: 66% | fair -198 | take -165 | FD -175 SHORT | FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31394044201/0.500?utm_campaign=timwilliams
- ATD Jahmyr Gibbs: 61% | fair -156 | take -130 | FD -220 SHORT | BELOW FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31394044220/0.500?utm_campaign=timwilliams
- ATD Rome Odunze: 32% | fair +213 | take +256 | FD +135 SHORT | BELOW FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31394044205/0.500?utm_campaign=timwilliams
- 2+TD D'Andre Swift: 30% | fair +236 | take +303 | FD +330 TAKE | VALUE | DISAGREE | https://www.gambly.com/deeplink/odds/2/31394044333/1.5?utm_campaign=timwilliams
- 2+TD Jahmyr Gibbs: 24% | fair +312 | take +394 | FD +250 SHORT | BELOW FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31394044088/1.5?utm_campaign=timwilliams

### PHI @ SF (Sun 1/3 4:25 PM ET) PRELIMINARY
- FTD Christian McCaffrey: 25% | fair +305 | take +386 | FD +230 SHORT | BELOW FAIR | DISAGREE | https://www.gambly.com/deeplink/odds/2/31549621080/_?utm_campaign=timwilliams
- FTD George Kittle: 16% | fair +517 | take +641 | FD +500 SHORT | BELOW FAIR | DISAGREE | https://www.gambly.com/deeplink/odds/2/31549621085/_?utm_campaign=timwilliams
- Either Christian McCaffrey or George Kittle: 41% | fair +144 | take +193 | FD - | app price only | NO MARKET | (not on free feed; check the app)
- ATD Christian McCaffrey: 71% | fair -244 | take -203 | FD -270 SHORT | BELOW FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31514934266/0.500?utm_campaign=timwilliams
- ATD George Kittle: 45% | fair +121 | take +145 | FD +110 SHORT | BELOW FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31514934268/0.500?utm_campaign=timwilliams
- ATD Tank Bigsby: 34% | fair +192 | take +230 | FD +360 TAKE | VALUE | DISAGREE | https://www.gambly.com/deeplink/odds/2/31546923992/0.500?utm_campaign=timwilliams
- 2+TD Christian McCaffrey: 35% | fair +186 | take +243 | FD +210 SHORT | FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31514297771/1.5?utm_campaign=timwilliams
- 2+TD George Kittle: 11% | fair +809 | take +991 | FD +750 SHORT | BELOW FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31514298944/1.5?utm_campaign=timwilliams

### DEN @ NE (Sun 1/3 8:20 PM ET) PRELIMINARY
- FTD Jonah Coleman: 12% | fair +736 | take +904 | FD - | FD not posted | MKT HIGHER | (not on free feed; check the app)
- FTD Rhamondre Stevenson: 11% | fair +800 | take +980 | FD - | FD not posted | MKT HIGHER | (not on free feed; check the app)
- Either Jonah Coleman or Rhamondre Stevenson (Q): 23% | fair +333 | take +420 | FD - | app price only | NO MARKET | (not on free feed; check the app)
- ATD Jonah Coleman: 46% | fair +116 | take +139 | FD +115 SHORT | BELOW FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31285906838/0.500?utm_campaign=timwilliams
- ATD RJ Harvey: 32% | fair +214 | take +257 | FD +230 SHORT | FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31285906836/0.500?utm_campaign=timwilliams
- 2+TD Jonah Coleman: 13% | fair +675 | take +830 | FD +800 SHORT | FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31285550101/1.5?utm_campaign=timwilliams
- 2+TD RJ Harvey: 6% | fair +1654 | take +2005 | FD +2000 SHORT | FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31285550098/1.5?utm_campaign=timwilliams

### HOU @ GB (Mon 1/4 8:15 PM ET) PRELIMINARY
- FTD Josh Jacobs: 15% | fair +566 | take +699 | FD +450 SHORT | BELOW FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31371217093/_?utm_campaign=timwilliams
- FTD Woody Marks: 9% | fair +966 | take +1179 | FD +750 SHORT | BELOW FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31371217118/_?utm_campaign=timwilliams
- Either Josh Jacobs or Woody Marks (Q): 24% | fair +310 | take +392 | FD - | app price only | NO MARKET | (not on free feed; check the app)
- ATD Josh Jacobs: 54% | fair -119 | take +101 | FD -120 SHORT | BELOW FAIR | AGREE | https://www.gambly.com/deeplink/odds/2/31361279959/0.500?utm_campaign=timwilliams
- 2+TD Josh Jacobs: 18% | fair +441 | take +549 | FD +550 TAKE | VALUE | DISAGREE | https://www.gambly.com/deeplink/odds/2/31356132973/1.5?utm_campaign=timwilliams
- 2+TD Woody Marks: 7% | fair +1393 | take +1691 | FD +1200 SHORT | BELOW FAIR | MKT HIGHER | https://www.gambly.com/deeplink/odds/2/31360588171/1.5?utm_campaign=timwilliams

### Combos (one parlay link each, $0.10)
- First TD 2 | Christian McCaffrey SF + D'Andre Swift CHI | 5.72% +1650 +2000 | Christian McCaffrey +230; D'Andre Swift +400 | est +1550 SHORT | full_support | https://www.gambly.com/deeplink/odds/2/31549621080,31394045793/_,_?utm_campaign=timwilliams
- First TD 2 | James Cook BUF + Kenneth Walker III KC | 3.69% +2609 +3151 | James Cook +270; Kenneth Walker +290 | est +1343 SHORT | full_support | https://www.gambly.com/deeplink/odds/2/31646398785,31271868069/_,_?utm_campaign=timwilliams
- First TD 2 | Jahmyr Gibbs DET + Javonte Williams DAL | 2.98% +3261 +3933 | Jahmyr Gibbs +420; Javonte Williams +420 | est +2604 SHORT | full_support | https://www.gambly.com/deeplink/odds/2/31394045812,31434973173/_,_?utm_campaign=timwilliams
- First TD 2 | George Kittle SF + Ashton Jeanty LV | 2.53% +3855 +4647 | George Kittle +500; Ashton Jeanty +340 | est +2540 SHORT | full_support | https://www.gambly.com/deeplink/odds/2/31549621085,31585426254/_,_?utm_campaign=timwilliams
- First TD 2 | DJ Moore BUF (Q) + Brock Bowers LV | 1.35% +7310 +8792 | DJ Moore +800; Brock Bowers +550 | est +5750 SHORT | full_support | https://www.gambly.com/deeplink/odds/2/31646398790,31585426253/_,_?utm_campaign=timwilliams
- First TD 2 | Travis Kelce KC + CeeDee Lamb DAL (Q) | 0.89% +11192 +13450 | Travis Kelce +700; CeeDee Lamb +650 | est +5900 SHORT | full_support | https://www.gambly.com/deeplink/odds/2/31271868067,31434973172/_,_?utm_campaign=timwilliams
- First TD 3 | Christian McCaffrey SF + D'Andre Swift CHI + James Cook BUF | 1.18% +8395 +10094 | Christian McCaffrey +230; D'Andre Swift +400; James Cook +270 | est +6005 SHORT | full_support | https://www.gambly.com/deeplink/odds/2/31549621080,31394045793,31646398785/_,_,_?utm_campaign=timwilliams
- First TD 3 | Jahmyr Gibbs DET + Kenneth Walker III KC + Javonte Williams DAL | 0.53% +18650 +22400 | Jahmyr Gibbs +420; Kenneth Walker +290; Javonte Williams +420 | est +10446 SHORT | full_support | https://www.gambly.com/deeplink/odds/2/31394045812,31271868069,31434973173/_,_,_?utm_campaign=timwilliams
- First TD 3 | George Kittle SF + DJ Moore BUF (Q) + Ashton Jeanty LV | 0.28% +35101 +42141 | George Kittle +500; DJ Moore +800; Ashton Jeanty +340 | est +23660 SHORT | full_support | https://www.gambly.com/deeplink/odds/2/31549621085,31646398790,31585426254/_,_,_?utm_campaign=timwilliams
- First TD 3 | Travis Kelce KC + CeeDee Lamb DAL (Q) + Brock Bowers LV | 0.11% +93923 +112727 | Travis Kelce +700; CeeDee Lamb +650; Brock Bowers +550 | est +38900 SHORT | full_support | https://www.gambly.com/deeplink/odds/2/31271868067,31434973172,31585426253/_,_,_?utm_campaign=timwilliams
- First TD 4 | Christian McCaffrey SF + D'Andre Swift CHI + James Cook BUF + Kenneth Walker III KC | 0.21% +47296 +56776 | Christian McCaffrey +230; D'Andre Swift +400; James Cook +270; Kenneth Walker +290 | est +23710 SHORT | full_support | https://www.gambly.com/deeplink/odds/2/31549621080,31394045793,31646398785,31271868069/_,_,_,_?utm_campaign=timwilliams
- First TD 4 | Christian McCaffrey SF + D'Andre Swift CHI + James Cook BUF + Javonte Williams DAL | 0.21% +47802 +57382 | Christian McCaffrey +230; D'Andre Swift +400; James Cook +270; Javonte Williams +420 | est +31646 SHORT | full_support | https://www.gambly.com/deeplink/odds/2/31549621080,31394045793,31646398785,31434973173/_,_,_,_?utm_campaign=timwilliams
- First TD 4 | George Kittle SF + Jahmyr Gibbs DET + Javonte Williams DAL + Ashton Jeanty LV | 0.08% +132827 +159413 | George Kittle +500; Jahmyr Gibbs +420; Javonte Williams +420; Ashton Jeanty +340 | est +71286 SHORT | full_support | https://www.gambly.com/deeplink/odds/2/31549621085,31394045812,31434973173,31585426254/_,_,_,_?utm_campaign=timwilliams
- First TD 4 | DJ Moore BUF (Q) + Travis Kelce KC + CeeDee Lamb DAL (Q) + Brock Bowers LV | 0.01% +836636 +1003983 | DJ Moore +800; Travis Kelce +700; CeeDee Lamb +650; Brock Bowers +550 | est +350900 SHORT | full_support | https://www.gambly.com/deeplink/odds/2/31646398790,31271868067,31434973172,31585426253/_,_,_,_?utm_campaign=timwilliams
- 2+ TDs 2 | Christian McCaffrey 2+ TDs + D'Andre Swift 2+ TDs | 10.41% +861 +1053 | Christian McCaffrey +210; D'Andre Swift +330 | est +1233 TAKE | full_support | https://www.gambly.com/deeplink/odds/2/31514297771,31394044333/1.5,1.5?utm_campaign=timwilliams
- 2+ TDs 2 | Christian McCaffrey 2+ TDs + Jahmyr Gibbs 2+ TDs | 8.49% +1078 +1313 | Christian McCaffrey +210; Jahmyr Gibbs +250 | est +985 SHORT | full_support | https://www.gambly.com/deeplink/odds/2/31514297771,31394044088/1.5,1.5?utm_campaign=timwilliams
- 2+ TDs 2 | Christian McCaffrey 2+ TDs + Javonte Williams 2+ TDs | 8.49% +1078 +1313 | Christian McCaffrey +210; Javonte Williams +250 | est +985 SHORT | full_support | https://www.gambly.com/deeplink/odds/2/31514297771,31434971574/1.5,1.5?utm_campaign=timwilliams
- 2+ TDs 2 | D'Andre Swift 2+ TDs + Javonte Williams 2+ TDs | 7.22% +1284 +1561 | D'Andre Swift +330; Javonte Williams +250 | est +1405 SHORT | full_support | https://www.gambly.com/deeplink/odds/2/31394044333,31434971574/1.5,1.5?utm_campaign=timwilliams
- 2+ TDs 2 | Jahmyr Gibbs 2+ TDs + Javonte Williams 2+ TDs | 5.89% +1597 +1936 | Jahmyr Gibbs +250; Javonte Williams +250 | est +1125 SHORT | full_support | https://www.gambly.com/deeplink/odds/2/31394044088,31434971574/1.5,1.5?utm_campaign=timwilliams
- 2+ TDs 2 | George Kittle 2+ TDs + Cam Skattebo 2+ TDs | 1.35% +7318 +8801 | George Kittle +750; Cam Skattebo +800 | est +7550 SHORT | full_support | https://www.gambly.com/deeplink/odds/2/31514298944,31434971898/1.5,1.5?utm_campaign=timwilliams
