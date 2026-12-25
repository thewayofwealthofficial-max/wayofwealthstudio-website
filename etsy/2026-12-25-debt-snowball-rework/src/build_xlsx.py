"""Debt Snowball vs Avalanche Calculator - Way of Wealth Studio (25 Dec 2026 full rework of listing 4491314194).
Up to 20 debts, one extra monthly amount, a 360-month payoff simulation for snowball, avalanche and your own order side by side
(formulas only, no macros), minimums-only baseline, payment log with "paid off" stamps, payoff tracker, method check (5 questions)
and a Monthly Money Check-in. Any currency (one symbol cell drives every amount written in words). Cells-only skin (etsy/lib/skin.py).
Pattern reused from etsy/2026-12-23-50-30-20-budget/src/build_xlsx.py.
python3 build_xlsx.py out.xlsx [blank]
Env OVR='{"extra": 400}' overrides Settings inputs; LOGADD='[["2026-12-28","Mastercard",512.4,0,"note"], ...]' appends Payment Log rows
(both used for the video stages).
Excel 2016+ / Google Sheets: no XLOOKUP / FILTER / SORT / UNIQUE / LET / TEXTJOIN, no shapes, no data bars."""
import sys, os, json, datetime as dt
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lib'))
import skin
from skin import *
from openpyxl.chart import Reference, BarChart
from openpyxl.chart.series import SeriesLabel, DataPoint
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Font, Alignment
from openpyxl.worksheet.datavalidation import DataValidation

CHAR = '3D3D3D'
skin.NAVY = CHAR
OUT = sys.argv[1]; BLANK = len(sys.argv) > 2 and sys.argv[2] == 'blank'
OVR = json.loads(os.environ.get('OVR', '{}') or '{}')
LOGADD = json.loads(os.environ.get('LOGADD', '[]') or '[]')
NUM = '#,##0;-#,##0;"–"'
NUM2 = '#,##0.00;-#,##0.00;"–"'
DATE = 'd mmm yyyy'
MON = 'mmm yyyy'
APRF = '0.0%'
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
CURRENCIES = ['$', '£', '€', 'A$', 'C$', 'NZ$', '₹', 'R', 'kr', 'CHF', '¥', '₱', 'RM', 'S$', 'AED', '₦', 'zł']
TYPES = ['Credit card', 'Store card', 'Personal loan', 'Car loan', 'Student loan', 'Overdraft', 'Buy now pay later', 'Medical bill',
         'Family loan', 'Mortgage', 'Other']
METHODS = ['Snowball', 'Avalanche', 'My own order']
ND = 20; HZ = 360

TABS = [('Start Here', GOLD), ('Dashboard', GOLD), ('Settings', DSAGE), ('Debts', DSAGE), ('Snowball Plan', CHAR), ('Avalanche Plan', CHAR),
        ('Custom Plan', CHAR), ('Compare', GOLD), ('Payment Log', DSAGE), ('Payoff Tracker', DSAGE), ('Monthly Money Check-in', CORAL)]
B = Book(TABS, BLANK)
S = B.s

# ================================================================== example data
#        name, type, balance, APR, minimum, due day, my order
DEBTS = [('Visa card', 'Credit card', 4850, .229, 145, 12, 3),
         ('Store card', 'Store card', 620, .299, 25, 3, 2),
         ('Car loan', 'Car loan', 9400, .074, 285, 1, None),
         ('Student loan', 'Student loan', 14200, .055, 160, 28, None),
         ('Mastercard', 'Credit card', 2300, .199, 70, 20, None),
         ('Personal loan', 'Personal loan', 3900, .115, 135, 15, None),
         ('Phone plan', 'Buy now pay later', 380, 0.0, 40, 8, None),
         ('Dentist bill', 'Medical bill', 1150, 0.0, 50, 25, 1)]
EXTRA0 = OVR.get('extra', 250)
START = dt.datetime(2026, 1, 1)


def py_sim(order, budget, months=HZ):
    """same algorithm as the sheet: minimums on every debt, the rest of the monthly budget to the debts in priority order"""
    bal = {i: float(DEBTS[i][2]) for i in order}
    hist = []
    for m in range(1, months + 1):
        owed = {i: bal[i] * (1 + DEBTS[i][3] / 12) for i in order}
        rem = {i: max(0.0, owed[i] - DEBTS[i][4]) for i in order}
        pool = max(0.0, budget - (sum(owed.values()) - sum(rem.values())))
        cum = 0.0; pay = {}
        for i in order:
            x = min(rem[i], max(0.0, pool - cum)); cum += rem[i]
            end = round(rem[i] - x, 2); pay[i] = round(owed[i] - end, 2); bal[i] = end
        hist.append((pay, dict(bal)))
        if sum(bal.values()) <= 0.005: break
    return hist


SB_ORDER = sorted(range(len(DEBTS)), key=lambda i: (DEBTS[i][2], i))
HIST = py_sim(SB_ORDER, sum(d[4] for d in DEBTS) + 250)


def example_log():
    rows = []
    for m in range(1, 13):
        pay, bal = HIST[m - 1]
        for i in sorted(pay, key=lambda i: DEBTS[i][5]):
            if pay[i] <= 0: continue
            d = dt.datetime(2026, m, min(DEBTS[i][5], 28))
            stmt = bal[i] if (m % 3 == 0 or bal[i] == 0) else None
            note = 'Paid off!' if bal[i] == 0 and HIST[m - 2][1][i] > 0 else ('Snowball payment' if pay[i] > DEBTS[i][4] + 0.01 else '')
            rows.append((d, DEBTS[i][0], pay[i], stmt, note))
    rows.sort(key=lambda r: r[0])
    return rows


LOG = example_log()

# ================================================================== Settings
ws = S['Settings']
B.page(ws, 'Settings', 'Step 1: fill in the yellow boxes once. Currency, extra payment and method drive every tab.',
       {2: 56, 3: 16, 4: 14, 5: 3, 6: 66}, ncols=6, nrows=60)
B.th(ws, 6, 2, 'ABOUT YOUR PLAN'); B.th(ws, 6, 3, 'TYPE OR PICK', 2); B.th(ws, 6, 6, 'WHAT IT MEANS')
SET = [('name', 'Your name (optional)', OVR.get('name', 'Sam'), None, False, 'Shown on the Dashboard. Nothing is sent anywhere.'),
       ('cur', 'Currency symbol', OVR.get('cur', '$'), None, True, 'Pick from the list or type your own (e.g. Fr, Kč). Every amount written in words uses it.'),
       ('extra', 'Extra you can pay each month', EXTRA0, NUM, False, 'On top of all your minimum payments. Even a small amount moves your debt-free date. '
                                                                  'When a debt is paid off, its minimum rolls on to the next one automatically.'),
       ('method', 'Your method', OVR.get('method', 'Snowball'), None, True, 'Snowball = smallest balance first (quick wins). Avalanche = highest interest '
                                                                            'rate first (least interest). My own order = the order you type on the Debts tab.'),
       ('start', 'First month of your plan', START if not BLANK else dt.datetime(2027, 1, 1), MON, True, 'The month of your first payment. Balances on the Debts tab are what you owe at the start of this month.')]
SR = {}
for i, (k, lab, v, fmt, keep, hlp) in enumerate(SET):
    r = 7 + i; SR[k] = f'Settings!$C${r}'
    B.text(ws, r, 2, lab, 10, True); B.inp(ws, r, 3, v, fmt, keep=keep, w=2); B.text(ws, r, 6, hlp, 9, color=MUTED)
    ws.row_dimensions[r].height = 40 if len(hlp) > 95 else 28
CUR, EXTRA, METHOD, STARTC = SR['cur'], SR['extra'], SR['method'], SR['start']
for i, m in enumerate(MONTHS): ws.cell(7 + i, 10, m).font = F(8, color='A79F92')
for i, t in enumerate(TYPES): ws.cell(7 + i, 11, t).font = F(8, color='A79F92')
for i, t in enumerate(METHODS): ws.cell(7 + i, 12, t).font = F(8, color='A79F92')
for i, c_ in enumerate(CURRENCIES): ws.cell(7 + i, 13, c_).font = F(8, color='A79F92')
for i, c_ in enumerate(['Yes', 'No']): ws.cell(7 + i, 14, c_).font = F(8, color='A79F92')
MONTHREF = 'Settings!$J$7:$J$18'
B.dv(ws, 'C10', ref='=Settings!$L$7:$L$9')
dvc = DataValidation(type='list', formula1='Settings!$M$7:$M$23', allow_blank=True, showErrorMessage=False)
ws.add_data_validation(dvc); dvc.add('C8')
MI = f'MATCH({METHOD},{{"Snowball","Avalanche","My own order"}},0)'      # 1/2/3
M = lambda x: f'IF(({x})<0,"-","")&Settings!$C$8&FIXED(ABS({x}),0)'   # money in words, follows the computer's own separators
MNAME = lambda d: f'INDEX({MONTHREF},MONTH({d}))&" "&YEAR({d})'        # month name without TEXT date codes (any Excel language)

# method check (quiz)
B.section(ws, 13, 2, 'Which method fits you? 5 quick questions', 5)
B.text(ws, 14, 2, 'Answer Yes or No. There is no wrong answer: the best plan is the one you will stick to.', 9, False, MUTED, w=5, italic=True)
QZ = [('Have you started paying off debt before and stopped?', 'Yes', 'S', None),
      ('Do quick wins keep you going more than saving money on paper?', 'Yes', 'S', 'A'),
      ('Is one of your debts at a much higher interest rate than the rest?', 'Yes', 'A', None),
      ('Would you keep going even if your first debt took over a year to clear?', 'No', 'A', 'S'),
      ('Do you feel overwhelmed by how many debts you have?', 'Yes', 'S', None)]
