# Trade copier comparison for Tim's Lucid accounts

**12/31/26: Apex DROPPED (Tim: "Nevermind apex. Cost to much.").** Lucid accounts only for now. Apex rows and notes below are kept for reference; skip them when choosing or setting up.

Research only, 12/31/2026. Nothing was bought, signed up for or connected. Private notes, not for public content.

## Tim's setup (what the copier has to fit)
- Trades ES by hand on TradingView. Normal size 2 contracts, sometimes adds 2 (up to 4).
- Lucid accounts show NinjaTrader, Tradovate and TradingView logos. Lucid's help center groups those three under the CQG / Tradovate route (Rithmic is a separate route with Quantower, Tradesea, R|Trader Pro etc.). So Tim's accounts are on the Tradovate side, and the copier must read a **Tradovate leader**.
- 2 LucidFlex 50K evals (one about to pass, one on day 1). No Apex (dropped 12/31).
- Works 6:00 AM to 4:30 PM, so the copier must run in the cloud (no PC or VPS left on).
- Lucid (Kei, 12/30, see README.md) approved copying his own trades across his own Lucid and Apex accounts, eval and funded. Conditions: no hedging, no coordinated trading with other traders, he is responsible for the copier. Kei named TradeSyncer as OK.

## Plain-word terms
- **Trade copier:** software that watches one account (the **leader**) and places the same trade on other accounts (the **followers**).
- **Multiplier:** how many contracts a follower trades per leader contract. 1x = same size, 0.5x = half.
- **Cloud copier:** runs on the company's servers, so your computer and phone can be off.
- **Daily loss limit (DLL):** the most an account can lose in one day before it is shut for the day. On LucidFlex it is a "soft breach": you are locked out until the next session, the account is not failed.
- **Consistency rule:** on a LucidFlex eval, your biggest single day must be 40% or less of total profit (50% with a paid add-on). Funded LucidFlex has no consistency rule.
- **Hedging:** being long on one account and short on another at the same time (same or related market). Banned at Lucid and Apex, including across your own accounts.

## Comparison (prices checked 12/31/2026)

