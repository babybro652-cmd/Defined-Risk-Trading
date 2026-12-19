# NFL Week 15 first look (Wed 12/16/2026, catch-up run)

Runs: `build_tracker.py --week 14` (Week Shortlist = Week 15), `first_td_data.py --download`, `first_td_week.py --week 15 --out "Puka Nacua"`,
`make_ftd_cards.py --week 15`, `make_ftd_combos.py --week 15` (2+ TD: x0.90 WR/TE only, RB/QB raw Poisson), `nfl_track.py plan --week 15`.
Injuries are Wednesday estimates; Thursday (TNF SF@LAC), Saturday (SEA@PHI 5 PM, CHI@BUF 8:20 PM) and Sunday inactives reruns decide bets.
Saturday games this week: the Saturday routine (10:47 AM) must treat SEA@PHI and CHI@BUF as game day.

Anytime TD Play (TD model v2): McCaffrey 72.7% (-267), Jacobs 61.4%, Cook 60.7%, Charbonnet 57.5%, Coleman 54.8%, Taylor 53.1% (Richardson QB cut),
K. Walker 53.1% (Mahomes Q), Swift 51.3%, Henry 51.2%, Kyren Williams 50.6%, Hubbard 49.6%, Tuten 48.9% (Lawrence Q, concussion), Hampton 47.6%.
Small stake (Q): Javonte Williams 61.3%, Gibbs 56.7%, Irving 51.1%.
First TD top: Jacobs 20.6%, Charbonnet 19.3%, McCaffrey 18.8%, Irving (Q) 18.8%, K. Walker 18.2%, Taylor 17.4%.
Either top pairs: Jacobs or Golden 33% (take +260), Taylor or Pollard 33% (+265), Charbonnet or JSN 32% (+274), McCaffrey or Hampton 28% (+330).
2+ TD: McCaffrey 37.3% (fair +168, take +222), Jacobs 24.7%, Cook 24.0%, Charbonnet 21.1%.
Combos lead: Jacobs + Charbonnet 3.96% (take +2929). Charts: out/charts/ftd_cards_wk15_p1-p4.png, ftd_combos_wk15.png, td2_combos_wk15.png.
QB flags: Richardson (IND), Rudolph (PIT), Dalton (ATL), Beck (ARI), Mendoza (LV), DeVito (NE, Maye out); Mahomes and Lawrence Q.
Either-player phone cards (bets.md 12/13 TO BUILD) still not built; old wide either chart used.

# Saturday final (Sat 12/19/2026, 10:48 AM ET run)

Runs: `build_tracker.py --week 15 --slate 15` (TNF SF 31-21 LAC in), `first_td_week.py --week 15`, `make_ftd_cards.py`, `make_ftd_combos.py`,
`make_either_cards.py`, `nfl_track.py plan --week 15`, `log_prices.py --sport nfl` for 12/19, 12/20, 12/21, `rec_shortlist.py --week 15 --min-avg 3.5` (new).
Sheet tabs updated: Injuries, Week Shortlist, Notes. Game-day inactives not posted yet for any game: Sunday 11:30 AM run decides Sunday bets;
SEA@PHI and CHI@BUF inactives post about 3:30 PM and 6:50 PM.

## Price bug fixed (the odd Javonte / Kyren prices)
`log_prices.py` matched players by last name + first initial across every game on the date, so Javonte Williams took Jameson Williams' (DET)
lines, Kyren Williams took another K. Williams' lines, Chase Brown took another C. Brown's. Now filtered by game (`game_filter`), and
`clean_name` no longer strips the D from D'Andre (Swift showed NO MARKET). Real FanDuel: Javonte first TD +460 (not +1600), anytime -175,
2+ TD +340 (not +2500); Kyren first TD +900, anytime +100, 2+ TD +700; Chase Brown first TD +410. 62 nfl_track book_price cells corrected to the
Saturday price (rows dated 12/19 to 12/21, none placed).