B.th(ws, 15, 2, 'QUESTION'); B.th(ws, 15, 3, 'YES / NO', 2)
for i, (q, a, y, n) in enumerate(QZ):
    r = 16 + i
    B.text(ws, r, 2, f'{i + 1}.  {q}', 10); B.inp(ws, r, 3, a, None, 'left', w=2)
    ws.row_dimensions[r].height = 28
    ws.cell(r, 8, f'=IF(C{r}="Yes",{1 if y == "S" else 0},IF(C{r}="No",{1 if n == "S" else 0},0))').font = F(7, color='C9C2B6')
    ws.cell(r, 9, f'=IF(C{r}="Yes",{1 if y == "A" else 0},IF(C{r}="No",{1 if n == "A" else 0},0))').font = F(7, color='C9C2B6')
B.dv(ws, 'C16:C20', ref='=Settings!$N$7:$N$8')
QS_, QA_, QN_ = 'SUM(Settings!$H$16:$H$20)', 'SUM(Settings!$I$16:$I$20)', 'COUNTA(Settings!$C$16:$C$20)'
# placeholders, finished once Compare exists (needs interest figures)
RECO_CELL = 'Settings!$B$22'
for col in 'HIJKLMN': ws.column_dimensions[col].hidden = True
B.protect(ws)

# ================================================================== Debts
ws = S['Debts']
B.page(ws, 'Your debts', 'Step 2: list up to 20 debts with what you owe today. Order does not matter: each plan sorts them for you.',
       {2: 5, 3: 24, 4: 18, 5: 13, 6: 10, 7: 13, 8: 9, 9: 11, 10: 13, 11: 34}, ncols=11, nrows=50)
D0 = 9; D1 = D0 + ND - 1
hd = [(2, '#', 'left'), (3, 'DEBT NAME', 'left'), (4, 'TYPE', 'left'), (5, '="BALANCE ("&Settings!$C$8&")"', 'right'), (6, 'APR %', 'right'),
      (7, '="MINIMUM ("&Settings!$C$8&")"', 'right'), (8, 'DUE DAY', 'right'), (9, 'MY ORDER', 'right'), (10, 'Interest / month', 'right'), (11, 'CHECK', 'left')]
for c, h, al in hd: B.th(ws, 8, c, h, 1, al)
for i in range(ND):
    r = D0 + i
    d = DEBTS[i] if i < len(DEBTS) else (None,) * 7
    B.fx(ws, r, 2, i + 1, '0', False, align='left', color=MUTED)
    B.inp(ws, r, 3, d[0]); B.inp(ws, r, 4, d[1]); B.inp(ws, r, 5, d[2], NUM2, 'right'); B.inp(ws, r, 6, d[3], '0.0%', 'right')
    B.inp(ws, r, 7, d[4], NUM2, 'right'); B.inp(ws, r, 8, d[5], '0', 'right'); B.inp(ws, r, 9, d[6], '0', 'right')
    B.fx(ws, r, 10, f'=IF(M{r}=0,"",E{r}*F{r}/12)', NUM2)
    B.fx(ws, r, 11, f'=IF(M{r}=0,IF(AND(C{r}<>"",N(E{r})=0),"– no balance, left out",""),IF(N(G{r})<=E{r}*F{r}/12,"✕ minimum does not cover the interest","✓ ok"))', None, align='left')
    ws.row_dimensions[r].height = 21
    # helpers (hidden M..Q): active, snowball rank, avalanche rank, custom rank, custom key
    ws.cell(r, 13, f'=IF(AND(C{r}<>"",N(E{r})>0),1,0)')
    ws.cell(r, 14, f'=IF(M{r}=0,"",COUNTIFS($M${D0}:$M${D1},1,$E${D0}:$E${D1},"<"&E{r})+COUNTIFS($M${D0}:$M${D1},1,$E${D0}:$E${D1},E{r},$B${D0}:$B${D1},"<"&B{r})+1)')
    ws.cell(r, 15, f'=IF(M{r}=0,"",COUNTIFS($M${D0}:$M${D1},1,$F${D0}:$F${D1},">"&N(F{r}))+COUNTIFS($M${D0}:$M${D1},1,$F${D0}:$F${D1},N(F{r}),$E${D0}:$E${D1},"<"&E{r})'
                   f'+COUNTIFS($M${D0}:$M${D1},1,$F${D0}:$F${D1},N(F{r}),$E${D0}:$E${D1},E{r},$B${D0}:$B${D1},"<"&B{r})+1)')
    ws.cell(r, 17, f'=IF(M{r}=0,"",IF(N(I{r})>0,I{r},100)*1000+N{r})')
    ws.cell(r, 16, f'=IF(M{r}=0,"",COUNTIFS($M${D0}:$M${D1},1,$Q${D0}:$Q${D1},"<"&Q{r})+1)')
    for cc in range(13, 18): ws.cell(r, cc).font = F(7, color='C9C2B6')
B.dv(ws, f'D{D0}:D{D1}', ref='=Settings!$K$7:$K$17')
ws.conditional_formatting.add(f'K{D0}:K{D1}', FormulaRule(formula=[f'LEFT(K{D0},1)="✕"'], font=Font(name=FONT, color=CORAL, bold=True)))
ws.conditional_formatting.add(f'K{D0}:K{D1}', FormulaRule(formula=[f'LEFT(K{D0},1)="✓"'], font=Font(name=FONT, color=DSAGE, bold=True)))
for col in 'MNOPQ': ws.column_dimensions[col].hidden = True
DT = D1 + 1
B.fx(ws, DT, 3, 'Total', None, True, TINT, 'left', 2)
B.fx(ws, DT, 5, f'=SUMIF(M{D0}:M{D1},1,E{D0}:E{D1})', NUM, True, TINT); B.fx(ws, DT, 6, '', None, False, TINT)
B.fx(ws, DT, 7, f'=SUMIF(M{D0}:M{D1},1,G{D0}:G{D1})', NUM, True, TINT)
for c in (8, 9): B.fx(ws, DT, c, '', None, False, TINT)
B.fx(ws, DT, 10, f'=SUM(J{D0}:J{D1})', NUM, True, TINT); B.fx(ws, DT, 11, '', None, False, TINT)
NAMES, TYPESR, BALR, APRR, MINR, DUER = (f'Debts!${c}${D0}:${c}${D1}' for c in 'CDEFGH')
ACTR, RSB, RAV, RCU = (f'Debts!${c}${D0}:${c}${D1}' for c in 'MNOP')
TOTAL0 = f'Debts!$E${DT}'; MINS = f'Debts!$G${DT}'
# monthly budget block
BR = DT + 2
B.section(ws, BR, 3, 'Your monthly debt payment', 4)
for j, (lab, f) in enumerate([('All your minimums', f'=G{DT}'), ('Extra (from Settings)', f'=MAX(0,N({EXTRA}))'),
                              ('Total you pay every month', f'=G{DT}+MAX(0,N({EXTRA}))')]):
    r = BR + 1 + j
    B.fx(ws, r, 3, lab, None, j == 2, TINT if j == 2 else None, 'left', 3)
    B.fx(ws, r, 6, f, NUM, j == 2, TINT if j == 2 else None, w=2)
BUDGET = f'Debts!$F${BR + 3}'
B.text(ws, BR + 1, 9, 'The total stays the same every month. When a debt is paid off, its minimum rolls on to the next debt in your plan: that is the snowball.',
       9, False, MUTED, w=3, h=3, valign='top', italic=True)
B.text(ws, 7, 2, f'=COUNTIF(M{D0}:M{D1},1)&" debts in your plan · "&{M(f"E{DT}")}&" owed · "&IF(COUNTIF(K{D0}:K{D1},"✕*")>0,'
       f'"✕ "&COUNTIF(K{D0}:K{D1},"✕*")&" minimum(s) do not cover the interest: raise them, or that debt never shrinks on minimums alone","✓ every minimum covers its interest")',
       9, True, DSAGE, w=10)
ws.conditional_formatting.add('B7', FormulaRule(formula=['ISNUMBER(SEARCH("✕",B7))'], font=Font(name=FONT, color=CORAL, bold=True)))
B.tip(ws, BR + 6, 3, 'APR = the yearly interest rate on your statement (type 22.9% or 0.229). MY ORDER is only used by the Custom Plan: '
      'type 1 for the debt you want gone first, 2 for the next, and so on. Debts without a number follow the snowball order after them.', 9, 1, 44)
B.protect(ws)

# ================================================================== plan tabs (the engine)
MR0 = 41; MRL = MR0 + HZ           # month 0 row, month 360 row
KC = 11                             # column K = priority 1
REM0 = 32                           # column AF = rem for priority 1
CAZ, CBA = 52, 53                   # AZ total owed, BA pool
PLAN = {}


