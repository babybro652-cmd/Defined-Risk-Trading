---
name: excel-office-scripts
description: Rules and test method for writing Excel Online Office Scripts (TypeScript, ExcelScript API) and the Power Automate flows that run them, learned on Tim's PIT tracker v6 (12/24). Use for any work Excel script, PIT tracker change, Power Automate "Run script" step, or when Tim reports an Office Scripts error (aliasing, request/response too large, parse errors, locked ranges). Triggers on "run skill excel-office-scripts", "Office Script", "Excel script", "Power Automate", "PIT tracker", "StampAndNotify", "ImportFromV5".
argument-hint: "[script name or the error Tim saw]"
---

# Excel Online Office Scripts + Power Automate

Owner: the personal agent (day-job help). Files: `personal/work/` (scripts `*.ts` + `*.txt`, builders
`build_pit_tracker_v*.py`, walkthroughs `pit-power-automate-walkthrough-v*.md/.docx`, mock harness `pit_v6_test/`).
Every rule below cost Tim a failed run at least once.

## Privacy (first)

- **Never put trainee data in the repo**: no real names, badges, hours, incidents, screenshots of the live tracker.
  Test only on fake workbooks (the builders' `--test` / `--qa` modes, `paste_v5.py --custom`). If Tim pastes real
  rows to debug, use them in the scratchpad only and summarize without names.
- **ADUSA rule:** work / company files stay out of everything else. Never open them in Drive for DRT, content or
  any other business task, and never quote them in public copy. Stay out of the employer's systems unless Tim
  pastes content in himself (personal.md rule 2).

## Language rules (Office Scripts is stricter TypeScript)

1. **No function types inside generic arguments.** `new Map<string, (r: Row) => Cell>()` fails to parse. Declare a
   top-level interface and use it: `interface RowFn { (r: Row): Cell; }` then `new Map<string, RowFn>()`.
2. **Never store ExcelScript objects** (Worksheet, Range, Table, ...) in object literals, arrays, Maps or interface
   fields. Error: "Aliasing or assignment of Office Scripts APIs is not allowed". Store the NAME (or address) and
   re-get it where you use it: `{ sheet: ws.getName() }` then `workbook.getWorksheet(p.sheet)`. Passing them as
   function arguments and local `const` variables is fine.
3. Explicit types everywhere (`const n: number = ...`); no `any`. Keep `type Cell = string | number | boolean`.
4. `function main(workbook: ExcelScript.Workbook): string[]` returning a short summary list works well: Tim sees it
   in the editor and Power Automate gets it as output.

## Size limits (Excel Online, about 5 MB each way)

- **Reads: at most 500 rows per getValues / getFormulas call** (and about 10,000 cells). Response limit ~5 MB.
  Read big tables in pieces (`readRows` in `ImportFromV5.ts`).
- **Writes: at most 150 rows per setValues / setFormulas call**, and keep text per call well under the limit
  (`WRITE_CHARS` 1.5M). Request limit ~5 MB. Queued writes add up until the next read, so do a small read
  between chunks to flush them: `ws.getRange("A1").getValues()` (`writeRows` / `flush` in `ImportFromV5.ts`).
- **Never look up a header or position per row.** Find header columns once (one read of the header row), cache the
  index map, then loop over arrays in memory. Per-row `getRange().getValues()` calls overflowed the response limit
  on 12/24 and are slow.
- Get a range's position from `getAddress()` once instead of four separate getRowIndex/getColumnIndex/... calls.

## Locked and spill ranges

- Live-copy tabs fed by spill formulas (FILTER etc.) can refuse `setColumnHidden`, formats, or writes. Wrap those
  calls in try/catch, record a "skipped <tab>: <message>" line in the summary, and keep going. Never let a cosmetic
  step stop the run.
- Don't write into a spill range; write to its source table.

## Design

- **Idempotent:** running twice gives the same result (match by key / row position, never append blindly). Say
  so in Tim's steps ("ran it twice by mistake? fine").
- **Validate before write:** read everything, check headers / required tabs / key columns, build the full plan in
  memory, and only then write. On a failed check, return "STOP: <what to fix>" with nothing written.
- Formula columns stay formulas; copy only typed / flow columns. Text that Excel would turn into a number, date or
  formula gets a leading apostrophe. Drop error texts (`#N/A`, `#REF!`, ...) and count them in the summary.
- Summary lines Tim can act on: "CHECK ..." for anything needing a look, counts per table, skipped tabs.

## Test before Tim runs it (mock harness)

`personal/work/pit_v6_test/README.md` has the full steps. The mock fails like Excel Online: a single read over 500
rows, a write over 150 rows, a read reply over 4 MB, or over 4 MB of writes queued between two reads (set a bit under
the real limits on purpose). `MOCK_NO_LIMITS=1` turns them off (only for the retired UpgradeToV6). STATS on stderr
counts reads (each = one sync).

```bash
cd personal/work/pit_v6_test
tsc --strict --strictNullChecks false --target es2020 --lib es2020 --outDir js excelscript.d.ts ../ImportFromV5.ts
node mock.js pa.json js/ImportFromV5.js oa.json      # run on a fake workbook
node mock.js oa.json js/ImportFromV5.js ob.json      # run again: must change nothing (diff oa/ob)
```
One `.ts` per tsc call. Build fake workbooks with the builders and `to_json.py` / `from_json.py`; recalc in
LibreOffice (`soffice --headless --convert-to xlsx`); check with `verify_import.py`. The mock does not catch rules 1-2
above (parse / aliasing): check those by reading the code before shipping. Formats and validation are recorded,
not applied. Test with at least 300 rows per big table so the chunking is exercised.

## Delivering to Tim

- **Scripts go as `.txt` files** (attachment / repo Raw view), one file per script, never pasted out of a doc.
  On 12/24 a walkthrough heading got pasted into the editor and the script failed. After editing a `.ts`, run
  `python3 personal/work/sync_walkthrough_v6.py` (updates the walkthrough md code blocks, the `.docx` and the
  `.txt` copies), then rebuild the workbook if it embeds the script.
- **One script per editor box**: Automate > New Script > select all > delete the sample > paste the whole `.txt`
  > rename > Save > Run.
- **Step-by-step, phone-friendly run steps**: numbered, one action each, exact menu names (Automate tab > All
  scripts > ...), what he should see when it worked, and what to screenshot. Say plainly when a step needs a
  computer (copying tabs) and which parts are fine on the phone (checking results).
- Power Automate: scripts live in Tim's OneDrive, not in the file, so updating a script updates the flow. After a
  file change: flow > Edit > Run script step > pick the new file and script > Save > Test once (green) > Turn on.
  Turn the flow off while moving data between files.
- Tell Tim what to send back: the summary screenshot or the exact error text and line number.

## When Tim reports an error

1. Get the exact message and line. 2. Match it: "Aliasing or assignment" = rule 2; parse error near `=>` inside `<>`
= rule 1; request / response too large or "payload" = size limits; "cannot change part of an array" / locked =
spill rule. 3. Fix, add the case to the mock if it can model it, rerun the harness, resync the `.txt`, commit with a
message naming the rule (see `git log -- personal/work` for the 12/24 examples), and give Tim the re-paste steps.
