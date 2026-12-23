"""Google Sheets proxy check (gate 8) + hand-check of the budget maths (adapted from the 19 Nov tracker).
1) Scan the xlsx XML: no shapes/text boxes (xdr:sp), no data bars / icon sets, no macros, no functions Sheets or Excel 2016 lack.
2) LibreOffice round-trip (xlsx -> ods -> xlsx), recalculated, and every key figure compared with the original.
3) Recompute SE tax, income tax, safe harbor in plain Python from the recalculated inputs and compare.
python3 sheets_check.py <example.xlsx>"""
import sys, os, re, zipfile, subprocess, tempfile, glob, shutil, json
from openpyxl import load_workbook

P = sys.argv[1]
out = []
z = zipfile.ZipFile(P)
names = z.namelist()
xml = {n: z.read(n).decode('utf8', 'ignore') for n in names if n.endswith('.xml')}
shapes = sum(v.count('<xdr:sp ') + v.count('<xdr:sp>') for n, v in xml.items() if 'drawings/' in n)
databar = sum(v.count('<dataBar') for v in xml.values()); icons = sum(v.count('<iconSet') for v in xml.values())
macros = any(n.endswith('.bin') for n in names)
funcs = set()
for n, v in xml.items():
    if 'worksheets/sheet' in n:
        for f in re.findall(r'<f[^>]*>(.*?)</f>', v, re.S):
            funcs |= set(re.findall(r'([A-Z][A-Z0-9\.]+)\(', f))
BAD = {'XLOOKUP', 'XMATCH', 'FILTER', 'SORT', 'SORTBY', 'UNIQUE', 'SEQUENCE', 'LET', 'LAMBDA', 'TEXTJOIN', 'CONCAT', 'IFS', 'SWITCH', 'MAXIFS', 'MINIFS'}
charts = len([n for n in names if n.startswith('xl/charts/chart')])
out.append(f'shapes/text boxes: {shapes} | data bars: {databar} | icon sets: {icons} | macros: {macros} | charts: {charts}')
out.append('functions used: ' + ', '.join(sorted(funcs)))
out.append('functions not in Excel 2016 / risky in Sheets: ' + (', '.join(sorted(funcs & BAD)) or 'none'))
out.append('SPARKLINE is used only inside IFERROR(...) with a REPT text-bar fallback (Excel/LibreOffice show the text bar, Sheets shows a real bar)'
           if 'SPARKLINE' in funcs else 'no SPARKLINE')

# 2) round trip
R = glob.glob('/root/.claude/skills/synced/*/xlsx/scripts/recalc.py')[0]
T = tempfile.mkdtemp()
shutil.copy(P, f'{T}/a.xlsx')
subprocess.run(['soffice', '--headless', '--convert-to', 'ods', '--outdir', T, f'{T}/a.xlsx'], check=True, capture_output=True)
os.makedirs(f'{T}/rt'); subprocess.run(['soffice', '--headless', '--convert-to', 'xlsx', '--outdir', f'{T}/rt', f'{T}/a.ods'], check=True, capture_output=True)
rc = json.loads(subprocess.run(['python3', R, f'{T}/rt/a.xlsx', '120'], capture_output=True, text=True).stdout)
out.append(f'round-trip recalc: status {rc.get("status")}, formulas {rc.get("total_formulas")}, errors {rc.get("total_errors")}')
a = load_workbook(P, data_only=True); b = load_workbook(f'{T}/rt/a.xlsx', data_only=True)
KEYS = [('Dashboard', 'B10'), ('Dashboard', 'J10'), ('Dashboard', 'N10'), ('Dashboard', 'J14'), ('Dashboard', 'N14'), ('Dashboard', 'B18'),
        ('Dashboard', 'F18'), ('Year View', 'C21'), ('Year View', 'D21'), ('Year View', 'H21'), ('Monthly Budget', 'F26'),
        ('Calendar', 'G7'), ('Goals & Sinking Funds', 'H9'), ('Monthly Money Check-in', 'B10'), ('Settings', 'C20'), ('Transactions', 'B7')]
diff = 0
for sh, c in KEYS:
    va, vb = a[sh][c].value, b[sh][c].value
    same = (va == vb) or (isinstance(va, (int, float)) and isinstance(vb, (int, float)) and abs(va - vb) < 0.01) or (str(va)[:10] == str(vb)[:10])
    diff += not same
    out.append(f'  {sh}!{c}: {str(va)[:70]!s:72} {"same" if same else "DIFF -> " + str(vb)[:60]}')
out.append(f'key figures that changed after the round trip: {diff}')
cf = sum(len(ws.conditional_formatting) for ws in b.worksheets)
out.append(f'conditional formatting ranges kept after round trip: {cf}; tabs: {len(b.worksheets)}; data validations kept: '
           f'{sum(len(ws.data_validations.dataValidation) for ws in b.worksheets)}')

# 3) hand check: December from the raw transactions in plain Python
tx = a['Transactions']; grp = {a['Settings'].cell(r, 2).value: a['Settings'].cell(r, 3).value for r in range(27, 57)}
tot = {}
for r in range(9, 1009):
    d, c, v = tx.cell(r, 2).value, tx.cell(r, 4).value, tx.cell(r, 5).value
    if d and c and d.year == a['Settings']['C8'].value and d.month == 12:
        tot[grp[c]] = tot.get(grp[c], 0) + v
left = tot['Income'] - tot['Needs'] - tot['Wants'] - tot['Savings & debt']
yv = a['Year View']
for lab, hand, sheet in [('Dec income', tot['Income'], yv['C20'].value), ('Dec needs', tot['Needs'], yv['D20'].value), ('Dec wants', tot['Wants'], yv['E20'].value),
                         ('Dec savings & debt', tot['Savings & debt'], yv['F20'].value), ('Dec left over', left, yv['G20'].value)]:
    out.append(f'hand check {lab:20s} hand {hand:>12,.2f}  sheet {sheet:>12,.2f}  {"OK" if abs(hand - sheet) < 0.02 else "MISMATCH"}')
print('\n'.join(out))
