# NBA first basket: where we are consistent (12/16/26)

Read only. No model, rank, fair or play list changed. Script: `analysis/nba/reports/fb_consistency.py`.
Sample: 721 graded #1-#3 picks, 244 games, 11/4 to 12/13 (top3_log ends 12/13). Exp = model chance at pick time.
ROI = paper ROI at take-at (fair x1.2). Break-even at take-at is Hit/Exp 0.83. FanDuel usually prices
shorter than take-at, so paper ROI is an upper bound: Tim's real first basket straights hit 18% but ran -13% at real prices (89 bets).
Under 20 picks = small sample, treat as noise. Nothing here is proven; first basket is mostly noise.

## Summary

Overall: top 3 covered 92 of 244 games (38%). Picks hit 12.8% vs 13.9% expected (Hit/Exp 0.92).

Lean on (consistent, at or above expected):
1. Guards on the tip-favored team: 33 of 182, 18.1% vs 13.2% exp, ROI +66%. Team tip 60%+: 20 of 93, 21.5% vs 13.7%, +97%.
   Cooled in December (G overall 6 of 48, at expected).
2. #2 and #3 picks: 61 of 480, 12.7% vs 12.4% exp (+17% / +26%). #2-#3 guards: 33 of 187, 17.6% vs 12.2%, +69%.
3. Non-center on a 60%+ tip team: 30 of 167, 18.0% vs 14.8%, +56%.
4. Team favored on the spread: 61 of 432, 14.1% vs 14.1% (model right; +17% to +23% at take-at).
5. Method 3PT (our 2 best method bets per game): 4 of 22, 18% vs 5.6% exp. Small; tracking only.

Stop or fade:
1. #1 pick is overpriced: 31 of 241, 12.9% vs 16.8% exp (Hit/Exp 0.77), -11%. #1 C 15 of 115 (0.79).
2. Centers / tip jumpers: C 21 of 230, 9.1% vs 14.6%, -30%. C on a 60%+ tip team 6 of 62, 9.7% vs 16.7%, -35%.
   When we win the tip, the guard scores, not the jumper.
3. Big underdogs and tip underdogs: team dog 6+ OR team tip under 45%: 13 of 159, 8.2% vs 12.8%, -21%.

