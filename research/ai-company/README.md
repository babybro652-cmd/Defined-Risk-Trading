# AI company: "53 AI agents run your company" (investigation, 12/6/2026)

Source: ReStructure AI Europe FB reel, 51.2K views, 2 days old (screenshots/01-12). Status: RESEARCH ONLY. Overlaps the saved Jarvis upgrade plan (memory/plans/jarvis-upgrade/), which Tim put on hold 12/2. Nothing here gets built until Tim says go.

## What the video shows
- **The Brain (AI CEO):** Claude Code. Every Monday 7:00 it runs `ceo plan --week N`, sets 4 weekly goals (e.g. 84 posts/wk, reply < 5 min, 0 open tickets, 98% paid on time) and hands ~17 tasks to 4 executives. Handoffs, "decides next".
- **4 executives x 12 agents = 48 (+ CEO and helpers = 53):**
  - **AI CMO** (content + ads): content manager, trend researcher, writer, video maker, voiceover, publisher (one post, every channel), growth manager, ad writer, ad creative, media buyer, budget guard, lead capture.
  - **AI CRO** (sales): speed responder (every lead gets a lane: P0 reply, P1 book/follow up, P2 upsell/win back), call booker, voice agent, follow-up, proposal writer, onboarding, check-ins, upsell spotter, review requester, win-back.
  - **AI COO** (delivery + support): ops manager, job starter, project tracker, vendor coordinator, QC, SOP writer, support manager, chat agent, phone support, ticket router, help center, escalation.
  - **AI CFO** (money): billing, invoicer, reminders, payment matcher, refund desk, subscriptions, finance manager, bookkeeper, expense watcher, cash forecaster, tax prep, morning reporter.
- **Shared data:** 12 signal tools (Meta ads, analytics, IG, Gmail, HubSpot, Calendly, Zendesk, Intercom, Stripe, QuickBooks, Asana, Drive) feed customers.db; every agent reads a "system of record" plus a 24-file knowledge base (/company /brand /offer /sales /operations /finance /compliance /reporting), indexed nightly.
- **Human in the loop:** every action logged; a daily 8:00 "morning page" (leads, calls booked, jobs done, invoices paid, waiting on you); "what interrupts the loop" = ad spend over cap, hot lead replies, invoice 30 days late, refund over limit, angry customer.
- 2nd video (screenshot 11-12): same idea for ads only: ad spy (competitor ads, days running), winner analyst, 48-hour tester, budget mover (EUR50/day, 33% on the winner), approval desk.

## Honest take
- The diagram is real architecture, but "53 agents" is mostly marketing. Most "agents" are one prompt + one tool call. In practice it is ~5 agents with checklists. The CTA ("free AI marketing PDF") is the actual product.
- It assumes a business with traffic and a stack (HubSpot, Stripe, Zendesk, QuickBooks). Tim's businesses are pre-traction (DRT ~123 TikTok followers, PL/Propa Pit low or no orders). Agents amplify existing demand; they don't create it. Running 48 agents on 0 leads wastes usage.

## How it maps to what we already have
| Video | Ours today | Gap |
|---|---|---|
| AI CEO (Brain) | Jarvis + "Plan the week" Sun 6:48 PM routine | No weekly goals/numbers scored per business |
| AI CMO | drt agent + daily content routine, Blotato (5 slots), Canva, analytics + followers.csv | No trend research loop, no ads, other businesses not posting |
| AI CRO | Nothing live (EA agent drafted, on hold) | DM/comment replies, lead lanes, follow-ups |
| AI COO | personal agent (Gmail, calendar), Jotform | No support inbox/tickets, no SOPs per business |
| AI CFO | wealth agent, net worth check-in, bill reminders | No Stripe/QuickBooks; business money not tracked |
| Knowledge base | memory/, research/, agent .md files | No per-business /offer /brand /faq files |
| Morning page | Weekday morning brief (personal) | Not business numbers |
| Interrupt rules | Tim-approval rules in CLAUDE.md, $250 rule (planned) | Fine as is |