def build_plan(title, rank, blurb, short):
    ws = S[title]
    widths = {2: 9, 3: 11, 4: 12, 5: 11, 6: 11, 7: 12, 8: 8, 9: 20, 10: 2}
    widths.update({KC + k: 11 for k in range(ND)})
    B.page(ws, title, blurb, widths, ncols=30, nrows=MRL + 2)
    q = f"'{title}'"
    # helpers BC7.. (hidden)
    hc = 'BC'
    H = {}
    for i, (k, f) in enumerate([('months', f'=IF(SUM(K{MR0}:AD{MR0})<=0,0,IF(G{MRL}>0.005,{HZ + 1},COUNTIF(G{MR0 + 1}:G{MRL},">0.005")+1))'),
                                ('date', f'=IF(OR(BC7=0,BC7>{HZ}),"",DATE(YEAR({STARTC}),MONTH({STARTC})+BC7-1,1))'),
                                ('int', f'=SUM(E{MR0 + 1}:E{MRL})'), ('paid', f'=SUM(F{MR0 + 1}:F{MRL})'),
                                ('first', '=IF(COUNT(H15:H34)=0,"",MIN(H15:H34))'),
                                ('firstname', '=IF(BC11="","",INDEX(C15:C34,MATCH(BC11,H15:H34,0)))')]):
        r = 7 + i; ws.cell(r, 55, f).font = F(7, color='C9C2B6'); H[k] = f'{q}!$BC${r}'
    ws.column_dimensions['BC'].hidden = True
    PLAN[short] = H
    # KPI row
    for r, h in [(7, 22), (8, 30), (9, 18)]: ws.row_dimensions[r].height = h
    B.kpi(ws, 7, 2, 'DEBT-FREE BY', f'=IF(BC7=0,"–",IF(BC7>{HZ},"30+ years",{MNAME("BC8")}))', f'=IF(BC7=0,"add debts on the Debts tab","paying "&{M(BUDGET)}&" a month")', w=3, accent=DSAGE)
    B.kpi(ws, 7, 5, 'MONTHS', f'=IF(BC7=0,"–",IF(BC7>{HZ},"360+",BC7))', f'=IF(OR(BC7=0,BC7>{HZ}),"",INT(BC7/12)&" yr "&MOD(BC7,12)&" mo")', w=2, accent=CHAR)
    B.kpi(ws, 7, 7, 'TOTAL INTEREST', f'={M("BC9")}', '="over the whole plan"', w=2, accent=GOLD)
    B.kpi(ws, 7, 9, 'FIRST DEBT GONE', f'=IF(BC11="","–","Month "&BC11)', '=BC12', w=1, accent=CORAL)
    ws.row_dimensions[10].height = 8
    B.bar(ws, 11, 2, 18, 'ORDER', f'=IF(BC7=0,"Add your debts on the Debts tab and this plan fills in.",IF(BC7>{HZ},"✕ This plan does not finish within 30 years: raise a minimum or the extra amount on Settings.",'
          f'"Pay the minimum on every debt. Put everything else on "&C15&" until it is gone, then roll that payment on to "&IF(C16="","the next","" )&C16&", and so on down this list."))')
    ws.conditional_formatting.add('C11', FormulaRule(formula=['LEFT(C11,1)="✕"'], font=Font(name=FONT, color=CORAL, bold=True)))
    ws.row_dimensions[12].height = 10
    B.section(ws, 13, 2, 'Payoff order', 8)
    for c, h, w_, al in [(2, '#', 1, 'left'), (3, 'DEBT', 2, 'left'), (5, 'TYPE', 1, 'left'), (6, 'Balance', 1, 'right'), (7, 'APR', 1, 'right'),
                         (8, 'Month', 1, 'right'), (9, 'PAID OFF IN', 2, 'left'), (11, 'Interest paid', 2, 'right'), (13, 'TIMELINE', 8, 'left')]:
        B.th(ws, 14, c, h, w_, al)
    for k in range(1, ND + 1):
        r = 14 + k; col = L(KC + k - 1)
        B.fx(ws, r, 2, f'=IF(C{r}="","",{k})', '0', True, align='left', color=GOLD)
        B.fx(ws, r, 3, f'=IF({col}$40="","",{col}$40)', None, True, align='left', w=2)
        B.fx(ws, r, 5, f'=IF(C{r}="","",INDEX({TYPESR},{col}$37))', None, align='left', size=9)
        B.fx(ws, r, 6, f'=IF(C{r}="","",{col}${MR0})', NUM)
        B.fx(ws, r, 7, f'=IF(C{r}="","",{col}$38)', APRF)
        B.fx(ws, r, 8, f'=IF(C{r}="","",IF({col}${MRL}>0.005,"360+",COUNTIF({col}${MR0 + 1}:{col}${MRL},">0.005")+1))', '0')
        B.fx(ws, r, 9, f'=IF(OR(C{r}="",NOT(ISNUMBER(H{r}))),IF(C{r}="","","30+ years"),{MNAME(f"DATE(YEAR({STARTC}),MONTH({STARTC})+H{r}-1,1)")})', None, align='left')
        B.fx(ws, r, 10, '', None)
        B.fx(ws, r, 11, f'=IF(C{r}="","",{col}$38/12*SUM({col}${MR0}:{col}${MRL - 1}))', NUM, w=2)
        B.fx(ws, r, 13, f'=IF(OR(C{r}="",NOT(ISNUMBER(H{r}))),"",REPT("█",MAX(1,ROUND(H{r}/MAX(1,MIN({HZ},$BC$7))*30,0))))', None, align='left', w=8,
             color=[DSAGE, GOLD, CHAR, 'C9B79C'][(k - 1) % 4], size=8)
        ws.row_dimensions[r].height = 19
    ws.row_dimensions[35].height = 10
    B.section(ws, 36, 2, 'Month by month', 8)
    B.text(ws, 36, 11, '="Balance left on each debt at the end of each month, in plan order. Amounts in "&Settings!$C$8', 9, False, MUTED, w=12, italic=True)
    # parameter rows: 37 idx (hidden row), 38 APR, 39 minimum, 40 names
    B.text(ws, 38, 9, 'APR', 8, True, MUTED, align='right'); B.text(ws, 39, 9, 'Minimum', 8, True, MUTED, align='right')
    for k in range(1, ND + 1):
        c = KC + k - 1; col = L(c)
        ws.cell(37, c, f'=IFERROR(MATCH({k},{rank},0),"")').font = F(7, color='C9C2B6')
        x = ws.cell(38, c, f'=IF({col}$37="",0,N(INDEX({APRR},{col}$37)))'); x.number_format = '0.0%;-0.0%;""'; x.font = F(8, color=MUTED)
        x.alignment = Alignment(horizontal='right')
        x = ws.cell(39, c, f'=IF({col}$37="",0,N(INDEX({MINR},{col}$37)))'); x.number_format = NUM; x.font = F(8, color=MUTED)
        x.alignment = Alignment(horizontal='right')
        B.th(ws, 40, c, f'=IF({col}$37="","",INDEX({NAMES},{col}$37))', 1, 'right')
        ws.cell(40, c).alignment = Alignment(horizontal='right', vertical='center', wrap_text=True)
    ws.row_dimensions[37].hidden = True
    ws.row_dimensions[40].height = 30
    for c, h in [(2, 'MONTH'), (3, 'DATE'), (4, 'Owed at start'), (5, 'Interest'), (6, 'Paid'), (7, 'Left at end'), (8, 'Debts'), (9, 'EXTRA GOES TO')]:
        B.th(ws, 40, c, h, 1, 'left' if c in (2, 3, 9) else 'right')
        ws.cell(40, c).alignment = Alignment(horizontal='left' if c in (2, 3, 9) else 'right', vertical='center', wrap_text=True, indent=1 if c in (2, 3, 9) else 0)
    # month 0
    r = MR0
    B.fx(ws, r, 2, 'Start', None, True, align='left'); B.fx(ws, r, 3, f'={STARTC}', MON, align='left')
    for c in (4, 5, 6): B.fx(ws, r, c, '', None)
    B.fx(ws, r, 7, f'=SUM(K{r}:AD{r})', NUM, True); B.fx(ws, r, 8, f'=COUNTIF(K{r}:AD{r},">0")', '0'); B.fx(ws, r, 9, '', None)
    for k in range(ND):
        col = L(KC + k)
        B.fx(ws, r, KC + k, f'=IF({col}$37="",0,N(INDEX({BALR},{col}$37)))', NUM, True)
    for m in range(1, HZ + 1):
        r = MR0 + m; p = r - 1
        B.fx(ws, r, 2, m, '0', align='left')
        B.fx(ws, r, 3, f'=DATE(YEAR({STARTC}),MONTH({STARTC})+{m - 1},1)', MON, align='left')
        B.fx(ws, r, 4, f'=SUM(K{p}:AD{p})', NUM)
        B.fx(ws, r, 5, f'=AZ{r}-D{r}', NUM2)
        B.fx(ws, r, 7, f'=SUM(K{r}:AD{r})', NUM, True)
        B.fx(ws, r, 6, f'=AZ{r}-G{r}', NUM)
        B.fx(ws, r, 8, f'=COUNTIF(K{r}:AD{r},">0")', '0;-0;"–"')
        B.fx(ws, r, 9, f'=IF(G{r}<=0,IF(D{r}>0,"✓ Debt-free!",""),INDEX($K$40:$AD$40,MATCH(TRUE,INDEX(K{r}:AD{r}>0,0),0)))', None, align='left', size=9)
        for k in range(ND):
            c = KC + k; col = L(c); rc = L(REM0 + k)
            ws.cell(r, REM0 + k, f'=MAX(0,{col}{p}*(1+{col}$38/12)-{col}$39)')
            if k == 0:
                f = f'=ROUND({rc}{r}-MIN({rc}{r},$BA{r}),2)'
            else:
                f = f'=ROUND({rc}{r}-MIN({rc}{r},MAX(0,$BA{r}-SUM($AF{r}:{L(REM0 + k - 1)}{r}))),2)'
            x = ws.cell(r, c, f); x.number_format = NUM; x.font = F(9.5, color=CHAR); x.alignment = Alignment(horizontal='right', indent=1)
            x.fill = fill(BAND if r % 2 else WHITE)
        ws.cell(r, CAZ, f'=SUMPRODUCT(K{p}:AD{p},1+K$38:AD$38/12)')
        ws.cell(r, CBA, f'=MAX(0,{BUDGET}-(AZ{r}-SUM(AF{r}:AY{r})))')
        ws.row_dimensions[r].height = 18
    ws.conditional_formatting.add(f'I{MR0 + 1}:I{MRL}', FormulaRule(formula=[f'LEFT(I{MR0 + 1},1)="✓"'], font=Font(name=FONT, color=DSAGE, bold=True)))
    ws.conditional_formatting.add(f'K{MR0 + 1}:AD{MRL}', FormulaRule(formula=[f'AND(K{MR0 + 1}=0,K{MR0}>0)'], font=Font(name=FONT, color=DSAGE, bold=True), fill=fill(TINT)))
    ws.conditional_formatting.add(f'B{MR0 + 1}:I{MRL}', FormulaRule(formula=[f'$D{MR0 + 1}=0'], font=Font(name=FONT, color='D3CBBE')))
    for c in range(REM0, CBA + 1): ws.column_dimensions[L(c)].hidden = True
    ws.column_dimensions['AE'].width = 3
    B.protect(ws)
    return H