## Drop / changes since Thursday
- DROP Bucky Irving (Out, ankle/personal). Sean Tucker starts: first TD 16.7% (fair +500, take +620), anytime 44.9% small stake.
- Quinshon Judkins Out: Sanders / Sampson split, both Skip.
- Trevor Lawrence Out, Quinn Ewers starts JAX: Tuten down to 42.9% anytime (small stake, was 48.9% Play), first TD 10.0%. JAX@HOU total 42.5 -> 40.5.
- Gibbs, Jacobs, Kyren, Javonte, Pollard, Tuten, Christian Watson, Zay Flowers, Mahomes: no designation (cleared). Gibbs first TD 12.0% -> 17.5%.
- Still Q: Charbonnet (SEA, Sat; reported expected to play, check 3:30 PM inactives), Hockenson, Ferguson, Stevenson, Ollie Gordon, Perine, Turpin.
  Waller Doubtful. Goedert, Darius Cooper (PHI), Loveland (CHI), Latu (BUF), Marlin Klein (HOU) Out. ARI QB Kedon Slovis.
- PHI QB is Joe Milton (started Weeks 11-14); SEA -11.5, PHI implied about 14.

## Line moves (FanDuel now vs model input)
SEA@PHI total 38.5 -> 39.5; CHI@BUF BUF -3 -> -3.5, total 56.5 -> 55.5; MIA@GB GB -13.5 -> -14.5; JAX@HOU HOU -3 -> -3.5, total 42.5 -> 40.5 (Ewers);
IND@TEN total 48.5 -> 47.5; NYJ@ARI total 43.5 -> 42.5; DEN@LV DEN -7 -> -6.5, total 45.5 -> 44.5. None big enough to move a pick.

