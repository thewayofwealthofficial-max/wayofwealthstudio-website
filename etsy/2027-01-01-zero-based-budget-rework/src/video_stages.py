"""Typing stages for the in-use video: full rebuilds of the EXAMPLE file (charts kept) with December's second paycheck (24 Dec)
given its jobs: blank column, the real pay typed digit by digit (1, 19, 198, 1980), rent typed digit by digit, the other categories,
then the emergency fund typed digit by digit until LEFT TO ASSIGN is 0 (green). Recalculated and rendered by LibreOffice.
Per stage: the December plan block (page 4, 600 dpi); the first and last stage also the Dashboard at 1200 dpi.
Run: python3 video_stages.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import render_build, EXAMPLE
from openpyxl import load_workbook

wb = load_workbook(EXAMPLE); pp = wb['Paycheck Plan']
B0 = 26 + 11 * 46                       # December block
P2 = {pp.cell(r, 2).value: pp.cell(r, 7).value for r in range(B0 + 12, B0 + 44)}   # names are formulas: use Settings order
st = wb['Settings']
names = [st.cell(r, 2).value for r in range(19, 51) if st.cell(r, 2).value]
vals = {n: pp.cell(B0 + 12 + i, 6).value for i, n in enumerate(names)}            # column F = P2
vals = {k: v for k, v in vals.items() if v}
assert sum(vals.values()) == 1980, sum(vals.values())
OTHER = {k: v for k, v in vals.items() if k not in ('Rent or mortgage', 'Emergency fund')}
RENT, EMER, PAY = vals['Rent or mortgage'], vals['Emergency fund'], 1980
digits = lambda n: [int(str(n)[:k]) for k in range(1, len(str(n)) + 1)]
STAGES = [('a0', None, {})]                                                     # blank column: usual pay from Settings
STAGES += [(f'a{k + 1}', v, {}) for k, v in enumerate(digits(PAY))]            # real pay typed digit by digit
STAGES += [(f'b{k + 1}', PAY, {'Rent or mortgage': v}) for k, v in enumerate(digits(RENT))]   # rent typed digit by digit
STAGES += [('c0', PAY, dict(OTHER, **{'Rent or mortgage': RENT}))]             # bills, everyday, sinking funds, investing done
STAGES += [(f'd{k + 1}', PAY, dict(OTHER, **{'Rent or mortgage': RENT, 'Emergency fund': v})) for k, v in enumerate(digits(EMER))]
if __name__ == '__main__':
    last = STAGES[-1][0]
    for name, pay, cats in STAGES:
        vs = {'m': 12, 'j': 2, 'pay': pay, 'cats': cats}
        render_build(name, {'VSTAGE': vs, 'PLANROWS': f'{B0}:{B0 + 45}'}, [4], dpi=600)
        if name in ('a0', last):
            render_build(name + 'd', {'VSTAGE': vs}, [1], dpi=1200)
        v = load_workbook(os.path.join(os.environ.get('ZBB_WORK', '/tmp/claude-0/-home-claude-wayofwealthstudio-website/bec3b66e-225e-5008-9f39-cf97b27062b8/scratchpad/work'), name, name + '.xlsx'), data_only=True)
        print(name, 'pay', pay, 'assigned', sum(cats.values()), '| month left', v['Paycheck Plan'][f'J{B0 + 8}'].value, '| P2 left', v['Paycheck Plan'][f'F{B0 + 8}'].value)