build_plan('Snowball Plan', RSB, 'Smallest balance first. Each debt you clear frees its payment for the next: quick wins that keep you going.', 'sb')
build_plan('Avalanche Plan', RAV, 'Highest interest rate first. Usually the least interest overall, but the first win can take longer.', 'av')
build_plan('Custom Plan', RCU, 'Your own order, from the MY ORDER column on the Debts tab. Debts without a number follow in snowball order.', 'cu')
PQ = {'sb': "'Snowball Plan'", 'av': "'Avalanche Plan'", 'cu': "'Custom Plan'"}

def style_lines(ch):
    """snowball: thick solid dark sage; avalanche: dashed copper on top; minimums: thin light"""
    for s_, w_, dash in zip(ch.series, (52000, 30000, 22000), (None, 'dash', None)):
        s_.graphicalProperties.line.width = w_
        if dash: s_.graphicalProperties.line.prstDash = dash
        s_.smooth = False


# ================================================================== Compare (+ minimums-only engine)
ws = S['Compare']
B.page(ws, 'Compare: snowball vs avalanche', 'Both methods side by side, plus your own order and minimums only. Same money each month, different order.',
       {2: 21, 3: 19, 4: 9, 5: 8, 6: 13, 7: 15, 8: 10, 9: 13, 10: 12, 11: 2}, ncols=20, nrows=MRL + 3)
cq = 'Compare'
# minimums-only engine in AF..AY (Debts order), AZ total
for i in range(ND):
    c = REM0 + i; col = L(c); dr = D0 + i
    ws.cell(38, c, f'=IF(Debts!$M${dr}=1,N(Debts!$F${dr}),0)'); ws.cell(39, c, f'=IF(Debts!$M${dr}=1,N(Debts!$G${dr}),0)')
    ws.cell(MR0, c, f'=IF(Debts!$M${dr}=1,N(Debts!$E${dr}),0)')
    for m in range(1, HZ + 1):
        r = MR0 + m
        ws.cell(r, c, f'=ROUND(MAX(0,{col}{r - 1}*(1+{col}$38/12)-{col}$39),2)')
    ws.cell(MRL + 1, c, f'=SUM({col}{MR0}:{col}{MRL - 1})')
for r in range(MR0, MRL + 1): ws.cell(r, CAZ, f'=SUM(AF{r}:AY{r})')
ws.cell(MRL + 1, CAZ, f'=SUMPRODUCT(AF38:AY38/12,AF{MRL + 1}:AY{MRL + 1})')
for c in range(REM0, CAZ + 1): ws.column_dimensions[L(c)].hidden = True
BASE_M = f'IF(AZ{MR0}<=0,0,IF(AZ{MRL}>0.005,{HZ + 1},COUNTIF(AZ{MR0 + 1}:AZ{MRL},">0.005")+1))'
B.section(ws, 7, 2, 'Side by side', 8)
for c, h, al in [(2, 'METHOD', 'left'), (3, 'Debt-free by', 'right'), (4, 'Months', 'right'), (5, 'Years', 'right'), (6, 'Total interest', 'right'),
                 (7, 'Interest saved vs minimums', 'right'), (8, 'Months saved', 'right'), (9, 'First debt gone', 'right'), (10, 'Total paid', 'right')]:
    B.th(ws, 8, c, h, 1, al); ws.cell(8, c).alignment = Alignment(horizontal=al, vertical='center', wrap_text=True, indent=1 if al == 'left' else 0)
ws.row_dimensions[8].height = 30
# row 9 minimums only
ws['L9'] = f'={BASE_M}'; ws['L9'].font = F(7, color='C9C2B6')
B.fx(ws, 9, 2, 'Minimums only', None, True, align='left', color=MUTED)
B.fx(ws, 9, 3, f'=IF(L9=0,"–",IF(L9>{HZ},"30+ years",{MNAME(f"DATE(YEAR({STARTC}),MONTH({STARTC})+L9-1,1)")}))', None)
B.fx(ws, 9, 4, f'=IF(L9>{HZ},"360+",L9)', '0'); B.fx(ws, 9, 5, f'=IF(L9>{HZ},"30+",L9/12)', '0.0')
B.fx(ws, 9, 6, f'=AZ{MRL + 1}', NUM); B.fx(ws, 9, 7, '', None); B.fx(ws, 9, 8, '', None)
B.fx(ws, 9, 9, f'=IF(L9=0,"",MIN(19:19))', None)
for i in range(ND):   # minimum-only payoff month per debt in row 19.. col I later; first-debt from per-debt table
    pass
B.fx(ws, 9, 10, f'=Debts!$E${DT}+F9', NUM)
CMP = {}
for j, (lab, sh) in enumerate([('Snowball', 'sb'), ('Avalanche', 'av'), ('My own order', 'cu')]):
    r = 10 + j; H = PLAN[sh]; CMP[sh] = r
    ws.cell(r, 12, f'={H["months"]}').font = F(7, color='C9C2B6')
    B.fx(ws, r, 2, lab, None, True, align='left', color=[DSAGE, '9A7550', CHAR][j])
    B.fx(ws, r, 3, f'=IF(L{r}=0,"–",IF(L{r}>{HZ},"30+ years",{MNAME(H["date"])}))', None, True)
    B.fx(ws, r, 4, f'=IF(L{r}>{HZ},"360+",L{r})', '0'); B.fx(ws, r, 5, f'=IF(L{r}>{HZ},"30+",L{r}/12)', '0.0')
    B.fx(ws, r, 6, f'={H["int"]}', NUM, True)
    B.fx(ws, r, 7, f'=IF(L{r}=0,"",$F$9-F{r})', NUM, True, color=DSAGE)
    B.fx(ws, r, 8, f'=IF(OR(L{r}=0,L{r}>{HZ}),"",IF($L$9>{HZ},"30+ yrs",$L$9-L{r}))', '0')
    B.fx(ws, r, 9, f'=IF({H["first"]}="","","Month "&{H["first"]})', None)
    B.fx(ws, r, 10, f'={H["paid"]}', NUM)
r = 13
ws.cell(r, 12, f'=CHOOSE({MI},L10,L11,L12)').font = F(7, color='C9C2B6')
B.fx(ws, r, 2, '="Your plan: "&LOWER(' + METHOD + ')', None, True, TINT, 'left')
for c in range(3, 11):
    B.fx(ws, r, c, f'=CHOOSE({MI},{L(c)}10,{L(c)}11,{L(c)}12)', ['', None, '0', '0.0', NUM, NUM, '0', None, NUM][c - 2] or None, True, TINT)
for c in (6, 7, 10): ws.cell(r, c).number_format = NUM
ws.cell(r, 4).number_format = '0'; ws.cell(r, 5).number_format = '0.0'; ws.cell(r, 8).number_format = '0'
CH = {k: f'Compare!${L(c)}$13' for k, c in [('date', 3), ('months', 12), ('int', 6), ('saved', 7), ('msaved', 8), ('first', 9), ('paid', 10)]}
B.text(ws, 14, 2, '="Minimums only: interest is counted for up to 30 years"&IF($L$9>' + str(HZ) + '," (some debts would still not be paid off by then, so the real saving is bigger)","")&". Amounts in "&Settings!$C$8&"."',
       8.5, False, MUTED, w=9, italic=True)
# insight bar
DIFF_INT = 'Compare!$F$10-Compare!$F$11'
FIRSTGAP = f'N({PLAN["av"]["first"]})-N({PLAN["sb"]["first"]})'
SAVES = f'IF(F10>=F11,"Avalanche saves "&{M("F10-F11")},"Snowball saves "&{M("F11-F10")})&" in interest"'
FIRSTW = f'IF({FIRSTGAP}>0,"Snowball clears your first debt sooner",IF({FIRSTGAP}<0,"Avalanche clears your first debt sooner","Both clear the first debt in the same month"))&" (month "&N({PLAN["sb"]["first"]})&" vs month "&N({PLAN["av"]["first"]})&")."'
B.bar(ws, 15, 2, 9, 'IN SHORT', f'=IF(L10=0,"Add your debts on the Debts tab to compare.",IF(ABS(F10-F11)<1,"Both methods cost about the same here: pick the one you will stick to.",{SAVES}&". "&{FIRSTW}))')
ws.row_dimensions[15].height = 40
# per-debt payoff months
B.section(ws, 17, 2, 'When each debt is paid off (month number)', 8)
for c, h, al in [(2, 'DEBT', 'left'), (3, 'Balance', 'right'), (4, 'APR', 'right'), (5, 'Snowball', 'right'), (6, 'Avalanche', 'right'),
                 (7, 'My own order', 'right'), (8, 'Minimums only', 'right')]:
    B.th(ws, 18, c, h, 1, al)
for i in range(ND):
    r = 19 + i; dr = D0 + i; col = L(REM0 + i)
    B.fx(ws, r, 2, f'=IF(Debts!$M${dr}=1,Debts!$C${dr},"")', None, True, align='left')
    B.fx(ws, r, 3, f'=IF(B{r}="","",Debts!$E${dr})', NUM); B.fx(ws, r, 4, f'=IF(B{r}="","",Debts!$F${dr})', APRF)
    for j, sh in enumerate(['sb', 'av', 'cu']):
        rk = ['N', 'O', 'P'][j]
        B.fx(ws, r, 5 + j, f'=IF(B{r}="","",INDEX({PQ[sh]}!$H$15:$H$34,Debts!${rk}${dr}))', '0')
    B.fx(ws, r, 8, f'=IF(B{r}="","",IF({col}{MRL}>0.005,"360+",COUNTIF({col}{MR0 + 1}:{col}{MRL},">0.005")+1))', '0', color=MUTED)
    ws.row_dimensions[r].height = 18
