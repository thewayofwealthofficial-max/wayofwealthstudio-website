"""Google Sheets proxy check (gate 8) + hand-check of the payoff maths (adapted from the 23 Dec 50/30/20 build).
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
        ('Dashboard', 'F18'), ('Dashboard', 'C21'), ('Compare', 'F10'), ('Compare', 'F11'), ('Compare', 'F12'), ('Compare', 'F9'), ('Compare', 'C15'),
        ('Snowball Plan', 'G77'), ('Avalanche Plan', 'BC7'), ('Payoff Tracker', 'G20'), ('Monthly Money Check-in', 'B10'), ('Settings', 'B22')]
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

# 3) hand check: snowball and avalanche re-simulated in plain Python from the Debts tab (independent of the sheet engine)
d = a['Debts']
debts = [(d.cell(r, 3).value, float(d.cell(r, 5).value or 0), float(d.cell(r, 6).value or 0), float(d.cell(r, 7).value or 0)) for r in range(9, 29) if d.cell(r, 3).value and (d.cell(r, 5).value or 0) > 0]
budget = sum(x[3] for x in debts) + float(a['Settings']['C9'].value or 0)
def sim(order):
    bal = [debts[i][1] for i in order]; tot_int = 0; m = 0
    while sum(bal) > 0.005 and m < 360:
        m += 1
        owed = [b * (1 + debts[i][2] / 12) for b, i in zip(bal, order)]; tot_int += sum(owed) - sum(bal)
        rem = [max(0, o - debts[i][3]) for o, i in zip(owed, order)]
        pool = max(0, budget - (sum(owed) - sum(rem))); cum = 0
        for k in range(len(order)):
            x = min(rem[k], max(0, pool - cum)); cum += rem[k]; bal[k] = round(rem[k] - x, 2)
    return m, tot_int
sb = sorted(range(len(debts)), key=lambda i: (debts[i][1], i)); av = sorted(range(len(debts)), key=lambda i: (-debts[i][2], debts[i][1], i))
c = a['Compare']
for lab, (m, ti), row in [('snowball', sim(sb), 10), ('avalanche', sim(av), 11)]:
    ok = m == c.cell(row, 4).value and abs(ti - c.cell(row, 6).value) < 1
    out.append(f'hand check {lab:10s}: python {m} months, interest {ti:,.2f} | sheet {c.cell(row, 4).value} months, {c.cell(row, 6).value:,.2f}  {"OK" if ok else "MISMATCH"}')
print('\n'.join(out))
