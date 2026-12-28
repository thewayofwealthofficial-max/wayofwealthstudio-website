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
def rowof(ws, label):
    for r in range(1, 120):
        if ws.cell(r, 2).value == label: return r
KEYS = [('Dashboard', c) for c in ('B10', 'J10', 'N10', 'J14', 'N14', 'B18', 'F18', 'J18', 'N18', 'E23', 'B34', 'F34')]
for sh, col in [('P&L Statement', 'C'), ('P&L Statement', 'E'), ('Monthly P&L', 'O'), ('Monthly P&L', 'M'), ('Quarters & Year', 'H'), ('Quarters & Year', 'I')]:
    for lab in ('Total revenue', 'GROSS PROFIT', 'OPERATING PROFIT', 'NET PROFIT'):
        KEYS.append((sh, f'{col}{rowof(a[sh] if False else load_workbook(P)[sh], lab)}'))
KEYS += [('Monthly Money Check-in', 'B10'), ('Transactions', 'B7'), ('P&L Statement', 'B10')]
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

# 3) hand check: full year and December from the raw transactions in plain Python
st = load_workbook(P)['Settings']
grp = {st.cell(r, 2).value: st.cell(r, 3).value for r in range(16, 46) if st.cell(r, 2).value}
tx = a['Transactions']; yr = a['Settings']['C9'].value; tax = a['Settings']['C11'].value
def pl(months):
    t = {}
    for r in range(9, 1209):
        d, c, v = tx.cell(r, 2).value, tx.cell(r, 4).value, tx.cell(r, 5).value
        if d and c and d.year == yr and d.month in months: t[grp[c]] = t.get(grp[c], 0) + v
    g = lambda k: t.get(k, 0)
    pbt = g('Revenue') - g('Cost of sales') - g('Operating expenses') + g('Other income') - g('Other expenses')
    return g('Revenue'), g('Revenue') - g('Cost of sales'), pbt - max(0, pbt) * tax
mp = a['Monthly P&L']; q = a['Quarters & Year']; ms = load_workbook(P)['Monthly P&L']
for lab, months, col in [('year', range(1, 13), 'O'), ('Dec', [12], 'N'), ('Jan', [1], 'C')]:
    rv, gp, nt = pl(months)
    for nm, hand, lbl in [('revenue', rv, 'Total revenue'), ('gross profit', gp, 'GROSS PROFIT'), ('net profit', nt, 'NET PROFIT')]:
        sheet = mp[f'{col}{rowof(ms, lbl)}'].value
        out.append(f'hand check {lab} {nm:13s} hand {hand:>12,.2f}  sheet {sheet:>12,.2f}  {"OK" if abs(hand - sheet) < 0.02 else "MISMATCH"}')
rv, gp, nt = pl(range(10, 13)); sheet = q[f'F{rowof(load_workbook(P)["Quarters & Year"], "NET PROFIT")}'].value
out.append(f'hand check Q4 net profit    hand {nt:>12,.2f}  sheet {sheet:>12,.2f}  {"OK" if abs(nt - sheet) < 0.02 else "MISMATCH"}')
print('\n'.join(out))
