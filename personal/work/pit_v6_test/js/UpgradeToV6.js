"use strict";
function main(workbook) {
    // PIT Tracker: upgrade a LIVE v5 workbook to v6 in place (12/23/2026). Run ONCE by hand (Automate > New script >
    // paste > Run), on the real file, after making a copy. Every row stays. Safe to run again: it checks before adding.
    // Columns are found by their header names, never by fixed letters.
    const KEEP_OLD_TIME_FAILS = false; // true = road tests that failed ONLY for time under v5 stay failed (history)
    const out = [];
    const upper = (x) => String(x).trim().toUpperCase();
    const blank = (x) => String(x).trim() === "";
    const num = (x) => typeof x === "number" ? x : (parseFloat(String(x)) || 0);
    const letter = (i) => {
        let s = "";
        let n = i + 1;
        while (n > 0) {
            const m = (n - 1) % 26;
            s = String.fromCharCode(65 + m) + s;
            n = Math.floor((n - 1) / 26);
        }
        return s;
    };
    const q = (sheet) => "'" + sheet.replace(/'/g, "''") + "'!";
    const heads = (tb) => tb.getHeaderRowRange().getValues()[0].map((h) => upper(h));
    const TTT = "TRAIN THE TRAINER";
    const TIME_AF = "SAFETY ABSOLUTE: AUTO FAIL - EXCEEDED THE TIME LIMIT";
    const OLD_TIME_MARK = "Safety Absolute: Auto Fail - Exceeded the time limit (v5 rule, kept by the v6 upgrade)";
    const GREEN = "#00B050";
    const DKGREEN = "#375623";
    const GREY = "#808080";
    const PAL = new Map([
        ["green", ["#C6EFCE", "#006100"]], ["yellow", ["#FFEB9C", "#9C5700"]], ["red", ["#FFC7CE", "#9C0006"]],
        ["orange", ["#FCD5B4", "#974706"]], ["purple", ["#E4DFEC", "#5B2C6F"]], ["gray", ["#EDEDED", "#595959"]],
        ["ltred", ["#FFE5E5", "#9C0006"]], ["trainer", ["#7FD1C7", "#004D45"]], ["ttt", ["#F9B872", "#7A3B00"]]
    ]);
    const mustTable = (name) => {
        const t = workbook.getTable(name);
        if (!t) {
            throw new Error("Table " + name + " not found. Is this the PIT Tracker v5 file?");
        }
        return t;
    };
    const mustSheet = (name) => {
        const w = workbook.getWorksheet(name);
        if (!w) {
            throw new Error("Tab " + name + " not found. Is this the PIT Tracker v5 file?");
        }
        return w;
    };
    const T = mustTable("PITTrackerTable");
    const G = mustTable("CorrectionsLog");
    const INC = mustTable("IncidentsLog");
    const RQ = mustTable("ReqTable");
    const LIST = mustSheet("LIST");
    const RTL = mustSheet("Road Test Corrections List");
    const TS = T.getWorksheet();
    const TSN = TS.getName();
    ["BADGE", "NAME", "TEAM", "TRAINING FOR", "HIRE TYPE", "PIT PHASE", "PIT STATUS", "HIRE DATE", "BEGINNING TRAINER",
        "MIDDLE TRAINER", "ENDING TRAINER", "COMP STATUS", "SIGN OFF DATE", "STATUS DATE", "PIT HOURS", "HOURS MISSED",
        "HOURS BEHIND", "SO SIT DOWN LIFT", "REQUIRED", "SIGNED", "MISSING", "SIGN-OFF CHECK", "REQ KEY", "REQ ROW", "NOTES",
        "OPEN SAFETY RETESTS", "OPEN COACHING RETESTS"].forEach((h) => {
        if (heads(T).indexOf(h) < 0) {
            throw new Error("PIT TRACKER has no column " + h + ". Nothing was changed.");
        }
    });
    ["BADGE", "PIT TYPE", "MINUTES", "TIME LIMIT", "OVER TIME", "ISSUE 1", "ISSUE 4", "CORRECTIONS", "AUTO FAIL", "RESULT",
        "FAILED", "TESTED", "MACHINE", "MACHINE RESULT", "ROW SUMMARY", "CATEGORY"].forEach((h) => {
        if (heads(G).indexOf(h) < 0) {
            throw new Error("CORRECTIONS LOG has no column " + h + ". Nothing was changed.");
        }
    });
    heads(RQ).slice(1).forEach((h) => {
        if (h !== "TRIPLE JACK" && heads(T).indexOf("SO " + h) < 0) {
            throw new Error("ReqTable machine " + h + " has no SO " + h + " column on PIT TRACKER. Nothing was changed.");
        }
    });
    // ---------- helpers ----------
    // Absolute A1 range of a table column body, e.g. 'PIT TRACKER'!$AH$2:$AH$1001
    const colRange = (tb, h) => {
        const i = heads(tb).indexOf(h);
        if (i < 0) {
            throw new Error(tb.getName() + " has no column " + h);
        }
        const b = tb.getRangeBetweenHeaderAndTotal();
        const L = letter(b.getColumnIndex() + i);
        return q(tb.getWorksheet().getName()) + "$" + L + "$" + (b.getRowIndex() + 1) + ":$" + L + "$" + (b.getRowIndex() + b.getRowCount());
    };
    const colLetter = (tb, h) => {
        const i = heads(tb).indexOf(h);
        if (i < 0) {
            throw new Error(tb.getName() + " has no column " + h);
        }
        return letter(tb.getRangeBetweenHeaderAndTotal().getColumnIndex() + i);
    };
    const bodyCol = (tb, h) => tb.getRangeBetweenHeaderAndTotal().getColumn(heads(tb).indexOf(h));
    const headCell = (tb, h) => tb.getHeaderRowRange().getCell(0, heads(tb).indexOf(h));
    const styleHead = (rg, fill) => {
        rg.getFormat().getFill().setColor(fill);
        rg.getFormat().getFont().setColor("#FFFFFF");
        rg.getFormat().getFont().setBold(true);
        rg.getFormat().setWrapText(true);
        rg.getFormat().setHorizontalAlignment(ExcelScript.HorizontalAlignment.center);
        rg.getFormat().setVerticalAlignment(ExcelScript.VerticalAlignment.center);
    };
    // Excel Online rejects one request over ~5 MB, so long formula columns go in chunks with a small read
    // between them (a read makes the script send what it has queued so far).
    const CHUNK = 150;
    const flush = (ws) => { ws.getRange("A1").getValues(); };
    // Writes f(sheet row) into column j of ws, rows r0 .. r0+n-1 (0-based row index r0)
    const writeFormulas = (ws, r0, j, n, f) => {
        for (let s = 0; s < n; s += CHUNK) {
            const k = Math.min(CHUNK, n - s);
            const block = [];
            for (let i = 0; i < k; i++) {
                block.push([f(r0 + s + i + 1)]);
            }
            ws.getRangeByIndexes(r0 + s, j, k, 1).setFormulas(block);
            flush(ws);
        }
    };
    // Writes one formula per body row: f(sheet row number)
    const fillFormulas = (tb, h, f) => {
        const col = bodyCol(tb, h);
        writeFormulas(tb.getWorksheet(), col.getRowIndex(), col.getColumnIndex(), col.getRowCount(), f);
    };
    // Conditional format. place: "top", "bottom", or a text found in an existing rule's formula on that sheet
    // (the new rule takes that rule's priority, i.e. it sits right above it).
    const addCF = (ws, addr, formula, color, bold, place, after) => {
        try {
            let pri = -1;
            if (place !== "bottom" && place !== "top") {
                ws.getRange().getConditionalFormats().forEach((cf) => {
                    if (pri >= 0 || cf.getType() !== ExcelScript.ConditionalFormatType.custom) {
                        return;
                    }
                    if (cf.getCustom().getRule().getFormula().indexOf(place) >= 0) {
                        pri = cf.getPriority() + (after ? 1 : 0);
                    }
                });
            }
            const pal = PAL.get(color);
            const cf = ws.getRange(addr).addConditionalFormat(ExcelScript.ConditionalFormatType.custom);
            const cu = cf.getCustom();
            cu.getRule().setFormula("=" + formula);
            cu.getFormat().getFill().setColor(pal[0]);
            cu.getFormat().getFont().setColor(pal[1]);
            if (bold) {
                cu.getFormat().getFont().setBold(true);
            }
            // a new rule starts at the top; moving it to the anchor's old priority puts it right above the anchor
            // (or right below it when after = true)
            if (place === "bottom") {
                cf.setPriority(-1);
            }
            else if (place !== "top") {
                cf.setPriority(pri >= 0 ? pri : -1);
            }
        }
        catch (e) {
            out.push("Note: could not add a color rule on " + ws.getName() + " " + addr + " (colors only, data is fine)");
        }
    };
    const hasCF = (ws, text) => {
        let found = false;
        try {
            ws.getRange().getConditionalFormats().forEach((cf) => {
                if (!found && cf.getType() === ExcelScript.ConditionalFormatType.custom &&
                    cf.getCustom().getRule().getFormula().indexOf(text) >= 0) {
                    found = true;
                }
            });
        }
        catch (e) {
            found = false;
        }
        return found;
    };
    const setList = (rg, source) => {
        const dv = rg.getDataValidation();
        dv.clear();
        dv.setRule({ list: { inCellDropDown: true, source: source } });
        dv.setErrorAlert({ showAlert: false, style: ExcelScript.DataValidationAlertStyle.stop, message: "", title: "" });
    };
    // ================= 1. LIST =================
    const lhead = LIST.getRange("A1:CZ1").getValues()[0].map((x) => upper(x));
    const lcol = (h, from) => {
        const k = lhead.indexOf(h, from);
        if (k < 0) {
            throw new Error("LIST has no " + h + " header in row 1");
        }
        return k;
    };
    // put value in a LIST column (rows 2..last): skip if there, else insert before `before` (shifting down) or at the first blank
    const addToList = (h, from, last, value, before) => {
        const j = lcol(h, from);
        const rg = LIST.getRangeByIndexes(1, j, last - 1, 1);
        const vals = rg.getValues().map((x) => String(x[0]).trim());
        if (vals.some((x) => upper(x) === upper(value))) {
            return j;
        }
        let used = 0;
        vals.forEach((x, i) => { if (x !== "") {
            used = i + 1;
        } });
        if (used >= vals.length) {
            out.push("LIST " + h + ": full, could not add " + value);
            return j;
        }
        const at = before === "" ? -1 : vals.findIndex((x) => upper(x) === upper(before));
        const next = vals.slice(0, used);
        if (at >= 0 && at < used) {
            next.splice(at, 0, value);
        }
        else {
            next.push(value);
        }
        while (next.length < vals.length) {
            next.push("");
        }
        rg.setValues(next.map((x) => [x]));
        out.push("LIST " + h + ": added " + value);
        return j;
    };
    addToList("PIT PHASE", 0, 40, "PIT - Triple Jack", "PIT - Road Test");
    addToList("TEAM", 0, 41, "TRAINER", "");
    addToList("HIRE TYPE", 0, 10, TTT, "");
    const ptCol = addToList("PIT TYPE", 0, 30, "Triple_Jack", "");
    const ptVals = LIST.getRangeByIndexes(1, ptCol, 29, 1).getValues().map((x) => String(x[0]).trim());
    let ptLast = 1;
    ptVals.forEach((x, i) => { if (x !== "") {
        ptLast = i + 2;
    } });
    const eqCol = addToList("EQUIPMENT", 0, 20, "TRIPLE JACK", "");
    let eqLast = 1;
    LIST.getRangeByIndexes(1, eqCol, 19, 1).getValues().forEach((x, i) => { if (!blank(x[0])) {
        eqLast = i + 2;
    } });
    addToList("TRAINING FOR", 0, 41, "TRIPLE JACK", "");
    // Time limit table (reference only in v6): add Triple_Jack, move the note down one row
    const tlc = lcol("TIME LIMIT (MIN)", 0) - 2;
    const tlRg = LIST.getRangeByIndexes(1, tlc, 40, 4);
    const tlv = tlRg.getValues();
    let nTypes = 0;
    while (nTypes < tlv.length && !blank(tlv[nTypes][0]) && String(tlv[nTypes][0]).indexOf(" ") < 0) {
        nTypes++;
    }
    const NOTE_V6 = "REFERENCE ONLY (v6, 12/23): going over the time limit is not an auto fail and not a correction. " +
        "Pass / fail on time is the trainer's call. The log shows OVER / UNDER; idle time outside the operator's control (IDLE MIN) " +
        "is taken out first.";
    if (!tlv.some((x) => String(x[0]).trim() === "Triple_Jack")) {
        const noteRow = 1 + nTypes; // 0-based sheet row of the note
        const oldNote = LIST.getRangeByIndexes(noteRow, tlc, 3, 4);
        try {
            oldNote.unmerge();
        }
        catch (e) { /* not merged */ }
        oldNote.clear(ExcelScript.ClearApplyTo.contents);
        LIST.getRangeByIndexes(noteRow, tlc, 1, 4).setValues([["Triple_Jack", "TRIPLE JACK", 25,
                "Triple jack (end rider form). Crosstrain only"]]);
        LIST.getRangeByIndexes(noteRow, tlc, 1, 4).copyFrom(LIST.getRangeByIndexes(noteRow - 1, tlc, 1, 4), ExcelScript.RangeCopyType.formats);
        const note = LIST.getRangeByIndexes(noteRow + 1, tlc, 3, 4);
        note.clear(ExcelScript.ClearApplyTo.formats);
        note.getCell(0, 0).setValue(NOTE_V6);
        note.merge(false);
        note.getFormat().setWrapText(true);
        note.getFormat().setVerticalAlignment(ExcelScript.VerticalAlignment.top);
        nTypes++;
        out.push("LIST time limits: Triple_Jack 25 added; marked reference only");
    }
    const tlLast = 1 + nTypes; // last sheet row (1-based) of the time table
    const tlType = "LIST!$" + letter(tlc) + "$2:$" + letter(tlc) + "$" + tlLast;
    const tlName = "LIST!$" + letter(tlc + 1) + "$2:$" + letter(tlc + 1) + "$" + tlLast;
    const tlMin = "LIST!$" + letter(tlc + 2) + "$2:$" + letter(tlc + 2) + "$" + tlLast;
    // ReqTable: TRIPLE JACK column (no team needs it), TRAINER row (no X), TRIPLE JACK row (X under TRIPLE JACK)
    if (heads(RQ).indexOf("TRIPLE JACK") < 0) {
        const rr = RQ.getRange();
        const right = LIST.getRangeByIndexes(rr.getRowIndex(), rr.getColumnIndex() + rr.getColumnCount(), rr.getRowCount(), 1);
        if (right.getValues().some((x) => !blank(x[0]))) {
            throw new Error("LIST: the column right of ReqTable is not empty. Move what is there, then run again.");
        }
        RQ.addColumn(-1, undefined, "TRIPLE JACK");
        const nh = headCell(RQ, "TRIPLE JACK");
        nh.copyFrom(headCell(RQ, "SIT DOWN LIFT"), ExcelScript.RangeCopyType.formats);
        nh.getFormat().setColumnWidth(80);
        out.push("ReqTable: TRIPLE JACK column added");
    }
    const addReqRow = (team, xCol) => {
        const rh = heads(RQ);
        let body = RQ.getRangeBetweenHeaderAndTotal();
        let vals = body.getValues();
        let r = vals.findIndex((x) => upper(x[0]) === team);
        if (r < 0) {
            r = vals.findIndex((x) => rh.every((h, j) => blank(x[j])));
            if (r < 0) {
                RQ.addRow(-1);
                body = RQ.getRangeBetweenHeaderAndTotal();
                r = body.getRowCount() - 1;
            }
            body.getCell(r, 0).setValue(team);
            out.push("ReqTable: " + team + " row added");
        }
        if (xCol !== "") {
            body.getCell(r, rh.indexOf(xCol)).setValue("X");
        }
    };
    addReqRow("TRAINER", "");
    addReqRow("TRIPLE JACK", "TRIPLE JACK");
    const RQB = RQ.getRangeBetweenHeaderAndTotal();
    const rq0 = RQB.getRowIndex() + 1;
    const rq1 = RQB.getRowIndex() + RQB.getRowCount();
    const EQUIP = heads(RQ).slice(1);
    const reqCol = (h) => colLetter(RQ, h);
    const reqColRange = (h) => "LIST!$" + reqCol(h) + "$" + rq0 + ":$" + reqCol(h) + "$" + rq1;
    const reqAll = "LIST!$" + reqCol(EQUIP[0]) + "$" + rq0 + ":$" + reqCol(EQUIP[EQUIP.length - 1]) + "$" + rq1;
    const reqTeam = reqColRange(heads(RQ)[0]);
    // v6 settings / lists: LEAVE COUNTS AS MISSED HOURS? (NO), ATTENDANCE STATUS, TTT TRACK
    const lhead2 = LIST.getRange("A1:CZ1").getValues()[0].map((x) => upper(x));
    let sc = lhead2.indexOf("LEAVE COUNTS AS MISSED HOURS?");
    if (sc < 0) {
        sc = lcol("FOLLOW-UP", 0) + 2;
        while (LIST.getRangeByIndexes(0, sc, 10, 3).getValues().some((x) => x.some((y) => !blank(y)))) {
            sc++;
        }
        const hdr = LIST.getRangeByIndexes(0, sc, 1, 3);
        hdr.setValues([["LEAVE COUNTS AS MISSED HOURS?", "ATTENDANCE STATUS", "TTT TRACK"]]);
        styleHead(hdr, GREEN);
        hdr.getFormat().setRowHeight(45);
        const set = LIST.getRangeByIndexes(1, sc, 1, 1);
        set.setValue("NO");
        set.getFormat().getFont().setBold(true);
        set.getFormat().getFont().setSize(12);
        set.getFormat().getFill().setColor("#FFF2CC");
        set.getFormat().setHorizontalAlignment(ExcelScript.HorizontalAlignment.center);
        const yn = lcol("YES/NO", 0);
        setList(set, "=LIST!$" + letter(yn) + "$2:$" + letter(yn) + "$3");
        const expl = LIST.getRangeByIndexes(2, sc, 6, 1);
        expl.getCell(0, 0).setValue("NO (Tim confirmed 12/23) = ON LEAVE pauses the clock like OFF: 0 hours missed and the day is " +
            "not counted in PIT HOURS. YES = an ON LEAVE weekday counts as 8 hours missed.");
        expl.merge(false);
        expl.getFormat().setWrapText(true);
        expl.getFormat().setVerticalAlignment(ExcelScript.VerticalAlignment.top);
        LIST.getRangeByIndexes(1, sc + 1, 4, 1).setValues([["TARDY"], ["ABSENT"], ["OFF"], ["ON LEAVE"]]);
        LIST.getRangeByIndexes(1, sc + 2, 3, 1).setValues([["PALLET JACK"], ["FORKLIFT"], ["BOTH"]]);
        LIST.getRangeByIndexes(0, sc, 1, 1).getFormat().setColumnWidth(170);
        LIST.getRangeByIndexes(0, sc + 1, 1, 2).getFormat().setColumnWidth(95);
        out.push("LIST: setting 'Leave counts as missed hours?' = NO added at " + letter(sc) + "2");
    }
    const LEAVE = "LeaveCountsAsMissed";
    if (!workbook.getNamedItem(LEAVE)) {
        workbook.addNamedItem(LEAVE, "=LIST!$" + letter(sc) + "$2");
    }
    const attStatusSrc = "=LIST!$" + letter(sc + 1) + "$2:$" + letter(sc + 1) + "$5";
    const tttTrackSrc = "=LIST!$" + letter(sc + 2) + "$2:$" + letter(sc + 2) + "$4";
    const trainersSrc = "=LIST!$" + letter(lcol("TRAINERS", 0)) + "$2:$" + letter(lcol("TRAINERS", 0)) + "$30";
    // notes column
    const nc = lhead.indexOf("NOTES");
    if (nc >= 0) {
        const nr = LIST.getRangeByIndexes(1, nc, 20, 1);
        const nv = nr.getValues().map((x) => String(x[0]));
        ["TRIPLE JACK (v6): crosstrain only (no team row has an X). Road test on the end rider form (Triple_Jack list).",
            "TEAM TRAINER (v6) picks a job in TRAINING FOR like SUPERVISOR. HIRE TYPE TRAIN THE TRAINER works like CROSSTRAIN.",
            "Leave setting (v6): " + letter(sc) + "2. NO = ON LEAVE pauses the clock (Tim confirmed 12/23). YES = 8 hours missed."
        ].forEach((t) => {
            if (nv.some((x) => x.slice(0, 18) === t.slice(0, 18))) {
                return;
            }
            const e = nv.findIndex((x) => x.trim() === "");
            if (e >= 0) {
                nr.getCell(e, 0).setValue(t);
                nv[e] = t;
            }
        });
    }
    // ================= 2. Road Test Corrections List =================
    const rlHead = RTL.getRange("A1:Z1").getValues()[0].map((x) => String(x).trim());
    let lastHead = 0;
    while (lastHead + 1 < rlHead.length && rlHead[lastHead + 1] !== "") {
        lastHead++;
    }
    let removed = 0;
    for (let j = 0; j <= lastHead; j++) { // the time-limit auto fail is gone in v6
        const rg = RTL.getRangeByIndexes(1, j, 79, 1);
        const vals = rg.getValues().map((x) => String(x[0]));
        const keep = vals.filter((x) => upper(x) !== TIME_AF);
        if (keep.length < vals.length) {
            removed += vals.length - keep.length;
            while (keep.length < vals.length) {
                keep.push("");
            }
            rg.setValues(keep.map((x) => [x]));
        }
    }
    if (removed > 0) {
        out.push("Road Test Corrections List: removed 'Exceeded the time limit' auto fail (" + removed + " lines)");
    }
    let tjCol = rlHead.indexOf("Triple_Jack");
    const erCol = rlHead.indexOf("End_Rider_Pallet_Jack");
    if (erCol < 0) {
        throw new Error("Road Test Corrections List has no End_Rider_Pallet_Jack column");
    }
    if (tjCol < 0) {
        tjCol = lastHead + 1;
        const dst = RTL.getRangeByIndexes(0, tjCol, 80, 1);
        if (dst.getValues().some((x) => !blank(x[0]))) {
            throw new Error("Road Test Corrections List: column " + letter(tjCol) + " is not empty. Move what is there, then run again.");
        }
        const src = RTL.getRangeByIndexes(0, erCol, 80, 1);
        dst.copyFrom(src, ExcelScript.RangeCopyType.formats);
        dst.setValues(src.getValues());
        dst.getCell(0, 0).setValue("Triple_Jack");
        dst.getFormat().setColumnWidth(260);
        out.push("Road Test Corrections List: Triple_Jack column (copy of your End_Rider_Pallet_Jack list) at " + letter(tjCol));
    }
    if (!workbook.getNamedItem("Triple_Jack")) {
        workbook.addNamedItem("Triple_Jack", "=" + q(RTL.getName()) + "$" + letter(tjCol) + "$2:$" + letter(tjCol) + "$80");
    }
    // ================= 3. PIT TRACKER columns =================
    const SPILL = ["COMPLETED", "TERMINATED", "JOB CHANGED", "ON LEAVE"];
    const DATEF = "m/d/yyyy";
    const HIDE0 = "General;-General;;@";
    // Insert a tracker column right after `afterHead` (also on the four live-copy tabs, so their headers and colors line up)
    const insertTrackerCol = (name, afterHead, fmt, width, fill) => {
        if (heads(T).indexOf(name) >= 0) {
            return;
        }
        const hs = heads(T);
        const idx = afterHead === "" ? hs.length : hs.indexOf(afterHead) + 1;
        const visible = afterHead !== "" && idx <= hs.indexOf("NOTES");
        T.addColumn(afterHead === "" ? -1 : idx, undefined, name);
        const hc = headCell(T, name);
        styleHead(hc, fill);
        const col = bodyCol(T, name);
        col.setNumberFormat(fmt);
        hc.getFormat().setColumnWidth(width);
        hc.setColumnHidden(fill === GREY);
        if (!visible) {
            return;
        }
        const c0 = T.getRange().getColumnIndex() + idx;
        SPILL.forEach((sn) => {
            const ws = workbook.getWorksheet(sn);
            if (!ws) {
                return;
            }
            try {
                if (upper(ws.getRangeByIndexes(0, c0 - 1, 1, 1).getValues()[0][0]) !== upper(hs[idx - 1])) {
                    throw new Error("headers do not line up");
                }
                ws.getRangeByIndexes(0, c0, 1, 1).getEntireColumn().insert(ExcelScript.InsertShiftDirection.right);
                const h = ws.getRangeByIndexes(0, c0, 1, 1);
                h.setValue(name);
                h.copyFrom(ws.getRangeByIndexes(0, c0 - 1, 1, 1), ExcelScript.RangeCopyType.formats);
                ws.getRangeByIndexes(1, c0, 60, 1).setNumberFormat(fmt === DATEF ? DATEF + ";;" : HIDE0);
                h.getFormat().setColumnWidth(width);
            }
            catch (e) {
                out.push("Note: " + sn + " tab: add a column " + name + " by hand after " + hs[idx - 1] + " (headers only)");
            }
        });
    };
    // Read typed HOURS MISSED / HOURS MADE UP before HOURS MISSED becomes a formula
    const hmF = bodyCol(T, "HOURS MISSED").getFormulas().map((x) => String(x[0]));
    const converted = hmF.some((x) => x.toUpperCase().indexOf("ATTENDANCE") >= 0);
    const carry = [];
    const carried = [];
    if (!converted) {
        const badges = bodyCol(T, "BADGE").getValues();
        const missed = bodyCol(T, "HOURS MISSED").getValues();
        const madeUp = heads(T).indexOf("HOURS MADE UP") >= 0 ? bodyCol(T, "HOURS MADE UP").getValues() : [];
        badges.forEach((b, i) => {
            const v = blank(b[0]) ? 0 : Math.max(0, num(missed[i][0]) - (madeUp.length > 0 ? num(madeUp[i][0]) : 0));
            carry.push(v);
            if (v > 0) {
                carried.push(String(b[0]).trim() + " (" + v + ")");
            }
        });
    }
    insertTrackerCol("SO TRIPLE JACK", "SO SIT DOWN LIFT", DATEF, 60, DKGREEN);
    insertTrackerCol("LAST ATTENDANCE", "HOURS MISSED", "General", 105, GREEN);
    insertTrackerCol("TTT CHECKLIST", "SIGN-OFF CHECK", "General", 125, GREEN);
    insertTrackerCol("HOURS MISSED BEFORE V6", "", "General", 60, GREY);
    if (!converted) {
        bodyCol(T, "HOURS MISSED BEFORE V6").setValues(carry.map((v) => [v > 0 ? v : ""]));
        out.push(carried.length > 0 ? "HOURS MISSED: old typed totals kept in hidden HOURS MISSED BEFORE V6 for badges " +
            carried.join(", ") : "HOURS MISSED: no old typed hours to carry over");
    }
    styleHead(headCell(T, "HOURS MISSED"), GREEN); // now automatic
    bodyCol(T, "HOURS MISSED").setNumberFormat("General");
    bodyCol(T, "HOURS BEHIND").setNumberFormat("General");
    if (heads(T).indexOf("HOURS MADE UP") >= 0) { // nothing uses it in v6; hidden (not deleted) so old copies keep working
        styleHead(headCell(T, "HOURS MADE UP"), GREY);
        headCell(T, "HOURS MADE UP").setColumnHidden(true);
        SPILL.forEach((sn) => {
            const ws = workbook.getWorksheet(sn);
            if (!ws) {
                return;
            }
            const hv = ws.getRange("A1:FZ1").getValues()[0].map((x) => upper(x));
            const k = hv.indexOf("HOURS MADE UP");
            if (k >= 0) {
                try {
                    ws.getRangeByIndexes(0, k, 1, 1).setColumnHidden(true);
                } // live-copy tabs may be protected / spill
                catch (e) {
                    out.push("Note: could not hide HOURS MADE UP on " + sn + " (sheet locked); hide it by hand or leave it");
                }
            }
        });
    }
    // tracker references (final positions)
    // Positions are final from here, so column lookups are cached (each lookup is a read; doing one per row
    // made the reply from Excel too big).
    const memo = (fn) => {
        const cache = new Map();
        return (h) => { if (!cache.has(h)) {
            cache.set(h, fn(h));
        } return cache.get(h); };
    };
    const tr = memo((h) => colRange(T, h));
    const tL = memo((h) => colLetter(T, h));
    const X = (h, r) => "$" + tL(h) + r;
    const TRB = T.getRangeBetweenHeaderAndTotal();
    const trLast = TRB.getRowIndex() + TRB.getRowCount();
    // ================= 4. ATTENDANCE tab =================
    const ATH = ["DATE", "BADGE", "NAME", "TEAM", "TRAINER", "STATUS", "ARRIVAL TIME", "COUNTED AS", "HOURS MISSED",
        "HOURS PAUSED", "FLAG", "REASON", "NOTES"];
    const ATIN = ["DATE", "BADGE", "STATUS", "ARRIVAL TIME", "REASON", "NOTES"];
    const AT_N = 2000;
    const placeAfter = (ws, after) => {
        const a = workbook.getWorksheet(after);
        if (a) {
            ws.setPosition(a.getPosition() + 1);
        }
    };
    let AT = workbook.getTable("AttendanceLog");
    if (!AT) {
        if (workbook.getWorksheet("ATTENDANCE")) {
            throw new Error("A tab named ATTENDANCE already exists without the table. Rename it, then run again.");
        }
        const ws = workbook.addWorksheet("ATTENDANCE");
        placeAfter(ws, INC.getWorksheet().getName());
        ws.getRangeByIndexes(0, 0, 1, ATH.length).setValues([ATH]);
        const last = AT_N + 1;
        const m = (r) => "MATCH($B" + r + "," + tr("BADGE") + ",0)";
        const idx = (h, r) => "INDEX(" + tr(h) + "," + m(r) + ")&\"\"";
        const st = (r) => "UPPER(TRIM($F" + r + "))";
        const mins = (r) => "ROUND(MOD($G" + r + ",1)*1440,0)";
        const leaveYes = "UPPER(TRIM(" + LEAVE + "))=\"YES\"";
        const F = new Map();
        F.set("NAME", (r) => "=IF($B" + r + "=\"\",\"\",IFERROR(" + idx("NAME", r) + ",\"\"))");
        F.set("TEAM", (r) => "=IF($B" + r + "=\"\",\"\",IFERROR(" + idx("TEAM", r) + ",\"\"))");
        F.set("TRAINER", (r) => "=IF($B" + r + "=\"\",\"\",IFERROR(IF(" + idx("ENDING TRAINER", r) + "<>\"\"," +
            idx("ENDING TRAINER", r) + ",IF(" + idx("MIDDLE TRAINER", r) + "<>\"\"," + idx("MIDDLE TRAINER", r) + "," +
            idx("BEGINNING TRAINER", r) + ")),\"\"))");
        F.set("COUNTED AS", (r) => "=IF($B" + r + "=\"\",\"\",IF(OR(" + st(r) + "=\"ABSENT\"," + st(r) + "=\"OFF\"," + st(r) +
            "=\"ON LEAVE\")," + st(r) + ",IF(ISNUMBER($G" + r + "),IF(" + mins(r) + ">480,\"ABSENT\",\"TARDY\"),IF(" + st(r) +
            "=\"TARDY\",\"TARDY\",\"\"))))");
        F.set("HOURS MISSED", (r) => "=IF($H" + r + "=\"\",\"\",IF($H" + r + "=\"ABSENT\",8,IF($H" + r + "=\"OFF\",0,IF($H" + r +
            "=\"ON LEAVE\",IF(" + leaveYes + ",8,0),IF(ISNUMBER($G" + r + "),MAX(0,MIN(8,(" + mins(r) + "-360)/60)),\"\")))))");
        F.set("HOURS PAUSED", (r) => "=IF($H" + r + "=\"\",\"\",IF(AND(OR($H" + r + "=\"OFF\",AND($H" + r + "=\"ON LEAVE\",NOT(" +
            leaveYes + "))),ISNUMBER($A" + r + "),WEEKDAY($A" + r + ",2)<=5),8,0))");
        F.set("FLAG", (r) => "=IF($B" + r + "=\"\",\"\",IF(NOT(ISNUMBER($A" + r + ")),\"Type the DATE\",IF(ISNA(" + m(r) +
            "),\"Badge not on PIT TRACKER\",IF(AND(" + st(r) + "<>\"\"," + st(r) + "<>\"TARDY\"," + st(r) + "<>\"ABSENT\"," + st(r) +
            "<>\"OFF\"," + st(r) + "<>\"ON LEAVE\"),\"Pick STATUS from the list\",IF(AND(" + st(r) + "=\"TARDY\",ISNUMBER($G" + r + ")," +
            mins(r) + ">480),\"After 8:00 AM: counted as ABSENT (8 hrs)\",IF(AND(" + st(r) + "=\"TARDY\",NOT(ISNUMBER($G" + r +
            "))),\"Type ARRIVAL TIME\",IF(AND(" + st(r) + "=\"TARDY\"," + mins(r) + "<=360),\"6:00 AM or earlier: not late?\",IF(AND(" +
            st(r) + "=\"ABSENT\",ISNUMBER($G" + r + ")," + mins(r) + "<=480),\"Arrived by 8:00 AM: TARDY?\",IF(" + st(r) +
            "=\"\",IF(ISNUMBER($G" + r + "),\"Pick STATUS (counted from the time)\",\"Pick STATUS\"),IF(COUNTIFS($B$2:$B$" + last +
            ",$B" + r + ",$A$2:$A$" + last + ",$A" + r + ")>1,\"Same badge and date twice\",\"\")))))))))");
        F.forEach((f, h) => {
            const j = ATH.indexOf(h);
            writeFormulas(ws, 1, j, AT_N, f);
        });
        AT = workbook.addTable(ws.getRangeByIndexes(0, 0, AT_N + 1, ATH.length), true);
        AT.setName("AttendanceLog");
        AT.setPredefinedTableStyle("TableStyleLight1");
        ATH.forEach((h, j) => {
            styleHead(ws.getRangeByIndexes(0, j, 1, 1), ATIN.indexOf(h) >= 0 ? DKGREEN : GREEN);
            ws.getRangeByIndexes(0, j, 1, 1).getFormat().setColumnWidth([11, 10, 22, 18, 15, 12, 11, 12, 9, 9, 34, 30, 40][j] * 6.5);
        });
        ws.getRangeByIndexes(0, 0, 1, ATH.length).getFormat().setRowHeight(40);
        ws.getRangeByIndexes(1, 0, AT_N, 1).setNumberFormat(DATEF);
        ws.getRangeByIndexes(1, 6, AT_N, 1).setNumberFormat("h:mm AM/PM");
        ws.getRangeByIndexes(1, 11, AT_N, 2).getFormat().setWrapText(true);
        setList(ws.getRangeByIndexes(1, 1, AT_N, 1), "=" + tr("BADGE"));
        setList(ws.getRangeByIndexes(1, 5, AT_N, 1), attStatusSrc);
        ws.getFreezePanes().freezeAt("A1:B1");
        ws.setTabColor("#1F4E78");
        const ca = "H2:H" + last;
        addCF(ws, ca, "H2=\"ABSENT\"", "red", true, "bottom", false);
        addCF(ws, ca, "H2=\"TARDY\"", "yellow", false, "bottom", false);
        addCF(ws, ca, "H2=\"OFF\"", "gray", false, "bottom", false);
        addCF(ws, ca, "H2=\"ON LEAVE\"", "purple", false, "bottom", false);
        addCF(ws, "K2:K" + last, "K2<>\"\"", "orange", true, "bottom", false);
        addCF(ws, "I2:I" + last, "AND(ISNUMBER(I2),I2>0)", "yellow", false, "bottom", false);
        addCF(ws, "J2:J" + last, "AND(ISNUMBER(J2),J2>0)", "gray", false, "bottom", false);
        out.push("ATTENDANCE tab added (2,000 rows)");
    }
    const at = memo((h) => colRange(AT, h));
    // ================= 5. TTT CHECKLIST tab =================
    const STEPS = [
        "1 CERTIFIED ON THE PIT(S) THEY WILL TRAIN ON (prerequisite)",
        "2 SHOWN WHERE THE PIT SAFETY TRAINING MATERIALS ARE (supply chain intranet safety page) AND REVIEWED THEM ALL",
        "3 CLASSROOM: TABLE OF CONTENTS (New Equipment Training, Bi-Annual Recertification, Post-accident / Near Miss / Unsafe operation)",
        "4 CLASSROOM: TRAINING GUIDE",
        "5 CLASSROOM: PROPER DOCUMENTATION AND TIMEFRAME RECOMMENDATIONS FOR EACH SECTION",
        "6 CLASSROOM: PIT SAFETY VIDEO",
        "7 CLASSROOM: POWERED INDUSTRIAL TRUCK SAFETY GUIDELINES",
        "8 CLASSROOM: SAFETY TEST",
        "9 CLASSROOM: TRAINERS GUIDE ON CONDUCTING OPERATOR EVALUATION",
        "10 CLASSROOM: NEW OPERATOR SKILLS EVALUATION",
        "11 CLASSROOM: 30-60-90 DAY EVALUATION",
        "12 CLASSROOM: RECERTIFICATION EVALUATIONS (incl. Non-Production Associate versions)",
        "13 CLASSROOM: SAFETY CAGE AND HARNESS (FORKLIFT ONLY)",
        "14 CLASSROOM: NEW EQUIPMENT TRAINING GUIDE AND SIGN OFF",
        "15 OBSERVATION OF SAFE LIFTING TECHNIQUES",
        "16 OBSERVED ALL HANDS-ON EVALUATION AND RECERTIFICATION PROCESSES",
        "17 DEMONSTRATED CLASSROOM, HANDS-ON EVALUATION AND RECERTIFICATION WITH NEW OPERATORS (certified trainer present)",
        "18 NEW-OPERATOR TRAINEE DOCUMENT SIGNED BY TRAINER, TRAINEE AND SUPERVISOR (with the truck type trained on)"
    ];
    const TTH = ["BADGE", "NAME", "TEAM", "TRAINING FOR", "TRACK", "CERTIFIED TRAINER"].concat(STEPS)
        .concat(["STEPS DONE", "STEPS NEEDED", "PROGRESS", "COMPLETE", "LAST STEP DATE", "NOTES"]);
    const TTIN = ["BADGE", "TRACK", "CERTIFIED TRAINER", "NOTES"].concat(STEPS);
    const TT0 = 6; // header row
    const TT_N = 200;
    let TTb = workbook.getTable("TTTChecklist");
    if (!TTb) {
        if (workbook.getWorksheet("TTT CHECKLIST")) {
            throw new Error("A tab named TTT CHECKLIST already exists without the table. Rename it, then run again.");
        }
        const ws = workbook.addWorksheet("TTT CHECKLIST");
        const ta = workbook.getWorksheet("TRAINER AUDIT");
        placeAfter(ws, ta ? "TRAINER AUDIT" : "ATTENDANCE");
        ws.getRange("A1").setValue("TRAIN THE TRAINER CHECKLIST  (ADUSA Distribution Center Train the Trainer Process for PIT Trainers)");
        ws.getRange("A1").getFormat().getFont().setBold(true);
        ws.getRange("A1").getFormat().getFont().setSize(14);
        ws.getRange("A1").getFormat().getFont().setColor("#375623");
        const notes = [
            "One row per TRAIN THE TRAINER trainee (HIRE TYPE on PIT TRACKER). Pick BADGE and TRACK (PALLET JACK, FORKLIFT or BOTH), " +
                "then type the date each step is done. Step 13 is forklift only (grey and not needed for PALLET JACK). Classroom steps " +
                "3-14: review only the documents for the truck type they will train.",
            "Trainers Guide on Conducting a PIT Operator Evaluation: review the form first; record start and end times; minimum 20 " +
                "minutes per observation; mark Yes / No for each section; comments are required for every behavioral opportunity; ask " +
                "the knowledge questions; pass corrective actions to leadership; trainer and operator both sign; file the evaluation.",
            "COMPLETE shows when every needed step has a date. It does not change PIT STATUS or COMP STATUS: set those to COMPLETED " +
                "on PIT TRACKER as usual."
        ];
        notes.forEach((t, i) => {
            const rg = ws.getRangeByIndexes(1 + i, 0, 1, 14);
            rg.getCell(0, 0).setValue(t);
            rg.merge(false);
            rg.getFormat().setWrapText(true);
            rg.getFormat().setVerticalAlignment(ExcelScript.VerticalAlignment.top);
            rg.getFormat().setRowHeight(48);
            if (i === 1) {
                rg.getFormat().getFont().setItalic(true);
                rg.getFormat().getFont().setColor("#1F4E78");
            }
        });
        ws.getRangeByIndexes(TT0 - 1, 0, 1, TTH.length).setValues([TTH]);
        const c = (h) => letter(TTH.indexOf(h));
        const s1 = c(STEPS[0]);
        const s18 = c(STEPS[17]);
        const s13 = c(STEPS[12]);
        const m = (r) => "MATCH($A" + r + "," + tr("BADGE") + ",0)";
        const pj = (r) => "UPPER(TRIM($" + c("TRACK") + r + "))=\"PALLET JACK\"";
        const F = new Map();
        ["NAME", "TEAM", "TRAINING FOR"].forEach((h) => {
            F.set(h, (r) => "=IF($A" + r + "=\"\",\"\",IFERROR(INDEX(" + tr(h) + "," + m(r) + ")&\"\",\"\"))");
        });
        F.set("STEPS DONE", (r) => "=IF($A" + r + "=\"\",\"\",COUNT($" + s1 + r + ":$" + s18 + r + ")-IF(" + pj(r) + ",COUNT($" +
            s13 + r + "),0))");
        F.set("STEPS NEEDED", (r) => "=IF($A" + r + "=\"\",\"\",IF(" + pj(r) + ",17,18))");
        F.set("PROGRESS", (r) => "=IF($A" + r + "=\"\",\"\",$" + c("STEPS DONE") + r + "&\" of \"&$" + c("STEPS NEEDED") + r + ")");
        F.set("COMPLETE", (r) => "=IF($A" + r + "=\"\",\"\",IF(TRIM($" + c("TRACK") + r + ")=\"\",\"Pick TRACK\",IF($" +
            c("STEPS DONE") + r + ">=$" + c("STEPS NEEDED") + r + ",\"COMPLETE\",\"IN PROGRESS\")))");
        F.set("LAST STEP DATE", (r) => "=IF(OR($A" + r + "=\"\",COUNT($" + s1 + r + ":$" + s18 + r + ")=0),\"\",MAX($" + s1 + r +
            ":$" + s18 + r + "))");
        F.forEach((f, h) => {
            writeFormulas(ws, TT0, TTH.indexOf(h), TT_N, f);
        });
        TTb = workbook.addTable(ws.getRangeByIndexes(TT0 - 1, 0, TT_N + 1, TTH.length), true);
        TTb.setName("TTTChecklist");
        TTb.setPredefinedTableStyle("TableStyleLight1");
        TTH.forEach((h, j) => {
            const hc = ws.getRangeByIndexes(TT0 - 1, j, 1, 1);
            styleHead(hc, TTIN.indexOf(h) >= 0 ? DKGREEN : GREEN);
            hc.getFormat().setColumnWidth(6.5 * (h === "BADGE" ? 10 : ["NAME", "TEAM", "TRAINING FOR"].indexOf(h) >= 0 ? 20 :
                ["TRACK", "PROGRESS", "COMPLETE"].indexOf(h) >= 0 ? 13 : h === "CERTIFIED TRAINER" ? 16 : h === "NOTES" ? 40 : 12));
        });
        ws.getRangeByIndexes(TT0 - 1, 0, 1, TTH.length).getFormat().setRowHeight(120);
        ws.getRangeByIndexes(TT0, TTH.indexOf(STEPS[0]), TT_N, 18).setNumberFormat(DATEF);
        ws.getRangeByIndexes(TT0, TTH.indexOf("LAST STEP DATE"), TT_N, 1).setNumberFormat(DATEF);
        setList(ws.getRangeByIndexes(TT0, 0, TT_N, 1), "=" + tr("BADGE"));
        setList(ws.getRangeByIndexes(TT0, TTH.indexOf("TRACK"), TT_N, 1), tttTrackSrc);
        setList(ws.getRangeByIndexes(TT0, TTH.indexOf("CERTIFIED TRAINER"), TT_N, 1), trainersSrc);
        ws.getFreezePanes().freezeAt("A1:B" + TT0);
        ws.setTabColor("#F9B872");
        const r0 = TT0 + 1;
        const r1 = TT0 + TT_N;
        addCF(ws, s13 + r0 + ":" + s13 + r1, "UPPER(TRIM($" + c("TRACK") + r0 + "))=\"PALLET JACK\"", "gray", false, "bottom", false);
        addCF(ws, s1 + r0 + ":" + s18 + r1, "ISNUMBER(" + s1 + r0 + ")", "green", false, "bottom", false);
        addCF(ws, s1 + r0 + ":" + s18 + r1, "AND($A" + r0 + "<>\"\"," + s1 + r0 + "=\"\")", "ltred", false, "bottom", false);
        const cp = c("COMPLETE");
        addCF(ws, cp + r0 + ":" + cp + r1, cp + r0 + "=\"COMPLETE\"", "green", true, "bottom", false);
        addCF(ws, cp + r0 + ":" + cp + r1, cp + r0 + "=\"IN PROGRESS\"", "yellow", false, "bottom", false);
        addCF(ws, cp + r0 + ":" + cp + r1, cp + r0 + "=\"Pick TRACK\"", "ltred", true, "bottom", false);
        out.push("TTT CHECKLIST tab added (18 steps, 200 rows)");
    }
    const tt = memo((h) => colRange(TTb, h));
    // ================= 6. PIT TRACKER formulas (rewritten every run; same result each time) =================
    const ENDED = ["COMPLETED", "TERMINATED", "JOB CHANGED"];
    const xhire = (r) => "OR(TRIM(" + X("HIRE TYPE", r) + ")=\"CROSSTRAIN\",TRIM(" + X("HIRE TYPE", r) + ")=\"" + TTT + "\")";
    const rqr = (r) => X("REQ ROW", r);
    const tf = new Map();
    tf.set("REQ KEY", (r) => "=IF(" + X("BADGE", r) + "=\"\",\"\",IF(TRIM(" + X("TRAINING FOR", r) + ")<>\"\",TRIM(" +
        X("TRAINING FOR", r) + "),IF(" + xhire(r) + ",\"\",TRIM(" + X("TEAM", r) + "))))");
    tf.set("REQ ROW", (r) => {
        const m = "MATCH(" + X("REQ KEY", r) + "," + reqTeam + ",0)";
        return "=IF(OR(" + X("BADGE", r) + "=\"\"," + X("REQ KEY", r) + "=\"\"),\"\",IFERROR(IF(COUNTIF(INDEX(" + reqAll + "," + m +
            ",0),\"X\")=0,\"\"," + m + "),\"\"))";
    });
    tf.set("REQUIRED", (r) => "=IF(OR(" + X("BADGE", r) + "=\"\"," + rqr(r) + "=\"\"),\"\",COUNTIF(INDEX(" + reqAll + "," +
        rqr(r) + ",0),\"X\"))");
    tf.set("SIGNED", (r) => "=IF(OR(" + X("BADGE", r) + "=\"\"," + rqr(r) + "=\"\"),\"\"," + EQUIP.map((e) => "(INDEX(" + reqColRange(e) + "," + rqr(r) + ")=\"X\")*(" + X("SO " + e, r) + "<>\"\")").join("+") + ")");
    tf.set("MISSING", (r) => "=IF(" + X("BADGE", r) + "=\"\",\"\",IF(" + rqr(r) + "=\"\",IF(OR(" + X("TEAM", r) + "<>\"\"," +
        xhire(r) + "),\"Pick TRAINING FOR\",\"\"),MID(" + EQUIP.map((e) => "IF(AND(INDEX(" + reqColRange(e) + "," + rqr(r) +
        ")=\"X\"," + X("SO " + e, r) + "=\"\"),\", \"&LIST!$" + reqCol(e) + "$" + (rq0 - 1) + ",\"\")").join("&") + ",3,500)))");
    tf.set("SIGN-OFF CHECK", (r) => {
        const cs = "TRIM(" + X("COMP STATUS", r) + ")";
        const tc = X("TTT CHECKLIST", r);
        return "=IF(" + X("BADGE", r) + "=\"\",\"\",IF(AND(" + cs + "=\"COMPLETED\"," + X("REQUIRED", r) + "<>\"\",N(" + X("SIGNED", r) +
            ")<N(" + X("REQUIRED", r) + ")),\"CHECK: \"&" + X("MISSING", r) + ",IF(AND(" + cs + "=\"COMPLETED\"," + tc + "<>\"\"," + tc +
            "<>\"COMPLETE\"),\"CHECK: TTT checklist \"&" + tc + ",IF(AND(" + X("REQUIRED", r) + "<>\"\"," + X("SIGNED", r) + "=" +
            X("REQUIRED", r) + "),\"All signed off\",\"\"))))";
    });
    tf.set("TTT CHECKLIST", (r) => {
        const m = "MATCH(" + X("BADGE", r) + "," + tt("BADGE") + ",0)";
        return "=IF(" + X("BADGE", r) + "=\"\",\"\",IF(TRIM(" + X("HIRE TYPE", r) + ")<>\"" + TTT + "\",\"\",IFERROR(IF(INDEX(" +
            tt("COMPLETE") + "," + m + ")=\"COMPLETE\",\"COMPLETE\",INDEX(" + tt("COMPLETE") + "," + m + ")&\" (\"&INDEX(" +
            tt("PROGRESS") + "," + m + ")&\")\"),\"Add to TTT CHECKLIST\")))";
    });
    // End of a trainee's clock: SIGN OFF DATE, else STATUS DATE once COMPLETED / TERMINATED / JOB CHANGED, else today.
    // Attendance rows after that date are not counted (Tim 12/24: no attendance tracking after completion).
    const endOf = (r) => {
        const cs = "TRIM(" + X("COMP STATUS", r) + ")";
        const ended = "OR(" + ENDED.map((e) => cs + "=\"" + e + "\"").join(",") + ")";
        return "IF(" + X("SIGN OFF DATE", r) + "<>\"\"," + X("SIGN OFF DATE", r) + ",IF(AND(" + ended + ",ISNUMBER(" +
            X("STATUS DATE", r) + ")),INT(" + X("STATUS DATE", r) + "),TODAY()))";
    };
    tf.set("HOURS MISSED", (r) => "=IF(" + X("BADGE", r) + "=\"\",\"\",SUMIFS(" + at("HOURS MISSED") + "," + at("BADGE") +
        "," + X("BADGE", r) + "," + at("DATE") + ",\"<\"&(INT(" + endOf(r) + ")+1))+N(" + X("HOURS MISSED BEFORE V6", r) + "))");
    tf.set("HOURS BEHIND", (r) => "=IF(" + X("BADGE", r) + "=\"\",\"\",N(" + X("HOURS MISSED", r) + "))");
    tf.set("PIT HOURS", (r) => {
        const endx = endOf(r);
        const hd = X("HIRE DATE", r);
        return "=IF(OR(" + X("BADGE", r) + "=\"\"," + hd + "=\"\"),\"\",MAX(0,MAX(0,NETWORKDAYS(" + hd + "+1," + endx + "))*8-SUMIFS(" +
            at("HOURS PAUSED") + "," + at("BADGE") + "," + X("BADGE", r) + "," + at("DATE") + ",\">=\"&(" + hd + "+1)," + at("DATE") +
            ",\"<\"&(INT(" + endx + ")+1))))";
    });
    tf.set("LAST ATTENDANCE", (r) => {
        const md = "MAXIFS(" + at("DATE") + "," + at("BADGE") + "," + X("BADGE", r) + ")";
        return "=IF(" + X("BADGE", r) + "=\"\",\"\",IFERROR(LOOKUP(2,1/((" + at("BADGE") + "=" + X("BADGE", r) + ")*(" + at("DATE") + "=" +
            md + ")*(" + at("COUNTED AS") + "<>\"\"))," + at("COUNTED AS") + ")&\" \"&TEXT(" + md + ",\"m/d/yyyy\"),\"\"))";
    });
    tf.forEach((f, h) => fillFormulas(T, h, f));
    out.push("PIT TRACKER: formulas updated (HOURS MISSED from ATTENDANCE, HOURS BEHIND = HOURS MISSED, PIT HOURS pauses " +
        "OFF / ON LEAVE, TRIPLE JACK, TRAIN THE TRAINER, LAST ATTENDANCE, TTT CHECKLIST)");
    // ================= 7. CORRECTIONS LOG: time is reference only =================
    const GS = G.getWorksheet();
    const gL = memo((h) => colLetter(G, h));
    const Y = (h, r) => "$" + gL(h) + r;
    if (KEEP_OLD_TIME_FAILS) {
        const gb = G.getRangeBetweenHeaderAndTotal();
        const gv = gb.getValues();
        const gh = heads(G);
        const iss = [1, 2, 3, 4].map((k) => gh.indexOf("ISSUE " + k));
        const kept = [];
        gv.forEach((row, r) => {
            if (blank(row[gh.indexOf("BADGE")]) || upper(row[gh.indexOf("OVER TIME")]) !== "OVER" ||
                upper(row[gh.indexOf("RESULT")]) !== "AUTO FAIL") {
                return;
            }
            if (iss.some((j) => upper(row[j]).indexOf("AUTO FAIL") >= 0)) {
                return;
            }
            const free = iss.find((j) => blank(row[j])) ?? -1;
            if (free >= 0) {
                gb.getCell(r, free).setValue(OLD_TIME_MARK);
            }
            kept.push(String(row[gh.indexOf("BADGE")]).trim() + " RT" + String(row[gh.indexOf("ROAD TEST #")]).trim());
        });
        if (kept.length > 0) {
            out.push("Old time-only fails kept as fails (history): " + kept.join(", ") +
                ". To pass one, clear that 'Exceeded the time limit (v5 rule...)' issue.");
        }
    }
    const lf = new Map();
    lf.set("TIME LIMIT", (r) => "=IF(" + Y("PIT TYPE", r) + "=\"\",\"\",IFERROR(INDEX(" + tlMin + ",MATCH(" + Y("PIT TYPE", r) +
        "," + tlType + ",0)),\"\"))");
    lf.set("MACHINE", (r) => "=IF(" + Y("PIT TYPE", r) + "=\"\",\"\",IFERROR(INDEX(" + tlName + ",MATCH(" + Y("PIT TYPE", r) +
        "," + tlType + ",0)),SUBSTITUTE(" + Y("PIT TYPE", r) + ",\"_\",\" \")))");
    lf.set("OVER TIME", (r) => {
        const mn = Y("MINUTES", r);
        const tl = Y("TIME LIMIT", r);
        return "=IF(" + mn + "=\"\",\"\",IF(NOT(ISNUMBER(" + tl + ")),\"NO LIMIT\",IF(" + mn + ">" + tl + ",\"OVER \"&(" + mn + "-" + tl +
            ")&\" min\",IF(" + mn + "<" + tl + ",\"UNDER \"&(" + tl + "-" + mn + ")&\" min\",\"AT LIMIT\"))))";
    });
    lf.set("AUTO FAIL", (r) => "=IF(" + Y("BADGE", r) + "=\"\",\"\",COUNTIF(" + Y("ISSUE 1", r) + ":" + Y("ISSUE 4", r) +
        ",\"*Auto Fail*\"))");
    const tcap = (r) => "IF(" + Y("MINUTES", r) + "=\"\",\"\",\"Time: \"&" + Y("MINUTES", r) + "&\" min (\"&IF(ISNUMBER(" +
        Y("TIME LIMIT", r) + "),\"limit \"&" + Y("TIME LIMIT", r) + "&\", \"&LOWER(" + Y("OVER TIME", r) + "),\"no limit\")&\")\")";
    lf.set("MACHINE RESULT", (r) => {
        const res = Y("RESULT", r);
        const cr = Y("CORRECTIONS", r);
        return "=IF(" + res + "=\"\",\"\"," + Y("MACHINE", r) + "&\": \"&IF(" + res + "=\"Auto Fail\",\"Auto Fail\",IF(N(" + Y("FAILED", r) +
            ")=1,\"Fail (\"&" + cr + "&\")\",IF(N(" + cr + ")=0,\"Pass\",\"Pass (\"&" + cr + "&\")\")))&IF(" + Y("MINUTES", r) +
            "=\"\",\"\",\" - \"&" + tcap(r) + "))";
    });
    lf.set("ROW SUMMARY", (r) => {
        const parts = ["IF(" + Y("CATEGORY", r) + "=\"\",\"\",\" | \"&" + Y("CATEGORY", r) + ")",
            "IF(" + Y("MINUTES", r) + "=\"\",\"\",\" | \"&" + tcap(r) + ")"].concat([1, 2, 3, 4].map((k) => "IF(" + Y("ISSUE " + k, r) + "=\"\",\"\",\" | \"&" + Y("ISSUE " + k, r) + ")"));
        return "=IF(N(" + Y("TESTED", r) + ")=0,\"\"," + Y("MACHINE", r) + "&\" [\"&" + Y("RESULT", r) + "&\"]\"&" + parts.join("&") + ")";
    });
    lf.forEach((f, h) => fillFormulas(G, h, f));
    setList(bodyCol(G, "PIT TYPE"), "=LIST!$" + letter(ptCol) + "$2:$" + letter(ptCol) + "$" + ptLast);
    out.push("CORRECTIONS LOG: time no longer fails a machine; OVER TIME shows OVER / UNDER; results show 'Time: x min (limit y, ...)'");
    const otc = colLetter(G, "OVER TIME");
    const gl = G.getRangeBetweenHeaderAndTotal().getRowIndex() + G.getRangeBetweenHeaderAndTotal().getRowCount();
    if (!hasCF(GS, "LEFT(" + otc + "2,4)=\"OVER\"")) {
        addCF(GS, otc + "2:" + otc + gl, "LEFT(" + otc + "2,4)=\"OVER\"", "orange", false, otc + "2=\"OVER\"", false);
        addCF(GS, otc + "2:" + otc + gl, "OR(LEFT(" + otc + "2,5)=\"UNDER\"," + otc + "2=\"AT LIMIT\")", "green", false, otc + "2=\"OVER\"", false);
    }
    const coc = colLetter(G, "COAST CERTIFIED");
    const ptl = colLetter(G, "PIT TYPE");
    if (!hasCF(GS, "Triple_Jack")) { // coast certified: the triple jack is a pallet jack (not greyed out)
        try {
            GS.getRange().getConditionalFormats().forEach((cf) => {
                if (cf.getType() === ExcelScript.ConditionalFormatType.custom &&
                    cf.getCustom().getRule().getFormula().indexOf("Pallet_Jack") >= 0) {
                    cf.getCustom().getRule().setFormula("=AND($A2<>\"\",ISERROR(SEARCH(\"Pallet_Jack\",$" + ptl + "2)),ISERROR(SEARCH(\"Triple_Jack\",$" +
                        ptl + "2)))");
                }
            });
        }
        catch (e) {
            out.push("Note: COAST CERTIFIED stays grey on Triple_Jack rows (color only)");
        }
    }
    // ================= 8. INCIDENTS equipment list =================
    setList(bodyCol(INC, "EQUIPMENT"), "=LIST!$" + letter(eqCol) + "$2:$" + letter(eqCol) + "$" + eqLast);
    // ================= 9. DASHBOARD / DAILY SUMMARY =================
    const findRow = (ws, a, b) => {
        const v = ws.getRange("A1:B200").getValues();
        return v.findIndex((x) => upper(x[0]) === a && upper(x[1]) === b) + 1; // 1-based, 0 = not found
    };
    const rowsUntil = (ws, start, stop) => {
        const v = ws.getRange("A" + (start + 1) + ":A" + (start + 80)).getValues();
        const k = v.findIndex((x) => stop === "" ? blank(x[0]) : upper(x[0]) === stop);
        return k < 0 ? 0 : start + 1 + k;
    };
    const hasA = (ws, from, to, val) => ws.getRange("A" + from + ":A" + to).getValues().some((x) => String(x[0]).trim() === val);
    // add a row before TOTAL: the TOTAL row moves down one (the row under it must be empty)
    const addBeforeTotal = (ws, head, label, cols, f) => {
        const tot = rowsUntil(ws, head, "TOTAL");
        if (tot === 0 || hasA(ws, head + 1, tot, label)) {
            return;
        }
        const lastCol = cols[cols.length - 1];
        if (ws.getRange("A" + (tot + 1) + ":" + lastCol + (tot + 1)).getValues()[0].some((x) => !blank(x))) {
            out.push("Note: " + ws.getName() + ": no room for a " + label + " row (row " + (tot + 1) + " is not empty)");
            return;
        }
        ws.getRange("A" + (tot + 1) + ":" + lastCol + (tot + 1)).copyFrom(ws.getRange("A" + tot + ":" + lastCol + tot), ExcelScript.RangeCopyType.formats);
        ws.getRange("A" + tot + ":" + lastCol + tot).copyFrom(ws.getRange("A" + (tot - 1) + ":" + lastCol + (tot - 1)), ExcelScript.RangeCopyType.formats);
        ws.getRange("A" + (tot + 1)).setValue("TOTAL");
        ws.getRange("A" + tot).setValue(label);
        for (let k = 1; k < cols.length; k++) {
            const cl = cols[k];
            const old = String(ws.getRange(cl + tot).getFormulas()[0][0]);
            if (old.toUpperCase().indexOf("SUM(") === 0 || old.toUpperCase().indexOf("=SUM(") === 0) {
                ws.getRange(cl + (tot + 1)).setFormula("=SUM(" + cl + (head + 1) + ":" + cl + tot + ")");
            }
            else if (old !== "") {
                ws.getRange(cl + (tot + 1)).setFormula(f(tot + 1, cl) === "" ? old : f(tot + 1, cl));
            }
            ws.getRange(cl + tot).setFormula(f(tot, cl));
        }
        ws.getRange("A" + (tot + 1) + ":" + lastCol + (tot + 1)).getFormat().getFont().setBold(true);
        out.push(ws.getName() + ": " + label + " row added");
    };
    const act = tr("COMP STATUS") + ",\"ACTIVE\"";
    const D = workbook.getWorksheet("DASHBOARD");
    if (D) {
        const th = findRow(D, "TEAM", "IN TRAINING");
        if (th > 0) {
            addBeforeTotal(D, th, "TRAINER", "ABCDEF", (r, cl) => {
                const t = tr("TEAM") + ",$A" + r;
                return cl === "B" ? "=COUNTIFS(" + t + "," + act + ")" : cl === "C" ? "=COUNTIFS(" + t + "," + tr("COMP STATUS") + ",\"COMPLETED\")" :
                    cl === "D" ? "=B" + r + "+C" + r : cl === "E" ? "=SUMIFS(" + tr("OPEN SAFETY RETESTS") + "," + t + "," + act + ")+SUMIFS(" +
                        tr("OPEN COACHING RETESTS") + "," + t + "," + act + ")" : "=COUNTIFS(" + t + "," + tr("COMP STATUS") + ",\"TERMINATED\")+COUNTIFS(" +
                        t + "," + tr("COMP STATUS") + ",\"JOB CHANGED\")";
            });
            const tot = rowsUntil(D, th, "TOTAL");
            if (tot > 0 && !hasCF(D, "$A" + (tot - 1) + "=\"TRAINER\"")) {
                addCF(D, "A" + (tot - 1) + ":F" + (tot - 1), "$A" + (tot - 1) + "=\"TRAINER\"", "trainer", false, "bottom", false);
            }
        }
        const eh = findRow(D, "EQUIPMENT", "IN TRAINING (PHASE)");
        if (eh > 0) {
            const e1 = rowsUntil(D, eh, "");
            if (e1 > 0 && !hasA(D, eh + 1, e1, "TRIPLE JACK")) {
                D.getRange("A" + e1 + ":D" + e1).copyFrom(D.getRange("A" + (e1 - 1) + ":D" + (e1 - 1)), ExcelScript.RangeCopyType.formats);
                D.getRange("A" + e1 + ":D" + e1).setFormulas([["TRIPLE JACK", "=COUNTIFS(" + tr("PIT PHASE") + ",\"*Triple Jack*\"," + act + ")",
                        "=COUNT(" + tr("SO TRIPLE JACK") + ")", "=SUMPRODUCT((" + tr("COMP STATUS") + "=\"ACTIVE\")*(" + tr("SO TRIPLE JACK") +
                            "=\"\")*(COUNTIFS(" + reqTeam + "," + tr("REQ KEY") + "," + reqColRange("TRIPLE JACK") + ",\"X\")>0))"]]);
                out.push("DASHBOARD: TRIPLE JACK equipment row added");
            }
        }
        const mh = findRow(D, "PIT TYPE", "TESTS LOGGED");
        if (mh > 0) {
            const lg = memo((h) => colRange(G, h));
            const mrow = (r, cl) => {
                const p = lg("PIT TYPE") + ",$A" + r;
                const m = new Map([
                    ["B", "=SUMIFS(" + lg("TESTED") + "," + p + ")"], ["C", "=SUMIFS(" + lg("CORRECTIONS") + "," + p + ")"],
                    ["D", "=IF(B" + r + "=0,\"\",C" + r + "/B" + r + ")"], ["E", "=COUNTIFS(" + p + "," + lg("AUTO FAIL") + ",\">0\")"],
                    ["F", "=COUNTIFS(" + p + "," + lg("OVER TIME") + ",\"OVER*\")"], ["G", "=COUNTIFS(" + p + "," + lg("CATEGORY") + ",\"Clean Pass\")"],
                    ["H", "=IFERROR(AVERAGEIFS(" + lg("MINUTES") + "," + p + "),\"\")"],
                    ["I", "=IFERROR(INDEX(" + tlMin + ",MATCH($A" + r + "," + tlType + ",0)),\"\")"], ["J", "=SUMIFS(" + lg("FAILED") + "," + p + ")"],
                    ["K", "=IF(B" + r + "=0,\"\",J" + r + "/B" + r + ")"], ["L", "=COUNTIFS(" + p + "," + lg("RETEST") + ",\"Open\")"]
                ]);
                return m.has(cl) ? m.get(cl) : "";
            };
            addBeforeTotal(D, mh, "Triple_Jack", "ABCDEFGHIJKL", (r, cl) => (cl === "D" || cl === "K") && upper(D.getRange("A" + r).getValues()[0][0]) === "TOTAL" ?
                (cl === "D" ? "=IF(B" + r + "=0,\"\",C" + r + "/B" + r + ")" : "=IF(B" + r + "=0,\"\",J" + r + "/B" + r + ")") : mrow(r, cl));
            const mt = rowsUntil(D, mh, "TOTAL");
            for (let r = mh + 1; r < mt; r++) {
                D.getRange("F" + r).setFormula(mrow(r, "F"));
                D.getRange("I" + r).setFormula(mrow(r, "I"));
            }
            D.getRange("F" + mh).setValue("OVER TIME (info)");
        }
        // v6 block H3:I11
        if (upper(D.getRange("H3").getValues()[0][0]) !== "ATTENDANCE / TRAIN THE TRAINER") {
            if (D.getRange("H3:I11").getValues().some((x) => x.some((y) => !blank(y)))) {
                out.push("Note: DASHBOARD H3:I11 is not empty, attendance counts not added");
            }
            else {
                const d30 = at("DATE") + ",\">=\"&(TODAY()-30)";
                const rows = [["ATTENDANCE / TRAIN THE TRAINER", "COUNT"],
                    ["Tardies (last 30 days)", "=COUNTIFS(" + at("COUNTED AS") + ",\"TARDY\"," + d30 + ")"],
                    ["Absences (last 30 days)", "=COUNTIFS(" + at("COUNTED AS") + ",\"ABSENT\"," + d30 + ")"],
                    ["Hours missed (last 30 days)", "=SUMIFS(" + at("HOURS MISSED") + "," + d30 + ")"],
                    ["Tardies (all time)", "=COUNTIFS(" + at("COUNTED AS") + ",\"TARDY\")"],
                    ["Absences (all time)", "=COUNTIFS(" + at("COUNTED AS") + ",\"ABSENT\")"],
                    ["Attendance rows to check (FLAG)", "=COUNTIF(" + at("FLAG") + ",\"?*\")"],
                    ["Train the Trainer (active)", "=COUNTIFS(" + tr("HIRE TYPE") + ",\"" + TTT + "\"," + tr("COMP STATUS") + ",\"ACTIVE\")"],
                    ["TTT checklists COMPLETE", "=COUNTIF(" + tt("COMPLETE") + ",\"COMPLETE\")"]];
                D.getRange("H3:I11").setFormulas(rows);
                styleHead(D.getRange("H3:I3"), GREEN);
                D.getRange("H4:H11").getFormat().getFont().setBold(true);
                D.getRange("I4:I11").getFormat().getFill().setColor("#E2EFDA");
                addCF(D, "I4:I9", "AND(ISNUMBER(I4),I4>0)", "yellow", false, "bottom", false);
                out.push("DASHBOARD: attendance and TTT counts added at H3");
            }
        }
    }
    const DS = workbook.getWorksheet("DAILY SUMMARY");
    if (DS) {
        const th = findRow(DS, "TEAM", "IN TRAINING");
        if (th > 0) {
            addBeforeTotal(DS, th, "TRAINER", "ABCDEF", (r, cl) => {
                const b = tr("TEAM") + ",$A" + r;
                return cl === "B" ? "=COUNTIFS(" + b + "," + act + ")" : cl === "C" ? "=COUNTIFS(" + b + "," + act + "," + tr("PIT PHASE") +
                    ",\"Campus*\")" : cl === "D" ? "=COUNTIFS(" + b + "," + act + "," + tr("PIT PHASE") + ",\"<>Campus*\")" : cl === "E" ?
                    "=COUNTIFS(" + b + "," + tr("PIT STATUS") + ",\"ON LEAVE\")" : "=COUNTIFS(" + b + "," + tr("SIGN OFF DATE") + ",TODAY())";
            });
            const tot = rowsUntil(DS, th, "TOTAL");
            if (tot > 0 && !hasCF(DS, "$A" + (tot - 1) + "=\"TRAINER\"")) {
                addCF(DS, "A" + (tot - 1) + ":F" + (tot - 1), "$A" + (tot - 1) + "=\"TRAINER\"", "trainer", false, "bottom", false);
            }
        }
    }
    // ================= 10. colors: TRAINER team, TRAIN THE TRAINER hire type, new tracker columns =================
    const tl = trLast;
    const vis = "A2:" + colLetter(T, "NOTES") + tl;
    const teamL = colLetter(T, "TEAM");
    const hireL = colLetter(T, "HIRE TYPE");
    if (!hasCF(TS, "=\"TRAINER\")")) {
        addCF(TS, vis, "AND($A2<>\"\",OR(TRIM($" + teamL + "2)=\"TRAINER\"))", "trainer", false, "\"SUPERVISOR\"", false);
        SPILL.forEach((sn) => {
            const ws = workbook.getWorksheet(sn);
            if (ws) {
                try {
                    addCF(ws, vis, "AND($A2<>\"\",OR(TRIM($" + teamL + "2)=\"TRAINER\"))", "trainer", false, "\"SUPERVISOR\"", false);
                }
                catch (e) {
                    out.push("Note: TRAINER color not added on " + sn + " (sheet locked)");
                }
            }
        });
        const ic = colLetter(INC, "TEAM");
        const il = INC.getRange().getRowIndex() + INC.getRange().getRowCount();
        addCF(INC.getWorksheet(), "A2:" + letter(INC.getRange().getColumnCount() - 1) + il, "AND($" + colLetter(INC, "BADGE") +
            "2<>\"\",OR(TRIM($" + ic + "2)=\"TRAINER\"))", "trainer", false, "\"SUPERVISOR\"", false);
        const tc = letter(lcol("TEAM", 0));
        addCF(LIST, tc + "2:" + tc + "41", "OR(TRIM(" + tc + "2)=\"TRAINER\")", "trainer", false, "\"SUPERVISOR\"", false);
        const qc = reqCol(heads(RQ)[0]);
        addCF(LIST, qc + "2:" + qc + rq1, "OR(TRIM(" + qc + "2)=\"TRAINER\")", "trainer", false, "\"SUPERVISOR\"", false);
    }
    if (!hasCF(TS, "=\"" + TTT + "\"")) {
        addCF(TS, hireL + "2:" + hireL + tl, "TRIM(" + hireL + "2)=\"" + TTT + "\"", "ttt", true, "\"CROSSTRAIN\"", false);
        SPILL.forEach((sn) => {
            const ws = workbook.getWorksheet(sn);
            if (ws) {
                try {
                    addCF(ws, hireL + "2:" + hireL + tl, "TRIM(" + hireL + "2)=\"" + TTT + "\"", "ttt", true, "\"CROSSTRAIN\"", false);
                }
                catch (e) {
                    out.push("Note: TTT color not added on " + sn + " (sheet locked)");
                }
            }
        });
    }
    const onHold = "=\"ON HOLD\")";
    const so = colLetter(T, "SO TRIPLE JACK");
    const rqL = colLetter(T, "REQ ROW");
    const reqTJ = "INDEX(LIST!$" + reqCol("TRIPLE JACK") + "$" + rq0 + ":$" + reqCol("TRIPLE JACK") + "$" + rq1 + ",$" + rqL + "2)";
    if (!hasCF(TS, reqCol("TRIPLE JACK") + "$" + rq0 + ":$" + reqCol("TRIPLE JACK"))) {
        const rg = so + "2:" + so + tl;
        addCF(TS, rg, "AND($A2<>\"\",$" + rqL + "2<>\"\",IFERROR(" + reqTJ + "<>\"X\",FALSE))", "gray", false, onHold, true);
        addCF(TS, rg, "AND($A2<>\"\",$" + rqL + "2<>\"\"," + so + "2=\"\",IFERROR(" + reqTJ + "=\"X\",FALSE))", "ltred", false, onHold, true);
        addCF(TS, rg, "AND($A2<>\"\",$" + rqL + "2<>\"\"," + so + "2<>\"\",IFERROR(" + reqTJ + "=\"X\",FALSE))", "green", false, onHold, true);
        const la = colLetter(T, "LAST ATTENDANCE");
        addCF(TS, la + "2:" + la + tl, "OR(LEFT(" + la + "2,3)=\"OFF\",LEFT(" + la + "2,8)=\"ON LEAVE\")", "gray", false, onHold, true);
        addCF(TS, la + "2:" + la + tl, "LEFT(" + la + "2,5)=\"TARDY\"", "yellow", false, onHold, true);
        addCF(TS, la + "2:" + la + tl, "LEFT(" + la + "2,6)=\"ABSENT\"", "red", false, onHold, true);
        const tc = colLetter(T, "TTT CHECKLIST");
        addCF(TS, tc + "2:" + tc + tl, tc + "2<>\"\"", "yellow", false, onHold, true);
        addCF(TS, tc + "2:" + tc + tl, tc + "2=\"Add to TTT CHECKLIST\"", "ltred", true, onHold, true);
        addCF(TS, tc + "2:" + tc + tl, tc + "2=\"COMPLETE\"", "green", true, onHold, true);
    }
    // ================= 11. HOW TO USE (DAILY) =================
    const H = workbook.getWorksheet("HOW TO USE (DAILY)");
    if (H) {
        const hr = H.getRange("B1:B200");
        const hv = hr.getValues().map((x) => String(x[0]));
        const swap = [
            ["   BADGE, NAME, TEAM, SCH, HIRE TYPE", "   BADGE, NAME, TEAM, SCH, HIRE TYPE (New Hire, Rehire, INTERNAL TRANSFER, CROSSTRAIN or TRAIN THE TRAINER), HIRE DATE (day 1)"],
            ["   TRAINING FOR: only when", "   TRAINING FOR: only when TEAM is SUPERVISOR, MANAGER or TRAINER (pick the job they train for) or HIRE TYPE is CROSSTRAIN / TRAIN THE TRAINER (pick the machine). Leave blank for everyone else."],
            ["   CROSSTRAIN: TEAM =", "   CROSSTRAIN: TEAM = the team they are on, HIRE TYPE = CROSSTRAIN, TRAINING FOR = the one machine (TRIPLE JACK is crosstrain only). TRAIN THE TRAINER: same, then add them on the TTT CHECKLIST tab."],
            ["Missed time:", "Not on time? Add ONE row on the ATTENDANCE tab (see ATTENDANCE at the bottom). Do not type on PIT TRACKER: HOURS MISSED adds itself up."],
            ["Made up time:", "Hours are not made up (v6). HOURS BEHIND = HOURS MISSED."],
            ["The flow switches PIT STATUS from ON SCHEDULE", "The flow switches PIT STATUS from ON SCHEDULE to IN PROGRESS when HOURS BEHIND (= HOURS MISSED) reaches 8."],
            ["Any 'Auto Fail' issue, or going over the time limit", "Any 'Auto Fail' issue fails that machine. TIME LIMIT (v6) is reference only: going over is NOT an auto fail and NOT a correction; pass / fail on time is the trainer's call. The log shows OVER TIME (example OVER 2 min); PIT TRACKER shows 'Time: 27 min (limit 25, over 2 min)'. TRIPLE JACK: crosstrain only, end rider form and rules."]
        ];
        swap.forEach((p) => {
            const k = hv.findIndex((x) => x.indexOf(p[0]) === 0 && x !== p[1]);
            if (k >= 0) {
                hr.getCell(k, 0).setValue(p[1]);
                hv[k] = p[1];
            }
        });
        if (hv.indexOf("ATTENDANCE (only days a trainee is NOT on time)") < 0) {
            let last = 0;
            hv.forEach((x, i) => { if (x.trim() !== "") {
                last = i;
            } });
            const headRow = hv.findIndex((x) => x.indexOf("INCIDENTS (") === 0);
            const autoRow = hv.findIndex((x) => x.indexOf("STATUS turns Complete") === 0);
            const plainRow = headRow + 1;
            const add = [["", ""],
                ["ATTENDANCE (only days a trainee is NOT on time)", "h"],
                ["Shift 6:00 AM to 2:30 PM = 8 training hours. On time = no row. Tab: ATTENDANCE, next empty row: DATE, BADGE, STATUS, ARRIVAL TIME (tardy only), REASON (OFF / ON LEAVE), NOTES.", "p"],
                ["TARDY: arrived 6:01 to 8:00. Hours missed = arrival minus 6:00 (7:15 = 1.25). ABSENT: after 8:00 or no show = 8 hours. TARDY with a time after 8:00 counts as ABSENT and FLAG says so.", "p"],
                ["OFF (scheduled day off) and ON LEAVE: 0 hours missed, and the weekday comes off PIT HOURS (the clock pauses). LIST setting 'Leave counts as missed hours?' = NO (Tim confirmed 12/23); YES makes ON LEAVE 8 hours missed.", "p"],
                ["NAME, TEAM, TRAINER, COUNTED AS, HOURS MISSED, HOURS PAUSED and FLAG fill by themselves. Fix anything FLAG lists. PIT TRACKER: HOURS MISSED total, LAST ATTENDANCE. No Teams messages.", "a"],
                ["", ""],
                ["TRAIN THE TRAINER (TTT CHECKLIST tab)", "h"],
                ["One row per TRAIN THE TRAINER trainee: BADGE, TRACK (PALLET JACK, FORKLIFT or BOTH), CERTIFIED TRAINER, then the date each of the 18 steps is done. Step 13 is forklift only.", "p"],
                ["PROGRESS shows '12 of 17'. PIT TRACKER TTT CHECKLIST shows progress or COMPLETE; then sign them off as usual. SIGN-OFF CHECK warns if COMPLETED is set first.", "a"]];
            add.forEach((p, i) => {
                const c = H.getRange("B" + (last + 2 + i));
                c.setValue(p[0]);
                const src = p[1] === "h" ? headRow : p[1] === "a" ? autoRow : plainRow;
                if (p[1] !== "" && src >= 0) {
                    c.copyFrom(H.getRange("B" + (src + 1)), ExcelScript.RangeCopyType.formats);
                }
            });
            out.push("HOW TO USE (DAILY): updated for v6");
        }
    }
    out.push("Done. Next: paste the v6 StampAndNotify script over the old one, then turn the flow back on.");
    return out;
}
