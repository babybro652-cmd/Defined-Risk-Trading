# PIT v6 script test harness (no trainee data)
Mock of the ExcelScript API used to dry-run UpgradeToV6.ts and StampAndNotify_v6.ts on a FAKE v5 workbook.
1. Build a small fake v5: copy build_pit_tracker_v5.py with N=60, LOGN=200, IN_ROWS=100, AUD_N=20, run it with --test, recalc in LibreOffice (soffice --headless --convert-to xlsx).
2. `python3 to_json.py v5_small.xlsx recalculated.xlsx v5.json`
3. `tsc --strict --strictNullChecks false --target es2020 --lib es2020 --outDir js excelscript.d.ts ../UpgradeToV6.ts`
4. `node mock.js v5.json js/UpgradeToV6.js up1.json` (run again on up1.json to check it changes nothing)
5. `python3 from_json.py up1.json up1.xlsx` (adds fake attendance / TTT rows), recalc in LibreOffice, compare with a `build_pit_tracker_v6.py --test` build.
Formats, colors and validation are recorded, not applied; column inserts shift formula references like Excel.