| | TradeSyncer | Tradecopia | CrossTrade | Replikanto (NinjaTrader) | Tradovate Group Trade | Apex built-in (WealthCharts) |
|---|---|---|---|---|---|---|
| Monthly cost | Basic $49/mo ($34/mo billed yearly), Pro $99 ($69), Flex $149 ($104) | Free plan $0; Pro (desktop) from $42.49/mo yearly; Pro+ / Pro+ Lite (cloud) from $67.99/mo yearly | Standard $29/mo; Pro $49/mo (adds Trade Copier + Account Manager) | One-time license: $249-399 on sale, $349-499 regular, 1 yr updates. Internet copying uses paid credits | Free (comes with Tradovate) | Included with a WealthCharts Apex subscription |
| Free trial | 7 days, card required, charged on day 7 unless cancelled | 7 days on Pro and Pro+ Lite | 7 days, no card | 7 days, 20 credits | n/a | n/a |
| Leader trades on TradingView | Yes, if the account selected in TradingView is the TradeSyncer leader (Tradovate leader) | Not stated on its Lucid page | Built around TradingView webhooks/alerts; manual TradingView copy not clearly stated | Indirect: works if the leader is a Tradovate account connected in NinjaTrader and NinjaTrader is running | **No.** Group Trade fires only from the Tradovate web/desktop app, not TradingView, not mobile | No, WealthCharts platform only |
| Lucid support | Yes, LucidFlex/Pro/Direct, Tradovate via OAuth login (no API key) and Rithmic | Yes, via Tradovate, Rithmic or NinjaTrader | Yes, dedicated Lucid page | Yes, through NinjaTrader (Tradovate or Rithmic connections) | Only accounts under the same login/firm. Cannot mix Lucid and Apex | No (Apex only) |
| Apex support | Yes | Yes | Yes | Yes | Only Apex-to-Apex | Apex-to-Apex only |
| Latency / reliability | Vendor claims 20-50 ms average. Trustpilot 4.4 (vendor-shown) but recurring complaints of followers not copying, disconnects, slippage. Widely used; named by Lucid support | No latency claim found. Large Trustpilot review base, mostly positive | Desync detection, auto-sync checks every 3 s. No independent latency data | Local copying is fast, but depends on your PC/VPS and connection; weak hardware can leave positions unmanaged | Native, no extra hop, but very limited | Native for Apex |
| Size multipliers per follower | Yes, plus ES to MES mapping | Yes, multiplier with a per-account contract cap | Independent sizing per follower | Yes, 7 methods (exact, ratio, net liq, etc.), ES to MES | Fixed quantities per account; every order must be a multiple of the group total | Not checked |
| Needs PC or VPS on | **No**, cloud on all plans | Pro: yes (app must stay open). Pro+/Pro+ Lite: no (cloud) | Tradovate accounts: cloud routing, no add-on. NinjaTrader routes: needs the NT8 add-on running | **Yes**, NinjaTrader must run all day (PC or VPS, about $40-70/mo extra) | No, but you trade inside Tradovate | No |
| Daily loss guard | Yes, per account (followers included since Aug 2025), from 6 PM ET, closes positions and cancels orders. Enforced at broker level on Tradovate | Yes, per account daily loss, daily profit and trade-count limits; enforced by Tradovate on Tradovate accounts | Yes (Pro Account Manager): daily loss, drawdown, end-of-day flatten | Follower Guard (disables a follower on a mismatch); no daily loss guard found | Tradovate's own risk settings only | Not checked |
| Auto-disconnect on limit | Separate "Lockout" setting stops copying to an account (by session, 30 min to 3 hr, or a set time). **Hitting the DLL does not lock by itself;** you must set the lockout | Yes: a breached account is flattened and stops copying until 5 PM CT while the others keep going | Tries to flatten and lock the account; no guarantee | Follower Guard disables mismatched followers (manual re-align) | No | Not checked |

## What to watch out for

### 1. One account hits its daily loss limit while the others keep going
Today the main eval hit its DLL. With a copier there are two cases:
- **Leader hits its DLL:** Lucid flattens the leader and locks it until the next session. The copier sees the close and closes the followers too, so all accounts stop together. You cannot place new trades on the leader, so nothing new copies.
- **A follower hits its DLL first** (worse fill, slippage, or it started the day further down): Lucid locks that follower. The copier keeps trying to send it trades, which get rejected, and the follower is now out of sync with the leader. Next session it may come back still holding a mismatched position or missing a trade.
- **Fix:** set each follower's TradeSyncer daily loss limit a little inside Lucid's own DLL, and turn on Lockout for that account when it triggers, so the copier stops sending it orders. Check every account is flat at the end of each session.
- **Tim's $1,000 personal max:** copying 2 accounts at 2 ES each means a 4 pt stop costs $400 per account, $800 real total. Decide whether $1,000 is per account or for all accounts together; 3 copied accounts at 2 ES is $1,200 on one 4 pt stop.

### 2. Consistency rule on each account
- Copied accounts at the same size make about the same profit each day, so a big day lands on every account at once.
- LucidFlex 50K eval: $3,000 target, biggest day 40% or less of total profit (50% with the add-on). Example: a $1,500 day needs at least $3,750 total profit to pass at 40%.
- An account that is about to pass and one on day 1 are at different points. The near-pass account can handle a big day better (it already has profit banked); the day-1 account will need more days either way. Once an account goes funded, LucidFlex funded has no consistency rule, but its size limits and DLL setting stay.
- Apex has its own rules (check before buying). Do not assume Lucid's numbers carry over.

### 3. Max contracts
- LucidFlex 50K max is 4 minis. Tim's 2 plus an add of 2 = 4, right at the cap. Keep multipliers at 1x on Lucid 50Ks and set a contract cap per follower so an add never pushes a follower over.
- Apex accounts have their own max per size; set their multiplier and cap to fit.

