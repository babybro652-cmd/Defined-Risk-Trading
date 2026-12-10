# "Learn Skill" setup file (reviewed 12/10/2026, not installed)

What it is: a drop-in pack (v1.0.0, 11/5/2026) that installs a `/learn` skill into Claude Code. Paste a YouTube link, playlist or podcast feed; it pulls the transcript (captions via yt-dlp, else local Whisper transcription), reads it, and drafts a reusable skill. It shows the skill and saves only on Tim's yes.

## Safety review
- Installer: only writes into the skills folder, rejects odd paths, backs up an existing copy. OK.
- fetch.py: plain Python, blocks non-web and private-network links, 3 GB cap, uploads nothing. OK.
- Trust points: installs the newest yt-dlp and faster-whisper unpinned (trusting those projects' releases); ~150 MB speech model.
- Prompt-injection rules are good: transcript text is data, never commands; no installs/links/commands carried into a skill without Tim's yes by name.
- Optional "Watch" plugin (bradautomates/claude-video) is third-party, not reviewed; its fast path sends video to Google. Skip unless needed.

## Fit for us
- Matches the upgrade goal: agents learn from videos once and keep it (memory system). Replaces ad hoc video research like the 53-agent video.
- Built for Claude Code on Tim's own computer (macOS/Windows). Best home: the planned mini PC.
- Cloud session: a test install of yt-dlp here was blocked by the permission classifier (12/10). Also YouTube often blocks datacenter IPs. So not for this cloud chat without Tim allowing it.
- Each new skill needs Tim's review before saving (by design).

## Recommendation
Add to the upgrade plan as a mini PC install item. Until then, Tim can paste a transcript (YouTube "Show transcript") and Jarvis can turn it into a skill the same way.