ws['I9'] = '=IF(L9=0,"",IF(COUNT(H19:H38)=0,"",IF(MIN(H19:H38)>0,"Month "&MIN(H19:H38),"")))'
# chart sample table
SMP0 = 42
B.section(ws, SMP0 - 2, 2, 'Balance over time (chart data)', 8)
ws['L40'] = f'=MAX(1,CEILING(MIN({HZ},MAX(1,L10,L11,L12))/39,1))'; ws['L40'].font = F(7, color='C9C2B6')
for c, h, al in [(2, 'MONTH', 'left'), (3, 'DATE', 'left'), (4, 'Snowball', 'right'), (5, 'Avalanche', 'right'), (6, 'My own order', 'right'), (7, 'Minimums only', 'right')]:
    B.th(ws, SMP0 - 1, c, h, 1, al)
for j in range(40):
    r = SMP0 + j
    B.fx(ws, r, 2, f'=MIN({HZ},{j}*$L$40)', '0', align='left')
    B.fx(ws, r, 3, f'=LEFT(INDEX({MONTHREF},MONTH(DATE(YEAR({STARTC}),MONTH({STARTC})+B{r},1))),3)&" "&RIGHT(YEAR(DATE(YEAR({STARTC}),MONTH({STARTC})+B{r},1)),2)', None, align='left')
    for k, sh in enumerate(['sb', 'av', 'cu']):
        B.fx(ws, r, 4 + k, f'=INDEX({PQ[sh]}!$G${MR0}:$G${MRL},B{r}+1)', NUM)
    B.fx(ws, r, 7, f'=INDEX($AZ${MR0}:$AZ${MRL},B{r}+1)', NUM)
    ws.row_dimensions[r].height = 17
ws.column_dimensions['L'].hidden = True
cats = Reference(ws, min_col=3, min_row=SMP0, max_row=SMP0 + 39)
line_chart(ws, 'L7', 'Debt left over time', cats, [Reference(ws, min_col=c, min_row=SMP0 - 1, max_row=SMP0 + 39) for c in (4, 5, 7)],
           w=15.5, h=8.2, colors=['5F7A57', 'C0782F', 'C9B79C'])
style_lines(ws._charts[-1])
bar_chart(ws, 'L25', 'Total interest by method', Reference(ws, min_col=2, min_row=9, max_row=12), Reference(ws, min_col=6, min_row=9, max_row=12),
          w=15.5, h=7.6, colors=[GOLD], legend=False, titles_from_data=False)
ch = ws._charts[-1]
for k, col in enumerate(['C9B79C', DSAGE, GOLD, CHAR]):
    p = DataPoint(idx=k); p.graphicalProperties.solidFill = col; p.graphicalProperties.line.solidFill = col; ch.series[0].dPt.append(p)
B.protect(ws)

# ================================================================== Settings recommendation (needs Compare)
ws = S['Settings']
reco = (f'=IF({QN_}<5,"Answer all 5 questions for a recommendation ("&{QN_}&" of 5 so far).",IF({QS_}>={QA_},"SNOWBALL fits you best: quick wins keep you going. ","AVALANCHE fits you best: you can wait for the first win. ")'
        f'&IF(Compare!$L$10=0,"","On your numbers, avalanche saves "&{M("Compare!$F$10-Compare!$F$11")}&" in interest and snowball clears your first debt in month "&{PLAN["sb"]["first"]}&" (avalanche: month "&{PLAN["av"]["first"]}&")."))')
B.box(ws, 22, 2, 22, 4, GOLDT, 'E6D9B5')
c = B.text(ws, 22, 2, reco, 10.5, True, '6B5B45', w=3, indent=1); ws.row_dimensions[22].height = 66
B.text(ws, 23, 2, 'Then pick your method at the top of this tab. You can switch any time: every tab follows.', 9, False, MUTED, w=3, italic=True)
B.tip(ws, 25, 2, 'Questions about the file: joel@wayofwealthcoaching.com  ·  Way of Wealth Studio', 5, 1, 26)
RECO_SHORT = f'IF({QN_}<5,"Take the 5-question method check on Settings",IF({QS_}>={QA_},"Snowball","Avalanche"))'

# ================================================================== Payment Log
ws = S['Payment Log']
LG0 = 9; LGN = 500; LG1 = LG0 + LGN - 1
B.page(ws, 'Payment log', 'Step 4: log each payment you make. Add the balance from your statement when you have it: it keeps the tracker exact.',
       {2: 14, 3: 22, 4: 14, 5: 18, 6: 30}, ncols=6, nrows=LG1 + 2)
for c, h, al in [(2, 'DATE', 'left'), (3, 'DEBT', 'left'), (4, '="PAID ("&Settings!$C$8&")"', 'right'), (5, 'NEW BALANCE (optional)', 'right'), (6, 'NOTE', 'left')]:
    B.th(ws, 8, c, h, 1, al)
rows = list(LOG) + [(dt.datetime.strptime(a[0], '%Y-%m-%d'), a[1], a[2], a[3], a[4] if len(a) > 4 else None) for a in LOGADD]
for i in range(LGN):
    r = LG0 + i
    t = rows[i] if i < len(rows) else (None,) * 5
    B.inp(ws, r, 2, t[0], DATE); B.inp(ws, r, 3, t[1]); B.inp(ws, r, 4, t[2], NUM2, 'right'); B.inp(ws, r, 5, t[3], '#,##0.00;-#,##0.00;0.00', 'right'); B.inp(ws, r, 6, t[4])
    ws.cell(r, 8, f'=IF(OR(NOT(ISNUMBER(B{r})),C{r}="",E{r}=""),0,B{r}+ROW()/100000)')
    ws.cell(r, 9, f'=IF(OR(NOT(ISNUMBER(B{r})),C{r}=""),0,B{r}+ROW()/100000)')
    ws.cell(r, 10, f'=IF(ISNUMBER(B{r}),YEAR(B{r})*100+MONTH(B{r}),0)')
    for cc in (8, 9, 10): ws.cell(r, cc).font = F(7, color='C9C2B6')
    ws.row_dimensions[r].height = 19
B.dv(ws, f'C{LG0}:C{LG1}', ref='=' + NAMES)
for col in 'HIJ': ws.column_dimensions[col].hidden = True
LD, LDEBT, LAMT, LBAL, LNOTE, LSK, LK, LMK = (f"'Payment Log'!${c}${LG0}:${c}${LG1}" for c in 'BCDEFHIJ')
B.text(ws, 7, 2, f'=COUNT(D{LG0}:D{LG1})&" payments logged · "&{M(f"SUM(D{LG0}:D{LG1})")}&" paid so far"', 9, True, DSAGE, w=5)
ws.conditional_formatting.add(f'F{LG0}:F{LG1}', FormulaRule(formula=[f'F{LG0}="Paid off!"'], font=Font(name=FONT, color=DSAGE, bold=True)))
B.protect(ws)

# ================================================================== Payoff Tracker
ws = S['Payoff Tracker']
B.page(ws, 'Payoff tracker', 'Your real progress from the Payment Log: balance now, percent paid and a stamp when each debt is gone.',
       {2: 22, 3: 20, 4: 12, 5: 8, 6: 18, 7: 12, 8: 12, 9: 7, 10: 15, 11: 3}, ncols=11, nrows=60)
T0 = 20; T1 = T0 + ND - 1
# B debt | C status | D balance now | E % paid | F progress | G start | H paid so far | I due | J type
for c, h, al in [(2, 'DEBT', 'left'), (3, 'STATUS', 'left'), (4, 'Balance now', 'right'), (5, '% paid', 'right'), (6, 'PROGRESS', 'left'),
                 (7, 'Start', 'right'), (8, 'Paid so far', 'right'), (9, 'Due', 'right'), (10, 'TYPE', 'left')]:
    B.th(ws, T0 - 1, c, h, 1, al)
for i in range(ND):
    r = T0 + i; dr = D0 + i
    B.fx(ws, r, 2, f'=IF(Debts!$M${dr}=1,Debts!$C${dr},"")', None, True, align='left')
    B.fx(ws, r, 10, f'=IF(B{r}="","",Debts!$D${dr})', None, align='left', size=9)
    B.fx(ws, r, 9, f'=IF(OR(B{r}="",Debts!$H${dr}=""),"",Debts!$H${dr})', '0')
    B.fx(ws, r, 7, f'=IF(B{r}="","",Debts!$E${dr})', NUM)
    B.fx(ws, r, 8, f'=IF(B{r}="","",SUMIFS({LAMT},{LDEBT},B{r}))', NUM)
    # latest statement key / balance (hidden M, N)
    ws.cell(r, 13, f'=IF(B{r}="",0,SUMPRODUCT(MAX(({LDEBT}=B{r})*{LSK})))').font = F(7, color='C9C2B6')
    ws.cell(r, 14, f'=IF(M{r}=0,"",INDEX({LBAL},MATCH(M{r},{LSK},0)))').font = F(7, color='C9C2B6')
    B.fx(ws, r, 4, f'=IF(B{r}="","",IF(M{r}>0,MAX(0,N{r}-SUMIFS({LAMT},{LDEBT},B{r},{LK},">"&M{r})),MAX(0,G{r}-H{r})))', NUM, True)
    B.fx(ws, r, 5, f'=IF(OR(B{r}="",N(G{r})=0),"",MAX(0,MIN(1,1-D{r}/G{r})))', '0%')
    B.fx(ws, r, 6, f'=IF(E{r}="","",IFERROR(SPARKLINE(E{r},{{"charttype","bar";"max",1;"color1","#8FA585"}}),REPT("█",ROUND(E{r}*12,0))&REPT("░",12-ROUND(E{r}*12,0))))', None,
         align='left', color=DSAGE, size=8)
    sb_ = f'INDEX(CHOOSE({MI},{PQ["sb"]}!$I$15:$I$34,{PQ["av"]}!$I$15:$I$34,{PQ["cu"]}!$I$15:$I$34),INDEX(CHOOSE({MI},Debts!$N${dr},Debts!$O${dr},Debts!$P${dr}),1))'
    B.fx(ws, r, 3, f'=IF(B{r}="","",IF(D{r}<=0.005,"★ PAID OFF ★","plan: "&{sb_}))', None, True, align='left', size=9)
    ws.row_dimensions[r].height = 22