### 4. All accounts blowing up together
- The copier multiplies the result of every trade, good or bad. One revenge trade on a bad day hits every account. A copier does not spread risk; it copies it.
- Guardrails: start with 2 accounts, not 5; keep Tim's rules (3.5-4 pt stop, 1-2 good trades, max daily loss); set TradeSyncer daily loss limits on every account; use lockout after the first DLL hit.
- Option: copy to only some accounts (e.g. keep one eval un-copied as a backup), so one bad day cannot end all of them.

### 5. Order types the copier will not copy
- TradeSyncer does not copy: multi-bracket ATM strategies, stop-limit orders, trailing stops, auto-breakeven, auto-trail. Use plain stop orders for stops; move stops by hand. Dragging a stop across price to force a fill is not supported.
- **Never turn on any "reverse" or "inverse" copy setting.** That would put a follower short while the leader is long, which is hedging and banned at Lucid (accounts reset and lose payout eligibility; repeat = breach) and Apex (closure).

### 6. Rules that stay Tim's responsibility
- Lucid: copiers allowed; trader is fully responsible for software errors. Lucid will not fix copier discrepancies (Kei, 12/30). Lucid does not give tech support for copiers.
- Apex: copying across your own PA accounts is allowed in the help center as quoted by third parties (updated 4/15/2026), all accounts must trade the same direction, up to 20 active PAs per household, automation/bots banned. Apex has not answered Tim yet; wait for its written answer before copying into Apex.
- Copying from Lucid into Apex is cross-firm. Lucid's approval covers it; Apex's answer still needed.

## Recommendation (beginner, budget, works around a day job)
**TradeSyncer Basic, start with the 7-day trial.**
- It is the one Lucid support named in writing as OK.
- Cloud, so it runs while Tim is at work and his phone is off the floor.
- Copies trades placed by hand in TradingView when the selected account is the leader (Tradovate leader), which matches how Tim trades.
- Basic = 2 connections (a "connection" is one login, e.g. one for Lucid, one for Apex), up to 10 accounts each. That covers the Lucid evals with room to spare (Apex dropped 12/31).
- Cost: $49/month, or $34/month billed yearly ($408/yr). Spending needs Tim's OK; the trial card is charged on day 7 unless cancelled.

