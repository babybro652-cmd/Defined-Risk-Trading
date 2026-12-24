"use strict";
function main(workbook) {
    const READ_ROWS = 500; // most rows per read (Excel Online reply limit ~5 MB)
    const READ_CELLS = 10000; // most cells per read
    const WRITE_ROWS = 150; // most rows per write (Excel Online request limit ~5 MB)
    const WRITE_CHARS = 1500000; // most text per write
    const TIME_AF = "SAFETY ABSOLUTE: AUTO FAIL - EXCEEDED THE TIME LIMIT";
    const OLD_TIME_MARK = "SAFETY ABSOLUTE: AUTO FAIL - EXCEEDED THE TIME LIMIT (V5 RULE, KEPT BY THE V6 UPGRADE)";
    const out = [];
    const warn = [];
    let errorsDropped = 0;
    const upper = (x) => String(x).trim().toUpperCase();
    const blank = (x) => String(x).trim() === "";
    const num = (x) => typeof x === "number" ? x : (parseFloat(String(x)) || 0);
    const short = (xs) => xs.length <= 15 ? xs.join(", ") : xs.slice(0, 15).join(", ") + " and " + (xs.length - 15) + " more";
    const flush = (ws) => { ws.getRange("A1").getValues(); }; // a read sends the queued writes
    const colNum = (s) => { let n = 0; for (let i = 0; i < s.length; i++) {
        n = n * 26 + s.charCodeAt(i) - 64;
    } return n - 1; };
    // Range position from its address (one read instead of four)
    const bounds = (rg) => {
        const a = rg.getAddress();
        const ref = a.slice(a.lastIndexOf("!") + 1).replace(/\$/g, "");
        const p = ref.split(":");
        const m1 = /^([A-Z]+)(\d+)$/.exec(p[0]);
        const m2 = /^([A-Z]+)(\d+)$/.exec(p.length > 1 ? p[1] : p[0]);
        if (m1 === null || m2 === null) {
            throw new Error("Unexpected address " + a);
        }
        const r0 = parseInt(m1[2]) - 1;
        const c0 = colNum(m1[1]);
        return { r0: r0, c0: c0, nr: parseInt(m2[2]) - r0, nc: colNum(m2[1]) - c0 + 1 };
    };
    // A pasted value, made safe to write back: error texts dropped, text that Excel would turn into a number, date or
    // formula keeps its text (leading apostrophe, like typing it).
    const clean = (x) => {
        if (typeof x !== "string") {
            return x;
        }
        const s = x;
        if (s.trim() === "") {
            return "";
        }
        if (/^#(N\/A|REF!|VALUE!|DIV\/0!|NAME\?|NUM!|NULL!|SPILL!|CALC!|GETTING_DATA|BUSY!)/.test(s.trim())) {
            errorsDropped++;
            return "";
        }
        if (/^[=+\-@']/.test(s) || /^[\d\s.,:\/$%()]+(\s*[AP]M)?$/i.test(s) || /^(TRUE|FALSE)$/i.test(s.trim())) {
            return "'" + s;
        }
        return s;
    };
    // Reads rows [r, r + n) of columns [0, nc) of ws in small pieces
    const readRows = (ws, r, n, c, nc) => {
        const res = [];
        const step = Math.max(10, Math.min(READ_ROWS, Math.floor(READ_CELLS / Math.max(1, nc))));
        for (let s = 0; s < n; s += step) {
            const k = Math.min(step, n - s);
            ws.getRangeByIndexes(r + s, c, k, nc).getValues().forEach((x) => res.push(x));
        }
        return res;
    };
    // Writes rows of values at (r0, c0) in pieces of at most WRITE_ROWS rows / WRITE_CHARS characters
    const writeRows = (ws, r0, c0, vals) => {
        let s = 0;
        while (s < vals.length) {
            let k = 0;
            let chars = 0;
            while (s + k < vals.length && k < WRITE_ROWS) {
                const len = vals[s + k].reduce((t, x) => t + String(x).length + 8, 0);
                if (k > 0 && chars + len > WRITE_CHARS) {
                    break;
                }
                chars += len;
                k++;
            }
            ws.getRangeByIndexes(r0 + s, c0, k, vals[0].length).setValues(vals.slice(s, s + k));
            flush(ws);
            s += k;
        }
    };
    // ---------- read a V5 tab (pasted at A1, header row found in the first 12 rows) ----------
    const readV5 = (tab, mustHave, keyHead) => {
        const res = { tab: tab, found: false, heads: [], rows: [], note: "" };
        const ws = workbook.getWorksheet(tab);
        if (!ws) {
            res.note = tab + ": tab not found (skipped)";
            return res;
        }
        const used = ws.getUsedRange(true);
        if (!used) {
            res.note = tab + ": empty (skipped)";
            return res;
        }
        const ub = bounds(used);
        const nr = ub.r0 + ub.nr;
        const nc = Math.min(250, ub.c0 + ub.nc);
        if (nr < 2) {
            res.note = tab + ": nothing pasted (skipped)";
            return res;
        }
        const top = ws.getRangeByIndexes(0, 0, Math.min(12, nr), nc).getValues();
        const h = top.findIndex((x) => mustHave.every((m) => x.some((y) => upper(y) === m)));
        if (h < 0) {
            res.note = tab + ": no " + mustHave.join(" / ") + " header row found (nothing pasted?) (skipped)";
            return res;
        }
        res.heads = top[h].map((x) => upper(x));
        if (h + 1 >= nr) {
            res.found = true;
            return res;
        }
        // pasted with formulas instead of values: stop before anything is copied
        const f1 = ws.getRangeByIndexes(h + 1, 0, 1, nc).getFormulas()[0].map((x) => String(x));
        if (f1.some((x) => x.startsWith("="))) {
            throw new Error(tab + " has formulas. Select all on that tab, Delete, then paste again with Ctrl+Shift+V (values only). " +
                "Nothing was changed.");
        }
        const k = res.heads.indexOf(keyHead);
        const keys = readRows(ws, h + 1, nr - h - 1, k, 1);
        let last = 0;
        keys.forEach((x, i) => { if (!blank(x[0])) {
            last = i + 1;
        } });
        res.rows = last > 0 ? readRows(ws, h + 1, last, 0, nc) : [];
        res.found = true;
        return res;
    };
    // ---------- plan one table: v5 rows -> the same rows of the v6 table, input columns only ----------
    // fix(v6 header, v5 rows) may return computed values for a v6 column (or undefined to copy by name)
    const planTable = (tableName, label, v5, keyHead, fix, known) => {
        if (v5.note !== "") {
            out.push(v5.note);
        }
        if (!v5.found) {
            return undefined;
        }
        const tb = workbook.getTable(tableName);
        if (!tb) {
            throw new Error("Table " + tableName + " not found. Run this in the new PIT_TRACKER_v6 file. Nothing was changed.");
        }
        const ws = tb.getWorksheet();
        const h6 = tb.getHeaderRowRange().getValues()[0].map((x) => upper(x));
        const bb = bounds(tb.getRangeBetweenHeaderAndTotal());
        const f6 = ws.getRangeByIndexes(bb.r0, bb.c0, 1, bb.nc).getFormulas()[0].map((x) => String(x));
        const n = v5.rows.length;
        if (n > bb.nr) {
            throw new Error(label + ": v5 has " + n + " rows but the v6 table has " + bb.nr + ". Drag the table's corner down to add " +
                (n - bb.nr) + " rows, then run again. Nothing was changed.");
        }
        const k5 = v5.heads.indexOf(keyHead);
        const k6 = h6.indexOf(keyHead);
        // v6 rows already used: a different value at a v5 row means v6 has its own data there; stop instead of overwriting it
        const cur = readRows(ws, bb.r0, bb.nr, bb.c0 + k6, 1);
        const clash = [];
        let below = 0;
        cur.forEach((x, i) => {
            if (blank(x[0])) {
                return;
            }
            if (i >= n) {
                below++;
                return;
            }
            if (upper(x[0]) !== upper(String(clean(v5.rows[i][k5])).replace(/^'/, ""))) {
                clash.push("row " + (bb.r0 + i + 1) + " (" + String(x[0]).trim() + ")");
            }
        });
        if (clash.length > 0) {
            throw new Error(label + " in v6 already has other data at " + short(clash) + ". Clear those rows in v6 (or start from a " +
                "fresh copy of PIT_TRACKER_v6), then run again. Nothing was changed.");
        }
        const cols = [];
        const data = [];
        for (let i = 0; i < n; i++) {
            data.push([]);
        }
        const missing = [];
        h6.forEach((h, j) => {
            if (h === "" || f6[j].startsWith("=")) {
                return;
            } // formula column: stays a formula
            const fixed = fix(h, v5);
            const i5 = v5.heads.indexOf(h);
            if (fixed === undefined && i5 < 0) {
                missing.push(h);
                return;
            }
            cols.push(j);
            for (let i = 0; i < n; i++) {
                data[i].push(fixed !== undefined ? fixed[i] : clean(i5 < v5.rows[i].length ? v5.rows[i][i5] : ""));
            }
        });
        const ignored = v5.heads.filter((h) => h !== "" && h6.indexOf(h) < 0 && known.indexOf(h) < 0);
        out.push(label + ": " + n + " rows from v5 (" + cols.length + " typed columns)" + (below > 0 ? "; " + below +
            " rows already below them in v6 were left as they are" : ""));
        if (ignored.length > 0) {
            out.push(label + ": v5 columns not in v6 (not copied): " + short(ignored));
        }
        if (missing.length > 0) {
            out.push(label + ": not in your v5 (left as they are in v6): " + short(missing));
        }
        return { label: label, ws: ws, r0: bb.r0, c0: bb.c0, n: n, cols: cols, data: data };
    };
    const noFix = (h, v5) => undefined;
    // ================= read everything first (nothing is written until all checks pass) =================
    const T5 = readV5("V5 PIT TRACKER", ["BADGE", "HIRE DATE", "COMP STATUS"], "BADGE");
    const G5 = readV5("V5 CORRECTIONS LOG", ["BADGE", "ROAD TEST #", "PIT TYPE", "ISSUE 1"], "BADGE");
    const I5 = readV5("V5 INCIDENTS", ["INC ID", "BADGE", "TYPE"], "BADGE");
    const A5 = readV5("V5 TRAINER AUDIT", ["AUDIT #", "TRAINER", "OBSERVER"], "TRAINER");
    const AT5 = readV5("V5 ATTENDANCE", ["DATE", "BADGE", "STATUS"], "BADGE");
    const TT5 = readV5("V5 TTT CHECKLIST", ["BADGE", "TRACK"], "BADGE");
    if (!T5.found) {
        throw new Error("V5 PIT TRACKER: " + T5.note + ". Paste your v5 PIT TRACKER tab there first (values only).");
    }
    // ---- PIT TRACKER: v6 HOURS MISSED is automatic (ATTENDANCE); typed v5 totals go to HOURS MISSED BEFORE V6 ----
    const tb6 = workbook.getTable("PITTrackerTable");
    if (!tb6) {
        throw new Error("Table PITTrackerTable not found. Run this in the new PIT_TRACKER_v6 file. Nothing was changed.");
    }
    if (tb6.getHeaderRowRange().getValues()[0].map((x) => upper(x)).indexOf("HOURS MISSED BEFORE V6") < 0) {
        throw new Error("This v6 file has no HOURS MISSED BEFORE V6 column. Use the PIT_TRACKER_v6.xlsx from 12/24. Nothing was changed.");
    }
    const tb5 = T5.heads.indexOf("BADGE");
    const iBefore = T5.heads.indexOf("HOURS MISSED BEFORE V6");
    const iMissed = T5.heads.indexOf("HOURS MISSED");
    const iMadeUp = T5.heads.indexOf("HOURS MADE UP");
    const carried = [];
    const carry = T5.rows.map((x) => {
        if (blank(x[tb5])) {
            return "";
        }
        // the old upgrade script already moved the typed totals (HOURS MISSED became a formula): use that column
        const v = iBefore >= 0 ? num(x[iBefore]) :
            Math.max(0, (iMissed >= 0 ? num(x[iMissed]) : 0) - (iMadeUp >= 0 ? num(x[iMadeUp]) : 0));
        if (v > 0) {
            carried.push(String(x[tb5]).trim() + " (" + v + ")");
        }
        return v > 0 ? v : "";
    });
    const schedFix = [];
    const trackerFix = (h, v5) => {
        if (h === "HOURS MISSED BEFORE V6") {
            return carry;
        }
        // the hidden SCHED POSTED columns did not come across: treat the scheduled dates as posted (no repeat messages)
        if ((h === "RT1 SCHED POSTED" || h === "RT2 SCHED POSTED") && v5.heads.indexOf(h) < 0) {
            const s = v5.heads.indexOf(h.slice(0, 3) + " SCHEDULED");
            if (s < 0) {
                return undefined;
            }
            schedFix.push(h);
            return v5.rows.map((x) => typeof x[s] === "number" ? Math.floor(x[s]) : "");
        }
        return undefined;
    };
    const tPlan = planTable("PITTrackerTable", "PIT TRACKER", T5, "BADGE", trackerFix, ["HOURS MADE UP"]);
    out.push("HOURS MISSED: " + (carried.length === 0 ? "no v5 hours to carry" : "v5 hours kept in hidden HOURS MISSED BEFORE V6 (from " +
        (iBefore >= 0 ? "v5 HOURS MISSED BEFORE V6" : "typed HOURS MISSED" + (iMadeUp >= 0 ? " minus HOURS MADE UP" : "")) + ") for " +
        short(carried)) + ". New missed time goes on ATTENDANCE.");
    if (schedFix.length > 0) {
        warn.push("v5 had no " + schedFix.join(" / ") + " column (hidden columns not copied?): scheduled dates were marked as already " +
            "posted, so no repeat 'ROAD TEST SCHEDULED' messages.");
    }
    // ---- CORRECTIONS LOG: time is reference only in v6 (time-only fails now pass) ----
    const gPlanFix = (h, v5) => {
        if (!/^ISSUE [1-4]$/.test(h)) {
            return undefined;
        }
        const j = v5.heads.indexOf(h);
        if (j < 0) {
            return undefined;
        }
        return v5.rows.map((x) => upper(x[j]) === OLD_TIME_MARK ? "" : clean(x[j]));
    };
    const gPlan = planTable("CorrectionsLog", "CORRECTIONS LOG", G5, "BADGE", gPlanFix, []);
    if (G5.found) {
        const gh = G5.heads;
        const iss = [1, 2, 3, 4].map((k) => gh.indexOf("ISSUE " + k)).filter((j) => j >= 0);
        const flipped = [];
        const handPicked = [];
        let marks = 0;
        G5.rows.forEach((x) => {
            const b = String(x[gh.indexOf("BADGE")]).trim();
            if (b === "") {
                return;
            }
            const who = b + " RT" + String(x[gh.indexOf("ROAD TEST #")]).trim() + " " + String(x[gh.indexOf("PIT TYPE")]).trim();
            if (iss.some((j) => upper(x[j]) === OLD_TIME_MARK)) {
                marks++;
            }
            if (iss.some((j) => upper(x[j]) === TIME_AF)) {
                handPicked.push(who);
                return;
            }
            const res = gh.indexOf("RESULT");
            const ot = gh.indexOf("OVER TIME");
            if (res >= 0 && ot >= 0 && upper(x[res]) === "AUTO FAIL" && upper(x[ot]).startsWith("OVER") &&
                !iss.some((j) => upper(x[j]).indexOf("AUTO FAIL") >= 0 && upper(x[j]) !== OLD_TIME_MARK)) {
                flipped.push(who);
            }
        });
        if (flipped.length > 0) {
            out.push("CORRECTIONS LOG: v5 time-only fails now pass (time is reference only): " + short(flipped));
        }
        if (marks > 0) {
            out.push("CORRECTIONS LOG: " + marks + " old 'time limit (v5 rule)' marks from the upgrade script dropped");
        }
        if (handPicked.length > 0) {
            warn.push("'Exceeded the time limit' was picked by hand on " + short(handPicked) + ": still an Auto Fail. To pass it, clear " +
                "that issue on the CORRECTIONS LOG.");
        }
    }
    const iPlan = planTable("IncidentsLog", "INCIDENTS", I5, "BADGE", noFix, []);
    const aPlan = planTable("TrainerAudit", "TRAINER AUDIT", A5, "TRAINER", noFix, []);
    const atPlan = planTable("AttendanceLog", "ATTENDANCE", AT5, "BADGE", noFix, []);
    const ttPlan = planTable("TTTChecklist", "TTT CHECKLIST", TT5, "BADGE", noFix, []);
    // ---- LIST (trainer names, added phases / teams / training for / hire types, ReqTable X marks, time limits, leave setting) ----
    const L5ws = workbook.getWorksheet("V5 LIST");
    const L6 = workbook.getWorksheet("LIST");
    let L5 = [];
    if (L5ws && L6) {
        const top = L5ws.getRange("A1:BZ81").getValues();
        if (top[0].some((x) => upper(x) === "PIT PHASE") && top[0].some((x) => upper(x) === "TRAINERS")) {
            if (L5ws.getRange("A2:BZ2").getFormulas()[0].some((x) => String(x).startsWith("="))) {
                throw new Error("V5 LIST has formulas. Delete it all and paste again with Ctrl+Shift+V (values only). Nothing was changed.");
            }
            L5 = top;
        }
        else {
            out.push("V5 LIST: nothing pasted (skipped)");
        }
    }
    const RT5ws = workbook.getWorksheet("V5 RT LIST");
    const RT6 = workbook.getWorksheet("Road Test Corrections List");
    let R5 = [];
    if (RT5ws && RT6) {
        const top = RT5ws.getRange("A1:Z81").getValues();
        if (top[0].some((x) => upper(x) === "END_RIDER_PALLET_JACK")) {
            R5 = top;
        }
        else {
            out.push("V5 RT LIST: nothing pasted (skipped)");
        }
    }
    // ================= write =================
    [tPlan, gPlan, iPlan, aPlan, atPlan, ttPlan].forEach((p) => {
        if (p === undefined || p.n === 0) {
            return;
        }
        // contiguous runs of typed columns, written in small pieces
        let a = 0;
        while (a < p.cols.length) {
            let b = a;
            while (b + 1 < p.cols.length && p.cols[b + 1] === p.cols[b] + 1) {
                b++;
            }
            writeRows(p.ws, p.r0, p.c0 + p.cols[a], p.data.map((x) => x.slice(a, b + 1)));
            a = b + 1;
        }
    });
    if (L5.length > 0 && L6) {
        const L = L6.getRange("A1:BZ81").getValues();
        const h5 = L5[0].map((x) => upper(x));
        const h6 = L[0].map((x) => upper(x));
        const changed = new Map(); // column -> changed rows (0-based sheet rows)
        const mark = (j, i) => {
            const rs = changed.has(j) ? changed.get(j) : [];
            rs.push(i);
            changed.set(j, rs);
        };
        const colVals = (rows, j, last) => {
            const r = [];
            for (let i = 1; i <= last; i++) {
                r.push(i < rows.length && j < rows[i].length ? String(rows[i][j]).trim() : "");
            }
            return r;
        };
        // trainer names (rows 2-30): v5 is the real list
        const tj5 = h5.indexOf("TRAINERS");
        const tj6 = h6.indexOf("TRAINERS");
        if (tj5 >= 0 && tj6 >= 0) {
            const v5n = colVals(L5, tj5, 29);
            if (v5n.some((x, i) => x !== String(L[i + 1][tj6]).trim())) {
                v5n.forEach((x, i) => { L[i + 1][tj6] = x; mark(tj6, i + 1); });
                out.push("LIST: trainer names copied (" + v5n.filter((x) => x !== "").length + ")");
            }
        }
        // lists you can add to: v5 entries that v6 does not have go in the first empty cells
        [["PIT PHASE", 39], ["TEAM", 40], ["TRAINING FOR", 40], ["HIRE TYPE", 9]].forEach((d) => {
            const h = d[0];
            const last = d[1];
            const j5 = h5.indexOf(h);
            const j6 = h6.indexOf(h);
            if (j5 < 0 || j6 < 0) {
                return;
            }
            const now6 = colVals(L, j6, last).map((x) => x.toUpperCase());
            const added = [];
            colVals(L5, j5, 80).forEach((s) => {
                if (s === "" || (upper(s) === "CROSSTRAIN" && h === "TEAM") || now6.indexOf(upper(s)) >= 0) {
                    return;
                }
                const e = now6.indexOf("");
                if (e < 0) {
                    warn.push("LIST " + h + ": full, not added: " + s);
                    return;
                }
                L[e + 1][j6] = s;
                now6[e] = upper(s);
                added.push(s);
                mark(j6, e + 1);
            });
            if (added.length > 0) {
                out.push("LIST " + h + ": added " + short(added));
            }
        });
        // correction labels (K:L, rows 2-30) you added
        const k5 = h5.indexOf("LABEL");
        const k6 = h6.indexOf("LABEL");
        if (k5 >= 0 && k6 >= 0) {
            const have = colVals(L, k6, 29).map((x) => x.toUpperCase());
            let added = 0;
            colVals(L5, k5, 29).forEach((s, i) => {
                if (s === "" || have.indexOf(upper(s)) >= 0) {
                    return;
                }
                const e = have.indexOf("");
                if (e < 0) {
                    warn.push("LIST LABEL: full, not added: " + s);
                    return;
                }
                L[e + 1][k6] = s;
                L[e + 1][k6 + 1] = String(L5[i + 1][k5 + 1]).trim();
                have[e] = upper(s);
                added++;
                mark(k6, e + 1);
                mark(k6 + 1, e + 1);
            });
            if (added > 0) {
                out.push("LIST: " + added + " correction labels added");
            }
        }
        // coaching tips (O) for the same bucket names (N)
        const b5 = h5.indexOf("COACHING TIP");
        const b6 = h6.indexOf("COACHING TIP");
        if (b5 > 0 && b6 > 0) {
            let tips = 0;
            for (let i = 1; i <= 8; i++) {
                const bucket = upper(L[i][b6 - 1]);
                const r5 = L5.findIndex((x, q) => q > 0 && upper(x[b5 - 1]) === bucket);
                if (bucket === "" || r5 < 0 || blank(L5[r5][b5]) || String(L5[r5][b5]).trim() === String(L[i][b6]).trim()) {
                    continue;
                }
                L[i][b6] = String(L5[r5][b5]).trim();
                tips++;
                mark(b6, i);
            }
            if (tips > 0) {
                out.push("LIST: " + tips + " coaching tips copied");
            }
        }
        // time limits (reference only in v6): your v5 minutes per PIT TYPE
        const tl5 = h5.indexOf("TIME LIMIT (MIN)");
        const tl6 = h6.indexOf("TIME LIMIT (MIN)");
        if (tl5 >= 2 && tl6 >= 2) {
            let n = 0;
            for (let i = 1; i < 30; i++) {
                const p = upper(L[i][tl6 - 2]);
                if (p === "" || p.indexOf(" ") >= 0) {
                    break;
                }
                const r5 = L5.findIndex((x, q) => q > 0 && upper(x[tl5 - 2]) === p);
                if (r5 < 0 || typeof L5[r5][tl5] !== "number" || L5[r5][tl5] === L[i][tl6]) {
                    continue;
                }
                L[i][tl6] = L5[r5][tl5];
                n++;
                mark(tl6, i);
            }
            if (n > 0) {
                out.push("LIST: " + n + " time limits copied from v5 (reference only in v6)");
            }
        }
        // leave setting, if the old upgrade script had added it
        const lv5 = h5.indexOf("LEAVE COUNTS AS MISSED HOURS?");
        const lv6 = h6.indexOf("LEAVE COUNTS AS MISSED HOURS?");
        if (lv5 >= 0 && lv6 >= 0 && ["YES", "NO"].indexOf(upper(L5[1][lv5])) >= 0 && upper(L5[1][lv5]) !== upper(L[1][lv6])) {
            L[1][lv6] = upper(L5[1][lv5]);
            mark(lv6, 1);
            out.push("LIST: leave setting = " + upper(L5[1][lv5]) + " (from v5)");
        }
        // write only the span of changed rows in each column (the time-limit note below the table is a merged cell)
        changed.forEach((rs, j) => {
            const a = Math.min(...rs);
            const b = Math.max(...rs);
            L6.getRangeByIndexes(a, j, b - a + 1, 1).setValues(L.slice(a, b + 1).map((x) => [clean(x[j])]));
            flush(L6);
        });
        // ReqTable X marks (v5: TEAM + one column per machine, right after the second TEAM header)
        const q5 = h5.indexOf("TEAM", h5.indexOf("TEAM") + 1);
        const req = workbook.getTable("ReqTable");
        if (q5 >= 0 && req) {
            const rh = req.getHeaderRowRange().getValues()[0].map((x) => upper(x));
            const rb = req.getRangeBetweenHeaderAndTotal();
            const rv = rb.getValues();
            const eq5 = [];
            for (let j = q5 + 1; j < h5.length && h5[j] !== ""; j++) {
                eq5.push(h5[j]);
            }
            const ch = [];
            const full = [];
            L5.slice(1).forEach((x) => {
                const team = String(x[q5]).trim();
                if (team === "" || upper(team) === "CROSSTRAIN") {
                    return;
                }
                let r = rv.findIndex((y) => upper(y[0]) === upper(team));
                if (r < 0) {
                    r = rv.findIndex((y) => y.every((z) => blank(z)));
                }
                if (r < 0) {
                    full.push(team);
                    return;
                }
                const next = rh.map((h, j) => {
                    if (j === 0) {
                        return r >= 0 && !blank(rv[r][0]) ? rv[r][0] : team;
                    }
                    const k = eq5.indexOf(h);
                    return k < 0 ? rv[r][j] : (upper(x[q5 + 1 + k]) === "X" ? "X" : "");
                });
                if (next.some((y, j) => upper(y) !== upper(rv[r][j]))) {
                    rv[r] = next;
                    ch.push(team);
                }
            });
            if (ch.length > 0) {
                rb.setValues(rv);
                flush(L6);
            }
            out.push("ReqTable: " + (ch.length > 0 ? ch.length + " rows set to your v5 marks (" + short(ch) + ")" : "already matches v5"));
            if (full.length > 0) {
                warn.push("ReqTable: no empty row for " + short(full));
            }
        }
    }
    // ---- Road Test Corrections List: your v5 lines that v6 does not have (End_Rider lines also go to Triple_Jack) ----
    if (R5.length > 0 && RT6) {
        const R = RT6.getRange("A1:Z81").getValues();
        const h6 = R[0].map((x) => upper(x));
        const tj = h6.indexOf("TRIPLE_JACK");
        const changed = new Set();
        let added = 0;
        const unknown = [];
        const addLine = (j, s) => {
            const col = R.slice(1, 80).map((x) => upper(x[j]));
            if (col.indexOf(upper(s)) >= 0) {
                return;
            }
            const e = col.indexOf("");
            if (e < 0) {
                warn.push("Road Test Corrections List " + R[0][j] + ": full (row 80), not added: " + s);
                return;
            }
            R[e + 1][j] = s;
            changed.add(j);
            added++;
        };
        R5[0].forEach((hc, j) => {
            const h = upper(hc);
            if (j === 0 || h === "" || h.indexOf(" ") >= 0 && h.length > 30) {
                return;
            } // Category, notes column
            const k = h6.indexOf(h);
            if (k < 1) {
                unknown.push(String(hc));
                return;
            }
            R5.slice(1, 80).forEach((x) => {
                const s = j < x.length ? String(x[j]).trim() : "";
                if (s === "" || upper(s) === TIME_AF || upper(s) === OLD_TIME_MARK) {
                    return;
                }
                addLine(k, s);
                if (h === "END_RIDER_PALLET_JACK" && tj > 0) {
                    addLine(tj, s);
                }
            });
        });
        changed.forEach((j) => {
            RT6.getRangeByIndexes(1, j, 79, 1).setValues(R.slice(1, 80).map((x) => [clean(x[j])]));
            flush(RT6);
        });
        out.push("Road Test Corrections List: " + added + " of your v5 lines added (time-limit auto fail left out)");
        if (unknown.length > 0) {
            warn.push("Road Test Corrections List: v5 columns not in v6 (not copied): " + short(unknown));
        }
    }
    if (errorsDropped > 0) {
        out.push(errorsDropped + " error values (#N/A, #REF!, ...) in typed v5 cells were left blank");
    }
    warn.forEach((w) => out.push("CHECK: " + w));
    out.push("Done. Check PIT TRACKER, CORRECTIONS LOG, INCIDENTS, ATTENDANCE and LIST, then delete the grey V5 tabs " +
        "(right-click > Delete). Running this again writes the same data (no duplicates).");
    return out;
}
