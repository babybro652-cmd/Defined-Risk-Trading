> Status: PLANNED, not active yet (Tim 12/2: don't build yet). See memory/plans/jarvis-upgrade/README.md.

# Shared memory (all agents read this first)

Every agent starts each chat with no memory. This folder is the memory.

## Rules (every agent, every task)
1. **Check first.** Before researching anything, read `memory/index.md`, your own
   `memory/<agent>.md`, and any matching `research/<topic>.md`. If the answer is there
   and its "recheck by" date hasn't passed, use it. Don't search again.
2. **Save what you learn.** End every task by adding short, dated notes:
   - lessons, wins, flops, Tim's preferences → `memory/<agent>.md`
   - research findings → `research/<topic>.md` (template below)
   - one line per new file or major fact → `memory/index.md`
3. **Keep it lean.** Bullets, not essays. Max ~150 lines per memory file; prune
   stale or replaced notes when you add new ones.
4. **Tim's words win.** If a note conflicts with CLAUDE.md or a newer instruction
   from Tim, follow Tim and fix the note.
5. Commit memory changes with the rest of your work.

## Research file template
```
# <Topic>
Researched: YYYY-MM-DD · Recheck by: YYYY-MM-DD · By: <agent>
## Bottom line
- one to three bullets
## Details
- ...
## Sources
- ...
```
Recheck guide: prices/offers/trends 30 days; tools/platform rules 90 days;
evergreen facts 1 year.
