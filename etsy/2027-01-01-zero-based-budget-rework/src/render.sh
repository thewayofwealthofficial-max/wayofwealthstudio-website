#!/bin/bash
# Build EXAMPLE + BLANK, recalc both, render every EXAMPLE tab to PNG in ../review/renders
set -e
cd "$(dirname "$0")"; mkdir -p ../out ../review/renders
EX="../out/Zero-Based Budget by Paycheck - EXAMPLE (filled in).xlsx"
BL="../out/Zero-Based Budget by Paycheck - BLANK (start here).xlsx"
python3 build_xlsx.py "$EX" && python3 build_xlsx.py "$BL" blank
R=$(ls /root/.claude/skills/synced/*/xlsx/scripts/recalc.py | head -1)
python3 $R "$EX" 240 > ../review/recalc_example.json; python3 $R "$BL" 240 > ../review/recalc_blank.json
grep -E '"status"|total_errors|total_formulas' ../review/recalc_example.json ../review/recalc_blank.json
T=$(mktemp -d); cp "$EX" $T/example.xlsx; cp "$BL" $T/blank.xlsx
(cd $T && soffice -env:UserInstallation=file:///tmp/lo_zbb --headless --convert-to pdf example.xlsx >/dev/null 2>&1 && soffice -env:UserInstallation=file:///tmp/lo_zbb --headless --convert-to pdf blank.xlsx >/dev/null 2>&1)
rm -f ../review/renders/*.png
pdftoppm -r 70 -png $T/example.pdf ../review/renders/ex
pdftoppm -r 50 -png $T/blank.pdf ../review/renders/bl
pdfinfo $T/example.pdf | grep Pages; pdfinfo $T/blank.pdf | grep Pages
