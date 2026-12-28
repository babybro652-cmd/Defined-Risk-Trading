# PIT Tracker v6: impact, measurables, monthly report (12/28/2026)

The point: show your supervisor and manager that the tracker makes training **faster, safer and
audit-ready**, and that you built it. Every number below comes from the tracker itself, so it
stays inside company systems (no copies of trainee data leave ADUSA).

## 1. The one-line story
"I built a PIT training tracker that shows where every trainee stands, flags safety retests and
missing sign-offs automatically, and cut the manual admin from about X hours a week to Y."
(Fill X and Y from section 4, item 9.)

## 2. How it helps the company (the 4 things managers care about)
1. **Safety:** auto-fail retests and missing equipment sign-offs are visible the same day, so
   nobody runs a machine they are not cleared on.
2. **Productivity:** new hires get signed off sooner, so they help the team sooner.
3. **Compliance and audit:** every trainee has a dated, complete record of their training and
   road tests. OSHA 1910.178(l) requires training, an evaluation and a certification record for
   every PIT operator, so complete records matter.
4. **Labor and turnover:** you can see who is falling behind or falling out during training,
   and which trainers get the best results.

## 3. The measurables (10 KPIs)
| # | KPI | How to calculate it from the tracker | Good direction | Why the manager cares |
|---|---|---|---|---|
| 1 | Avg days to sign-off | Avg (STATUS DATE minus hire/start date) for people COMPLETED this month | Down | Faster to productive |
| 2 | Avg PIT hours to sign-off | Avg PIT HOURS, COMPLETED this month | Steady/down | Training cost per person |
| 3 | First road test pass rate | Passes on RT1 / all RT1 taken this month | Up | Training quality |
| 4 | Safety auto-fail rate | Auto Fails / all road tests this month | Down | Safety |
| 5 | Avg corrections per road test | (RT1 + RT2 CORRECTIONS) / road tests | Down | Skill level at test |
| 6 | Days from fail to retest | Avg (RT2 DATE minus RT1 DATE) for retests this month | Down | No one sits uncleared |
| 7 | Open retests at month end | Dashboard "Open Safety/Coaching Retests" | Down | Backlog |
| 8 | % active trainees 8+ hours behind | Behind 8+ / Total Active | Down | On-time training |
| 9 | Admin hours saved per week | Time the old way vs now (stamps, reports, follow-ups) | Up | Your time back to the floor |
| 10 | Record completeness | Rows with no blanks in required fields and no "CHECK" sign-off / all rows | 100% | Audit-ready |

Extras if asked: training fallout (terminated or job changed while in training / started that
month), crosstrain sign-offs, and pass-rate spread between trainers (smaller spread = more
consistent training; talk about it as coaching, not blame).

## 4. Getting your baseline (do this first, once)
- KPIs 1-8 and 10: run the numbers for the earliest full month in the tracker, or the first
  month after v6 went live. That is month 0.
- KPI 9 (time saved): write down how long these took before the tracker: daily status update,
  finding who needs a retest, building the summary for the manager, chasing missing sign-offs.
  Then time the same tasks for one week now. Before minus after = hours saved per week.
  Times 50 weeks = hours per year. That number goes on your resume.

## 5. How to track it every month (inside the workbook)
1. **KPI HISTORY tab** with one table, one row per month: Month, then KPIs 1-10, plus a notes
   column ("what changed this month").
2. **Monthly snapshot:** on the 1st at 9 AM a Power Automate flow runs an Office Script that
   counts last month's numbers and adds one row to KPI HISTORY. Nothing is deleted.
3. **Email to your supervisor** from the same flow: the month's 10 numbers, up/down vs last
   month, and 3 lines (win, watch item, next step). No trainee names.
4. A small line chart on the KPI HISTORY tab for KPIs 1, 3, 4 and 8.

Jarvis can write the Office Script and the flow steps (skill: excel-office-scripts) once you
confirm the column names for hire/start date and the RT dates in v6.

## 6. Monthly report template (paste into the email or a 1-page doc)
```
PIT Training Report: <Month YYYY>
Signed off: <n>   Active: <n>   Started: <n>

KPI                           This month   Last month   Change
Avg days to sign-off          <>           <>           <>
First road test pass rate     <>%          <>%          <>
Safety auto-fail rate         <>%          <>%          <>
Days from fail to retest      <>           <>           <>
Open retests (month end)      <>           <>           <>
% 8+ hours behind             <>%          <>%          <>
Record completeness           <>%          <>%          <>
Admin hours saved / week      <>           <>           <>

Win: <one sentence>
Watch: <one sentence>
Next month I will: <one action>
```

## 7. Your portfolio (what you keep for promotions)
Keep this in your own notes. Results and skills only; no trainee names, badges or raw data.
- **What you built:** v1 to v6 in about a month, Excel tables, dashboard, trainer analytics,
  Office Scripts, Power Automate stamps and notifications, import from the old version.
- **Results:** the before/after numbers from the monthly reports (example: "first test pass
  rate up from X% to Y% over 3 months", "retest wait down from X to Y days", "N hours of admin
  saved per week").
- **Adoption:** who uses it (trainers, supervisors, manager), how many trainees it tracks.
- **STAR stories:** add 2 to `star-practice-log.md`: building the tracker (problem, what you
  did, result) and one time it caught something (a missed sign-off or a safety retest).
- **Ask for feedback:** after each monthly report, ask your supervisor "is this useful, what
  would you add?" Their answers show leadership and give you the next version.

## 8. Talking to your supervisor/manager (first month)
- "I want to report the training numbers monthly so we can see if we are improving. Here are
  the 10 I picked. Which 3 matter most to you?"
- Let them pick the top 3, report those first every month, and keep the rest below.
