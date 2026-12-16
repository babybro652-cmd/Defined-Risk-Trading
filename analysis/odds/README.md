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

## Test log 12/16/26 (dry run, before the 6 PM NBA plan)
- NBA props board for tonight: 13 games, FanDuel first basket for every game (e.g. SGA +410, Wembanyama +390,
  Brunson +430, Luka +430). FanDuel ML / spread / total for all 13 (e.g. NYK -235 / NOP +6.5, total 223.5).
- `log_prices.py --sport nfl --date 2026-12-21 --dry-run`: 5 of 6 Week 16 picks priced (either-player is not on free).
  Walker first TD: ours +449, FD +300 (SHORT), market +379, AGREE. Kelce first TD: ours +1004, FD +850, DK +950,
  market +1095, AGREE. Walker anytime: ours -113, FD -165, market -155, MKT HIGHER. Rice 2+ TD: ours +1462, FD +2500
  (TAKE), market +2338, DISAGREE.
- `log_prices.py --sport nba --date 2026-12-13 --dry-run`: 72 picks read from all four NBA logs, all NO MARKET
  (games over, as expected); 24 method / combo picks skipped (not on free).
