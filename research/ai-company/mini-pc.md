# Home base mini PC (research, 12/9/2026)

Planning only. Nothing bought or signed up for. Goal: one always-on box at home in Roxboro for Claude Code (Remote Control + scheduled jobs), logged-in browsers (bo3.gg, TradingView, FanDuel/Underdog), Playwright/Chrome, ffmpeg (1080x1920, 30 fps), OBS. Local AI is optional.

**Big caveat:** RAM and SSD prices spiked through 2026 (DRAM/NAND shortage). A Ryzen 7 32GB/1TB box that was ~$570 in Feb 2026 now runs ~$900-1,000 on Amazon (Dec 3 price survey). Black Friday deals were the exception. Prices below move weekly; check before buying.

## The pick
**Bosgame P6 Neo: Ryzen 7 6800H, 24GB, 1TB, ~$485-520 (Amazon).**
- 8 cores / 16 threads: handles several Chrome profiles + Playwright + Claude Code at once with room to spare.
- 24GB RAM (above the 16GB floor) and 1TB SSD are enough for agents plus a trade-clip folder.
- Radeon 680M has a hardware video encoder (AMF): ffmpeg and OBS encode 1080x1920 without pegging the CPU.
- Dual LAN, USB4. Windows 11 preinstalled, so TradingView desktop, OBS, and the FanDuel/Underdog location check work like Tim's PC.
- Tradeoff: RAM is soldered (no upgrade path) and Bosgame is a smaller brand. If a ~$550-650 Ryzen 7 32GB deal with SO-DIMM RAM shows up (e.g. Bosgame M4 8745HS, was $569 in Feb), take that instead.

## 3 tiers
| | Budget | Sweet spot (pick) | Power / local AI |
|---|---|---|---|
| Model | Beelink Mini S13 (or EQ14) | Bosgame P6 Neo | GMKtec EVO-X2 |
| Price | $290-349 | ~$485-520 | ~$2,400 |
| CPU | Intel N150, 4 cores | Ryzen 7 6800H, 8C/16T | Ryzen AI Max+ 395, 16C |
| RAM | 16GB, single slot, not worth upgrading | 24GB LPDDR5X, soldered | 64GB unified, soldered |
| Storage | 500GB | 1TB | 2TB |
| Ports | 1-2 GbE, HDMI x2, USB-A | Dual LAN, USB4, HDMI | 2.5GbE, USB4, HDMI/DP |
| Idle power | ~6-8W | ~8-12W | ~12-20W |
| Yearly power* | ~$9-12 | ~$15-20 | ~$30-45 |
| Noise | near silent | quiet idle, audible on renders | loud under AI load |
| Good for | browsers + Claude Code + light ffmpeg | everything on the list | all of that + 30-70B local LLMs |
| Weak spot | 2+ heavy Chrome sessions while OBS records | soldered RAM | price; overkill now |

*Yearly cost at $0.13/kWh, 24/7, using a realistic average (idle most of the day, bursts for renders). 10W 24/7 = 87.6 kWh = $11.40/yr.

Alternates per tier:
- Budget: GMKtec M5S (Ryzen 5 5400U, 16GB, 256GB) hit $299.99 on Black Friday; needs a bigger SSD, so it lands near the N150 price.
- Sweet spot: Refurb M4 Mac mini 16GB/256GB, ~$659 (Amazon Renewed / eBay). ~3W idle (~$5/yr), silent, but 256GB is too small for video and nothing is upgradeable; add a USB SSD.
- Power: Mac mini M5 Pro 24GB/512GB, $1,699 (Apple, Sept 2026). New base Mac mini is M6 16GB/256GB at $899, poor value for this job. Mid step: Minisforum UM880 Plus (8845HS, 32GB/1TB) ~$899.

## OS tradeoffs
| | Windows 11 | macOS | Linux |
|---|---|---|---|
| Claude Code | native (needs Git for Windows) or WSL | native, smooth | native, smoothest |
| Chrome / Playwright | full | full | full |
| OBS + TradingView desktop | full | full | OBS yes, TradingView web only |
| FanDuel / Underdog geolocation | works | works | location plugin likely unsupported (unverified) |
| Always-on stability | needs Update tamed | very good | very good |
| Verdict | **Use this.** Matches Tim's PC, sportsbooks work | good if Mac | cheapest, but sportsbooks are a problem |

## Must-haves (any box)
- 16GB RAM minimum (24-32GB preferred), 500GB+ NVMe (1TB if storing video).
- Wired ethernet to the router (no Wi-Fi for a server).
- BIOS setting "Restore on AC power loss = Power On" (Mac: "Start up automatically after a power failure"). Confirm it exists before the return window closes.
- Hardware video encode (Intel QSV, AMD AMF, Apple VideoToolbox) for ffmpeg/OBS.
- Real Windows license preinstalled (avoid grey-market keys).
- Return window of 30+ days; buy from Amazon or the brand's US store.

## UPS
APC Back-UPS 600VA (BE600M1) or CyberPower CP685AVRG, ~$70-90 (price not verified today). Mini PC + router + modem pull ~30-40W, so either gives 20-40 min. Plug the router and modem in too, or the box stays up with no internet.