## How we could achieve it (Tim-sized version, phased)
**Phase 0, free, no new tools:** one knowledge folder per business (offer, brand voice, FAQ, prices, shipping/refunds). This is what every agent reads. Tim fills blanks.
**Phase 1, "CEO + scoreboard":** Monday goals per business (3-4 numbers each), handed to the existing agents; Friday score. Business numbers added to the morning brief ("morning page").
**Phase 2, CMO for one business:** the growth agent draft (research what's working, adapt, make, test 2-3 versions, measure sales). Start with the business closest to sales.
**Phase 3, CRO = the EA agent draft:** FAQ replies to DMs/comments via Blotato, escalate non-FAQ and orders over $250.
**Phase 4, only after sales exist:** COO/CFO pieces (support inbox, Stripe/Shopify order + refund watch, payment matching). Ads with a hard daily cap and Tim approval (spends money).

## Limits / costs to decide
- Claude usage limits: dozens of agents per day won't fit the current plan; batch work into a few routines.
- Blotato Starter = 5 accounts; adding PL/Propa Pit back needs a higher plan ($).
- Voice/phone agents, HubSpot, Zendesk, QuickBooks: paid tools we don't need yet.
- Tim's approval rules stay: money, public trade posts, PL posts, emails, deletes.

## Status
Tim 12/6: "Hold off. We still planning." Do not build any of this.

## Decision for Tim (later)
Build this as the upgrade (fold it into the saved Jarvis upgrade plan), starting with Phase 0 + 1? Or keep it as research only for now.

## Tim follow-up (12/6): roles across ALL businesses + more apps
- **Structure:** yes, the 4 roles should be functional and cover every business (DRT, PL, Propa Pit, Legionz, Peace by Page), not one agent per business. Each role reads a per-business knowledge folder (offer, brand voice, FAQ, prices, approval rules). Business agents become those knowledge folders (or thin "business briefs" the roles load). Jarvis = CEO. Wealth and bets stay personal, outside the company.
- **Blotato, what we use vs. what it has:** we use scheduling, posting, analytics, comment listing. Not used yet: AI design/video templates (create_design, list_design_templates: faceless videos, slideshows, carousels), create_source (turn a URL, YouTube or article into content), DM automations (SKOOL ones built but inactive), comment replies/DMs (EA job). Plan limit: Starter = 5 accounts.
- **Higgsfield:** AI video generation (text/image to video, effects, avatars). No Claude connector in the registry (checked 12/6). Options: its API via an API key (network secret) and a small script, or keep using the existing "generate" skill (kie.ai, cheapest-model routing, spend cap ledger) which already does AI video. Paid per generation either way: needs Tim's approval and a monthly cap.
- **"Strike":** assumed Stripe (payments). Stripe connector exists in the registry (read balances, payments, refunds; write needs care). Useful for the CFO role once there are sales. Confirm with Tim.
- **Others in the registry worth it later:** QuickBooks (books), Shopify (already connected; Propa Pit orders), Jotform (connected; forms/leads).

## Requirement (Tim 12/6): agents learn, adjust, pivot (esp. content + social growth)
Planning notes, not built:
- **Measure every post:** views, watch time/retention, saves, shares, follows gained, profile visits, link clicks; pulled 24h and 7d after posting (Blotato analytics; followers.csv weekly).
- **Tag every post** with hook type, format (footage, card, voiceover, carousel), topic, length, post time, platform, CTA. That makes patterns findable.
- **Weekly review (CMO):** rank last week's posts, find what beat the account average and what flopped, write 3 lessons to memory/<business>.md with evidence (numbers).
- **Adjust rules:** do more of what beat average 2+ weeks in a row; drop a format/hook after it trails average 2-3 weeks; always keep ~20% of slots for tests (new hooks, formats, trends from research).
- **Pivot trigger:** if an account's follows/views are flat or down 3-4 weeks, stop and propose a new direction (niche angle, format, platform focus) to Tim with the data, instead of repeating.
- **Learn from outside too:** trend/competitor research per niche, adapted (never copied), logged in research/ with recheck dates so it isn't repeated.
- **Tim's feedback is a lesson:** every "change this" from Tim gets written to memory so it's never repeated (already done for DRT: motto, CTAs, filler words).
- Existing start: memory/drt.md learnings (6:40 PM trade reels with price/time first words do best; FB text-only flops).

## Requirement (Tim 12/6): each business has its own content routine
- No one-size routine. Each business brief defines its own content playbook: starting format, platforms, cadence, voice, what counts as a win (sales, leads, follows).
- Two main shapes:
  - **Long-form first, then repurpose:** one long piece (video, podcast, article, course module) cut into shorts, carousels, quotes, posts per platform (repurpose skill / Blotato create_source).
  - **Short-native:** infographics, short videos, cards, carousels made directly.
- Draft fits to confirm with Tim later (guesses): DRT = trade footage/screen recordings + course modules as long form; PL = long-form money explainers repurposed; Propa Pit = short product/lifestyle videos + graphics; Legionz = before/after short videos and photos; Peace by Page = short calming infographics/quote cards.
- The learn/adjust/pivot loop runs per business, on that business's own playbook and numbers.

## Link Tim sent 12/7 (facebook.com/share/1AAfccK8YS)
Login wall; points to the restructureai.eu FB page (same creator as the 53-agent reel). Web search found nothing on the company. Waiting on Tim's screenshots.

## Full video (Tim sent 12/7, 99 s screen recording; contact sheets in screenshots/video-sheet-*.png)
Same ReStructure AI reel, full length. New details beyond the screenshots:
- Built **"on Claude Code"** (the Brain / AI CEO).
- **Morning page, 8:00 in your inbox, one page:** company status (new leads 37, calls booked 12, jobs done 9, invoices paid 8), cash in (EUR 38,400 vs 12,900 out), "needs your yes: 2" with Approve buttons (raise ad cap, refund EUR 640, EUR 4,900 vendor). Owner = "YOU" approving only exceptions.
- **CMO before/after:** posts 0 -> 3 -> 5 -> 77 per week; languages 1 -> 6 (voiceover in EN/FR/DE/IT/ES/NL); one post goes to every channel (IG, TikTok, LinkedIn, YouTube).
- **CRO before/after:** reply time 3 hours -> 2 min; repeat customers 0% -> 13% (upsell spotter + "no lead goes cold" follow-up).
- **COO/CFO before/after:** open tickets 14 -> 6 -> 0; paid on time 71% (ledger, invoicer, payments-safe).
- CTA: "AI agent guide PDF" (the product they sell).

### What it adds to our plan (planning notes, not built)
- The **morning page with Approve buttons** is the piece that fits Tim best: one 8:00 AM summary per business + a short "needs your yes" list (posts about real trades, refunds, spend, orders over $250). Our weekday morning brief could become this.
- **Before/after scoreboard per role** (posts/wk, reply time, repeat %, open tickets) = the weekly numbers each role is judged on (matches the learn/adjust/pivot loop above).
- Multi-language voiceover: low priority for Tim's US audience.
- "77 posts/wk" is unrealistic on Blotato Starter (5 accounts) and our usage limits; quality > volume for Tim's size.

## Blotato update (Tim forwarded 12/8 email, read 12/9)
Relevant to the plan (not built):
- DM automations now have a 24-hour automated follow-up DM (fits the CRO / EA "no lead goes cold").
- New integrations: Google Business Profile (good for Legionz local SEO), Slack, Discord; WhatsApp, Reddit, Telegram coming.
- ContentSkills video editor + cloud rendering in Blotato (faster, parallel, "zero cost", still hacky); 1000+ video effects. Could cover some of the Higgsfield/AI video need.
- FB/IG optional ai_generated label parameter.
- Free daily onboarding call Mon-Thu 7 PM ET.
- New pricing goes live now for monthly non-agency plans: check what it does to the Starter plan (5 accounts) before renewal.

- Mini PC home base + home file server research (12/9): see `mini-pc.md` (pick: Bosgame P6 Neo, ~$485-520).
