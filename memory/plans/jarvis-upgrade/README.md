# Jarvis upgrade plan (SAVED, NOT BUILT)

Status: on hold. Tim, 12/2/2026: "Dont start building yet. Just commit this to memory for now."
Do not activate any of this until Tim says to build.

## New name: Atlas (Tim, 12/10)
"Atlas. Cuz you are my main assistant and friend." Rename Jarvis to Atlas as part of the upgrade.

## What Tim wants (his words, 12/2)
- "look into upgrading you and get you more help and [create] an executive assistant agent"
- "we need something to help growth these businesses... orders is stale so we need something that can go out and research, find whats working and tweak it for our business and do the content"
- "I need you, and the other agents to be able to learn and committ to memory so that way we dont have to research the same thing over and over"
- "I need my executive assistant to be able to run my businesses without me, including answering messages, commenting on posts, replying to post, etc. Unless its something outside the faqs for the businesses or involves a high ticket order"
- High-ticket threshold: "We will start with 250" ($250)

## The plan (agreed in chat)
1. **Memory system** (all agents + Jarvis): read memory/ first, check research/ before searching, save dated lessons after. Research files carry a "recheck by" date. Rules in memory/README.md.
2. **EA agent** (draft: ea-agent-draft.md):
   - Answers DMs, comments, post replies and customer emails from approved FAQs only.
   - Escalates: non-FAQ, orders over $250, refunds, complaints, money/legal/collabs, all DRT trade content, PL financial advice.
   - Learns by adding Tim's escalation answers to the FAQs. Daily reply log. "Pause replies" kill switch.
   - One waiting-on-Tim list (draft list: waiting-on-tim-draft.md).
   - Evening digest (proposed daily 8:47 PM).
   - Follow-ups, Sunday review.
3. **Growth agent** (draft: growth-agent-draft.md):
   - Weekly loop: research what sells, break it down, adapt (never copy), make, test 2-3 versions, measure SALES, keep or cut.
   - Starts with Propa Pit + DRT (proposed Sun 2:17 PM).
4. **Cost and usage:** cheaper models for routine jobs, the top model for picks and content.
5. **Home mini PC + file server** (Tim added 12/9; research: research/ai-company/mini-pc.md):
   - One device, always on at home: runs Jarvis/agents with logged-in browsers (sites the cloud can't reach), edits trade videos, and is Tim's file server.
   - Pick: Bosgame P6 Neo (Ryzen 7 6800H, 24GB, 1TB, Windows 11), about $485-520; about $565-600 with a UPS. Add a 2TB SSD later ($150-220).
   - Phone videos auto-sync to it (Syncthing). Reach it from anywhere, phone and PC, with Tailscale (no router ports). Nightly copy to Google Drive for cloud agents + offsite backup.
   - Install the /learn skill on it (video/podcast to skill; review: research/ai-company/learn-skill.md).
   - Before buying: recheck price, confirm auto power-on after outage, Tailscale plan (free tier is personal use).
6. **Later:** WhatsApp/Telegram access to Jarvis.

## Needed before building
- Blotato reactivated (comments, DMs and posting run through it).
- Business FAQ drafts written, then Tim approves and fills in the blanks (shipping, refunds, prices, service area).
- Claude plan upgrade decision (usage limits).
- Mini PC bought and set up (6 steps in mini-pc.md).
- Tim's go.

## When Tim says build
- Rename Jarvis to Atlas everywhere: CLAUDE.md, agent files, routine prompts that say "As Jarvis" (update_trigger), session title.
- Move the drafts to .claude/agents/ea.md and growth.md.
- Add the EA authority + $250 rule to CLAUDE.md.
- Add the memory rule to every agent.
- Draft faqs/.
- Re-enable the disabled routines: trig_015rmowufW7hLEnifqAYAUXE (EA digest), trig_019ETnAzyiGT83miuke61pkX (growth loop).

## Added 12/31/26: Jarvis dashboard idea (parked with the upgrade, Tim: "we will wait")
- Inspiration: morgan_kouts IG reel "I wake my AI up like Tony Stark" (voice wake-up, spoken briefing, big screen with revenue chart, IG views, news).
- Sections sketched 12/31: greeting line; trading (eval balance, % to target, room before consistency target rises, cushion over loss line); money (paycheck vs bills due, next bills); bets (yesterday's net, Underdog streak, tonight's plan); content (today's posts, last post views); top 3 to-dos; next calendar item. Optional "Play briefing" audio.
- Tim did NOT like the plain text-box look of the first sketch. Style still to pick: (1) Tony Stark dark/glowing, (2) clean phone cards, (3) TradingView dark, or a screenshot he likes.
- Note: CLAUDE.md says no dashboard (removed 9/30); building this needs Tim's go and a CLAUDE.md update.

## Connectors and apps research (1/1/27)
- Brain (learning + memory, lead section), connectors, apps, mini PC software, starter stack ($29/mo) and Tim's decisions: `research/ai-company/connectors-apps-2027-01.md`
- Questions for Tim: memory/plans/jarvis-upgrade/questions-for-tim.md (1/1/27, 41 questions). Tim 1/1: still do not build.

## Learning loop example (Tim 1/1/27: "This is part of that learning that I want in the upgrade")
The 1/1 NBA work is the pattern the Atlas brain should run for every business:
1. Notice a miss (SA tip team won, missed first shot, lost first basket; all Spurs bets lost).
2. Test the idea on real history before changing anything (fb-miss-pool-test, fb-tipteam-bump-test): fades and cross-team pairs were worse; tip-team bump under 1 SE. Verdict: no change.
3. Save the lesson with numbers (memory/bets.md) so nobody re-tests it from scratch.
4. Start a live log (analysis/nba/data/tipteam_live_log.csv, set_track.csv) and set a "recheck by" date (~June 2027, 300 games).
5. Retest on the live data, then keep, change or drop the rule with Tim's OK.
Same loop for DRT posts (views/follows), Propa Pit (sales), trades (rules vs results). Build this as the brain's standard "lesson" format.