## Setup notes
1. Windows: local or Microsoft account with auto-login (netplwiz, or Sysinternals Autologon).
2. Power plan: sleep Never, hibernate off, display off after 10 min is fine. Disable USB selective suspend.
3. Windows Update: set active hours, defer feature updates, so it does not reboot mid-job. Auto-login brings it back after a reboot.
4. Claude Code + Remote Control: install, sign in, start `claude remote-control` on the working folder from Task Scheduler "at log on", so Jarvis can attach after every reboot.
5. Chrome: one profile per purpose (TradingView, sportsbooks, bo3.gg), stay logged in. Playwright uses a persistent profile copy.
6. Remote access: Tailscale (free) for Tim's phone/PC; Chrome Remote Desktop or RustDesk for the screen. No router ports opened.
7. BIOS: AC power-on, then test: pull the plug, plug back in, confirm it boots, logs in, and Remote Control reconnects.

## Home file server
Goal: Tim sends trade videos from his phone (or PC) from anywhere; Jarvis/agents pick them up and edit.

**Same box or separate NAS?** Use the same mini PC.
| Option | Added cost | Notes |
|---|---|---|
| Mini PC internal 1TB | $0 | Enough for months of 1080p clips if old raw files get pruned |
| + 2TB USB/NVMe SSD | ~$150-220 (NAND prices up; unverified) | Second M.2 slot or USB 10Gbps enclosure |
| Separate NAS (UGREEN DXP2800 / Synology DS225+) | $340-400 diskless + drives ($150+) | Overkill now; adds a second always-on device. Revisit if video library passes ~2TB |

**Phone uploads (Android):**
- Syncthing-Fork (Play Store / F-Droid): auto-syncs the screen-recording / camera folder to `D:\TradeInbox` on the box over Tailscale. Free, no cloud. Caveats: official Syncthing Android app was discontinued; the fork's v2 has battery-drain reports. Set it to sync on Wi-Fi + charging, or on demand.
- Backup option: Google Drive app upload to a "Trade Inbox" folder; the box pulls it with rclone. Works today with no new software on the phone.
- Nextcloud / Immich: heavier (server + database). Not needed for a drop folder.

**Remote access without opening ports:**
- Tailscale free Personal plan: up to 6 users, unlimited devices, non-commercial use only. Tim's phone, PC, and the box join one private network. Business use may need a paid plan; check terms.
- Cloudflare Tunnel + Access: free, needs a domain (~$10/yr). Gives a private HTTPS address protected by login or a service token.

**How cloud agent sessions get files:**
1. Best: agents run ON the box (Remote Control). Files are local; no transfer needed.
2. Cloud sessions: the box mirrors `TradeInbox` and finished edits to Google Drive with rclone on a schedule; cloud agents read Drive via the connector. Finished clips go to Blotato from the box directly.
3. Optional: Cloudflare Tunnel endpoint with a service token, added to the cloud environment's allowed hosts. Only if Drive becomes a bottleneck.

**Backup:** Google Drive stays the offsite copy (rclone sync nightly, raw clips + finished edits). Local SSD is the working copy, not the only copy.

**Recommended setup (6 steps):**
1. Mini PC with 1TB (add 2TB SSD later when full).
2. Install Tailscale on box, Tim's phone, Tim's PC.
3. Create `D:\TradeInbox` (raw) and `D:\TradeOut` (finished).
4. Syncthing on box + Syncthing-Fork on phone, phone's recording folder to `TradeInbox` (Drive upload as fallback).
5. rclone scheduled task: mirror `TradeInbox` and `TradeOut` to Google Drive nightly (offsite backup + cloud agent access).
6. Agent routine on the box watches `TradeInbox`, cuts 1080x1920 clips with ffmpeg into `TradeOut`, asks Tim before any real-trade post.

**Added cost for file server:** $0 to start (Tailscale, Syncthing, rclone free; Drive space Tim has). ~$150-220 later for a 2TB SSD. Optional ~$10/yr domain for Cloudflare Tunnel.

## Total to start
Pick ($485-520) + UPS (~$80) = **~$565-600.** Budget path: N150 box ($290-349) + UPS = ~$370-430.

## Could not verify
- Today's exact prices for every model (Amazon prices shift daily; P6 Neo $484.49 seen 11/25, list $519.99).
- Bosgame P6 Neo idle watts and second M.2 slot; N150 and EVO-X2 idle figures are typical review ranges, not measured for these exact units.
- Whether the P6 Neo BIOS has AC power-on (most do; test on arrival).
- FanDuel/Underdog location plugin on Linux.
- UPS and 2TB SSD prices today.
- Tailscale "non-commercial" fit for Tim's business use.

Sources: computingforgeeks.com mini PC price survey (Dec 3, 2026), virtualizationhowto.com Black Friday 2026, starryhope.com, techradar.com, macrumors/refurb.me, Apple newsroom (Aug 2026), Tom's Hardware Mac mini 2026 review, tailscale.com pricing, F-Droid Syncthing-Fork, bitdoze.com NAS comparison.
