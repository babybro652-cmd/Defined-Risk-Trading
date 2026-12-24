# PIT v6 script test harness (no trainee data)
Mock of the ExcelScript API used to dry-run the Office Scripts on FAKE workbooks. The mock fails like Excel Online
(12/24): any single getValues/getFormulas over 500 rows, setValues/setFormulas over 150 rows, a read reply over 4 MB, or
over 4 MB of writes queued between two reads. STATS on stderr counts reads (each read = one sync). MOCK_NO_LIMITS=1 turns
the limits off (needed for the retired UpgradeToV6). Formats, colors and validation are recorded, not applied; column
inserts shift formula references like Excel; a leading apostrophe keeps text, number-looking text becomes a number.

Compile: `tsc --strict --strictNullChecks false --target es2020 --lib es2020 --outDir js excelscript.d.ts ../ImportFromV5.ts`
(same for ../StampAndNotify_v6.ts; one file per tsc call).

## ImportFromV5 (v5 -> fresh v6), 12/24
1. Template with fixed spill ranges: `python3 ../build_pit_tracker_v6.py v6qa.xlsx --qa`, then `python3 to_json.py v6qa.xlsx v6qa.xlsx v6.json`.
2. Fake v5: copy build_pit_tracker_v5.py with N=60, LOGN=200, IN_ROWS=100, AUD_N=20, run it with --test, recalc in
   LibreOffice (`soffice --headless --convert-to xlsx --outdir rc v5a.xlsx`). Partly upgraded v5: `to_json.py` the v5
   build, `MOCK_NO_LIMITS=1 node mock.js v5.json js/UpgradeToV6.js up.json`, `python3 from_json.py up.json v5b.xlsx`
   (adds fake attendance / TTT rows), recalc.
3. Paste: `python3 paste_v5.py v6.json rc/v5a.xlsx pa.json --custom` (values into the V5 tabs, 300 synthetic bulk
   trainees / 600 log rows / 160 incidents / 520 attendance rows, fake LIST and road test list edits).
4. `node mock.js pa.json js/ImportFromV5.js oa.json`; run it again on oa.json and diff (must change nothing).
5. `python3 from_json.py oa.json oa.xlsx --plain`, recalc, `python3 verify_import.py pa.json rc/oa.xlsx oa.xlsx --custom`
   (typed cells equal v5, HOURS MISSED = carried + attendance up to the end of the clock, v5 results for WEEK / PIT HOURS /
   TRAINED HOURS / REQUIRED / MISSING / PACE unchanged, no error cells; the 6 FILTER spill cells show #NAME? in this
   LibreOffice only).
6. StampAndNotify after the import: `python3 with_values.py oa.json rc/oa.xlsx oac.json`, `node mock.js oac.json js/StampAndNotify_v6.js x.json`.

## UpgradeToV6 (retired 12/24, kept for reference)
Same fake v5, `MOCK_NO_LIMITS=1 node mock.js v5.json js/UpgradeToV6.js up1.json`, `python3 from_json.py up1.json up1.xlsx`,
recalc, compare with a `build_pit_tracker_v6.py --test` build.