Teams (n 20+): above expected BOS 5/24, MIA 7/33, LAL 7/36, SA 9/51, ORL 6/36, CLE 6/37, IND 5/22.
Missing most: BKN 1/33, PHX 1/22, LAC 2/29, WSH 2/25, MEM 2/28, NY 2/23, TOR 3/30.
Blind spot (scored first, never in our top 3): Jalen Johnson ATL 4, Landry Shamet NY 3, Jaylen Wells MEM 3,
Nolan Traore BKN 3, Aday Mara OKC 3, Tyler Herro MIL 3, De'Andre Hunter SAC 3. Mostly guards and wings.
Calibrated tip: 65%+ favorites won 73% (priced 72%, good); 60-65% won only 49% of 41 (priced 62%).
Play list rule (#1, tip 60%+, 16%+) on the logged p: 10 of 61, 16.4% vs 21.5% (-13%). The README +14% back-test used the recalibrated p, so the two differ.

### Overall

| Group | n | Hits | Hit % | Exp % | Hit/Exp | ROI take-at |
|---|---|---|---|---|---|---|
| All #1-#3 | 721 | 92 | 12.8% | 13.9% | 0.92 | +11% |

### By rank

| Group | n | Hits | Hit % | Exp % | Hit/Exp | ROI take-at |
|---|---|---|---|---|---|---|
| #1 | 241 | 31 | 12.9% | 16.8% | 0.77 | -11% |
| #2 | 240 | 31 | 12.9% | 13.1% | 0.98 | +17% |
| #3 | 240 | 30 | 12.5% | 11.7% | 1.07 | +26% |

### Rank by period

| Group | n | Hits | Hit % | Exp % | Hit/Exp | ROI take-at |
|---|---|---|---|---|---|---|
| #1 11/04-11/30 | 184 | 23 | 12.5% | 16.8% | 0.75 | -15% |
| #1 12/01-12/13 | 57 | 8 | 14.0% | 16.7% | 0.84 | +1% |
| #2 11/04-11/30 | 183 | 24 | 13.1% | 13.2% | 1.00 | +19% |
| #2 12/01-12/13 | 57 | 7 | 12.3% | 13.1% | 0.94 | +10% |
| #3 11/04-11/30 | 184 | 27 | 14.7% | 11.7% | 1.26 | +49% |
| #3 12/01-12/13 | 56 | 3 | 5.4% | 11.9% | 0.45 | -48% |

### Players picked 6+ times: best vs expected

| Group | n | Hits | Hit % | Exp % | Hit/Exp | ROI take-at | Hits over exp |
|---|---|---|---|---|---|---|---|
| Ivica Zubac (IND) (small) | 14 | 5 | 35.7% | 13.8% | 2.58 | +196% | +3.1 |
| Desmond Bane (ORL) (small) | 9 | 4 | 44.4% | 12.1% | 3.66 | +327% | +2.9 |
| LaMelo Ball (MIN) (small) | 7 | 3 | 42.9% | 13.2% | 3.26 | +274% | +2.1 |
| Paul George (BOS) (small) | 8 | 3 | 37.5% | 13.6% | 2.76 | +233% | +1.9 |
| Tyrese Maxey (PHI) (small) | 9 | 3 | 33.3% | 13.6% | 2.44 | +208% | +1.8 |
| Scottie Barnes (TOR) (small) | 8 | 3 | 37.5% | 16.4% | 2.29 | +174% | +1.7 |
| De'Aaron Fox (SA) (small) | 13 | 3 | 23.1% | 12.3% | 1.87 | +119% | +1.4 |
| Giannis Antetokounmpo (MIA) (small) | 13 | 3 | 23.1% | 14.1% | 1.64 | +125% | +1.2 |
| Kevin Durant (HOU) (small) | 7 | 2 | 28.6% | 12.5% | 2.28 | +176% | +1.1 |
| Shai Gilgeous-Alexander (OKC) (small) | 7 | 2 | 28.6% | 13.1% | 2.17 | +203% | +1.1 |
| Austin Reaves (LAL) (small) | 7 | 2 | 28.6% | 13.2% | 2.16 | +194% | +1.1 |
| Darius Garland (LAC) (small) | 7 | 2 | 28.6% | 13.3% | 2.14 | +162% | +1.1 |
| Nikola Jokic (DEN) (small) | 16 | 4 | 25.0% | 18.6% | 1.35 | +76% | +1.0 |
| Luka Doncic (LAL) (small) | 14 | 4 | 28.6% | 22.6% | 1.27 | +66% | +0.8 |
| Jalen Brunson (NY) (small) | 10 | 2 | 20.0% | 13.9% | 1.44 | +72% | +0.6 |

### Players picked 6+ times: worst vs expected

| Group | n | Hits | Hit % | Exp % | Hit/Exp | ROI take-at | Hits over exp |
|---|---|---|---|---|---|---|---|
| Wendell Carter Jr. (ORL) (small) | 14 | 0 | 0.0% | 15.7% | 0.00 | -100% | -2.2 |
| Karl-Anthony Towns (NY) (small) | 13 | 0 | 0.0% | 13.6% | 0.00 | -100% | -1.8 |
| Brook Lopez (LAC) (small) | 13 | 0 | 0.0% | 13.4% | 0.00 | -100% | -1.7 |
| Devin Booker (PHX) (small) | 14 | 0 | 0.0% | 11.8% | 0.00 | -100% | -1.7 |
| Day'Ron Sharpe (BKN) (small) | 12 | 0 | 0.0% | 13.4% | 0.00 | -100% | -1.6 |
| Domantas Sabonis (SAC) (small) | 10 | 0 | 0.0% | 15.2% | 0.00 | -100% | -1.5 |
| Jaden McDaniels (MIN) (small) | 11 | 0 | 0.0% | 12.3% | 0.00 | -100% | -1.3 |
| Julius Randle (BKN) (small) | 10 | 0 | 0.0% | 12.9% | 0.00 | -100% | -1.3 |
| Ty Jerome (MEM) (small) | 10 | 0 | 0.0% | 12.8% | 0.00 | -100% | -1.3 |
| Alperen Sengun (HOU) (small) | 15 | 1 | 6.7% | 15.0% | 0.45 | -47% | -1.2 |
| Joel Embiid (PHI) (small) | 9 | 0 | 0.0% | 13.7% | 0.00 | -100% | -1.2 |
| Yaxel Lendeborg (GS) (small) | 10 | 0 | 0.0% | 12.2% | 0.00 | -100% | -1.2 |

### Blind spot: who keeps scoring first without us

Our top 3 covered 92 of 244 games.

| Player | Scored first, NOT in our top 3 | Scored first, in our top 3 | Times we picked him |
|---|---|---|---|
| Jalen Johnson (ATL) | 4 | 0 | 2 |
| Landry Shamet (NY) | 3 | 0 | 0 |
| Jaylen Wells (MEM) | 3 | 0 | 0 |
| Nolan Traore (BKN) | 3 | 0 | 0 |
| Aday Mara (OKC) | 3 | 0 | 2 |
| Tyler Herro (MIL) | 3 | 0 | 1 |
| De'Andre Hunter (SAC) | 3 | 0 | 1 |
| Jaime Jaquez Jr. (MIL) | 2 | 0 | 1 |
| Andrew Nembhard (IND) | 2 | 0 | 8 |
| Kelly Oubre Jr. (IND) | 2 | 0 | 0 |
| Jalen Green (PHX) | 2 | 0 | 3 |
| Matisse Thybulle (LAL) | 2 | 0 | 0 |
| Julian Champagnie (SA) | 2 | 0 | 0 |
| Klay Thompson (MIA) | 2 | 0 | 1 |
| Ryan Rollins (MIL) | 2 | 0 | 0 |

### By team of the pick (#1-#3)

| Group | n | Hits | Hit % | Exp % | Hit/Exp | ROI take-at |
|---|---|---|---|---|---|---|
| IND | 22 | 5 | 22.7% | 12.9% | 1.76 | +89% |
| NO (small) | 11 | 2 | 18.2% | 11.4% | 1.60 | +80% |
| BOS | 24 | 5 | 20.8% | 13.5% | 1.55 | +92% |
| MIA | 33 | 7 | 21.2% | 16.8% | 1.27 | +75% |
| MIN | 26 | 4 | 15.4% | 12.7% | 1.21 | +37% |
| ORL | 36 | 6 | 16.7% | 14.0% | 1.19 | +54% |
| LAL | 36 | 7 | 19.4% | 16.8% | 1.15 | +48% |
| CLE | 37 | 6 | 16.2% | 14.5% | 1.12 | +38% |
| SA | 51 | 9 | 17.6% | 15.8% | 1.12 | +40% |
| PHI | 27 | 4 | 14.8% | 13.4% | 1.10 | +41% |
| OKC | 22 | 3 | 13.6% | 12.7% | 1.07 | +44% |
| DEN | 31 | 5 | 16.1% | 16.0% | 1.01 | +19% |
| HOU | 22 | 3 | 13.6% | 14.2% | 0.96 | +24% |
| CHI (small) | 8 | 1 | 12.5% | 13.1% | 0.95 | +1% |
| GS | 24 | 3 | 12.5% | 13.5% | 0.93 | +9% |
| POR | 26 | 3 | 11.5% | 12.8% | 0.90 | +5% |
| DET (small) | 18 | 2 | 11.1% | 12.8% | 0.87 | +11% |
| UTAH (small) | 19 | 2 | 10.5% | 12.8% | 0.82 | +1% |
| TOR | 30 | 3 | 10.0% | 13.9% | 0.72 | -27% |
| NY | 23 | 2 | 8.7% | 13.7% | 0.63 | -25% |
| ATL (small) | 15 | 1 | 6.7% | 11.6% | 0.57 | -12% |
| MEM | 28 | 2 | 7.1% | 12.7% | 0.56 | -36% |
| DAL (small) | 14 | 1 | 7.1% | 12.8% | 0.56 | -32% |
| WSH | 25 | 2 | 8.0% | 14.6% | 0.55 | -39% |
| LAC | 29 | 2 | 6.9% | 13.0% | 0.53 | -37% |
| PHX | 22 | 1 | 4.5% | 12.1% | 0.38 | -57% |
| BKN | 33 | 1 | 3.0% | 13.2% | 0.23 | -72% |
| CHA (small) | 9 | 0 | 0.0% | 11.9% | 0.00 | -100% |
| MIL (small) | 8 | 0 | 0.0% | 11.4% | 0.00 | -100% |
| SAC (small) | 12 | 0 | 0.0% | 14.4% | 0.00 | -100% |

### Team first basket top 2 by team (10/20-11/22, the only logged span)

(small) here = fewer than 10 picks.

| Group | n | Hits | Hit % | Exp % | Hit/Exp | ROI take-at |
|---|---|---|---|---|---|---|
| All team FB top 2 | 320 | 77 | 24.1% | 25.7% | 0.94 | +15% |
| LAC | 10 | 5 | 50.0% | 25.4% | 1.97 | +139% |
| OKC | 11 | 4 | 36.4% | 22.2% | 1.64 | +106% |
| ORL | 10 | 4 | 40.0% | 25.3% | 1.58 | +96% |
| BOS | 10 | 4 | 40.0% | 27.0% | 1.48 | +80% |
| CHI | 11 | 4 | 36.4% | 26.6% | 1.37 | +78% |
| DAL | 12 | 4 | 33.3% | 25.5% | 1.31 | +50% |
| POR (small) | 7 | 2 | 28.6% | 23.8% | 1.20 | +49% |
| BKN (small) | 7 | 2 | 28.6% | 24.3% | 1.17 | +41% |
| WSH | 16 | 5 | 31.2% | 27.3% | 1.14 | +31% |
| NO | 12 | 3 | 25.0% | 23.4% | 1.07 | +26% |
| MIN | 12 | 3 | 25.0% | 23.8% | 1.05 | +29% |
| CHA (small) | 8 | 2 | 25.0% | 23.9% | 1.05 | +28% |
| SA | 14 | 4 | 28.6% | 28.9% | 0.99 | +55% |
| MIA | 10 | 3 | 30.0% | 31.2% | 0.96 | +10% |
| TOR | 13 | 3 | 23.1% | 24.1% | 0.96 | +10% |
| GS (small) | 9 | 2 | 22.2% | 24.1% | 0.92 | +25% |
| NY | 12 | 3 | 25.0% | 28.2% | 0.89 | +1% |
| MIL | 10 | 2 | 20.0% | 22.8% | 0.88 | +5% |
| PHI (small) | 9 | 2 | 22.2% | 25.8% | 0.86 | +15% |
| LAL (small) | 8 | 2 | 25.0% | 31.6% | 0.79 | -23% |
| SAC | 10 | 2 | 20.0% | 25.9% | 0.77 | -24% |
| DET | 11 | 2 | 18.2% | 24.5% | 0.74 | -7% |
| PHX | 12 | 2 | 16.7% | 22.6% | 0.74 | -12% |
| UTAH | 14 | 2 | 14.3% | 26.3% | 0.54 | -30% |
| DEN | 14 | 2 | 14.3% | 30.0% | 0.48 | -43% |
| ATL | 10 | 1 | 10.0% | 22.0% | 0.46 | -42% |
| IND (small) | 9 | 1 | 11.1% | 24.9% | 0.45 | -49% |
| MEM | 11 | 1 | 9.1% | 24.3% | 0.37 | -59% |
| HOU | 10 | 1 | 10.0% | 27.4% | 0.37 | -49% |
| CLE (small) | 8 | 0 | 0.0% | 26.3% | 0.00 | -100% |

### Calibrated tip % of the pick's team

| Group | n | Hits | Hit % | Exp % | Hit/Exp | ROI take-at |
|---|---|---|---|---|---|---|
| Team tip under 45% | 77 | 6 | 7.8% | 12.2% | 0.64 | -22% |
| Team tip 45-50% | 101 | 10 | 9.9% | 13.0% | 0.76 | -11% |
| Team tip 50-55% | 154 | 21 | 13.6% | 13.4% | 1.02 | +20% |
| Team tip 55-60% | 159 | 19 | 11.9% | 13.7% | 0.87 | +3% |
| Team tip 60%+ | 229 | 36 | 15.7% | 15.3% | 1.02 | +31% |

### Home vs away

| Group | n | Hits | Hit % | Exp % | Hit/Exp | ROI take-at |
|---|---|---|---|---|---|---|
| Home | 351 | 46 | 13.1% | 13.8% | 0.95 | +11% |
| Away | 370 | 46 | 12.4% | 13.9% | 0.89 | +10% |

### Tip outcome

Hit % depends almost entirely on the tip. Our tip favorite won 59% of tips (games in the log, side of the #1 pick).

| Group | n | Hits | Hit % | Exp % | Hit/Exp | ROI take-at |
|---|---|---|---|---|---|---|
| Pick on tip favorite, team WON tip | 313 | 58 | 18.5% | 14.6% | 1.27 | +57% |
| Pick on tip favorite, team LOST tip | 214 | 16 | 7.5% | 14.0% | 0.53 | -35% |
| Pick on tip underdog, team WON tip | 81 | 9 | 11.1% | 12.8% | 0.87 | +2% |
| Pick on tip underdog, team LOST tip | 113 | 9 | 8.0% | 12.6% | 0.63 | -24% |

### Tip favorite accuracy (calibrated)

| Calibrated fav band | Games | Fav won tip | Priced |
|---|---|---|---|
| 50-55% | 85 | 54% | 52% |
| 55-60% | 71 | 61% | 57% |
| 60-65% | 41 | 49% | 62% |
| 65%+ | 45 | 73% | 72% |

### Tip winner scored first, by team (all games 10/20-12/15)

League: 63% of 377 games.

| Team (won tip) | Tips won | Then scored first | Rate |
|---|---|---|---|
| PHX | 11 | 10 | 91% |
| NO | 7 | 6 | 86% |
| MIA | 17 | 14 | 82% |
| BOS | 11 | 9 | 82% |
| MEM | 9 | 7 | 78% |
| LAL | 18 | 14 | 78% |
| IND | 13 | 10 | 77% |
| DEN | 13 | 10 | 77% |
| SAC | 8 | 6 | 75% |
| MIN | 16 | 12 | 75% |
| SA | 23 | 17 | 74% |
| OKC | 10 | 7 | 70% |
| PHI | 15 | 10 | 67% |
| CLE | 17 | 11 | 65% |
| TOR | 14 | 9 | 64% |
| POR | 16 | 10 | 62% |
| GS | 10 | 6 | 60% |
| NY | 14 | 8 | 57% |
| MIL | 14 | 8 | 57% |
| ATL | 9 | 5 | 56% |
| UTAH | 11 | 6 | 55% |
| LAC | 10 | 5 | 50% |
| CHI | 6 | 3 | 50% |
| CHA | 10 | 5 | 50% |
| ORL | 15 | 7 | 47% |
| DET | 9 | 4 | 44% |
| HOU | 16 | 7 | 44% |
| BKN | 12 | 5 | 42% |
| DAL | 8 | 3 | 38% |
| WSH | 15 | 5 | 33% |

### By position

| Group | n | Hits | Hit % | Exp % | Hit/Exp | ROI take-at |
|---|---|---|---|---|---|---|
| C | 230 | 21 | 9.1% | 14.6% | 0.62 | -30% |
| F | 263 | 33 | 12.5% | 13.9% | 0.90 | +10% |
| G | 228 | 38 | 16.7% | 13.1% | 1.28 | +53% |
| ? (small) | 0 | 0 | 0.0% | 0.0% | 0.00 | +0% |

### Jumper and first shot

Shot taker rows are after the fact (explains hits, not a pre-game filter).

| Group | n | Hits | Hit % | Exp % | Hit/Exp | ROI take-at |
|---|---|---|---|---|---|---|
| Pick is his team's tip jumper | 276 | 29 | 10.5% | 15.2% | 0.69 | -21% |
| Pick is not the jumper | 445 | 63 | 14.2% | 13.0% | 1.09 | +30% |
| Pick took his team's 1st shot | 154 | 65 | 42.2% | 14.0% | 3.01 | +270% |
| Pick did not take 1st shot | 567 | 27 | 4.8% | 13.8% | 0.34 | -60% |

### Top 3 coverage when the game's first shot is made vs missed

First shot of the game went in 111 of 270 games since 11/4.

| Game first shot | Games | Top 3 covered | Coverage |
|---|---|---|---|
| made | 95 | 35 | 37% |
| missed | 143 | 53 | 37% |

### 1st-shot taker by team (season so far)

| Team | Games | Top 1st-shot taker | Times | Share | Made | We picked him (top 3) |
|---|---|---|---|---|---|---|
| TOR | 25 | Scottie Barnes | 12 | 48% | 6/12 | 8 |
| DAL | 24 | Cooper Flagg | 11 | 46% | 4/11 | 12 |
| MIA | 25 | Bam Adebayo | 10 | 40% | 7/10 | 15 |
| LAL | 25 | Luka Doncic | 10 | 40% | 4/10 | 14 |
| NY | 26 | Jalen Brunson | 10 | 38% | 5/10 | 10 |
| NO | 27 | Jeremiah Fears | 10 | 37% | 4/10 | 4 |
| ORL | 24 | Desmond Bane | 8 | 33% | 4/8 | 9 |
| UTAH | 27 | Ace Bailey | 9 | 33% | 3/9 | 9 |
| SAC | 24 | Domantas Sabonis | 8 | 33% | 4/8 | 10 |
| SA | 28 | Devin Vassell | 9 | 32% | 3/9 | 14 |
| BOS | 27 | Paul George | 8 | 30% | 4/8 | 8 |
| CHA | 24 | Naz Reid | 7 | 29% | 2/7 | 6 |
| LAC | 24 | Darius Garland | 7 | 29% | 4/7 | 7 |
| DEN | 24 | Cameron Johnson | 7 | 29% | 4/7 | 3 |
| CHI | 25 | Norman Powell | 7 | 28% | 2/7 | 1 |
| GS | 25 | Draymond Green | 7 | 28% | 3/7 | 0 |
| POR | 26 | Deni Avdija | 7 | 27% | 3/7 | 8 |
| PHI | 27 | Tyrese Maxey | 7 | 26% | 4/7 | 9 |
| MIN | 27 | Jonathan Kuminga | 7 | 26% | 3/7 | 6 |
| MEM | 27 | Cedric Coward | 7 | 26% | 4/7 | 4 |
| PHX | 25 | Dillon Brooks | 6 | 24% | 3/6 | 5 |
| WSH | 26 | Anthony Davis | 6 | 23% | 3/6 | 14 |
| HOU | 26 | Kevin Durant | 6 | 23% | 3/6 | 7 |
| MIL | 27 | Myles Turner | 6 | 22% | 2/6 | 2 |
| DET | 25 | John Collins | 5 | 20% | 2/5 | 13 |
| OKC | 25 | Shai Gilgeous-Alexander | 5 | 20% | 3/5 | 7 |
| ATL | 25 | Jalen Johnson | 5 | 20% | 2/5 | 2 |
| BKN | 25 | Julius Randle | 5 | 20% | 1/5 | 10 |
| IND | 25 | Ivica Zubac | 5 | 20% | 3/5 | 14 |
| CLE | 26 | Jarrett Allen | 5 | 19% | 5/5 | 14 |

### Back-to-backs

| Group | n | Hits | Hit % | Exp % | Hit/Exp | ROI take-at |
|---|---|---|---|---|---|---|
| Pick's team on a back-to-back | 96 | 15 | 15.6% | 14.0% | 1.12 | +34% |
| Rested | 625 | 77 | 12.3% | 13.9% | 0.89 | +7% |

### Favorite vs underdog (closing spread)

| Group | n | Hits | Hit % | Exp % | Hit/Exp | ROI take-at |
|---|---|---|---|---|---|---|
| Team favored by 6+ | 234 | 33 | 14.1% | 14.5% | 0.97 | +23% |
| Team favored 0.5-5.5 | 198 | 28 | 14.1% | 13.7% | 1.03 | +17% |
| Team underdog 0.5-5.5 | 184 | 23 | 12.5% | 13.8% | 0.91 | +11% |
| Team underdog 6+ | 105 | 8 | 7.6% | 13.1% | 0.58 | -30% |

### Combined filters

| Group | n | Hits | Hit % | Exp % | Hit/Exp | ROI take-at |
|---|---|---|---|---|---|---|
| #1 with 60%+ cal tip and 16%+ (play list rule) | 61 | 10 | 16.4% | 21.5% | 0.76 | -13% |
| #1 C on tip-favored team | 100 | 14 | 14.0% | 16.9% | 0.83 | -2% |
| #1-#3 C on tip-favored team | 165 | 17 | 10.3% | 15.3% | 0.68 | -24% |
| #1-#3 jumper on tip-favored team | 185 | 22 | 11.9% | 16.3% | 0.73 | -16% |
| #1-#3 G on tip-underdog team | 46 | 5 | 10.9% | 12.3% | 0.88 | -0% |
| #1-#3 on tip-underdog team, tip under 45% | 77 | 6 | 7.8% | 12.2% | 0.64 | -22% |
| G on tip-favored team | 182 | 33 | 18.1% | 13.2% | 1.37 | +66% |
| G, team tip 60%+ | 93 | 20 | 21.5% | 13.7% | 1.58 | +97% |
| C, team tip 60%+ | 62 | 6 | 9.7% | 16.7% | 0.58 | -35% |
| Non-C, team tip 60%+ | 167 | 30 | 18.0% | 14.8% | 1.21 | +56% |
| #2-#3 G | 187 | 33 | 17.6% | 12.2% | 1.44 | +69% |
| #1 G | 41 | 5 | 12.2% | 16.9% | 0.72 | -20% |
| #1 C | 115 | 15 | 13.0% | 16.6% | 0.79 | -8% |
| G, Nov | 180 | 32 | 17.8% | 13.0% | 1.36 | +64% |
| G, Dec | 48 | 6 | 12.5% | 13.1% | 0.96 | +12% |
| Fade set: team dog 6+ OR team tip under 45% | 159 | 13 | 8.2% | 12.8% | 0.64 | -21% |

### Method of first basket: our 2 best per game, by method (11/18-12/13)

Rebuilt from method_longshots files (best player + method per player, 2 players a game), graded on FanDuel first points method.

| Group | n | Hits | Hit % | Exp % | Hit/Exp | ROI take-at |
|---|---|---|---|---|---|---|
| All (top 2 per game) | 106 | 9 | 8.5% | 6.7% | 1.27 | +66% |
| 3PT | 22 | 4 | 18.2% | 5.6% | 3.23 | +289% |
| Dunk (small) | 17 | 0 | 0.0% | 7.2% | 0.00 | -100% |
| Layup (small) | 14 | 1 | 7.1% | 5.5% | 1.31 | +40% |
| Other | 53 | 4 | 7.5% | 7.3% | 1.04 | +34% |

### Real money (props_track nba_fb_placed, 10/20-12/13)

| Group | n | Hits | Hit % | Break-even | ROI |
|---|---|---|---|---|---|
| Tim placed first basket straights | 89 | 16 | 18.0% | 14.5% (FD implied) | -13% at real prices |

Top guard tracking (12/11-12/13): 5 of 45 (expected 4.7). Too small to read.