## Saturday games: every TD price is SHORT of take-at
| Pick | Ours | Fair / take | FD | |
|---|---|---|---|---|
| Charbonnet (Q) first TD | 19.4% | +416 / +519 | +350 | SHORT |
| JSN first TD | 12.9% | +677 / +833 | +350 | SHORT |
| Charbonnet anytime | 57.4% | -135 / -112 | -135 | SHORT (at fair) |
| Charbonnet 2+ TD | 21.0% | +375 / +470 | +460 | SHORT (close) |
| Barkley anytime | 30.1% | +233 / +279 | +200 | SHORT |
| Cook first TD | 14.2% | +602 / +742 | +360 | SHORT |
| Swift first TD | 12.0% | +736 / +903 | +700 | SHORT |
| Cook anytime | 60.7% | -154 / -129 | -240 | SHORT |
| Swift anytime | 51.4% | -106 / +113 | -130 | SHORT |
| Cook 2+ TD | 24.0% | +317 / +400 | +230 | SHORT |
| Swift 2+ TD | 16.3% | +513 / +636 | +470 | SHORT |
Either pairs (not on the free feed, check the app): Charbonnet or JSN 32.2% (fair +210, take +272); Cook or Swift 26.2% (+282, +358).
Only Saturday TAKE: JSN over 6.5 receptions -140 (9/13 over, est 71%, fair -241; PHI #5 softest vs WR catches).

## Receptions shortlist (new `rec_shortlist.py`; est = 2026 over-rate at the FD line, shrunk, 70/30 with last 5; a lean, not a fitted model)
Sat: JSN o6.5 -140 TAKE; DeVonta Smith o5.5 +124 SHORT (4/8); Burden o4.5 -132 SHORT. Sun TAKE: Gibbs o3.5 -114 (10/12, MIN #30),
McMillan o4.5 -172 (9/13), Olave o5.5 +108 (9/13), Likely o4.5 -102 (9/13), Fannin o4.5 -130, Bowers o5.5 -114 (6/9), Higgins o4.5 -130,
Egbuka o4.5 +118, Rice o3.5 +120 (Mon). Full list `analysis/nfl/out/rec_shortlist_wk15.csv`.

## Sunday / Monday candidates at take-at now (confirm on the Sunday 11:30 AM inactives run)
Kyren Williams first TD +900 (ours 14.0%, take +759) and 2+ TD +700 (take +659): market DISAGREE (books price him well below us; he practiced fully,
Corum share risk). Woody Marks first TD +700 (take +695) and anytime +165 (49.0%, take +125; cold 2/12). RJ Harvey first TD +1200 (take +1186).
Everything else SHORT, incl. Jacobs first TD +330 (take +492), Taylor +360 (+510), Gibbs +390 (+585), Walker +290 (+555).

## Combos (one Gambly parlay link each, all legs full_support; every FD combo price is SHORT of take-at)
`analysis/nfl/out/ftd_combo_links_wk15.csv`. Lead 2-leg: Jacobs + Taylor first TD 3.99% (fair +2407, take +2908, FD about +1878).
2+ TD lead: Jacobs + Javonte 6.10% (fair +1539, take +1866, FD about +1704).

# Saturday PM final (Sat 12/19/2026, 3:25 PM ET run; replaces the SEA@PHI inactives rerun)

Runs: `build_tracker.py --week 15 --slate 15 --injuries-only`, `first_td_week.py --week 15`, `make_ftd_cards.py`, `make_ftd_combos.py`,
`make_either_cards.py`, `ftd_combo_links.py`, `nfl_track.py plan --week 15`, `log_prices.py --sport nfl` 12/19, 12/20, 12/21, `rec_shortlist.py`.

SEA@PHI inactives posted (3:33 PM check). Charbonnet ACTIVE. SEA out: DeMarcus Lawrence, Hart, Mullens (QB3), Reed, Lucas, Okada, Oluwatimi,
Lundt, Pritchett, Eastern. PHI out: Lane Johnson (OT), Jones, Goedert, Woolen, Ringo, Trotter, Cornelius, Darius Cooper, Cole Payton (QB).
No skill-player surprise: Goedert / Cooper were already Out. Model unchanged for SEA@PHI. CHI@BUF and Sunday lists not posted yet.

New price bug fixed: `log_prices.Board.select` matched Brian Robinson's lines to Bijan (same game, same "B. Robinson" key):
Bijan showed first TD +2700 / anytime +650. Now keeps the full-name match when two players share a key in one game.
Real: Bijan first TD +470, anytime -135, 2+ TD +500.

SEA@PHI: every first TD / anytime / 2+ TD price SHORT (Charbonnet first TD +340 vs take +519; 2+ TD +450 vs +471, close).
Only SEA@PHI TAKE: JSN o6.5 receptions -140. Sunday/MNF first TD at take-at now: Kyren +900 (take +759), Woody Marks +700 (+695),
RJ Harvey +1200 (+1186), Dobbins +1700 (+1434), Daniels +1300 (+1218), Emmett Johnson +2000 (+1340); confirm on the Sunday inactives run.

# CHI@BUF inactives rerun (Sat 12/19/2026, 6:52 PM ET)

Inactives posted. CHI out: D'Andre Swift (RB1), Colston Loveland (TE1), Salvon Ahmed (RB), Keenum, Bagent, Lewis, McFadden, Phillips III,
Turner, Booker, van den Berg, Elliott. BUF out: Skyler Bell (WR), Keleki Latu (TE), Kyle Allen (QB3), Rousseau, Jackson, Sanders, Bowry, Kilgore.
Vacancy shift: Swift -> Monangai. Hand check: Roschon Johnson (depth RB4, dropped; likely RB2 now) and Qadir Ismail (TE4 on ESPN depth, likely TE2).

First TD: Cook 14.5% fair +589 take +727 (FD +360 SHORT); Monangai 12.8% +678 take +834 (FD +1100 TAKE, FD still had Swift +700 posted:
price likely stale, bet early); Odunze 8.3% +1105 take +1347 (FD +1300 SHORT, close); Allen 7.7% take +1464 (FD +550 SHORT).
Either Cook or Monangai: take +339 (not on free feed). 2+ TD: Cook 24.0% take +400 (FD +220 SHORT); Monangai 12.2% take +885 (FD +800 SHORT).
2+ TD 2-leg Jacobs + Cook: 6.01%, fair +1564, take +1897, FD est +1180 SHORT. SEA@PHI dropped from combos (in progress).