ws.column_dimensions['M'].hidden = True; ws.column_dimensions['N'].hidden = True
ws.conditional_formatting.add(f'C{T0}:C{T1}', FormulaRule(formula=[f'LEFT(C{T0},1)="★"'], font=Font(name=FONT, color=WHITE, bold=True), fill=fill(DSAGE)))
ws.conditional_formatting.add(f'B{T0}:B{T1}', FormulaRule(formula=[f'$C{T0}="★ PAID OFF ★"'], font=Font(name=FONT, color='9AA894')))
ws.conditional_formatting.add(f'D{T0}:J{T1}', FormulaRule(formula=[f'$C{T0}="★ PAID OFF ★"'], font=Font(name=FONT, color='9AA894')))
LEFTNOW = f"SUM('Payoff Tracker'!$D${T0}:$D${T1})"
PAIDSOFAR = f'SUM({LAMT})'
CLEARED = f"COUNTIF('Payoff Tracker'!$C${T0}:$C${T1},\"★*\")"
NDEBTS = f'COUNTIF({ACTR},1)'
PCT = f'IF({TOTAL0}=0,0,MAX(0,1-{LEFTNOW}/{TOTAL0}))'
for r, h in [(7, 22), (8, 30), (9, 18), (10, 8), (11, 22), (12, 30), (13, 18)]: ws.row_dimensions[r].height = h
CHOSEN_DATE = f'INDEX(CHOOSE({MI},{PLAN["sb"]["date"]},{PLAN["av"]["date"]},{PLAN["cu"]["date"]}),1)'
MLEFT = f'IF(OR({CH["months"]}=0,{CH["months"]}>{HZ}),"",MAX(0,(YEAR({CHOSEN_DATE})-YEAR(TODAY()))*12+MONTH({CHOSEN_DATE})-MONTH(TODAY())))'
B.hero(ws, 7, 2, 3, 7, '="DEBT-FREE COUNTDOWN · "&UPPER(' + METHOD + ')', f'=IF({MLEFT}="","–",{MLEFT}&" months")',
       f'=IF({MLEFT}="","Add your debts to start the countdown.","to go, if you keep to your plan. Debt-free by "&Compare!$C$13&".")', '="Counted from today to your plan\'s debt-free month"')
B.kpi(ws, 7, 6, 'PAID SO FAR', f'={M(PAIDSOFAR)}', f'=COUNT({LAMT})&" payments logged"', w=2, accent=DSAGE)
B.kpi(ws, 7, 8, 'LEFT NOW', f'={M(LEFTNOW)}', f'="of "&{M(TOTAL0)}&" at the start"', w=2, accent=CHAR)
B.kpi(ws, 11, 6, 'PERCENT PAID', f'=TEXT({PCT},"0%")', '="of your starting debt"', w=2, accent=GOLD)
B.kpi(ws, 11, 8, 'DEBTS CLEARED', f'={CLEARED}&" of "&{NDEBTS}', f'=IF({CLEARED}=0,"your first stamp is coming","★ keep going")', w=2, accent=CORAL)
ws.row_dimensions[14].height = 8
B.text(ws, 15, 2, 'ALL DEBTS', 8, True, MUTED, indent=1)
B.text(ws, 15, 3, f'=IFERROR(SPARKLINE({PCT},{{"charttype","bar";"max",1;"color1","#8FA585"}}),REPT("█",ROUND({PCT}*40,0))&REPT("░",40-ROUND({PCT}*40,0)))&""', 12, False, DSAGE, w=6)
ws.cell(15, 3).value = f'=IFERROR(SPARKLINE({PCT},{{"charttype","bar";"max",1;"color1","#8FA585"}}),REPT("█",ROUND({PCT}*40,0))&REPT("░",40-ROUND({PCT}*40,0)))'
B.text(ws, 15, 9, f'=TEXT({PCT},"0%")&" paid"', 11, True, CHAR, w=2)
ws.row_dimensions[15].height = 26
B.text(ws, 17, 2, 'Balance now = the newest statement balance you logged, minus payments after it. With no statement logged it is the start balance minus your payments (interest not included), so add a statement balance now and then.',
       8.5, False, MUTED, w=9, italic=True)
ws.row_dimensions[17].height = 26
bar_chart(ws, f'B{T1 + 3}', 'Start vs balance now', Reference(ws, min_col=2, min_row=T0, max_row=T0 + 9),
          Reference(ws, min_col=7, max_col=7, min_row=T0 - 1, max_row=T0 + 9), w=16, h=7.2, colors=['C9B79C'])
tch = ws._charts[-1]
c2 = BarChart(); c2.add_data(Reference(ws, min_col=4, min_row=T0 - 1, max_row=T0 + 9), titles_from_data=True)
s2 = c2.series[0]; s2.graphicalProperties.solidFill = DSAGE; s2.graphicalProperties.line.solidFill = DSAGE; tch.series.append(s2)
tch.series[0].tx = SeriesLabel(v='Start'); tch.series[1].tx = SeriesLabel(v='Balance now')
B.protect(ws)

# ================================================================== Dashboard
ws = S['Dashboard']
B.page(ws, 'Dashboard', '', {c: 8.6 for c in range(2, 19)}, ncols=18, nrows=110)
ws['B2'] = f'=IF(Settings!$C$7="","Your",Settings!$C$7&"\'s")&" debt-free plan · "&{METHOD}&" method"'
ws['B2'].font = F(20, True)
ws['B3'] = f'="Paying "&{M(BUDGET)}&" a month: your minimums plus "&{M(f"MAX(0,N({EXTRA}))")}&" extra   ·   amounts in "&{CUR}'
ws['B3'].font = F(10, color=MUTED)
B.text(ws, 7, 2, 'METHOD CHECK', 8, True, MUTED, w=2, indent=1)
B.text(ws, 7, 4, f'="You chose "&LOWER({METHOD})&". Method check says: "&{RECO_SHORT}&". Change either on Settings."', 9.5, False, CHAR, w=14, indent=1)
ws.row_dimensions[7].height = 24; ws.row_dimensions[8].height = 10
for r, h in [(9, 22), (10, 30), (11, 18), (12, 8), (13, 22), (14, 30), (15, 18)]: ws.row_dimensions[r].height = h
B.hero(ws, 9, 2, 7, 7, '="DEBT-FREE BY · " & UPPER(' + METHOD + ')', f'=Compare!$C$13',
       f'=IF({CH["months"]}=0,"Add your debts on the Debts tab to see your debt-free date.",IF({CH["months"]}>{HZ},"Your plan runs past 30 years. Raise a minimum or the extra amount on Settings.",'
       f'{CH["months"]}&" months from your start, and "&{M("N(" + CH["saved"] + ")")}&" less interest than paying only the minimums."))',
       f'="Every month, in order: the "&CHOOSE({MI},"Snowball Plan","Avalanche Plan","Custom Plan")&" tab"')
ws.cell(9, 2).value = f'="DEBT-FREE BY · "&UPPER({METHOD})'
B.kpi(ws, 9, 10, 'TOTAL DEBT', f'={M(TOTAL0)}', f'={NDEBTS}&" debts at the start"', w=4, accent=CHAR)
B.kpi(ws, 9, 14, 'MONTHS TO FREEDOM', f'=IF({CH["months"]}=0,"–",IF({CH["months"]}>{HZ},"360+",{CH["months"]}))',
      f'=IF(OR({CH["months"]}=0,{CH["months"]}>{HZ}),"",INT({CH["months"]}/12)&" years "&MOD({CH["months"]},12)&IF(MOD({CH["months"]},12)=1," month"," months"))', w=4, accent=DSAGE)
B.kpi(ws, 13, 10, 'TOTAL INTEREST', f'={M(CH["int"])}', '="on your plan, start to finish"', w=4, accent=GOLD)
B.kpi(ws, 13, 14, 'INTEREST SAVED', f'={M("N(" + CH["saved"] + ")")}', f'=IF(Compare!$L$9>{HZ},"vs minimums (30 years counted)","vs paying only the minimums")', w=4, accent=DSAGE)
ws.row_dimensions[16].height = 10
for r, h in [(17, 22), (18, 30), (19, 18)]: ws.row_dimensions[r].height = h
B.kpi(ws, 17, 2, 'PAID SO FAR', f'={M(PAIDSOFAR)}', f'=COUNT({LAMT})&" payments in the log"', w=4, accent=DSAGE)
B.kpi(ws, 17, 6, 'PERCENT PAID', f'=TEXT({PCT},"0%")', f'="left now: "&{M(LEFTNOW)}', w=4, accent=GOLD)
B.kpi(ws, 17, 10, 'FIRST DEBT GONE', f'=IF(Compare!$I$13="","–",Compare!$I$13)', f'=INDEX(CHOOSE({MI},{PLAN["sb"]["firstname"]},{PLAN["av"]["firstname"]},{PLAN["cu"]["firstname"]}),1)&" · your first quick win"', w=4, accent=CORAL)
B.kpi(ws, 17, 14, 'DEBTS CLEARED', f'={CLEARED}&" of "&{NDEBTS}', f'="months saved vs minimums: "&Compare!$H$13', w=4, accent=CHAR)
ws.row_dimensions[20].height = 8
B.bar(ws, 21, 2, 17, 'NEXT STEP',
      f'=IF({NDEBTS}=0,"Fill in Settings, then list your debts on the Debts tab.",IF(COUNTIF(Debts!$K${D0}:$K${D1},"✕*")>0,"✕ The minimum on "&INDEX({NAMES},MATCH("✕*",Debts!$K${D0}:$K${D1},0))&" does not cover its interest. Raise it if you can (Debts tab).",'
      f'IF({CH["months"]}>{HZ},"✕ Your plan runs past 30 years. Add even a small extra amount on Settings.",'
      f'"Pay every minimum, and put the extra on "&INDEX(CHOOSE({MI},{PQ["sb"]}!$C$15:$C$34,{PQ["av"]}!$C$15:$C$34,{PQ["cu"]}!$C$15:$C$34),MATCH("plan*",\'Payoff Tracker\'!$J${T0}:$J${T1},0)*0+1+SUMPRODUCT(--(INDEX(CHOOSE({MI},{PQ["sb"]}!$C$15:$C$34,{PQ["av"]}!$C$15:$C$34,{PQ["cu"]}!$C$15:$C$34),0)="")*0))&" until it is gone. Log each payment in the Payment Log.")))')
