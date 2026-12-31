# January 2027 goals (from Jason Rose, 12/28/2026). Review by Tue 1/26/2027.

| # | Goal | Status | Next step |
|---|---|---|---|
| 1 | Baseline from December completed data (trainer performance) | Not started | Pull December numbers with Mario |
| 2 | First-attempt pass rate, overall and by trainer | Tracked by trainer | Add overall %, per trainee |
| 3 | Top 3 recurring deficiencies + a coaching action for each | Data exists | Rank issues, write actions |
| 4 | 100% documentation (road tests, safety flags, corrections, duration exceptions) | Flags exist | Define "complete", get to 100% |
| 5 | One development opportunity per trainer | Top opportunity + audit form exist | Set and record one per trainer |
| 6 | Monthly review: January vs December | Not started | Compare at end of January |
| 7 | Set improvement targets with Mario after the baseline | Not started | Meet Mario after goal 1 |
| 8 | Collaborate with Mario, Jamal and the POLs; explore wider training department use | Not started | Share the tracker, collect feedback |

## Tim notes 12/30 (brainstorm; not met with Mario yet)
1. Analytics filter by month AND by year, or a monthly/yearly reset that keeps every month's and year's history.
2. Track paperwork errors and computer errors per trainer. Keep these OUT of the certification message.
3. Terminology change: "signoff" becomes "certified / certify / certification" everywhere (sheets, scripts, messages, Power Automate).
Still open: first-attempt pass rate per trainee vs per machine, targets (both wait on Mario).

## Tim notes 12/30, round 2 (brainstorm)
### Paperwork errors (trainer error)
Checklist; any item missing = 1 trainer error (trainer did not check paperwork before turning it in):
- Trainee Name
- Trainee Signature
- Date
- Paper test
- Trainer Name
- Trainer Signature
Log which items were missing, per trainer.
### Computer certification errors
- Only Mario can check these, so Tim logs them when Mario reports.
- Log: trainee's computer certification date, error logged date. Days between = how long the trainer took to complete the computer certification.
- More than 2 days = unacceptable (flag).
### Certification message
- Use "PIT CERTIFIED" or "PIT CERTIFICATION COMPLETE" wording. Error tracking never appears in it.
### Confirmed by Tim 12/30
- Each missing paperwork item = 1 trainer error (a packet missing 3 items = 3 errors).
- Days taken = trainee's computer certification date to the date Tim logs Mario's error. Over 2 days = red flag.
- Computer Errors tab also logs the date the TRAINER SAYS they completed the computer certification (trainer-reported date). Which gap the 2-day rule uses: asked Tim 12/30.
### Computer certification rule (Tim 12/30, replaces the "over 2 days" wording)
- Trainer must complete the computer certification the SAME day the trainee is certified, or the NEXT day at the latest. Any later = violation, noted per trainer.
- Mario does the final check and sees the trainee's completion date. A trainee on Mario's list = trainee did their part, trainer did not.
- Log per case: trainer, trainee, trainee certified date, trainee computer completion date (from Mario), date Mario flagged it, date trainer says they did it.
- Days late = trainer-reported date (or Mario's flag date if still open) minus trainee certified date. 0-1 = OK, 2+ = violation (red).
### Hours vs schedule (Tim 12/31, brainstorm, still tabled)
- Tracker must accurately count hours and MISSED hours based on the schedule.
- Open questions for Tim: whose hours (trainee training hours, trainer hours, or both); where the schedule comes from (typed in, imported, fixed shifts); what counts as missed (absent day, late/early out, partial); does a trainee need a set number of hours before certification; roll up by month/year like the other analytics.
- Tim answers 12/31: (1) trainees only; (2) add a Training Schedule column = the planned schedule; (3) missed = all of it (absent days, late, early out, partial); (4) training hours: minimum 8, ideal 40, max 60 per trainee; (5) month/year rollup question unclear to Tim, re-asked in plain words.
- Q5 answered 12/31: YES, monthly totals (e.g. December: hours scheduled, hours missed), plus per-trainee totals.
