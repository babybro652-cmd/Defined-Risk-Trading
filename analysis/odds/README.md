# Odds tooling (Unabated odds API, free tier)

Tim approved 12/16/26. Goal: real FanDuel prices in every tracking log at plan time (the price leak: Tim's NFL legs ran
about 15% below fair), a market check next to each pick, bet links that count toward the free-tier traffic target, and
live halftime checks.

## Key and access
- The API key is a network secret. The proxy adds `X-Api-Key` for data.unabated.com. Scripts send
  `X-Api-Key: placeholder`. Never put the key in code, files, logs or chat.
- Base URL `https://data.unabated.com`. Docs: docs.unabated.com (`/llms.txt` and `/llms-full.txt` have everything).

## Free tier: what we get (checked 12/16/26)
| Item | Free? | Notes |
|---|---|---|
| Rate limit | 1 odds request / 5 s per key | Shared across ALL `/market/.../odds` calls. `unabated.py` runs one cross-process queue (file lock, 5.1 s) and honors Retry-After on 429/503. Discovery calls are not counted; we space them 1 s. |
| Delay | 15 s or more | Polling faster does not help. |
| Leagues | NFL, NBA, MLB (Tim's scope) | `/league` lists many more; the docs say free covers "supported sports with included-book data". |
| Books | FanDuel (id 2), DraftKings 1, BetMGM 4, Caesars 20, Fanatics 86, theScore 36, Novig 89, ProphetX 66, Kalshi 105, Polymarket 107 / US 111, Underdog 73, Underdog PM 121, PrizePicks 72, Pick6 84 | From `/market/nba/props/sources`. |
| Straight odds (ML / spread / total, full game, halves, quarters) | Yes | `/market/{league}/straight/odds`. Failed server-side ("Unexpected error") from about 11:40 AM to 12:15 PM ET 12/16, then worked. Scripts catch the error and say so. |
| Player props | Yes | `/market/{league}/props/odds?betTypeId=..`. NBA: First Basket 158 (FD, DK, Caesars, Fanatics), First Team Basket 159 (FD, DK), Points 73, Threes 69, Rebounds 77, Assists 70, Double Double 330 (Over 0.5 = yes). NFL: First TD 95 (FD + 11 others), Anytime TD 216 (0.5 = anytime, alt 1.5 = 2+ TDs), Receptions 15, Rec yds 16, Rush yds 12. Period 1 = full game (2 = 1H, 3 = 2H, 4-7 = quarters). |
| Not in the free feed | | Method of first basket, Either Player first TD (177 is empty), Player 2+ TDs 217 (use 216 alt 1.5), First Three Point Scorer 366. |
| Live odds | "live" section is in the free response | 0 live groups at noon 12/16 (no games on). Verify at the first halftime check tonight; `live_check.py` says plainly when the feed has no live lines for the game. SSE streaming is NOT on free. |
| Unabated Line / edge calcs | No | Paid tiers only. We build our own no-vig market consensus (below). In-game fair prices are Enterprise only. |
| Deep links | Yes | Generic Gambly links in every line (`deepLink`). |
| Player news, lineups, SSE | No | Concierge / Enterprise. |

## Free access depends on deeplink traffic (read this)
- Unabated's pricing page: "Free eligibility is $0 while required monthly deeplink traffic targets are maintained."
  The docs and pricing pages do NOT publish a number. Access "may be revoked at Unabated/Gambly's discretion when the
  partner conditions are not met." If Tim wants the exact target, ask Unabated support (Email Support link on unabated.com).
- Partner code: `timwilliams` (in `config.json`, a public tracking id, not a secret). The free links have no query
  string; we append `?utm_campaign=timwilliams` (`unabated.tracked_link()`, per the docs' helper: keep the path,
  replace any existing utm_campaign). Untagged clicks do not count.
- Traffic comes from Tim's own clicks: `log_prices.py` writes a tagged FanDuel "bet link" next to every pick
  (`out/market_check.csv` column `bet_link`, `out/bet_links_<sport>_<date>.md`, and a "Bet links" section in the NBA
  play list). Tim taps the link to load the bet on FanDuel.
- Check the count: Unabated's Manage API Keys page (tools.unabated.com/api-keys) has a "Test your deeplinks" tester
  and a lifetime click counter with the last-click time. Tim can check his monthly traffic there. Affiliate reporting
  can lag; do not change the code because a count is slow.
- The pricing page frames Free as a content-partner (publishing) tier; personal-only use is not what it is built for,
  so the access could be pulled. Concierge ($799/month) is the paid personal tier. Not worth it at Tim's stakes.

## Files
- `config.json`: base_url, partner_code, min_interval_s (5.1), cache_ttl_s (60).
- `unabated.py`: client. Queue + cache (`cache/`, gitignored; every live odds pull also keeps a timestamped
  `snap_*.json.gz` for price history and the live check's pregame prior). Helpers: `leagues()`, `bet_types()`,
  `sources()`, `fanduel_id()` (2), `events()`, `people()`, `teams()`, `odds()`, `iter_lines()` (flat rows:
  event, period, bet type, side, person, book, points, price, opener, deeplink, alt), `no_vig()`, `consensus()`,
  `best_price()`, `tracked_link()`.
  CLI: `python3 analysis/odds/unabated.py sources --league nba --market props`,
  `... fanduel --league nba --market props --bet-type 158 --game "Knicks@Pelicans"`, `... bettypes --grep basket`.
- `log_prices.py`: FanDuel price + market check for our picks (below).
- `live_check.py`: live game check (below).
- `out/market_check.csv`: one row per pick per run (a rerun replaces that date and sport).

## log_prices.py (run right after picks are built)
```
python3 analysis/odds/log_prices.py --sport nba --date <today>       # STEP 1 and again in STEP 2
python3 analysis/odds/log_prices.py --sport nfl --date <game date>   # after each NFL first TD run, per game date
python3 analysis/odds/log_prices.py --sport nfl --date 2026-12-21 --dry-run   # print only
```
- Fills FanDuel prices: top3_log `fd_odds` (through `top3_track.py odds`, latest price wins), props_track /
  nfl_track `book_price` (only blank and not placed: Tim's slip price is never overwritten), guard_track `fd_price`
  (blank only). dd_log has no price column: market_check.csv holds DD prices.
- Market check columns: our_p, fair, take_at, fd_price, fd_vs_take (TAKE / SHORT), best_price + best_book
  (sportsbooks only), mkt_p / mkt_fair / n_books (consensus no-vig, FanDuel excluded), gap (our_p - mkt_p, points),
  flag, bet_link.
  - Two-way props: each book's own no-vig Over chance, averaged. One-way (no Under posted): median implied / 1.06.
  - N-way (first basket, first TD, team first basket): each book normalized to 100% over the event's field (200% for
    team first basket), books that price 70%+ of the field, averaged. DFS pick'em books are left out.
  - Flag: DISAGREE = market well below us (under 30%: mkt < 0.85 x ours; else 7+ points below). MKT HIGHER = the
    reverse. AGREE otherwise. NO MARKET = not on the free feed or not posted yet.
- SHOWN AND TRACKED ONLY. It never changes a pick, rank, fair or the play list. After about 100 graded picks per model,
  compare hit rate vs expected for AGREE vs DISAGREE (the hit-rate filter Tim asked for) before any rule changes.

## live_check.py (on demand and at halftime)
```
python3 analysis/odds/live_check.py --game "NYK@NO"
python3 analysis/odds/live_check.py --sport nfl --game "NE@KC"
python3 analysis/odds/live_check.py --game "NYK@NO" --leg "Jalen Brunson 25+ points"   # a leg not in our logs
```
- ESPN live score, clock, box score. Pace projection of the final total (pace blended with the pregame total by time
  left). Player remaining-game projection: per-minute rate (box score blended with the pregame market line from the
  plan-time snapshot, 10-minute prior), remaining minutes from his minutes pace, x0.75 for foul trouble (3 PF in the
  1st half, 4 by the 3rd), x0.5 at 5 PF, x0.7 in a 20+ point 2nd-half blowout. Points: normal (var 2.2 x mean);
  threes / rebounds / assists / receptions: Poisson. NFL anytime TD: pregame chance scaled to time left.
- Lists FanDuel live 2nd-half totals off our projection by 3+ points and live props at or past our take-at
  (fair profit x1.2; never shorter than -300). Full game and 2nd-half lines only: no fast in-play markets.
- Tim's open legs (placed = Yes or Parlay leg, ungraded, that game) plus any `--leg`: ON TRACK (65%+), AT RISK
  (35-65%), LOSING, WON / LOST. "HEDGE WORTH IT" only when the other side at FanDuel's live price is +EV on our live
  chance by 5%+; otherwise no hedge (a fair-price hedge only pays vig).
- Halftime routine text is in `.claude/agents/bets.md` ("Live checks").

## live_parlay.py: halftime live parlay builder (Tim approved 12/17/26)
```
python3 analysis/odds/live_parlay.py --games "NY@NO" --with-check        # the halftime send_later command (NBA)
python3 analysis/odds/live_parlay.py --sport nfl --games "NE@KC" --with-check
python3 analysis/odds/live_parlay.py --games "SA@CLE" --date 2026-12-15 --replay                     # historical dry run
python3 analysis/odds/live_parlay.py --games "SA@CLE" --date 2026-12-15 --replay --replay-board live # no-leg path
python3 analysis/odds/live_parlay.py grade --date <yesterday>             # next-morning grading
```
- Only games Tim has a bet in. Takes every game passed that is at halftime or in Q3 (NFL: halftime or 2nd half);
  others print as skipped. `--with-check` runs live_check.py per game first.
- Board: one FanDuel straight pull (2H = period 3, spread 2 / total 3) and one props pull, lines updated after tip only.
- Leg chance: 2H total = 2H points so far + rest-of-game projection (live_check pace blend), normal with sd 12.5 (NBA) /
  10 (NFL) per half scaled by time left; 2H spread = 2H margin so far + pregame spread for the time left, sd 9 / 10.
  NBA props = live_check `nba_player_proj` (box score + pregame line prior). NFL receptions = Poisson on the first-half
  rate with a 30-min prior at the pregame line; anytime TD = pregame no-vig chance scaled to time left, rushers only.
- Leg filter: FanDuel price at or past take-at (fair profit x1.2), -300 or longer, 2H total gap 3+ pts, 2H spread 2+ pts.
  NBA: threes, rebounds, assists Over / Under, points Under only. One line per market (best EV).
- Parlays: 2 legs; a 3-leg only if all legs have EV 20%+ at FanDuel's price. Different games ranked first. Same-game
  pairs blocked when they pull against each other (Over + Under, side + opponent's player overs, total Under + player
  overs, two legs on one player); allowed ones are flagged SGP (no est price: FanDuel reprices SGPs, Tim checks the app
  price against take-at). Combined = product, fair = 1/combined, take-at = fair decimal x1.2, est price = product of
  FanDuel leg prices. $0.50 a 2-leg, $0.25 a 3-leg or SGP, max 2. No leg: "No live parlay: nothing past take-at".
- Log: `out/live_parlays.csv` (legs, leg_json for grading, combined_p, fair, take_at, est_price, stake, result,
  leg_results, pnl_1 at the est price) and model_track `nba_live_parlay` / `nfl_live_parlay` rows ("Pick", book_price =
  est price) so `model_scorecard.py` shows them. `--dry-run` / `--replay` log nothing; `--log-file` for tests.
- Grade: ESPN finals. 2H lines include OT; a push or DNP leg drops out and the parlay pays on the rest.
- Replay (`--replay`): rebuilds halftime from ESPN play-by-play (points, threes, rebounds, assists, fouls, minutes from
  substitutions) and uses a SYNTHETIC board (book doubles each first-half stat at -115; 2H lines from the pregame numbers
  at -110). Tests the pipeline only; its legs and results mean nothing about edge.

### Test log 12/16/26
- Replay SA@CLE 12/15 (halftime SA 65-59): 38 legs, 2 SGPs (Harris U10.5 reb + Castle U14.5 ast; 3-leg Merrill /
  Harden / Castle unders), replay graded W, W. DEN@POR: 2 SGPs, W, W. Both games together: parlay 1 crossed games
  (DeRozan U34.5 pts + Harris U10.5 reb, est +250, $0.50). Grading on a scratch log: 2 of 2 graded.
- `--replay-board live` on SA@CLE (real feed, game over): "No live parlay: nothing past take-at".
- Live mode before tip (NY@NO 12/16): "Skipped ... No live parlay: no game at halftime or in the 2nd half".
- NFL replay PIT@JAX 12/14 (score / 2H lines only): nothing past take-at.

## Test log 12/16/26 (dry run, before the 6 PM NBA plan)
- NBA props board for tonight: 13 games, FanDuel first basket for every game (e.g. SGA +410, Wembanyama +390,
  Brunson +430, Luka +430). FanDuel ML / spread / total for all 13 (e.g. NYK -235 / NOP +6.5, total 223.5).
- `log_prices.py --sport nfl --date 2026-12-21 --dry-run`: 5 of 6 Week 16 picks priced (either-player is not on free).
  Walker first TD: ours +449, FD +300 (SHORT), market +379, AGREE. Kelce first TD: ours +1004, FD +850, DK +950,
  market +1095, AGREE. Walker anytime: ours -113, FD -165, market -155, MKT HIGHER. Rice 2+ TD: ours +1462, FD +2500
  (TAKE), market +2338, DISAGREE.
- `log_prices.py --sport nba --date 2026-12-13 --dry-run`: 72 picks read from all four NBA logs, all NO MARKET
  (games over, as expected); 24 method / combo picks skipped (not on free).
