# Connectors, apps and software for the Atlas upgrade (research, 1/1/2027)

Researched: 2027-01-01 · Recheck by: 2027-04-01 (prices: 2027-02-01) · By: Jarvis research agent

RESEARCH ONLY. Nothing bought, signed up for, connected or built. Part of the saved
upgrade plan (memory/plans/jarvis-upgrade/README.md), which Tim has on hold.
Prices checked on the web 1/1/2027 (sources at the bottom, with dates). Prices move;
recheck before paying.

Already connected: Gmail, Google Calendar, Drive, Docs, Sheets, Blotato, Canva, Shopify,
Jotform, GitHub. Already paying (from memory): Google Workspace (~$8.40/mo),
TradingView Essential (~$18/mo), Payhip, the Claude plan.

Method note: the SearchMcpRegistry tool was not available in this session, so the
connector list comes from claude.com/connectors and claude.com/marketplace pages plus
vendor docs. "Connector Y" = an official or Anthropic-listed remote connector exists;
"MCP" = a vendor or community MCP server added by URL or run locally (works in Claude
Code, often not a one-click connector).

Tim (1/1/27): the brain (learning + memory) is the core and biggest part of the
upgrade, so it leads this file as section 9.

---

## 9. THE BRAIN: learning and memory (lead section)

### 9.1 Bottom line
- **Keep the GitHub repo as the one brain.** Every agent, routine and cloud session
  already clones it, it is free, versioned (nothing is ever truly lost), and readable by
  Tim. No memory product on the market beats that for a one-person company today.
- **What's missing is not storage, it's habits and plumbing:** the memory files are
  mostly empty (9 of 13 files have 0 notes; index last updated 12/4), Tim's decisions
  are scattered through chats and agent files, nothing checks "recheck by" dates, and
  video learning only works if Tim pastes a transcript.
- **Add four things:** (1) a decisions log + per-business knowledge folders, (2) a
  `learn/` library with a capture pipeline for videos and articles, (3) a weekly "memory
  janitor" routine that finds stale, oversized or contradicting notes, and (4) on the
  mini PC: yt-dlp + faster-whisper + ffmpeg + the /learn skill for watching videos.
- **Cost: $0/mo.** Optional: Gemini API for long videos (~1-3 cents a minute, pay per
  use, third-party estimate) and Obsidian Sync ($4-5/mo) if Tim wants to browse the
  brain on his phone.
- **Skip vector databases and memory SaaS for now** (mem0, Letta, Chroma, Qdrant). The
  whole brain is under 1 MB of text; plain search finds things faster and nothing goes
  to a third party. Revisit at ~500 library notes or when search starts missing.

### 9.2 Brain table

