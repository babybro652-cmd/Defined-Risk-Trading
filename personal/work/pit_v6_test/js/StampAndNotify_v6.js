"use strict";
function main(workbook) {
    // PIT Tracker StampAndNotify v6 (12/24/2026). Finds every column by its header name. Reads big tables in pieces.
    const OFFSET_HOURS = -5; // Eastern Standard Time. Change to -4 from mid-March to early November.
    const BR = "<br>"; // line break in Teams. If Teams shows "<br>" as text, change to "\n".
    const BEHIND_LIMIT = 8; // hours behind that turn ON SCHEDULE into IN PROGRESS
    const TTT_ROAD_TEST_ROWS = true; // true = also make road test rows for TRAIN THE TRAINER (like CROSSTRAIN)
    const XHIRE = ["CROSSTRAIN", "TRAIN THE TRAINER"]; // keep their real TEAM, use TRAINING FOR
    const now = (Date.now() + OFFSET_HOURS * 3600000) / 86400000 + 25569;
    const today = Math.floor(now);
    const messages = [];
    const ENDED = ["COMPLETED", "TERMINATED", "JOB CHANGED"]; // clock stops, no more road test rows
    const upper = (x) => String(x).trim().toUpperCase();
    // Excel Online refuses one reply over ~5 MB: read table bodies in pieces of at most 500 rows / 10,000 cells
    const readBody = (rg) => {
        const n = rg.getRowCount();
        const nc = rg.getColumnCount();
        const step = Math.max(10, Math.min(500, Math.floor(10000 / Math.max(1, nc))));
        const res = [];
        for (let s = 0; s < n; s += step) {
            rg.getCell(s, 0).getResizedRange(Math.min(step, n - s) - 1, nc - 1).getValues().forEach((x) => res.push(x));
        }
        return res;
    };
    const num = (x) => typeof x === "number" ? x : (parseFloat(String(x)) || 0);
    const fmtDate = (x) => {
        if (typeof x !== "number" || x === 0) {
            return String(x);
        }
        const d = new Date(Math.round((Math.floor(x) - 25569) * 86400000));
        return (d.getUTCMonth() + 1) + "/" + d.getUTCDate() + "/" + d.getUTCFullYear();
    };
    const equipFromPhase = (p) => {
        const map = [["TRIPLE", "TRIPLE JACK"], ["END RIDER", "END RIDER"], ["CENTER RIDER", "CENTER RIDER"],
            ["FORKLIFT", "FORKLIFT (REACH TRUCK)"], ["REACH", "FORKLIFT (REACH TRUCK)"], ["DOCK TRUCK", "DOCK TRUCK"],
            ["CHERRY", "CHERRY PICKER"], ["SIT DOWN", "SIT DOWN LIFT"], ["SELECTION", "END RIDER"]];
        for (const m of map) {
            if (p.indexOf(m[0]) >= 0) {
                return m[1];
            }
        }
        return "";
    };
    // ReqTable equipment header -> CORRECTIONS LOG PIT TYPE (the forklift is the reach truck at this site)
    const PIT_TYPE = new Map([
        ["END RIDER", "End_Rider_Pallet_Jack"], ["CENTER RIDER", "Center_Rider_Pallet_Jack"],
        ["FORKLIFT (REACH TRUCK)", "Forklift_Reach_Truck"], ["DOCK TRUCK", "Dock_Truck"], ["CHERRY PICKER", "Cherry_Picker"],
        ["SIT DOWN LIFT", "Sit_Down_Lift"], ["TRIPLE JACK", "Triple_Jack"]
    ]);
    // Freezer (TEAM or TRAINING FOR starts with FZ): the freezer road test forms
    const FZ_TYPE = new Map([
        ["END RIDER", "FZ_Pallet_Jack"], ["FORKLIFT (REACH TRUCK)", "FZ_Forklift"]
    ]);
    // ---- PIT TRACKER ----
    const t = workbook.getTable("PITTrackerTable");
    if (!t) {
        throw new Error("Table PITTrackerTable not found");
    }
    const heads = t.getHeaderRowRange().getValues()[0].map((h) => upper(h));
    const c = (n) => heads.indexOf(n);
    ["BADGE", "NAME", "TEAM", "TRAINING FOR", "SCH", "HIRE TYPE", "WEEK", "HIRE DATE", "PIT PHASE", "PIT STATUS",
        "COMP STATUS", "MOVED TO PIT", "STATUS DATE", "RT1 SCHEDULED", "RT2 SCHEDULED", "RT1 SCHED POSTED",
        "RT2 SCHED POSTED", "RT1 DATE", "RT2 DATE", "HOURS MISSED", "HOURS BEHIND", "TRAINED HOURS"].forEach((n) => {
        if (c(n) < 0) {
            throw new Error("Missing column on PIT TRACKER: " + n);
        }
    });
    const body = t.getRangeBetweenHeaderAndTotal();
    const v = readBody(body);
    const txt = (row, n) => {
        const i = c(n);
        return i < 0 ? "" : String(row[i]).trim();
    };
    const dt = (row, n) => {
        const i = c(n);
        return i < 0 ? "" : fmtDate(row[i]);
    };
    // Badge, Name, Team, SCH, Hire type, Week, Test date: the scheduled and fail messages start the same way
    const card = (row, title, date) => [
        title,
        "Badge: " + txt(row, "BADGE"),
        "Name: " + txt(row, "NAME"),
        "Team: " + txt(row, "TEAM"),
        "SCH: " + txt(row, "SCH"),
        "Hire type: " + txt(row, "HIRE TYPE"),
        "Week: " + txt(row, "WEEK"),
        "Test date: " + fmtDate(date)
    ];
    const byBadge = new Map();
    v.forEach((row, r) => {
        const badge = txt(row, "BADGE");
        if (badge === "") {
            return;
        }
        if (!byBadge.has(badge)) {
            byBadge.set(badge, r);
        }
        const comp = upper(row[c("COMP STATUS")]);
        const ended = ENDED.indexOf(comp) >= 0;
        // MOVED TO PIT = HIRE DATE + 1 day (date only)
        const hire = row[c("HIRE DATE")];
        if (typeof hire === "number" && hire > 0 && row[c("MOVED TO PIT")] === "") {
            const moveDay = Math.floor(hire) + 1;
            const phase = upper(row[c("PIT PHASE")]);
            if (today >= moveDay || (phase !== "" && !phase.startsWith("CAMPUS"))) {
                const cell = body.getCell(r, c("MOVED TO PIT"));
                cell.setValue(moveDay);
                cell.setNumberFormat("m/d/yyyy");
                row[c("MOVED TO PIT")] = moveDay;
            }
        }
        // PIT STATUS: only ON SCHEDULE <-> IN PROGRESS, from hours behind (v6: HOURS BEHIND = HOURS MISSED from ATTENDANCE)
        if (!ended) {
            const missed = num(row[c("HOURS MISSED")]);
            const behind = num(row[c("HOURS BEHIND")]);
            const ps = upper(row[c("PIT STATUS")]);
            let next = "";
            if (ps === "ON SCHEDULE" && behind >= BEHIND_LIMIT) {
                next = "IN PROGRESS";
            }
            if (ps === "IN PROGRESS" && missed > 0 && behind < BEHIND_LIMIT) {
                next = "ON SCHEDULE";
            }
            if (next !== "") {
                body.getCell(r, c("PIT STATUS")).setValue(next);
                row[c("PIT STATUS")] = next;
            }
        }
        // ROAD TEST SCHEDULED (RT1 / RT2): once per date; a changed date posts RESCHEDULED once
        if (!ended) {
            [1, 2].forEach((n) => {
                const sc = row[c("RT" + n + " SCHEDULED")];
                if (typeof sc !== "number" || sc <= 0) {
                    return;
                }
                const day = Math.floor(sc);
                const posted = row[c("RT" + n + " SCHED POSTED")];
                if (typeof posted === "number" && Math.floor(posted) === day) {
                    return;
                }
                const again = String(posted).trim() !== "";
                messages.push(card(row, "ROAD TEST " + (again ? "RESCHEDULED" : "SCHEDULED") + " (RT" + n + ")", day).join(BR));
                const cell = body.getCell(r, c("RT" + n + " SCHED POSTED"));
                cell.setValue(day);
                cell.setNumberFormat("m/d/yyyy");
                row[c("RT" + n + " SCHED POSTED")] = day;
            });
        }
        // STATUS DATE on COMPLETED / TERMINATED / JOB CHANGED; sign-off message for COMPLETED only
        if (ended && row[c("STATUS DATE")] === "") {
            const cell = body.getCell(r, c("STATUS DATE"));
            cell.setValue(now);
            cell.setNumberFormat("m/d/yyyy h:mm AM/PM");
            if (comp === "COMPLETED") {
                const mid = txt(row, "MIDDLE TRAINER");
                messages.push([
                    "PIT SIGN-OFF COMPLETE",
                    "Trainee: " + txt(row, "NAME") + " (Badge " + badge + ")",
                    "Team: " + txt(row, "TEAM") + (txt(row, "TRAINING FOR") !== "" ? " (training for " + txt(row, "TRAINING FOR") + ")" : ""),
                    "Hire date: " + dt(row, "HIRE DATE") + "  |  Signed off: " + dt(row, "SIGN OFF DATE"),
                    "Trainers: " + txt(row, "BEGINNING TRAINER") + " (start), " + (mid !== "" ? mid + " (middle), " : "") +
                        txt(row, "ENDING TRAINER") + " (end)",
                    "PIT hours (est.): " + txt(row, "TRAINED HOURS")
                ].join(BR));
            }
        }
    });
    // ---- CORRECTIONS LOG: one row per road test per machine, each machine has its own RESULT ----
    const cl = workbook.getTable("CorrectionsLog");
    const req = workbook.getTable("ReqTable");
    if (cl && req) {
        const lh = cl.getHeaderRowRange().getValues()[0].map((h) => upper(h));
        const lc = (n) => lh.indexOf(n);
        ["BADGE", "ROAD TEST #", "PIT TYPE", "RESULT", "FAIL POSTED", "MACHINE", "CORRECTIONS", "AUTO FAIL", "OVER TIME",
            "MINUTES", "TIME LIMIT", "START TIME", "END TIME", "ISSUE 1", "ISSUE 2", "ISSUE 3", "ISSUE 4"].forEach((n) => {
            if (lc(n) < 0) {
                throw new Error("Missing column on CORRECTIONS LOG: " + n);
            }
        });
        const clBody = cl.getRangeBetweenHeaderAndTotal();
        const clVals = readBody(clBody);
        const isFail = (x) => upper(x) === "AUTO FAIL" || upper(x) === "FAIL - 4+ CORRECTIONS";
        // ROAD TEST FAIL messages: one per trainee and road test, listing each newly failed machine
        const groups = new Map();
        clVals.forEach((row, r) => {
            const b = String(row[lc("BADGE")]).trim();
            if (b === "" || !isFail(row[lc("RESULT")]) || String(row[lc("FAIL POSTED")]).trim() !== "") {
                return;
            }
            if (String(row[lc("START TIME")]).trim() !== "" && String(row[lc("END TIME")]).trim() === "") {
                return;
            }
            const ti = byBadge.get(b);
            if (ti === undefined) {
                return;
            }
            const n = num(row[lc("ROAD TEST #")]);
            const date = v[ti][c("RT" + (n === 2 ? 2 : 1) + " DATE")];
            if (typeof date !== "number" || date <= 0) {
                return;
            }
            let reason = num(row[lc("CORRECTIONS")]) + " corrections (3 allowed)";
            if (num(row[lc("AUTO FAIL")]) > 0) {
                const items = [];
                [1, 2, 3, 4].forEach((k) => {
                    const s = String(row[lc("ISSUE " + k)]).trim();
                    if (s.toUpperCase().indexOf("AUTO FAIL") >= 0) {
                        items.push(s.replace(/^.*Auto Fail\s*-\s*/i, ""));
                    }
                });
                reason = "Auto fail: " + items.join("; ");
            }
            // v6: time is reference only (never a fail); shown so the trainer can judge it
            const mins = row[lc("MINUTES")];
            let timeLine = "";
            if (typeof mins === "number") {
                const lim = row[lc("TIME LIMIT")];
                timeLine = "Time: " + mins + " min (" + (typeof lim === "number" ? "limit " + lim + ", " +
                    String(row[lc("OVER TIME")]).trim().toLowerCase() : "no limit") + ")";
            }
            const key = b + "|" + n;
            if (!groups.has(key)) {
                groups.set(key, { trow: v[ti], n: n === 2 ? 2 : 1, date: date, lines: [] });
            }
            const grp = groups.get(key);
            grp.lines.push("Failed machine: " + String(row[lc("MACHINE")]).trim());
            grp.lines.push("Reason: " + reason);
            if (timeLine !== "") {
                grp.lines.push(timeLine);
            }
            const cell = clBody.getCell(r, lc("FAIL POSTED"));
            cell.setValue(now);
            cell.setNumberFormat("m/d/yyyy h:mm AM/PM");
        });
        groups.forEach((grp) => {
            messages.push(card(grp.trow, "ROAD TEST FAIL (RT" + grp.n + ")", grp.date).concat(grp.lines).join(BR));
        });
        // Which rows exist, and which machines failed road test 1
        const have = new Map(); // "badge|test" -> machines
        const failed1 = new Map(); // badge -> PIT TYPEs that failed RT1
        const free = [];
        clVals.forEach((row, r) => {
            const b = String(row[lc("BADGE")]).trim();
            if (b === "") {
                if (String(row[lc("ROAD TEST #")]).trim() === "" && String(row[lc("PIT TYPE")]).trim() === "") {
                    free.push(r);
                }
                return;
            }
            const test = String(row[lc("ROAD TEST #")]).trim();
            const p = String(row[lc("PIT TYPE")]).trim();
            const key = b + "|" + test;
            const list = have.has(key) ? have.get(key) : [];
            if (p !== "" && list.indexOf(p) < 0) {
                list.push(p);
            }
            have.set(key, list);
            if (test === "1" && p !== "" && isFail(row[lc("RESULT")])) {
                const f = failed1.has(b) ? failed1.get(b) : [];
                if (f.indexOf(p) < 0) {
                    f.push(p);
                }
                failed1.set(b, f);
            }
        });
        let fi = 0;
        let total = clVals.length; // table rows (kept here, so no row count is read per new row)
        const addLogRow = (badge, test, pit) => {
            let target = clBody;
            let r = 0;
            if (fi < free.length) {
                r = free[fi];
                fi++;
            }
            else {
                cl.addRow();
                target = cl.getRangeBetweenHeaderAndTotal();
                r = total;
                total++;
            }
            target.getCell(r, lc("BADGE")).setValue(badge);
            target.getCell(r, lc("ROAD TEST #")).setValue(test);
            target.getCell(r, lc("PIT TYPE")).setValue(pit);
        };
        const rh = req.getHeaderRowRange().getValues()[0].map((h) => upper(h));
        const rv = req.getRangeBetweenHeaderAndTotal().getValues();
        const machinesFor = (key, fz) => {
            const out = [];
            if (key === "") {
                return out;
            }
            const row = rv.find((x) => upper(x[rh.indexOf("TEAM")]) === key);
            if (row === undefined) {
                return out;
            }
            rh.forEach((h, j) => {
                const p = fz && FZ_TYPE.has(h) ? FZ_TYPE.get(h) : PIT_TYPE.get(h);
                if (p !== undefined && upper(row[j]) === "X") {
                    out.push(p);
                }
            });
            return out;
        };
        v.forEach((row) => {
            const badge = txt(row, "BADGE");
            if (badge === "" || row[c("MOVED TO PIT")] === "") {
                return;
            }
            if (ENDED.indexOf(upper(row[c("COMP STATUS")])) >= 0) {
                return;
            }
            const team = upper(row[c("TEAM")]);
            const tf = upper(row[c("TRAINING FOR")]);
            const hireType = upper(row[c("HIRE TYPE")]);
            if (hireType === "TRAIN THE TRAINER" && !TTT_ROAD_TEST_ROWS) {
                return;
            }
            const key = tf !== "" ? tf : (XHIRE.indexOf(hireType) >= 0 ? "" : team);
            const fz = key.startsWith("FZ") || team.startsWith("FZ");
            // Road test 1: every required machine, once
            const k1 = badge + "|1";
            if (!have.has(k1)) {
                const m = machinesFor(key, fz);
                m.forEach((p) => addLogRow(row[c("BADGE")], 1, p));
                if (m.length > 0) {
                    have.set(k1, m);
                }
            }
            // Road test 2: only the machines that failed road test 1, once RT2 is scheduled or dated
            if (row[c("RT2 SCHEDULED")] !== "" || row[c("RT2 DATE")] !== "") {
                const k2 = badge + "|2";
                const done = have.has(k2) ? have.get(k2) : [];
                const f = failed1.has(badge) ? failed1.get(badge) : [];
                f.forEach((p) => {
                    if (done.indexOf(p) < 0) {
                        addLogRow(row[c("BADGE")], 2, p);
                        done.push(p);
                    }
                });
                if (done.length > 0) {
                    have.set(k2, done);
                }
            }
        });
    }
    // ---- INCIDENTS ----
    const inc = workbook.getTable("IncidentsLog");
    if (inc) {
        const ih = inc.getHeaderRowRange().getValues()[0].map((h) => upper(h));
        const ic = (n) => ih.indexOf(n);
        ["BADGE", "DATE", "LOCATION", "EQUIPMENT"].forEach((n) => {
            if (ic(n) < 0) {
                throw new Error("Missing column on INCIDENTS: " + n);
            }
        });
        const ib = inc.getRangeBetweenHeaderAndTotal();
        const iv = readBody(ib);
        iv.forEach((row, r) => {
            const badge = String(row[ic("BADGE")]).trim();
            if (badge === "") {
                return;
            }
            const tr = byBadge.get(badge);
            const trow = tr === undefined ? undefined : v[tr];
            const phase = trow === undefined ? "" : upper(trow[c("PIT PHASE")]);
            if (row[ic("DATE")] === "") {
                const cell = ib.getCell(r, ic("DATE"));
                cell.setValue(today);
                cell.setNumberFormat("m/d/yyyy");
            }
            const loc0 = String(row[ic("LOCATION")]).trim();
            if (loc0 === "" && phase !== "") {
                ib.getCell(r, ic("LOCATION")).setValue(phase.startsWith("CAMPUS") ? "Campus South" : "Main");
            }
            const equip0 = String(row[ic("EQUIPMENT")]).trim();
            if (equip0 === "" && phase !== "") {
                const equip = equipFromPhase(phase);
                if (equip !== "") {
                    ib.getCell(r, ic("EQUIPMENT")).setValue(equip);
                }
            }
        });
    }
    // ---- ATTENDANCE (v6): a blank DATE gets today. No Teams messages for attendance. ----
    const att = workbook.getTable("AttendanceLog");
    if (att) {
        const ah = att.getHeaderRowRange().getValues()[0].map((h) => upper(h));
        const ab = ah.indexOf("BADGE");
        const ad = ah.indexOf("DATE");
        if (ab >= 0 && ad >= 0) {
            const abody = att.getRangeBetweenHeaderAndTotal();
            readBody(abody).forEach((row, r) => {
                if (String(row[ab]).trim() !== "" && String(row[ad]).trim() === "") {
                    const cell = abody.getCell(r, ad);
                    cell.setValue(today);
                    cell.setNumberFormat("m/d/yyyy");
                }
            });
        }
    }
    return messages;
}