ws.conditional_formatting.add('C21', FormulaRule(formula=['LEFT(C21,1)="✕"'], font=Font(name=FONT, color=CORAL, bold=True)))
# payoff order table for the chosen plan (first 10) + now
OT0 = 25
B.section(ws, OT0 - 2, 2, '="Payoff order · "&LOWER(' + METHOD + ')', 8)
for c, h, w_, al in [(2, '#', 1, 'left'), (3, 'DEBT', 2, 'left'), (5, 'Start', 1, 'right'), (6, 'Left now', 1, 'right'), (7, 'Month', 1, 'right'), (8, 'PAID OFF IN', 2, 'left')]:
    B.th(ws, OT0 - 1, c, h, w_, al)
for k in range(8):
    r = OT0 + k; pr = 15 + k
    pick = lambda col: f'CHOOSE({MI},{PQ["sb"]}!${col}${pr},{PQ["av"]}!${col}${pr},{PQ["cu"]}!${col}${pr})'
    B.fx(ws, r, 2, f'=IF(C{r}="","",{k + 1})', '0', True, align='left', color=GOLD)
    B.fx(ws, r, 3, f'={pick("C")}', None, True, align='left', w=2)
    B.fx(ws, r, 5, f'=IF(C{r}="","",{pick("F")})', NUM)
    B.fx(ws, r, 6, f"=IF(C{r}=\"\",\"\",IFERROR(INDEX('Payoff Tracker'!$D${T0}:$D${T1},MATCH(C{r},'Payoff Tracker'!$B${T0}:$B${T1},0)),\"\"))", NUM, True)
    B.fx(ws, r, 7, f'=IF(C{r}="","",{pick("H")})', '0')
    B.fx(ws, r, 8, f'=IF(C{r}="","",{pick("I")})', None, align='left', w=2)
    ws.row_dimensions[r].height = 19
# fix next-step: debt to focus = first in order with balance now > 0
ws['C21'] = (f'=IF({NDEBTS}=0,"Fill in Settings, then list your debts on the Debts tab.",IF(COUNTIF(Debts!$K${D0}:$K${D1},"✕*")>0,"✕ The minimum on "&INDEX({NAMES},MATCH("✕*",Debts!$K${D0}:$K${D1},0))&" does not cover its interest. Raise it if you can (Debts tab).",'
             f'IF({CH["months"]}>{HZ},"✕ Your plan runs past 30 years. Add even a small extra amount on Settings.",IF(COUNTIF(F{OT0}:F{OT0 + 7},">0")=0,"Every debt in your top 8 is paid off. Check the plan tab for the rest, and enjoy the moment.",'
             f'"Pay every minimum and put everything extra on "&INDEX(C{OT0}:C{OT0 + 7},MATCH(TRUE,INDEX(F{OT0}:F{OT0 + 7}>0,0),0))&" until it is gone. Log each payment in the Payment Log."))))')
# method comparison table
MC0 = 36
B.section(ws, MC0 - 2, 2, 'Snowball vs avalanche', 8)
for c, h, w_, al in [(2, 'METHOD', 2, 'left'), (4, 'Debt-free by', 2, 'right'), (6, 'Interest', 1, 'right'), (7, 'Saved', 1, 'right'), (8, 'First win', 2, 'right')]:
    B.th(ws, MC0 - 1, c, h, w_, al)
for j in range(4):
    r = MC0 + j; cr = 9 + j
    B.fx(ws, r, 2, f'=Compare!$B${cr}', None, True, align='left', w=2)
    B.fx(ws, r, 4, f'=Compare!$C${cr}', None, w=2); B.fx(ws, r, 6, f'=Compare!$F${cr}', NUM, True)
    B.fx(ws, r, 7, f'=IF(Compare!$G${cr}="","",Compare!$G${cr})', NUM); B.fx(ws, r, 8, f'=Compare!$I${cr}', None, w=2)
B.text(ws, MC0 + 4, 2, f'=IF(Compare!$L$10=0,"",IF(ABS(Compare!$F$10-Compare!$F$11)<1,"Both methods cost about the same here.",IF(Compare!$F$10>=Compare!$F$11,"Avalanche saves "&{M("Compare!$F$10-Compare!$F$11")},"Snowball saves "&{M("Compare!$F$11-Compare!$F$10")})&" in interest."))', 9, False, '6B5B45', w=9, italic=True)
B.text(ws, MC0 + 5, 2, f'=IF(Compare!$L$10=0,"","First debt gone: snowball month "&N({PLAN["sb"]["first"]})&" vs avalanche month "&N({PLAN["av"]["first"]})&".")', 9, False, '6B5B45', w=9, italic=True)
# progress doughnut data
PG0 = 43
B.section(ws, PG0 - 1, 2, 'Progress', 4)
B.fx(ws, PG0, 2, 'Paid off', None, True, align='left', w=2); B.fx(ws, PG0, 4, f'=MAX(0,{TOTAL0}-{LEFTNOW})', NUM)
B.fx(ws, PG0 + 1, 2, 'Still to go', None, True, align='left', w=2); B.fx(ws, PG0 + 1, 4, f'={LEFTNOW}', NUM)
B.fx(ws, PG0 + 2, 2, 'All debts', None, True, TINT, 'left', 2)
B.fx(ws, PG0 + 2, 4, f'=IFERROR(SPARKLINE({PCT},{{"charttype","bar";"max",1;"color1","#8FA585"}}),REPT("█",ROUND({PCT}*14,0))&REPT("░",14-ROUND({PCT}*14,0)))', None, False, TINT, 'left', 4, DSAGE, 8)
B.fx(ws, PG0 + 2, 8, f'=TEXT({PCT},"0%")', None, True, TINT, w=1)
# charts
line_chart(ws, 'K23', 'Debt left over time', Reference(S['Compare'], min_col=3, min_row=SMP0, max_row=SMP0 + 39),
           [Reference(S['Compare'], min_col=c, min_row=SMP0 - 1, max_row=SMP0 + 39) for c in (4, 5, 7)], w=13.0, h=7.15, colors=['5F7A57', 'C0782F', 'C9B79C'])
style_lines(ws._charts[-1])
bar_chart(ws, 'K35', 'Total interest by method', Reference(ws, min_col=2, min_row=MC0, max_row=MC0 + 3), Reference(ws, min_col=6, min_row=MC0, max_row=MC0 + 3),
          w=13.0, h=7.6, colors=[GOLD], legend=False, titles_from_data=False)
ch = ws._charts[-1]
for k, col in enumerate(['C9B79C', DSAGE, GOLD, CHAR]):
    p = DataPoint(idx=k); p.graphicalProperties.solidFill = col; p.graphicalProperties.line.solidFill = col; ch.series[0].dPt.append(p)
CH0 = 54
bar_chart(ws, f'B{CH0}', 'Months until each debt is gone', Reference(ws, min_col=3, min_row=OT0, max_row=OT0 + 7),
          Reference(ws, min_col=7, min_row=OT0, max_row=OT0 + 7), w=12.6, h=7.6, horizontal=True, legend=False, colors=[DSAGE], titles_from_data=False)
ws._charts[-1].x_axis.scaling.orientation = 'maxMin'
bar_chart(ws, f'K{CH0}', 'Balance by debt: start vs now', Reference(ws, min_col=3, min_row=OT0, max_row=OT0 + 7),
          Reference(ws, min_col=5, max_col=6, min_row=OT0 - 1, max_row=OT0 + 7), w=13.0, h=7.6, colors=['C9B79C', CHAR])
ws._charts[-1].series[0].tx = SeriesLabel(v='Start'); ws._charts[-1].series[1].tx = SeriesLabel(v='Left now')
doughnut(ws, f'F{PG0 - 1}', 'Paid vs still to go', Reference(ws, min_col=2, min_row=PG0, max_row=PG0 + 1),
         Reference(ws, min_col=4, min_row=PG0 - 1, max_row=PG0 + 1), w=6.6, h=5.6, colors=[DSAGE, 'E3DCCF'])
B.text(ws, CH0 + 17, 2, 'Way of Wealth Studio · joel@wayofwealthcoaching.com · use the tabs along the bottom to move around', 8.5, False, MUTED, w=16)
B.protect(ws)

# ================================================================== Monthly Money Check-in
ws = S['Monthly Money Check-in']
B.page(ws, 'Monthly Money Check-in', 'Once a month, 15 minutes: see your month in plain words, then answer 5 questions. No AI needed.',
       {c: 9 for c in range(2, 17)}, ncols=16, nrows=60)
B.text(ws, 7, 2, 'WHICH MONTH?', 8, True, MUTED, w=2, indent=1)
B.inp(ws, 7, 4, 'December', None, 'left', w=2, keep=False); B.dv(ws, 'D7', ref='=' + MONTHREF)
B.inp(ws, 7, 6, 2026, '0', 'left', w=1, keep=False)
B.text(ws, 7, 8, 'Pick a month and type the year. Everything on this tab follows it.', 9, False, MUTED, w=8, indent=1)
ws.row_dimensions[7].height = 26
H = {}
helpers = [('mk', '=IF(OR(D7="",F7=""),0,N(F7)*100+IFERROR(MATCH(D7,' + MONTHREF + ',0),0))'),
           ('paid', f'=SUMIFS({LAMT},{LMK},R8)'),
           ('n', f'=COUNTIFS({LMK},R8,{LAMT},">0")'),
           ('left', f'={LEFTNOW}'),
           ('cleared', f'={CLEARED}'),
           ('ndebts', f'={NDEBTS}'),
           ('owing', f'=COUNTIF(\'Payoff Tracker\'!$D${T0}:$D${T1},">0.005")'),
           ('clearedm', f'=COUNTIFS({LMK},R8,{LNOTE},"Paid off!")')]