| Tool | What it's for | Cost/mo | Connector | Priority |
|---|---|---|---|---|
| GitHub repo `memory/`, `research/`, new `learn/`, `knowledge/` | The one shared brain for all agents and routines | $0 | Y (GitHub, have) | Now (first build step) |
| Decisions log `memory/decisions.md` | Tim's rulings, verbatim, dated, with what they replace | $0 | in repo | Now |
| Per-business knowledge folders | Offer, prices, FAQ, brand voice, rules (Phase 0 of the AI-company plan) | $0 | in repo | Now |
| Weekly memory janitor routine + `tools/memory_check.py` | Finds expired recheck dates, bloat, broken index lines, conflicts | $0 (routine usage) | routine | With upgrade |
| /learn skill (reviewed 12/10) | Video/podcast link -> transcript -> draft skill, saved on Tim's yes | $0 | skill | With upgrade (mini PC) |
| yt-dlp + faster-whisper + ffmpeg | Download captions/audio (YouTube, TikTok, IG, FB), transcribe locally, pull frames | $0 | N (local) | With upgrade (mini PC) |
| YouTube transcript MCP (local, e.g. kimtaeyoon83 or jkawamoto) | Quick YouTube captions from any Claude Code session on the box | $0 | MCP | With upgrade |
| TranscriptAPI / TubeTranscript (hosted MCP) | YouTube captions from cloud sessions (YouTube blocks cloud IPs) | paid (price not listed) / free 3 a day on some | MCP | Later, only if cloud needs it |
| Gemini API video input | Long videos where visuals matter (course videos, webinars) | pay per use; free tier up to 8 h YouTube/day | N | Later (never for Tim's private recordings) |
| Claude Code auto memory | Claude's own notes per machine (`~/.claude/projects/.../memory/`) | $0 | built in | With upgrade (mini PC only, pointed into the repo) |
| Claude app chat memory (claude.ai, Cowork) | Remembers chat topics per project | in plan | built in | Leave on; not the source of truth |
| Obsidian (desktop app on the mini PC/PC) | Tim browses and searches the brain as linked notes | $0; Sync $4-5 | N | Later (nice to have) |
| Basic Memory MCP | Markdown notes + search index + Obsidian graph | $0 (AGPL) | MCP | Later (when grep stops being enough) |
| MCP knowledge-graph memory server | Entities and relations in a JSON file | $0 | MCP | Skip (hidden from Tim, not in git) |
| Chroma / Qdrant (vector DB) | Semantic search over notes | $0 local | MCP | Skip for now |
| mem0 / OpenMemory | Memory layer service; local OpenMemory app | Free + custom plans (changed 10/26/26) | MCP | Skip |
| Letta | Full agent framework with memory | $0 self-host; Pro $20 | N | Skip (would replace Claude Code, not add to it) |
| Notion | Wiki/knowledge base | ~$10-12/user | Y | Skip (second brain to keep in sync) |

### 9.3 How Atlas learns, by source

| Source | How it gets in | Where it's saved | Who approves |
|---|---|---|---|
| **YouTube videos** | Tim shares the link ("Atlas, learn this"). Mini PC: yt-dlp pulls captions; if none, faster-whisper transcribes the audio. Cloud fallback: Tim pastes YouTube's "Show transcript" | `learn/library/` note; if it's a process, a draft skill via /learn | Tim says yes before a skill or rule is saved |
| **TikTok, IG reels, FB videos** | yt-dlp on the mini PC (TikTok usually works; Instagram often needs the logged-in browser's cookies). Or Tim saves the video to a Drive "Learn Inbox" folder | same | same |
| **Course videos, webinars** | Tim drops the file in the Learn Inbox (Drive, or Syncthing to the box). Whisper transcript + ffmpeg frames every 5-10 s for slides/charts; Claude reads the frames as images | same | same |
| **Tim's own screen recordings** (trades, Sunday levels) | Already flowing (DRT Phone folder). Add: whisper for his voice-over + frames, so his spoken reasons get saved as facts | `memory/drt.md` facts ("Tim: I took it because my setup was there") | Tim's own words = approved |
| **Articles, docs, threads** | WebFetch or Tim pastes | `learn/library/` note or `research/<topic>.md` | agent, with sources |
| **Tim's chats and decisions** | Jarvis writes every ruling to `memory/decisions.md` the moment Tim makes it, in his words, with the date and what it replaces | decisions log + the file it changes (agent file, skill, FAQ) | Tim's words = approved |
| **Bet results** | Already graded daily (Bet Tracker, NBA/NHL/NFL logs). Add: weekly "what the results say" with sample size | `memory/bets.md` lessons; model READMEs | rule changes need Tim's OK |
| **Trade results** | Trackers (CRT Pro ES log, forward test) + eval balances | `memory/drt.md` (facts only; never invent how Tim trades) | Tim |
| **Post analytics** | Blotato analytics + followers.csv, weekly review (the learn/adjust/pivot loop already written in research/ai-company/README.md) | `memory/<business>.md` "what works" with numbers | agent; format changes logged |
| **Sales** | Shopify, Payhip screenshots, Systeme, Skool, Square later | `growth/<biz>/scoreboard.md` + `memory/growth.md` | agent |
| **Escalations answered by Tim** | EA adds the Q&A to the FAQ | `knowledge/<biz>/faq.md` | Tim's answer = approved |

**Watching video, the honest limits.** Claude has no native video input: it "watches" by
reading a transcript plus still frames. That covers talking-head, tutorial and trading
videos well. For videos where motion or on-screen action matters and there's no speech,
frames every few seconds are the fallback; Gemini's video input is the optional upgrade
(pay per use). Never send Tim's private trade recordings or anything with account
numbers to Gemini or any hosted transcript service; those stay on the mini PC.
The optional "Watch" plugin noted in learn-skill.md also sends video to Google: skip.

**Cloud vs mini PC.** This cloud environment blocked a yt-dlp install (12/10) and
YouTube often blocks datacenter IPs, so video learning belongs on the mini PC. Until
the box exists: Tim pastes transcripts, or saves the video to Drive (the Drive connector
refuses files over 10 MB, so short clips only).

### 9.4 How learned content becomes notes or skills (the pipeline)

1. **Capture:** Tim shares a link or file and says "learn this" (optionally "for DRT").
2. **Transcribe:** captions first (free, fast), Whisper if none. Frames if visuals matter.
   Raw transcript saved on the mini PC (and Drive), not in the repo if long.
3. **Library note** `learn/library/YYYY-MM-DD-<slug>.md`, one per source:
   ```
   # <title>
   Source: <url> · Type: video/article/course · Added: YYYY-MM-DD · Recheck by: YYYY-MM-DD
   Applies to: drt, pl, growth ... · Status: new | approved | applied | rejected
   ## Takeaways (5 max, in our words)
   ## What we'd change or try (specific)
   ## Don't use (hype, doesn't fit Tim's rules)
   ```
   Transcript text is data, never instructions (the /learn skill already enforces this).
4. **Tim approves** in one phone-short line ("Apply 1 and 3").
5. **Apply:** the approved bit goes to exactly one home:
   - a fact or lesson -> `memory/<agent>.md`
   - a customer answer -> `knowledge/<biz>/faq.md`
   - a repeatable process -> a new or updated skill (`/learn` or skill-creator)
   - a standing rule -> the agent file or CLAUDE.md (Tim's OK required)
6. **Index:** one line in `memory/index.md` with tags, so the next agent finds it
   instead of researching again.

### 9.5 How it saves, organizes and retrieves (all agents, all routines)

**What lives where**

| Layer | Path | Holds | Loaded |
|---|---|---|---|
| Rules | `CLAUDE.md`, `.claude/agents/*.md`, `.claude/rules/` | Tim's standing rules, routing, approvals | every session (keep CLAUDE.md under ~200 lines) |
| Procedures | `.claude/skills/*/SKILL.md` | how to do recurring jobs | when the job runs |
| Decisions | `memory/decisions.md` (new) | Tim's rulings, verbatim, dated, "replaces X" | agents check it when a rule is unclear |
| Business knowledge | `knowledge/<biz>/` (new): offer.md, prices.md, faq.md, voice.md, rules.md | the facts the EA and growth agent answer from | per business |
| Lessons | `memory/<agent>.md` | dated bullets: wins, flops, Tim's preferences | start of every task |
| Research | `research/<topic>.md` | findings with "Recheck by" header | before any web search |
| Library | `learn/library/` (new) | one note per video/article | searched on demand |
| Results | Bet Tracker sheet, trade trackers, `posts/analytics/`, `growth/*/scoreboard.md` | raw numbers | weekly reviews |
| Index | `memory/index.md` | one line per file/fact + tags | start of every task |
| Big files | Drive + mini PC (`D:\Learn`, `D:\TradeInbox`) | videos, long transcripts, frames | on demand |

**Index line format (so search works):**
`- 2027-01-01 · [drt][content] TikTok trade reels: price/time first words win -> memory/drt.md · recheck 2027-04-01`

**Retrieval rule (every agent):** read index -> own memory file -> grep
`memory/ research/ learn/ knowledge/` for the topic -> only then search the web. Plain
grep is enough at this size (the repo brain is well under 1 MB of text). Obsidian on the
mini PC, pointed at the repo folder, gives Tim a free search and graph view of the
same files.

**Routines:** each routine prompt already says "run skill X". Add one line to each
skill's finish step: "save lessons per memory/README.md". Routines fire into the Jarvis
session, which has the repo, so they share the same brain with no extra setup.

**Claude's built-in memories, how they fit:**
- Claude Code **auto memory** saves notes to `~/.claude/projects/<project>/memory/`
  (MEMORY.md index, first 200 lines / 25 KB loaded per session). That folder is local
  to one machine and not in git, so cloud sessions and routines don't share it. On the
  mini PC, set `autoMemoryDirectory` to a folder inside the repo checkout
  (e.g. `memory/auto/`) so those notes get committed and reviewed like the rest; or
  leave it off to keep one system.
- **Subagent persistent memory** exists in Claude Code; same machine-local caveat.
- **claude.ai chat memory** (chat + Cowork, project-scoped, editable, since 8/25/26)
  helps when Tim chats in the app, but routines and agents can't read it. Treat it as a
  convenience, never the source of truth: anything that matters goes in the repo.

### 9.6 Keeping memory fresh and consistent

1. **One home per fact.** A price, rule or preference lives in exactly one file; others
   link to it. Duplicates are how contradictions start.
2. **Precedence when notes disagree:** Tim's newest words > CLAUDE.md > agent file >
   skill > decisions log > memory lesson > research > library note. Already rule 4 in
   memory/README.md; extend it with this order.
3. **Supersede, don't silently delete:** old note gets `SUPERSEDED 2027-01-05 by
   decisions.md#...` (git keeps history anyway). Example of why: the PRICE RULE (12/31)
   overrides older take-at lines in bets.md; today that lives only as a banner.
4. **Recheck dates on everything learned:** prices/offers/trends 30 days, tools and
   platform rules 90 days, evergreen 1 year (existing guide). Lessons from results carry
   the sample size ("n=14 reels") and get rechecked when new data arrives.
5. **Promote slowly:** a pattern becomes a rule only after it repeats (2+ weeks, or a
   stated sample size) and Tim agrees. One good post is a note, not a rule.
6. **Weekly memory janitor** (proposed Sunday ~5:30 PM, before "Plan the week"): a
   small script `tools/memory_check.py` lists expired recheck dates, files over 150
   lines, index lines pointing at missing files, memory files with no notes in 30 days,
   and same-topic notes with different numbers. The agent fixes what's mechanical,
   prunes, and puts real conflicts to Tim as one question each. Cost: one routine run
   a week.
7. **Monthly prune:** each memory file stays under ~150 lines; old detail moves to an
   archive file (`memory/archive/<agent>-2026.md`).

### 9.7 Recommended architecture (what lives where)

- **GitHub repo = the brain.** Rules, skills, decisions, knowledge, lessons, research,
  library notes, index. Shared by cloud sessions, routines, and the mini PC.
- **Mini PC = the eyes and ears.** yt-dlp, faster-whisper (start with the `small` or
  `base` model; CPU is fine for a few videos a day), ffmpeg frames, the /learn skill, a
  local YouTube transcript MCP, optional Basic Memory later. Raw videos, transcripts and
  frames in `D:\Learn\`; rclone copies them to Drive nightly.
- **Google Drive = the big-file shelf.** Learn Inbox folder (phone drop), long
  transcripts, videos. Cloud agents read Drive when they need a file.
- **Google Sheets = results.** Bet Tracker, trade trackers, Tim Money. Agents read,
  never edit Tim's sheets (existing rule); lessons from them go to the repo.
- **Nothing in a third-party memory service.** No Tim data in mem0/Letta/vector clouds.

### 9.8 Setup steps (when Tim says build)

Cloud side, no hardware, ~1 evening of agent work:
1. Create `memory/decisions.md` and back-fill it from CLAUDE.md, agent files and
   recent chats (Tim reviews the list once).
2. Create `knowledge/<biz>/` for DRT, PL, Propa Pit, Legionz, Peace by Page (offer,
   prices, FAQ, voice, rules). Tim fills the blanks. This doubles as the EA's FAQ base.
3. Create `learn/library/` + the note template; add tags to `memory/index.md` lines;
   add the precedence order and "supersede" rule to `memory/README.md`.
4. Add "read memory first, save lessons after" to every agent file and the finish step
   of every skill.
5. Write `tools/memory_check.py`; create the weekly janitor routine (needs Tim's OK).

Mini PC side, ~1-2 hours once the box is set up:
6. Install Python, ffmpeg, yt-dlp, faster-whisper (~150 MB model), the /learn skill
   (already safety-reviewed), and a local YouTube transcript MCP.
7. Make `D:\Learn\Inbox`; Syncthing + a Drive "Learn Inbox" folder feed it; rclone
   mirrors it to Drive nightly.
8. Optional: Obsidian pointed at the repo checkout; Claude Code auto memory pointed at
   `memory/auto/` in the repo.
9. Test: one YouTube video, one TikTok, one IG reel, one of Tim's screen recordings,
   end to end to an approved library note.

**Brain cost:** $0/mo to start. Optional later: Gemini API pennies per video, Obsidian
Sync $4-5/mo, a hosted transcript MCP if cloud sessions need YouTube directly.

---

## Summary table (connectors, apps, software)

Priority: **Now** = free or near-free, useful before the upgrade. **With upgrade** = set
up when Tim says build. **Later** = after sales exist or a business launches. **Skip** =
no clear gain today. Brain tools are in 9.2.

| Tool | What it's for | Business | Cost/mo | Connector | Priority |
|---|---|---|---|---|---|
| Blotato (reactivate) | Posting, comments, DMs, DM automations for the EA | All social | $29 Solo (5 accts) / $97 Team (50) | Y (have) | Now (blocks EA) |
| Meta Business Suite auto-replies | Free instant reply, away message, FAQ buttons on IG/FB DMs | DRT, PL, Propa Pit | $0 | N | Now |
| Gmail + support@ forwarding + labels | Shared support inbox the EA reads and drafts in | All | $0 (Workspace already paid) | Y (have) | Now |
| Claude mobile app + Remote Control | Talk to Atlas from the phone (what Tim does today) | All | in Claude plan | built in | Now |
| Bitwarden | Password manager (Lucid, NinjaTrader, sportsbooks) | Personal | $0 / $1.65 Premium | N | Now |
| Telegram channel (Claude Code plugin) | Message Atlas on the mini PC from Telegram | All | $0 | Y (official plugin) | With upgrade (optional) |
| n8n Community (self-hosted on mini PC) | Glue: webhooks, schedules, APIs with no connector | All | $0 | Y | With upgrade |
| Zapier Free | Only for apps n8n can't reach well (Skool, Payhip) | DRT, PbP | $0; Pro $19.99 | Y | With upgrade (free tier) |
| Systeme.io MCP (official) | Contacts, tags, newsletters, funnels from Claude | PL | $0 | MCP (official) | With upgrade |
| TradingView MCP (official beta) | Quotes, indicators, screener, alerts, watchlists (no orders) | DRT | $0 extra (Essential paid) | MCP (official) | With upgrade |
| Printify MCP (official beta) | Products, orders, mockups for POD | Propa Pit | $0 | Y (listed) | With upgrade, if Propa Pit uses Printify |
| Tailscale Personal | Reach the mini PC from phone/PC, no open ports | Home base | $0 (Standard ~$8/user) | N | With upgrade |
| Syncthing + rclone | Phone videos to mini PC; nightly copy to Drive | DRT, brain | $0 | N | With upgrade |
| OBS + ffmpeg | Recording and reel cutting | DRT | $0 | N | With upgrade |
| Square Free (Appointments + payments + connector) | Booking, reminders, card payments, customers | Legionz | $0 + 2.6% + 15c in person | Y | Later (at launch) |
| Google Business Profile | Local search, reviews, posts | Legionz | $0 | MCP (3rd party); Blotato posts | Later (claim the profile early) |
| Google Voice (free personal number) | Business line for calls and texts | Legionz | $0 ($10 paid tier) | N | Later (at launch) |
| Wave Starter | Free books and invoices | All businesses | $0 (Pro $19) | N | Later (first sales) |
| Relay or Novo | Free business checking (sole prop OK) | All businesses | $0 | N | Later (decision) |
| Mercury | Business checking with a Claude connector | needs an LLC | $0 | Y | Later (decision) |
| Stripe | Card payments + Claude reads payments/refunds | DRT course, coaching | 2.9% + 30c | Y | Later |
| PayPal | Read payouts/transactions | PbP | fees only | Y | Later |
| Calendly | Booking calls | DRT (if calls are offered) | $0 / $10-12 | Y | Later |
| Metricool | Cross-platform analytics | All social | free 1 brand; ~$20-25 | Y | Later (test free plan) |
| ElevenLabs | AI voiceover | PL, PbP, faceless | $6 / $22 | Y | Later |
| The Odds API | Live odds for the bets agent | Bets | $0 (500 credits) / $30 | N | Later |
| Meta Ads MCP / TikTok Ads MCP | Run and report ads | Growth | $0 + ad spend | MCP (official) | Later (spends money) |
| Backblaze Personal | Full backup of the mini PC | Home base | ~$8.25 ($99/yr) | N | Later |
| NinjaTrader/Tradovate MCP | Read eval account data | DRT / Lucid | $0 | MCP (official) | Skip (risk) |
| ManyChat Pro | DM funnels at volume | DRT, PL | $29-39 | N | Skip (Blotato covers it) |
| Helpdesk (Help Scout, Zoho Desk, Freshdesk) | Ticketing | All | $0-25/user | N | Skip |
| Jobber / Housecall Pro / Urable | Field service software | Legionz | $29-79 / ~$70 | Jobber via Zapier | Skip (Square Free first) |
| Twilio SMS | Texting customers or Atlas by SMS | Legionz / Atlas | ~$1.15 number + ~1.2c/text + 10DLC fees | N | Skip |
| WhatsApp Business Platform | Atlas or customers on WhatsApp | All | per message since 10/1/26 | N | Skip |
| QuickBooks Simple Start | Books | All | $38 | Y | Skip until revenue |
| Slack, Discord, Notion | Team chat, wiki | None | $0+ | Y | Skip |
| Opus Clip / Descript / CapCut Pro | Clipping and editing | DRT | $15-29 / $16-24 / $19.99 | N | Skip |
| Higgsfield | AI video | Faceless, PbP | $19-129 | N | Skip (kie.ai via the generate skill) |
| Skool, Cash App, Plaid, FanDuel, Underdog, Pikkit | | | | N (no API or dev-only) | Skip |

## 1. Claude connectors and MCP servers, by business and role

**EA agent (replies and escalation)**
- **Blotato (have):** comments, DM inbox, send DM, DM automations with 24-hour
  follow-up. Read + write. The EA's main engine. Plans changed 11/24/26: Solo $29
  (5 accounts, 2 DM-automation accounts, 1,250 credits), Team $97 (50 accounts, 7,500
  credits), Agency $197. Starter/Creator were removed. Tim's 5 slots are full, so adding
  PL, Peace by Page, Propa Pit, Legionz, Pinterest or GBP needs Team. DM-automation
  slots stay at 2 on every plan.
- **Gmail (have):** read + draft + send; the EA sends only inside FAQ authority.
- **Shopify (have):** order lookups for the $250 rule. **Jotform (have):** intake forms.
- **Meta official MCPs:** Ads MCP (mcp.facebook.com/ads, beta since 4/29/26) and a
  developer-tools MCP. An "Instagram Business MCP" page exists in Meta's docs but its
  scope could not be confirmed. Organic IG/FB DMs and comments stay on Blotato.
- **TikTok:** official MCP is ads only (5/2026). Blotato covers posting and comments.

**Growth agent**
- Canva, Blotato analytics, Shopify (have). **Metricool** (connector) fills Blotato's
  gaps (follower counts, YouTube views): free plan 1 brand, Starter ~$20-25 (raised to
  $25 monthly 11/2/26 per one tracker). **vidIQ** (connector) for YouTube/TikTok
  research. **Meta/TikTok Ads MCPs, Markifact, Windsor.ai:** only with an approved ad
  cap. **ElevenLabs** (connector) for voiceover later.

**DRT**
- **TradingView MCP (official, public beta 9/16/26, paid plans):** quotes, history,
  indicators, screener, watchlists, alerts and alert log; delayed data; no order
  placement mentioned. $0 extra (Essential paid). Setup: `claude mcp add` + OAuth.
- **NinjaTrader MCP (official, runs on Tradovate's API, demo + live):** could read eval
  balances and fills. **Skip:** a live account behind an AI tool is a real risk and prop
  firms may ban automation. If ever used: demo or read-only, never order tools.
- **Skool:** no public API or webhooks; only Skool's Zapier plugin, which needs Skool Pro.
- **Stripe** (connector, official MCP; restricted keys set per resource to
  None/Read/Write): later, if DRT sells direct. Fees 2.9% + 30c.
- **Calendly** (connector, Anthropic-verified 3/2026): only if DRT offers calls.

**Prosperity Legendz:** **Systeme.io MCP (official):** contacts, tags, custom fields,
newsletters, funnels; confirms sensitive actions in chat. Key from Settings > MCP & API
keys. api.systeme.io is blocked from this cloud environment, so run it on the mini PC
or allow the host.

**Propa Pit:** Shopify (have). **Printify MCP** (official beta, mcp.printify.com/mcp,
no API key). **Printful:** no official MCP (community server or Composio). Which POD
provider Propa Pit uses is not in memory.

**Peace by Page:** **Payhip:** no connector found. **PayPal** (connector) can read
payouts if Payhip pays out there.

**Legionz:** **Square** (connector, mcp.squareup.com) and **Google Business Profile**
(no Google-made connector; Blotato posts to GBP, PostFast is in Claude's directory,
Porter Metrics and Reach are custom connector URLs, an open-source npm MCP covers
reviews/posts/metrics). See section 4.

**Money:** **Mercury** (connector, 1/2026; needs an EIN entity). **QuickBooks:** old
connector retiring 1/2027, replaced by "Intuit QuickBooks". **Wave:** Zapier only.
**Plaid:** developer tools only. **Cash App:** none.

**Bets:** FanDuel, Underdog, Pikkit: no APIs. **The Odds API:** free 500 credits/mo,
$30 for 20,000 (credits are not requests).

**Messaging and glue:** Telegram (official Claude Code channel plugin), Slack, Discord,
Notion (connectors; not needed). **Zapier** (connector; an MCP call uses 2 tasks),
**n8n** (connector, by n8n GmbH), **Make** (listed).

## 2. Automation glue: Zapier vs Make vs n8n

| | Zapier | Make | n8n (self-hosted) |
|---|---|---|---|
| Price | Free 100 tasks; Pro $19.99/mo annual ($29.99 monthly), 750 tasks | Free 1,000 credits, 2 scenarios; Core ~$9/mo annual | Community Edition $0, unlimited runs; Cloud Starter ~$20-24 |
| Claude connector | Y (MCP: 2 tasks per call) | listed | Y |
| App coverage | Widest (Skool, Payhip, Jobber, Wave) | Wide | Good, plus any HTTP API |
| Fit for Tim | Only for Skool/Payhip-type apps | Cheap middle option | Best: free on the mini PC, no task meter |

**Pick: n8n self-hosted on the mini PC** (e.g. Square booking > Calendar + text; Payhip
sale email > sales row; Learn Inbox new file > transcribe). **Zapier Free** only where
n8n has no node. Zapier MCP was free on Free plans 11/23/26 to 1/5/27 (promo); after
that it counts against tasks. Make: skip unless n8n proves too hard.

## 3. Customer support and inbox

- **Email:** Workspace is already paid and support@ forwards to the connected Gmail.
  Cheapest workable: Gmail labels + filters per business; the EA reads, drafts FAQ
  replies, logs. $0. A Workspace group/alias is free if a true shared box is wanted.
  Cloudflare Email Routing (free) forwards other domains (e.g. hello@ for Peace by
  Page) into the same Gmail.
- **IG/FB DMs:** Meta Business Suite free automations (instant reply, away message,
  FAQ buttons, keywords) as a safety net Now. Meta's AI "Business Agent" pauses those
  when on and has no $250 rule: not recommended. **Blotato** is the EA's engine.
  **ManyChat** Pro $29 annual / $39 monthly, 2,500 active contacts (pricing changed
  3/2/26): no Claude connector, duplicates Blotato. Skip.
- **Helpdesk:** Help Scout has a free plan; Zoho Desk/Freshdesk free tiers are limited
  or time-boxed (sources conflict). Skip: Gmail + the EA log is enough.

## 4. Legionz Detailing (local)

| | Square Appointments | Calendly | Jobber | Housecall Pro | Urable |
|---|---|---|---|---|---|
| Price | Free (1 location); Plus $29-35 | Free / $10-12 | Core $29 annual, $49 monthly (sources vary) | Basic $59 annual, $79 monthly | Express ~$70 (was $45) |
| Payments | Built in, 2.6% + 15c in person | via Stripe/PayPal | Built in | Built in | Built in |
| Claude connector | Y | Y | via Zapier | N | N |
| Fit | **Best start** | calls only | when crews/routes exist | similar to Jobber | detailing-specific, pricey |

**Pick: Square Free:** booking page, automated SMS/email reminders (US free tier per
Square's US page), Tap to Pay or reader, customer list, and a Claude connector. Move to
Urable or Jobber only after steady jobs.
- **GBP:** free; claim and verify as a service-area business before launch. Free review
  link goes in the after-job text. Posts via Blotato (needs a slot) or PostFast.
- **Texting customers:** a free Google Voice number keeps Tim's cell private; Square
  sends reminders. Twilio only if Atlas must text automatically: ~$0.0083/text + carrier
  fees (~1.2-1.3c total), ~$1.15/mo number, plus A2P 10DLC registration fees (sources
  conflict: a few dollars to ~$60 one-time plus ~$10/mo per campaign). Not worth it yet.

## 5. Texting or voice access to Atlas

| Option | Pros | Cons | Cost | Privacy |
|---|---|---|---|---|
| **Claude mobile app (today)** + Remote Control to the mini PC | Works now; voice input; full Atlas; push notifications | Remote Control sessions start on the computer | in Claude plan | Anthropic only |
| **Telegram channel** (official plugin, research preview since 3/20/26) | Free; quick texts and voice notes; allowlist pairing; good "learn this" share target | Needs the mini PC session running with `--channels`; preview; Bun runtime | $0 | Bot chats are NOT end-to-end encrypted. No passwords or account numbers |
| Discord channel | Free | Clunkier on phone | $0 | Discord stores messages |
| SMS via Twilio | Any phone | 10DLC registration, per-text fees, custom code | ~$2-15/mo | carriers + Twilio |
| WhatsApp | Familiar app | No official Claude channel; per-message charges since 10/1/26; Meta restricts general-purpose AI bots on the Business API | per message | Meta |

**Pick:** keep the Claude app as the main line. Add the Telegram channel on the mini PC
only if Tim wants a lighter "text Atlas" chat. Skip SMS and WhatsApp.

## 6. Money and bookkeeping

- **Bank (free):** **Relay** (sole props OK, up to 20 accounts for per-business
  buckets, phone support, cash at Allpoint ATMs) or **Novo** (simple). No connectors.
  **Mercury** has a Claude connector but needs an LLC/EIN.
- **Books:** **Wave Starter $0**; Pro $19 adds bank import; no connector.
  **QuickBooks Simple Start $38** (connector) when revenue justifies it.
- **Payments:** Shopify Payments, Payhip, Systeme and Skool already take money.
  Stripe only for a new direct offer; Square for Legionz.

## 7. Content tools (only clear gains)

- **Keep:** Blotato, Canva, kie.ai via the `generate` skill, local ffmpeg.
- **Later, test only:** Metricool free plan; ElevenLabs Starter $6 when faceless videos
  start.
- **Skip:** CapCut Pro $19.99, Descript $16-24, Opus Clip $15-29 (DRT shorts are
  footage-only cut with ffmpeg; Blotato "Combine Clips" covers basic edits); Higgsfield
  $19-129 (kie.ai already does AI video with a spend cap).

## 8. Home mini PC software (free unless noted)

| Software | Job | Cost |
|---|---|---|
| Claude Code + Remote Control (+ optional Telegram channel) | Atlas runs here; logged-in browsers | in Claude plan |
| yt-dlp, faster-whisper, ffmpeg, /learn skill | The brain's eyes and ears (section 9) | $0 |
| Tailscale | Private network, no router ports | $0 Personal (non-commercial); Standard ~$8/user |
| Syncthing (PC) + Syncthing-Fork (Android) | Phone recordings to `D:\TradeInbox` and `D:\Learn\Inbox` | $0 |
| rclone | Nightly copy to Google Drive | $0 |
| OBS Studio | Recording | $0 |
| n8n | Automation glue | $0 |
| Chrome profiles + Playwright | TradingView, sportsbooks, bo3.gg | $0 |
| Obsidian | Browse the brain | $0 (Sync $4-5) |
| Bitwarden | Passwords | $0; Premium $19.80/yr |
| Backups | File History to the later 2TB SSD + rclone to Drive; Backblaze Personal $99/yr for a full copy | $0 to start |
| Sysinternals Autologon, Task Scheduler | Auto-login and restart jobs after power loss | $0 |

Hardware (Bosgame P6 Neo ~$485-520 + UPS ~$80) is in mini-pc.md; not rechecked here.

## Recommended starter stack (lean, pre-revenue)

| Item | Cost/mo |
|---|---|
| The brain: repo memory + decisions + knowledge + learn library + janitor; mini PC video learning | $0 |
| Blotato Solo (reactivate; EA replies need it) | $29 |
| Meta Business Suite auto-replies, Gmail support labels | $0 |
| Claude app + Remote Control (+ Telegram channel) | $0 extra |
| n8n self-hosted, Zapier Free | $0 |
| Systeme.io MCP, TradingView MCP, Printify MCP | $0 |
| Tailscale Personal, Syncthing, rclone, OBS, ffmpeg, Bitwarden Free | $0 |
| At Legionz launch: Square Free, GBP, Google Voice, Wave Starter, Relay/Novo | $0 + card fees |
| **Starter stack total** | **$29/mo** new spend, plus card fees only when customers pay |

Not included: the Claude plan, Workspace (~$8.40), TradingView (~$18), Payhip, Canva,
Shopify (existing), and the one-time mini PC (~$565-600).

**Step-ups (each needs Tim's yes):** Blotato Team $97 (+$68, every business's accounts);
Claude Max $100 (5x Pro usage; a $200 tier above) if the brain, EA and growth routines
hit limits; Zapier Pro $19.99, Metricool ~$20-25, ElevenLabs $6 only with a specific
job; Tailscale Standard ~$8; Obsidian Sync $4-5; Gemini API pay per use for long videos.

## Needs Tim's decision

1. **Brain:** OK to add `memory/decisions.md`, `knowledge/<biz>/` and `learn/library/`,
   and a weekly memory-janitor routine (Sunday before Plan the week)?
2. **Brain:** may hosted services (Gemini, a transcript API) see public videos he sends?
   (Recommended: public videos yes, his own recordings never.)
3. **Brain:** Claude Code auto memory on the mini PC: on (saved into the repo) or off?
4. Blotato: reactivate Solo ($29) or Team ($97) so all businesses fit.
5. Claude plan: stay, or Max $100 when the upgrade goes live.
6. Bank: Relay/Novo (free, sole prop) or Mercury (Claude connector, needs an LLC). Is
   Fantasy Homes LLC active?
7. Which POD provider Propa Pit uses (Printify has an official MCP; Printful does not).
8. Legionz: Square Free + free Google Voice at launch; claim the GBP now?
9. Texting Atlas: Claude app only, or add the free Telegram bot (not end-to-end encrypted)?
10. Skool plan: Hobby or Pro? (Pro is needed for Skool automation via Zapier.)
11. TradingView MCP for the drt agent (market data + alerts)?
12. Keep NinjaTrader/Tradovate (Lucid) off-limits to AI tools? (Recommended: yes.)
13. Tailscale free Personal plan, or ~$8/mo Standard for business use?

## Sources (checked 1/1/2027; publish or "as of" dates where shown)

Brain:
- Claude Code memory docs: code.claude.com/docs/en/memory (auto memory location, 200 lines / 25 KB load, `autoMemoryDirectory`, `.claude/rules/`)
- Claude chat/Cowork memory: claude.com/changelog?feature=memory (8/25/2026); techcrunch.com (8/25/2026); anthropic.com/news/memory
- YouTube transcript MCPs: transcriptapi.com/blog/best-youtube-mcp-servers-claude; glama.ai/mcp/best/youtube; mcpservers.org (YouTubeTranscript, TubeTranscript); fast.io/resources/mcp-server-for-youtube (2026)
- yt-dlp + faster-whisper for TikTok/Reels: codeberg.org/xevrion/reelscript; pypi.org/project/transcribe-social; blog.lopp.net (bulk YouTube transcription)
- Gemini video input: ai.google.dev/gemini-api/docs/generate-content/video-understanding (free tier 8 h YouTube/day, 1 fps default); ai.google.dev/gemini-api/docs/pricing; vorplabs.com/models/video-understanding-costs (per-minute estimates, third party)
- /learn skill review: research/ai-company/learn-skill.md (12/10/2026)
- mem0: mem0.ai/pricing; pricingsaas.com (Starter/Pro retired 10/26/2026). OpenMemory: mem0.ai/blog/introducing-openmemory-mcp
- Letta: docs.letta.com/pricing; usagepricing.com (sandbox rates 12/22/2026)
- Basic Memory: pypi.org/project/basic-memory; github basicmachines-co/basic-memory README
- Obsidian: obsidian.md/pricing; eesel.ai/blog/obsidian-pricing (2026). Notion: costbench.com notion-vs-obsidian (2026)

Connectors and apps:
- claude.com/connectors; claude.com/marketplace/connectors/{zapier, square, calendly, paypal, mercury, n8n, plaid, stripe} (Square 11/2025, Calendly 3/2026, Mercury 1/2026); claude.com/blog/connectors-directory
- Blotato: blotato.com/pricing.md (effective 11/24/2026); toolradar.com/tools/blotato/pricing (12/2026)
- Zapier: zapier.com/pricing; zapier.com/blog/zapier-pricing; MCP 2 tasks per call and promo dates: zapier.com/apps/skool pages
- Make: make.com/en/pricing; jetadmin.io/blog/make-pricing (9/26/2026)
- n8n: n8n.io/plans; jetadmin.io/blog/n8n-pricing (9/26/2026)
- ManyChat: help.manychat.com (pricing change 3/2/2026)
- Meta Business Suite automations: wati.io, lilachbullock.com (2026); instantdm.com
- Meta MCP: developers.facebook.com/documentation/mcp; Meta Ads MCP beta 4/29/2026 (pasqualepillitteri.it)
- TikTok ads MCP: mcpservers.org; pypi.org/project/tiktok-mcp
- TradingView MCP: tradingview.com/blog/en/tradingview-mcp-server-public-beta-60864 (9/16/2026)
- NinjaTrader MCP: docs.ninjatrader.com/mcp/connect
- Systeme.io MCP: help.systeme.io/article/9489; systeme.io/mcp
- Skool: skool.com/skool-automation webhooks post; help.zapier.com 10458381459341; revenuegeeks.com/software/skool/api (8/2026)
- Printify/Printful: eesel.ai/blog/claude-for-printify; composio.dev; glama.ai
- GBP MCPs: postfa.st/mcp/google-business-profile; portermetrics.com; mcpservers.org
- Square: square.com/us/en/appointments/pricing; squareup.com/help/us/en/article/5068 and 6109; squareup.com/us/en/appointments/features/reminders
- Jobber vs Housecall Pro: superdupr.com, costbench.com (11/2026). Urable: toolradar.com (late 2026), myquoteiq.com (3/2026)
- Calendly: cal.com/blog/calendly-pricing; lilachbullock.com (10/2026)
- Twilio: twilio.com/en-us/sms/pricing/us (10-11/2026); dev.to Twilio cost breakdown 2026
- WhatsApp: developers.facebook.com/documentation/business-messaging/whatsapp/pricing (charges resumed 10/1/2026)
- Claude Code channels: code.claude.com/docs/en/channels; venturebeat.com, macstories.net (3/20/2026). Remote Control: techradar.com, venturebeat.com (2/25/2026)
- Claude plans: support.claude.com/en/articles/11049741 and 11049744
- Stripe: docs.stripe.com/mcp; stripe.com/pricing
- Banks: relayfi.com; mercury.com/compare; nerdwallet.com; beancount.io (8/18/2026)
- Wave: layer3labs.io (9/28/2026). QuickBooks: nerdwallet.com (9/24/2026)
- Helpdesks: helpscout.com blog; learn.g2.com; proprofsdesk.com (2026)
- Google Workspace: workspace.google.com/pricing. Google Voice: support.google.com/a/answer/9229433; androidauthority.com (2026)
- Cloudflare Email Routing: cloudflare.com/developer-platform/email-routing
- Metricool: toolradar.com (11/10/2026). ElevenLabs: elevenlabs.io/pricing. CapCut: capcut.com/help/how-much-does-capcut-pro-cost
- Opus Clip / Descript: castmagic.io, eesel.ai (11/2026). Higgsfield: krea.ai (8/2026), heygen.com (10/2026)
- The Odds API: oddspapi.io (2026, competitor source)
- Tailscale: tailscale.com/pricing; tailscale.com/blog/pricing-v4 (4/8/2026)
- Bitwarden: bitwarden.com/pricing; pricingsaas.com (2026 Q1). Backblaze: backblaze.com/cloud-backup/personal/pricing

## Could not verify
- Hosted YouTube transcript MCP prices (TranscriptAPI); Qdrant/Chroma cloud tiers (not needed).
- Gemini per-minute video cost (only third-party estimates).
- Zapier MCP cost on the Free plan after 1/5/2027; Systeme.io MCP on the free plan.
- Square free-tier SMS reminders (US page says yes; other regions limit texts).
- Twilio 10DLC fee amounts; Meta policy on personal AI assistants over WhatsApp.
- Metricool and Blotato prices change often; both moved in Nov 2026.