Runner-up: **Tradecopia Pro+ Lite** (cloud, per-account loss limits that close out the account and keep the others going until 5 PM CT), from $67.99/mo billed yearly. Its Lucid page does not confirm TradingView manual trades, so test that first.
Skip for Tim: Replikanto (needs NinjaTrader running all day, PC or VPS), Tradovate Group Trade (does not work from TradingView or mobile, no brackets, can't mix firms), WealthCharts (Apex-only platform).

## Step by step: TradeSyncer setup (when Tim says go)
1. **Wait for the market to be open and pick a quiet test day.** Do setup in the evening; test the next session.
2. Go to tradesyncer.com and start the 7-day trial on **Basic** (card required; set a reminder for day 6 to keep or cancel).
3. **Connections > + Connection > Tradovate.** You are sent to Tradovate's login page. Log in with the Lucid Tradovate login (the same one TradingView uses). No API key needed. TradeSyncer says it does not store the password.
4. TradeSyncer lists the Lucid accounts on that login. Pick the **leader**: the account Tim selects in TradingView every day.
5. Set the other Lucid eval as a **follower**. Multiplier **1x**. Set a max contracts cap of 4 (LucidFlex 50K limit).
6. **Risk Management, per account:** set a daily loss limit a little under Lucid's DLL for that account (for example $50-100 inside it), and set a **Lockout** so the account stops copying when it triggers. Remember: hitting TradeSyncer's DLL does not lock the account unless lockout is set.
7. Make sure any reverse / inverse option is **off**. Leave Follower Protection on.
8. In TradingView, open the trading panel and confirm the selected account is the leader account.
9. **Test with 1 contract** on the first live trade: enter, place a plain stop order (not stop-limit) and a limit target, then exit. In TradeSyncer and in each Lucid dashboard, check the follower got the same entry, stop, target and exit, and how many ticks of slippage.
10. Check both accounts are **flat** at the end of each session for the first week. Any mismatch: flatten the follower by hand and re-sync.
11. (Dropped 12/31, Apex not used.) Later, for Apex: buy Apex accounts on **Tradovate** (keeps one connection type), add a second connection with the Apex login, set multipliers and caps to Apex's size limits. Only after Apex answers in writing.

## Sources (checked 12/31/2026)
- Lucid supported platforms (CQG: NinjaTrader, Tradovate, TradingView; Rithmic list): https://support.lucidtrading.com/en/articles/11404614-what-platforms-are-supported
- LucidFlex eval rules ($3,000 target, $2,000 MLL, 4 minis, 40%/50% consistency): https://support.lucidtrading.com/en/articles/12945790-lucidflex-evaluation-account
- LucidFlex customization (DLL soft breach, consistency eval only, settings fixed): https://support.lucidtrading.com/en/articles/16226050-lucidflex-customization
- Lucid hedging ban: https://support.lucidtrading.com/en/articles/11404734-prohibited-hedging
- Lucid copiers allowed, trader responsible: https://support.lucidtrading.com/en/articles/11404728-other-trading-activities and https://lucidtrading.com/general-faq/
- TradeSyncer plans (help center, dated 7/30/2026; the pricing page loads prices by script and could not be read): https://help.tradesyncer.com/en/articles/16102922-which-subscription-plans-are-available and https://tradesyncer.com/pricing
- TradeSyncer Lucid page (trial, cloud, multipliers, under 50 ms claim): https://tradesyncer.com/lucidtrading-trade-copier
- TradeSyncer TradingView support: https://help.tradesyncer.com/en/articles/11107996-is-tradingview-supported
- TradeSyncer risk management and lockouts: https://help.tradesyncer.com/en/articles/12332177-risk-management-and-account-lockouts
- TradeSyncer follower DLL (changelog Aug 2025): https://s2f.featurebase.app/changelog/8242025
- TradeSyncer unsupported order types: https://help.tradesyncer.com/en/articles/10216822-must-read-before-starting-with-tradesyncer
- TradeSyncer Tradovate OAuth connection: https://help.tradesyncer.com/en/articles/11746822-how-to-add-a-tradovate-connection
- TradeSyncer review (latency 20-40 ms claim, no VPS; published by a VPS seller): https://newyorkcityservers.com/blog/tradesyncer-review
- TradeSyncer Trustpilot (mixed reviews): https://www.trustpilot.com/review/tradesyncer.com?page=8
- Tradecopia Lucid copier (prices, cloud vs desktop, per-account limits): https://tradecopia.com/lucid-trade-copier
- CrossTrade Lucid page (prices, trial, Account Manager): https://crosstrade.io/prop-firms/lucid-trading
- Replikanto review (prices as of 11/7/2026, NinjaTrader must run; FlowBots' own site returned an error 12/31): https://www.quantvps.com/blog/replikanto-trade-copier-review
- Tradovate Prop group trading: https://prop.tradovate.com/platform
- Tradovate Group Trade limits (same provider, no TradingView, no mobile, fixed sizes): https://crosstrade.io/blog/tradovate-group-trade-vs-trade-copier
- Apex Tradovate group copier help page (blocked to automated reads): https://apextraderfunding.com/help-center/tradovate/tradovate-group-copier/
- Apex copy trading rules (third-party summary of the help center, 4/15/2026 and 7/31/2026 updates): https://phidiaspropfirm.com/education/apex-copy-trading
- WealthCharts Apex trade copier: https://www.wealthcharts.com/kb/category/brokers-and-trading/apex-trader-funding/Trade-Copier

## Open items
- Apex written answer on copying (no longer needed; Apex dropped 12/31).
- Lucid DLL dollar amount on Tim's two accounts (check each dashboard; not listed on the help page).
- Lucid account caps per person: CrossTrade says 5 funded and 10 evals; not confirmed on Lucid's site.
- Tim's go before any trial (card charged day 7) or purchase.