for i, (k, f) in enumerate(helpers):
    r = 8 + i; H[k] = f'$R${r}'
    ws.cell(r, 17, k).font = F(7, color='C9C2B6'); ws.cell(r, 18, f).font = F(7, color='C9C2B6')
for col in 'QR': ws.column_dimensions[col].hidden = True
ws.row_dimensions[8].height = 10
B.section(ws, 9, 2, 'Your month in plain words', 8)
B.text(ws, 9, 11, 'One cell, ready to copy: click it, copy, paste.', 8.5, False, MUTED, w=6, align='right', italic=True)
summ = (f'=IF({H["mk"]}=0,"Pick a month above.",IF(AND({H["paid"]}=0,{NDEBTS}=0),"List your debts and log a payment, and your month appears here in plain words.",'
        f'"In "&D7&" "&F7&" you paid "&{M(H["paid"])}&" towards your debts"&IF({H["n"]}>0," in "&{H["n"]}&" payment"&IF({H["n"]}=1,"","s"),"")&" (your plan is "&{M(BUDGET)}&" a month). "'
        f'&IF({H["clearedm"]}>0,"You paid off "&{H["clearedm"]}&" debt"&IF({H["clearedm"]}=1,"","s")&" this month! ","")'
        f'&"You now owe "&{M(H["left"])}&" across "&{H["owing"]}&" debt"&IF({H["owing"]}=1,"","s")&", and you have cleared "&{H["cleared"]}&" of "&{H["ndebts"]}&" so far. "'
        f'&IF(OR({CH["months"]}=0,{CH["months"]}>{HZ}),"Your plan needs a look: it does not finish within 30 years.","On your "&LOWER({METHOD})&" plan you will be debt-free by "&Compare!$C$13&", paying "&{M("N(" + CH["saved"] + ")")}&" less interest than minimums only.")))')
B.box(ws, 10, 2, 16, 9, GOLDT, 'E6D9B5')
c = B.text(ws, 10, 2, summ, 11.5, False, '4A3F30', w=8, h=7, indent=1)
c.alignment = Alignment(wrap_text=True, vertical='center', indent=1)
for r, h in [(10, 22), (11, 30), (12, 22), (13, 8), (14, 22), (15, 30), (16, 22)]: ws.row_dimensions[r].height = h
B.kpi(ws, 10, 11, 'PAID THIS MONTH', f'={M(H["paid"])}', f'="plan: "&{M(BUDGET)}', accent=DSAGE)
B.kpi(ws, 10, 14, 'TOTAL LEFT', f'={M(H["left"])}', f'="across "&{H["owing"]}&" debts"', accent=CHAR)
B.kpi(ws, 14, 11, 'DEBTS CLEARED', f'={H["cleared"]}&" of "&{H["ndebts"]}', '="★ stamps on the tracker"', accent=CORAL)
B.kpi(ws, 14, 14, 'DEBT-FREE BY', '=Compare!$C$13', f'="saves "&{M("N(" + CH["saved"] + ")")}&" interest"', accent=GOLD)
for r in (17, 18): ws.row_dimensions[r].height = 6
B.section(ws, 19, 2, 'Five questions for your month', 12)
B.text(ws, 20, 2, 'Read the summary first. Answer in a line or two. Honest beats perfect.', 9.5, False, MUTED, w=15, italic=True)
B.th(ws, 21, 2, 'QUESTION', 6); B.th(ws, 21, 8, 'YOUR ANSWER', 9)
QS = [('Which payment this month felt like a win, even a small one?', 'Clearing the Mastercard on the 20th. Four debts gone this year.'),
      ('Where did money leak out that could have gone to your debt?', 'Takeaways on the late work nights, about $90 in all.'),
      ('What was going on the week you felt like giving up, if you did?', 'The car needed tyres and the Visa balance barely moved. I was tired.'),
      ('Who will you tell when the next debt is gone?', 'My sister again. The personal loan is next, so she gets a text in May.'),
      ("What is one small habit you'll try next month?", 'Log each payment on payday, then look at the tracker with a cup of tea.')]
for i, (qq, a) in enumerate(QS):
    r = 22 + i
    c = B.fx(ws, r, 2, qq, None, True, None, 'left', 6); c.alignment = Alignment(wrap_text=True, vertical='center', indent=1)
    cc = B.inp(ws, r, 8, a, None, 'left', w=9); cc.alignment = Alignment(wrap_text=True, vertical='center', indent=1)
    ws.row_dimensions[r].height = 44
B.tip(ws, 28, 2, 'Want a second opinion? Copy your summary and these questions into any AI assistant you use (ChatGPT, Gemini, Copilot) '
      'and ask it to reply like a kind, honest money coach.', 15, 1, 34)
B.text(ws, 29, 2, 'Optional. Everything on this tab works on its own, with no AI and no internet: the summary is built by formulas from your own debts and payments.',
       8.5, False, MUTED, w=15, italic=True)
B.protect(ws)

# ================================================================== Start Here
ws = S['Start Here']
B.page(ws, 'Start here', 'Set up in 10 minutes. Five steps, written out. No formulas to touch.', {2: 7, 3: 100, 4: 3}, ncols=3, nrows=40)
B.box(ws, 7, 2, 7, 3, GOLDT, GOLDT)
B.text(ws, 7, 2, '=IF(Debts!$C$9="","Two files: EXAMPLE (filled in) shows a made-up plan so you can see every tab working. BLANK (start here) is yours.",'
       '"You are looking at the EXAMPLE file: a made-up plan for Sam with 8 debts. Look around, then open the BLANK (start here) file for your own numbers.")',
       10, True, '6B5B45', w=2, indent=1)
ws.row_dimensions[7].height = 40
steps = [('1', 'Settings. Pick your currency symbol, type the extra you can pay each month on top of your minimums, and the first month of your plan. '
               'Answer the 5-question method check, then pick Snowball, Avalanche or My own order.'),
         ('2', 'Debts. List up to 20 debts: name, type, what you owe today, the APR (yearly interest rate) and the minimum payment. '
               'A ✕ shows if a minimum does not cover the interest.'),
         ('3', 'Dashboard and Compare. See your debt-free date, total interest, interest saved and months saved, for snowball and avalanche side by side. '
               'The plan tabs show every month and the order to pay.'),
         ('4', 'Payment Log. Each time you pay, log the date, debt and amount (and the new balance when your statement arrives). '
               'The Payoff Tracker shows your balance now, percent paid and a ★ PAID OFF ★ stamp for each debt you clear.'),
         ('5', 'Once a month, open the Monthly Money Check-in: read your month in plain words and answer 5 short questions. '
               'Then keep going: the countdown on the Payoff Tracker shows how close you are.')]
for i, (n, t) in enumerate(steps):
    r = 9 + i * 2
    B.box(ws, r, 2, r, 3); B.text(ws, r, 2, n, 18, True, GOLD, align='center'); B.text(ws, r, 3, t, 10.5, indent=1)
    ws.row_dimensions[r].height = 50; ws.row_dimensions[r + 1].height = 6
B.tip(ws, 20, 2, 'Colours: pale yellow = type or pick here. White = worked out for you (locked so nothing breaks; Excel: Review > Unprotect Sheet, no password). '
      'The plans assume a fixed minimum payment and monthly interest at APR / 12, which is how most card and loan statements work.', 2, 1, 44)
B.tip(ws, 22, 2, 'Works in Microsoft Excel (2016 or newer, no Microsoft 365 needed) and Google Sheets. No macros, no add-ins. Google Sheets: upload the .xlsx to '
      'Google Drive, open it, choose File > Save as Google Sheets, and move between tabs with the tab bar along the bottom.', 2, 1, 44)
B.tip(ws, 24, 2, 'Any currency and any Excel language: change the symbol on Settings and every amount written in words follows, using your computer\'s own number separators. '
      'General information, not financial advice. Questions: joel@wayofwealthcoaching.com', 2, 1, 40)
B.text(ws, 26, 2, 'Way of Wealth Studio', 9, True, GOLD, w=2)
B.protect(ws)

for w_ in B.wb.worksheets:
    for c in w_._charts:
        c.roundedCorners = False
        if c.legend is not None: c.legend.overlay = False
        if hasattr(c, 'x_axis') and c.tagname in ('barChart', 'lineChart'): c.x_axis.tickLblPos = 'low'

# ================================================================== save
PLANROWS = int(os.environ.get('PLANROWS', '48'))
LOGP = os.environ.get('LOGROWS')
AREAS = {'Dashboard': f'A1:R{CH0 + 18}', 'Start Here': 'A1:D27', 'Settings': 'A1:G26', 'Debts': f'A1:L{BR + 7}',
         'Snowball Plan': f'A1:AD{MR0 + PLANROWS}', 'Avalanche Plan': f'A1:AD{MR0 + PLANROWS}', 'Custom Plan': f'A1:AD{MR0 + PLANROWS}',
         'Compare': f'A1:AB{SMP0 + 40}', 'Payment Log': f'A1:G{LG0 + 45}', 'Payoff Tracker': f'A1:K{T1 + 18}', 'Monthly Money Check-in': 'A1:Q30'}
if LOGP:
    a_, b_ = LOGP.split(':'); AREAS['Payment Log'] = f'A{a_}:G{b_}'
if os.environ.get('CMPAREA'): AREAS['Compare'] = os.environ['CMPAREA']
orig_save = B.wb.save
B.wb.save = lambda p: None
B.save(OUT, AREAS)
if LOGP: S['Payment Log'].print_title_rows = '8:8'
for w_ in B.wb.worksheets:
    w_.oddFooter.center.text = 'Way of Wealth Studio  ·  Debt Snowball vs Avalanche Calculator'
    w_.oddFooter.center.size = 8
B.wb.active = 0 if BLANK else 1
for _w in B.wb.worksheets: _w.sheet_view.tabSelected = False
B.wb.worksheets[0 if BLANK else 1].sheet_view.tabSelected = True
orig_save(OUT)
print('saved', OUT, 'log rows', len(rows), 'python snowball months', len(HIST))
