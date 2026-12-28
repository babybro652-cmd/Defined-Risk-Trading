# PIT Training Tracker (Nov-Dec 2026)

**Problem:** PIT training was tracked by hand. Hard to see where each trainee stood, who needed
a retest, which sign-offs were missing, or which trainers needed support.

**What I built (Excel Online + Office Scripts + Power Automate):**
- One tracker for every trainee: phases, hours, road tests by machine, pace, sign-offs.
- Corrections Log: each road test scored per machine from the DC road test forms; auto fails
  and 4+ corrections fail automatically.
- Dashboard: active, signed off, open safety and coaching retests, 8+ hours behind, missing info.
- Trainer Analytics: per-trainer 1st and 2nd test pass/fail, pass %, safety and coaching flags,
  corrections by category, top opportunity, pace (rushed / held back).
- Trainer Audit with developmental feedback (strength, opportunity, agreed next action).
- Attendance, incidents, on leave, completed / terminated / job changed views.
- Automation: date stamps and notifications through Power Automate; import from the old version.

**Versions:** v1-v2 (Nov 2026), v3 12/10, v4 12/16, v5 12/18, v6 12/23. Demoed to my mentor
(Jason Rose, cc Mario Easter) on 12/28.

**Skills shown:** Excel tables, formulas (XLOOKUP, SUMPRODUCT, FILTER, LET), data validation,
Office Scripts (TypeScript), Power Automate, dashboard design, training process design.
This was a stretch: my Excel skills were a development area before this project.

**Impact:** to be measured from the December baseline (see `03-results-log.md`).
Admin time saved: before ___ hrs/week, after ___ hrs/week.
