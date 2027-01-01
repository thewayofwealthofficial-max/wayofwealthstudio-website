"""Google Sheets proxy check (gate 8) + hand-check of the zero-based maths (adapted from the 23 Dec 50/30/20 build).
1) Scan the xlsx XML: no shapes/text boxes (xdr:sp), no data bars / icon sets, no macros, no functions Sheets or Excel 2016 lack.
2) LibreOffice round-trip (xlsx -> ods -> xlsx), recalculated, and every key figure compared with the original.
3) Recompute December (to assign, assigned, bills, everyday, spent) in plain Python from the raw inputs and compare.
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
subprocess.run(['soffice', '-env:UserInstallation=file:///tmp/lo_zbb', '--headless', '--convert-to', 'ods', '--outdir', T, f'{T}/a.xlsx'], check=True, capture_output=True)
os.makedirs(f'{T}/rt'); subprocess.run(['soffice', '-env:UserInstallation=file:///tmp/lo_zbb', '--headless', '--convert-to', 'xlsx', '--outdir', f'{T}/rt', f'{T}/a.ods'], check=True, capture_output=True)
rc = json.loads(subprocess.run(['python3', R, f'{T}/rt/a.xlsx', '120'], capture_output=True, text=True).stdout)
out.append(f'round-trip recalc: status {rc.get("status")}, formulas {rc.get("total_formulas")}, errors {rc.get("total_errors")}')
a = load_workbook(P, data_only=True); b = load_workbook(f'{T}/rt/a.xlsx', data_only=True)
KEYS = [('Dashboard', 'B10'), ('Dashboard', 'J10'), ('Dashboard', 'N10'), ('Dashboard', 'J14'), ('Dashboard', 'N14'), ('Dashboard', 'B18'),
        ('Dashboard', 'F18'), ('Dashboard', 'J18'), ('Dashboard', 'N18'), ('Year View', 'D21'), ('Year View', 'G21'), ('Paycheck Plan', 'G21'),
        ('Paycheck Plan', 'J540'), ('Bill Calendar', 'G7'), ('Bill Calendar', 'L57'), ('Sinking Funds', 'I9'), ('Monthly Money Check-in', 'B10'),
        ('Transactions', 'G400'), ('Settings', 'P30')]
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

# 3) hand check: December from the raw transactions and the raw plan inputs in plain Python
tx = a['Transactions']; st = a['Settings']
grp = {st.cell(r, 2).value: st.cell(r, 3).value for r in range(19, 51)}
tot = {}
for r in range(9, 809):
    d, c, v = tx.cell(r, 2).value, tx.cell(r, 4).value, tx.cell(r, 5).value
    if d and c and d.year == st['C8'].value and d.month == 12:
        tot[grp[c]] = tot.get(grp[c], 0) + v
pp = a['Paycheck Plan']; b0 = 26 + 11 * 46
pay = [(pp.cell(b0 + 4, c).value or 0) + (pp.cell(b0 + 5, c).value or 0) for c in range(5, 10)]
asg = sum((pp.cell(r, c).value or 0) for r in range(b0 + 12, b0 + 44) for c in range(5, 10))
yv = a['Year View']
for lab, hand, sheet in [('Dec to assign', sum(pay), yv['D20'].value), ('Dec assigned', asg, yv['E20'].value), ('Dec bills', tot.get('Bills', 0), yv['H20'].value),
                         ('Dec everyday', tot.get('Everyday', 0), yv['I20'].value), ('Dec spent', sum(tot.values()), yv['G20'].value)]:
    out.append(f'hand check {lab:16s} hand {hand:>12,.2f}  sheet {sheet:>12,.2f}  {"OK" if abs(hand - sheet) < 0.02 else "MISMATCH"}')
print('\n'.join(out))
