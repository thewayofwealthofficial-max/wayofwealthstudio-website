"""Profit and Loss Statement Spreadsheet - Way of Wealth Studio (28 Dec 2026, full rework of listing 4496773955).
A small-business P&L that writes a proper statement: revenue, cost of sales, gross profit, operating expenses,
operating profit, other income and costs, profit before tax, tax set-aside and net profit, with margins.
Monthly, quarterly, year-to-date and full-year statements from one log; a printable statement page with
previous-period comparison; last-year comparison; any currency; Monthly Money Check-in.
Cells-only skin (etsy/lib/skin.py): works in Excel 2016+ and Google Sheets.
python3 build_xlsx.py out.xlsx [blank]
Env EXTRA='[{"B":"2026-12-18","C":"...","D":"...","E":64}, ...]' appends typed rows (video stages).
"""
import sys, os, json, random, calendar, datetime as dt
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lib'))
import skin
from skin import *
from openpyxl.chart import Reference, BarChart, LineChart
from openpyxl.chart.series import SeriesLabel
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Font, Alignment, Border
from openpyxl.worksheet.datavalidation import DataValidation

CHAR = '3D3D3D'
skin.NAVY = CHAR
OUT = sys.argv[1]; BLANK = len(sys.argv) > 2 and sys.argv[2] == 'blank'
EXTRA = json.loads(os.environ.get('EXTRA', 'null') or 'null')
NUM = '#,##0;-#,##0;"–"'
NUM2 = '#,##0.00;-#,##0.00;"–"'
NEG = '#,##0;(#,##0);"–"'
DATE = 'd mmm yyyy'
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
PERIODS = MONTHS + ['Q1 (Jan-Mar)', 'Q2 (Apr-Jun)', 'Q3 (Jul-Sep)', 'Q4 (Oct-Dec)', 'Year to date', 'Full year']
GROUPS = ['Revenue', 'Cost of sales', 'Operating expenses', 'Other income', 'Other expenses']
SLOTS = {'Revenue': 5, 'Cost of sales': 6, 'Operating expenses': 12, 'Other income': 2, 'Other expenses': 2}
CURRENCIES = ['$', '£', '€', 'A$', 'C$', 'NZ$', '₹', 'R', 'kr', 'CHF', '¥', '₱', 'RM', 'S$', 'AED', '₦', 'zł']
GCOL = {'Revenue': '6E8BA3', 'Cost of sales': GOLD, 'Operating expenses': CHAR, 'Other income': DSAGE, 'Other expenses': CORAL}

TABS = [('Dashboard', GOLD), ('Start Here', GOLD), ('Settings', DSAGE), ('Transactions', DSAGE), ('P&L Statement', CHAR),
        ('Monthly P&L', DSAGE), ('Quarters & Year', DSAGE), ('Monthly Money Check-in', CORAL)]
B = Book(TABS, BLANK)
S = B.s
TRN, PLS, MPL, QY, MC = "Transactions", "'P&L Statement'", "'Monthly P&L'", "'Quarters & Year'", "'Monthly Money Check-in'"

# ================================================================== example data (a made-up candle business)
CATS = [('Online shop sales', 'Revenue', 21400), ('Market and fair sales', 'Revenue', 9800), ('Wholesale orders', 'Revenue', 6200),
        ('Candle-making workshops', 'Revenue', 1900),
        ('Wax and wicks', 'Cost of sales', 3900), ('Jars and packaging', 'Cost of sales', 3300), ('Fragrance oils', 'Cost of sales', 2600),
        ('Postage to customers', 'Cost of sales', 2700), ('Selling and card fees', 'Cost of sales', 2500),
        ('Studio rent', 'Operating expenses', 4800), ('Market stall fees', 'Operating expenses', 1500), ('Marketing and ads', 'Operating expenses', 1300),
        ('Website and software', 'Operating expenses', 640), ('Equipment', 'Operating expenses', 900), ('Insurance', 'Operating expenses', 380),
        ('Phone and internet', 'Operating expenses', 600), ('Accountant and bank fees', 'Operating expenses', 700), ('Travel and fuel', 'Operating expenses', 950),
        ('Training and courses', 'Operating expenses', 250),
        ('Interest earned', 'Other income', 40), ('Loan interest', 'Other expenses', 310)]
NCATROWS = 30
if BLANK:
    CATS = [('Product sales', 'Revenue', None), ('Service income', 'Revenue', None), ('Materials', 'Cost of sales', None),
            ('Packaging', 'Cost of sales', None), ('Postage to customers', 'Cost of sales', None), ('Platform and card fees', 'Cost of sales', None),
            ('Rent', 'Operating expenses', None), ('Software and subscriptions', 'Operating expenses', None), ('Marketing and ads', 'Operating expenses', None),
            ('Insurance', 'Operating expenses', None), ('Phone and internet', 'Operating expenses', None), ('Equipment', 'Operating expenses', None),
            ('Accountant and bank fees', 'Operating expenses', None), ('Travel', 'Operating expenses', None), ('Training', 'Operating expenses', None),
            ('Interest earned', 'Other income', None), ('Loan interest', 'Other expenses', None)]
YEAR_EX = 2026
LAST_DAY = dt.date(2026, 12, 31)


def example_tx():
    rnd = random.Random(28)
    tx = []
    def add(d, what, cat, amt):
        if d <= LAST_DAY and amt: tx.append((dt.datetime(d.year, d.month, d.day), what, cat, round(amt, 2)))
    season = [0.62, 0.7, 0.82, 0.78, 0.86, 0.8, 0.74, 0.8, 0.95, 1.2, 1.75, 1.95]
    for m in range(1, 13):
        D = lambda day: dt.date(YEAR_EX, m, min(day, calendar.monthrange(YEAR_EX, m)[1]))
        k = season[m - 1]
        online = 0
        for day in (7, 14, 21, 28):
            a = rnd.uniform(430, 560) * k; online += a
            add(D(day), 'Shop payout', 'Online shop sales', a)
        markets = 0
        for j in range(2 if m < 10 else 4):
            a = rnd.uniform(380, 640) * (1.3 if m >= 10 else 1); markets += a
            add(D(rnd.randint(3, 27)), rnd.choice(['Saturday market', 'Craft fair', 'Makers market', 'Christmas fair' if m >= 11 else 'Food festival stall']), 'Market and fair sales', a)
        if m in (3, 5, 9, 10, 11):
            add(D(rnd.randint(8, 20)), rnd.choice(['Gift shop order', 'Boutique restock', 'Cafe candles order']), 'Wholesale orders', rnd.choice([980, 1240, 1460, 1720]))
        if m in (2, 4, 6, 10, 11, 12):
            add(D(rnd.randint(9, 24)), 'Candle workshop (8 people)', 'Candle-making workshops', rnd.choice([280, 320, 360]))
        sales = online + markets
        add(D(4), 'Soy wax order', 'Wax and wicks', sales * rnd.uniform(.085, .105))
        add(D(5), 'Jars and boxes', 'Jars and packaging', sales * rnd.uniform(.07, .09))
        if m % 2 == 1 or m >= 10: add(D(9), 'Fragrance oils', 'Fragrance oils', sales * rnd.uniform(.09, .12) * (2 if m % 2 == 1 and m < 10 else 1))
        add(D(28), 'Postage this month', 'Postage to customers', online * rnd.uniform(.11, .13))
        add(D(28), 'Shop and card fees', 'Selling and card fees', sales * rnd.uniform(.055, .065))
        add(D(1), 'Studio rent', 'Studio rent', 400 if m < 7 else 420)
        add(D(3), 'Website plan', 'Website and software', 39)
        add(D(3), 'Design app', 'Website and software', 12)
        add(D(12), 'Phone + broadband', 'Phone and internet', 52)
        add(D(15), 'Business insurance', 'Insurance', 34)
        add(D(20), 'Bank fees', 'Accountant and bank fees', 9)
        add(D(22), 'Loan interest', 'Loan interest', 24 - m * 0.6)
        add(D(25), 'Savings interest', 'Interest earned', 3 + m * 0.3)
        for j in range(2 if m < 10 else 4):
            add(D(rnd.randint(2, 26)), 'Pitch fee', 'Market stall fees', rnd.choice([45, 60, 75, 90]))
        for j in range(rnd.randint(1, 3)):
            add(D(rnd.randint(2, 27)), rnd.choice(['Social ads', 'Fuel to market', 'Van fuel', 'Parking']), rnd.choice(['Marketing and ads', 'Travel and fuel']), rnd.uniform(25, 95))
        if m in (10, 11): add(D(6), 'Gift guide ad', 'Marketing and ads', 180)
        if m in (2, 8): add(D(16), rnd.choice(['Pouring jug and thermometer', 'Second melter']), 'Equipment', rnd.choice([210, 340]))
        if m == 4: add(D(18), 'Accountant: year-end accounts', 'Accountant and bank fees', 480)
        if m == 6: add(D(11), 'Online course: product photos', 'Training and courses', 149)
    tx.sort(key=lambda t: t[0])
    return tx


TX = example_tx()
TX0 = 9; TXN = 1200; TX1 = TX0 + TXN - 1
if isinstance(EXTRA, dict): EXTRA = [EXTRA]
EXTRA = [e for e in (EXTRA or []) if any(e.values())]

# ================================================================== Settings
ws = S['Settings']
B.page(ws, 'Settings', 'Step 1: fill in the yellow boxes once. Name, year, currency and your categories drive every tab.',
       {2: 34, 3: 20, 4: 13, 5: 13, 6: 3, 7: 58}, ncols=7, nrows=64)
B.th(ws, 6, 2, 'ABOUT YOUR BUSINESS'); B.th(ws, 6, 3, 'TYPE OR PICK', 3); B.th(ws, 6, 7, 'WHAT IT MEANS')
SET = [('name', 'Business name', 'Rowan Candle Co.' if not BLANK else None, None, True, 'Printed at the top of your P&L statement.'),
       ('owner', 'Your name (optional)', 'Alex Rowan' if not BLANK else None, None, False, 'Printed as "Prepared by" on the statement.'),
       ('yr', 'Year', 2026 if not BLANK else 2027, '0', True, 'Type the year. Transactions count only dates in this year (Jan to Dec).'),
       ('cur', 'Currency symbol', '$', None, True, 'Pick from the list or type your own (e.g. Fr, Kč). Every amount in words uses it.'),
       ('tax', 'Tax to set aside (% of profit)', .2 if not BLANK else .2, '0%', True,
        'A rough set-aside for income tax on profit, not a tax calculation. Your real tax depends on where you live; ask your accountant or tax office.'),
       ('goal', 'Net profit goal for the year', 18000, NUM, False, 'Used for the goal card and the check-in.')]
SR = {}
for i, (k, lab, v, fmt, keep, hlp) in enumerate(SET):
    r = 7 + i; SR[k] = f'Settings!$C${r}'
    B.text(ws, r, 2, lab, 10, True); B.inp(ws, r, 3, v, fmt, keep=keep, w=3); B.text(ws, r, 7, hlp, 9, color=MUTED)
    ws.row_dimensions[r].height = 40 if len(hlp) > 90 else 26
YR, CUR, TAX = SR['yr'], SR['cur'], SR['tax']
for i, m in enumerate(MONTHS): ws.cell(7 + i, 10, m).font = F(8, color='A79F92')
for i, g in enumerate(GROUPS): ws.cell(7 + i, 11, g).font = F(8, color='A79F92')
for i, p in enumerate(PERIODS): ws.cell(7 + i, 12, p).font = F(8, color='A79F92')
for i, c_ in enumerate(CURRENCIES): ws.cell(7 + i, 13, c_).font = F(8, color='A79F92')
MONTHREF = 'Settings!$J$7:$J$18'
PERREF = 'Settings!$L$7:$L$24'
dvc = DataValidation(type='list', formula1='Settings!$M$7:$M$23', allow_blank=True, showErrorMessage=False)
ws.add_data_validation(dvc); dvc.add('C10')
M = lambda x: f'IF(({x})<0,"-","")&Settings!$C$10&FIXED(ABS({x}),0)'
C0 = 16; C1 = C0 + NCATROWS - 1
B.section(ws, C0 - 2, 2, 'Your categories', 4)
B.th(ws, C0 - 1, 2, 'CATEGORY'); B.th(ws, C0 - 1, 3, 'Line on your P&L'); B.th(ws, C0 - 1, 4, '="LAST YEAR ("&C10&")"', 2, 'right')
B.text(ws, C0 - 1, 7, 'Rename, add or delete categories and pick the P&L line for each. Revenue = sales. Cost of sales = what each sale costs you '
       '(materials, packaging, postage, selling fees). Operating expenses = running costs (rent, software, ads). Other income / other expenses = '
       'not from trading (interest, grants, loan interest). Last year = the full-year total, if you have it (optional).',
       9, False, MUTED, h=5, valign='top')
LY = {c[0]: c[2] for c in CATS}
for i in range(NCATROWS):
    r = C0 + i
    c = CATS[i] if i < len(CATS) else (None, None, None)
    B.inp(ws, r, 2, c[0], keep=True); B.inp(ws, r, 3, c[1], keep=True)
    B.inp(ws, r, 4, c[2] if not BLANK else None, NUM, 'right', w=2)
    ws.cell(r, 8, f'=IF(OR(B{r}="",C{r}=""),"",C{r}&"|"&COUNTIFS(C${C0}:C{r},C{r},B${C0}:B{r},"<>"))').font = F(8, color='A79F92')
    ws.row_dimensions[r].height = 19
B.dv(ws, f'C{C0}:C{C1}', ref='Settings!$K$7:$K$11')
CATR, GRPR, LYR, KEYR = (f'Settings!$B${C0}:$B${C1}', f'Settings!$C${C0}:$C${C1}', f'Settings!$D${C0}:$D${C1}', f'Settings!$H${C0}:$H${C1}')
B.text(ws, C1 + 1, 2, '=IF(COUNTA(B' + str(C0) + ':B' + str(C1) + ')=0,"",COUNTIF(C' + str(C0) + ':C' + str(C1) + ',"Operating expenses")&" operating expense categories · the P&L tabs list up to 12 by name and count all of them in the totals")',
       8.5, False, MUTED, w=5, italic=True)
B.tip(ws, C1 + 3, 2, 'Questions about the file: joel@wayofwealthcoaching.com  ·  Way of Wealth Studio', 6, 1, 26)
for col in 'HJKLM': ws.column_dimensions[col].hidden = True
B.protect(ws)

# ================================================================== Transactions
ws = S['Transactions']
B.page(ws, 'Transactions', 'Step 2: log every sale and every cost, in any order. Pick a category: the P&L line and month fill in.',
       {2: 14, 3: 30, 4: 26, 5: 13, 6: 20, 7: 9, 8: 22}, ncols=8, nrows=TX1 + 2)
B.text(ws, 7, 2, f'="Counted for "&{YR}&": "&COUNTIFS(J{TX0}:J{TX1},">0",F{TX0}:F{TX1},"Revenue")&" sales, "&COUNTIFS(J{TX0}:J{TX1},">0",F{TX0}:F{TX1},"<>Revenue",F{TX0}:F{TX1},"<>")&" costs and other items   ·   rows that need a look: "&COUNTIF(F{TX0}:F{TX1},"✕*")',
       9, True, DSAGE, w=7)
B.th(ws, 8, 2, 'DATE'); B.th(ws, 8, 3, 'WHAT'); B.th(ws, 8, 4, 'CATEGORY'); B.th(ws, 8, 5, '="AMOUNT ("&Settings!$C$10&")"', 1, 'right')
B.th(ws, 8, 6, 'P&L LINE (auto)'); B.th(ws, 8, 7, 'MONTH'); B.th(ws, 8, 8, 'NOTE')
rows = list(TX) if not BLANK else []
for e in EXTRA:
    rows.append((dt.datetime.strptime(e['B'], '%Y-%m-%d') if e.get('B') else None, e.get('C'), e.get('D'), e.get('E')))
for i in range(TXN):
    r = TX0 + i
    t = rows[i] if i < len(rows) else (None, None, None, None)
    B.inp(ws, r, 2, t[0], DATE); B.inp(ws, r, 3, t[1]); B.inp(ws, r, 4, t[2]); B.inp(ws, r, 5, t[3], NUM2, 'right'); B.inp(ws, r, 8, None)
    B.fx(ws, r, 6, f'=IF(D{r}="","",IFERROR(INDEX({GRPR},MATCH(D{r},{CATR},0)),"✕ pick a category"))', None, align='left')
    B.fx(ws, r, 7, f'=IF(J{r}=0,IF(B{r}="","","– other year"),LEFT(INDEX({MONTHREF},J{r}),3))', None, align='left')
    ws.cell(r, 10, f'=IF(ISNUMBER(B{r}),IF(YEAR(B{r})={YR},MONTH(B{r}),0),0)').font = F(7, color='C9C2B6')
    ws.row_dimensions[r].height = 19
B.dv(ws, f'D{TX0}:D{TX1}', ref=CATR)
ws.conditional_formatting.add(f'F{TX0}:F{TX1}', FormulaRule(formula=[f'LEFT(F{TX0},1)="✕"'], font=Font(name=FONT, color=CORAL, bold=True)))
for g, col in [('Revenue', '4F6E86'), ('Cost of sales', '9A7550'), ('Operating expenses', CHAR), ('Other income', '6F8A66'), ('Other expenses', CORAL)]:
    ws.conditional_formatting.add(f'F{TX0}:F{TX1}', FormulaRule(formula=[f'F{TX0}="{g}"'], font=Font(name=FONT, color=col, bold=True)))
ws.column_dimensions['J'].hidden = True
T_D, T_W, T_C, T_A, T_G, T_M = (f'{TRN}!${c}${TX0}:${c}${TX1}' for c in 'BCDEFJ')
LASTM = f'MAX({T_M})'
B.protect(ws)


def sc(cat, s, e):      # one category, months s..e
    return f'SUMIFS({T_A},{T_C},{cat},{T_M},">="&{s},{T_M},"<="&{e})'


def sg(g, s, e):
    return f'SUMIFS({T_A},{T_G},"{g}",{T_M},">="&{s},{T_M},"<="&{e})'


def bar_f(pct, color, n=12):
    p = f'MAX(0,MIN(1,{pct}))'
    return (f'IFERROR(SPARKLINE({p},{{"charttype","bar";"max",1;"color1","#{color}"}}),'
            f'REPT("█",ROUND({p}*{n},0))&REPT("░",{n}-ROUND({p}*{n},0)))')


def picker(ws, r, default, hc='U', note=None, lab='WHICH PERIOD?'):
    """Period dropdown at D{r}; helpers in hidden column hc rows r..r+5: idx, s, e, ps, pe, prevtype(0 none,1 period,2 last year)."""
    B.text(ws, r, 2, lab, 8, True, MUTED, w=2, indent=1)
    B.inp(ws, r, 4, default, None, 'left', w=3, keep=True)
    B.dv(ws, f'D{r}', ref=PERREF)
    if note: B.text(ws, r, 7, note, 9, False, MUTED, w=8, indent=1)
    ws.row_dimensions[r].height = 26
    i, s, e = f'${hc}${r}', f'${hc}${r + 1}', f'${hc}${r + 2}'
    ws[f'{hc}{r}'] = f'=IFERROR(MATCH(D{r},{PERREF},0),18)'
    ws[f'{hc}{r + 1}'] = f'=IF({i}<=12,{i},IF({i}<=16,({i}-12)*3-2,1))'
    ws[f'{hc}{r + 2}'] = f'=IF({i}<=12,{i},IF({i}<=16,({i}-12)*3,IF({i}=17,MAX(1,{LASTM}),12)))'
    ws[f'{hc}{r + 3}'] = f'=IF({i}=18,0,IF({i}=17,0,{s}-({e}-{s}+1)))'
    ws[f'{hc}{r + 4}'] = f'=IF({i}=18,0,IF({i}=17,0,{s}-1))'
    ws[f'{hc}{r + 5}'] = f'=IF({i}=18,IF(SUM({LYR})>0,2,0),IF(AND({i}<17,{s}>1),1,0))'
    for k in range(6): ws[f'{hc}{r + k}'].font = F(7, color='C9C2B6')
    ws.column_dimensions[hc].hidden = True
    return i, s, e, f'${hc}${r + 3}', f'${hc}${r + 4}', f'${hc}${r + 5}'


def period_name(i):
    return f'IF({i}<=12,INDEX({MONTHREF},{i})&" "&{YR},IF({i}<=16,"Q"&({i}-12)&" "&{YR},IF({i}=17,"Jan to "&LEFT(INDEX({MONTHREF},MAX(1,{LASTM})),3)&" "&{YR},"Year "&{YR})))'


def prev_name(i, pt):
    return (f'IF({pt}=0,"",IF({pt}=2,"last year",IF({i}<=12,LEFT(INDEX({MONTHREF},{i}-1),3)&" "&{YR},"Q"&({i}-13)&" "&{YR})))')


# ------------------------------------------------------------------ statement line model
LINES = [('head', 'Revenue')] + [('cat', 'Revenue', n) for n in range(1, SLOTS['Revenue'] + 1)] + [('tot', 'Revenue', 'Total revenue')] + \
        [('head', 'Cost of sales')] + [('cat', 'Cost of sales', n) for n in range(1, SLOTS['Cost of sales'] + 1)] + [('tot', 'Cost of sales', 'Total cost of sales')] + \
        [('calc', 'gross', 'GROSS PROFIT'), ('pct', 'gross', 'Gross margin')] + \
        [('head', 'Operating expenses')] + [('cat', 'Operating expenses', n) for n in range(1, SLOTS['Operating expenses'] + 1)] + \
        [('tot', 'Operating expenses', 'Total operating expenses')] + \
        [('calc', 'op', 'OPERATING PROFIT'), ('pct', 'op', 'Operating margin')] + \
        [('head', 'Other income')] + [('cat', 'Other income', n) for n in range(1, SLOTS['Other income'] + 1)] + [('tot', 'Other income', 'Total other income')] + \
        [('head', 'Other expenses')] + [('cat', 'Other expenses', n) for n in range(1, SLOTS['Other expenses'] + 1)] + [('tot', 'Other expenses', 'Total other expenses')] + \
        [('calc', 'pbt', 'PROFIT BEFORE TAX'), ('calc', 'tax', 'Tax to set aside'), ('calc', 'net', 'NET PROFIT'), ('pct', 'net', 'Net profit margin')]


def statement(ws, r0, lab_col, lab_w, cols, show_lab=True, small=False, last=None):
    """cols: list of (col, catfn(catref)->expr, grpfn(g)->expr, guard or None). Returns {key: row}."""
    rowof = {}
    r = r0
    for ln in LINES:
        kind = ln[0]
        rh = 17 if small else 19
        if kind == 'head':
            B.box(ws, r, lab_col, r, last or cols[-1][0], TINT, TINT)
            B.text(ws, r, lab_col, ln[1].upper(), 8.5, True, GCOL[ln[1]] if ln[1] != 'Cost of sales' else '9A7550', w=lab_w, indent=1)
            ws.row_dimensions[r].height = rh + 2
        elif kind == 'cat':
            g, n = ln[1], ln[2]
            lab = f'{L(lab_col)}{r}'
            B.fx(ws, r, lab_col, f'=IFERROR(INDEX({CATR},MATCH("{g}|{n}",{KEYR},0)),"")', None, align='left', w=lab_w, size=9.5 if small else 10)
            ws.cell(r, lab_col).alignment = Alignment(horizontal='left', vertical='center', indent=2)
            for c, catfn, grpfn, guard in cols:
                f = f'IF({lab}="","",{catfn(lab)})'
                if guard: f = f'IF({guard},"",{f[0:]})'
                B.fx(ws, r, c, '=' + f, NUM, size=9.5 if small else 10)
            ws.row_dimensions[r].height = rh
        elif kind == 'tot':
            g = ln[1]; n = SLOTS[g]
            # catch-all line: categories beyond the named slots (only shows when there are more)
            lab = f'{L(lab_col)}{r}'
            cnt = f'COUNTIF({GRPR},"{g}")'
            B.fx(ws, r, lab_col, f'=IF({cnt}>{n},"+ "&({cnt}-{n})&" more "&IF({cnt}-{n}=1,"category","categories"),"")', None, align='left', w=lab_w, size=9.5 if small else 10)
            ws.cell(r, lab_col).alignment = Alignment(horizontal='left', vertical='center', indent=2)
            ws.cell(r, lab_col).font = F(9.5 if small else 10, False, MUTED, True)
            for c, catfn, grpfn, guard in cols:
                f = f'IF({lab}="","",{grpfn(g)}-SUM({L(c)}{r - n}:{L(c)}{r - 1}))'
                if guard: f = f'IF({guard},"",{f})'
                B.fx(ws, r, c, '=' + f, NUM, size=9.5 if small else 10)
            ws.row_dimensions[r].height = rh
            r += 1
            rowof[g] = r
            B.fx(ws, r, lab_col, ln[2], None, True, 'FBF8F3', 'left', lab_w)
            for c, catfn, grpfn, guard in cols:
                f = grpfn(g)
                if guard: f = f'IF({guard},"",{f})'
                B.fx(ws, r, c, '=' + f, NUM, True, 'FBF8F3')
            ws.row_dimensions[r].height = rh
        elif kind == 'calc':
            k = ln[1]; rowof[k] = r
            big = k in ('gross', 'op', 'pbt', 'net')
            bg = GOLDT if k == 'net' else (WHITE if not big else 'F3F0EA')
            B.fx(ws, r, lab_col, ln[2], None, big, bg, 'left', lab_w, color=CHAR, size=10.5 if k == 'net' else 10)
            for c, catfn, grpfn, guard in cols:
                X = lambda key: f'N({L(c)}{rowof[key]})'
                f = {'gross': lambda: f'{X("Revenue")}-{X("Cost of sales")}', 'op': lambda: f'{X("gross")}-{X("Operating expenses")}',
                     'pbt': lambda: f'{X("op")}+{X("Other income")}-{X("Other expenses")}', 'tax': lambda: f'MAX(0,{X("pbt")})*N({TAX})',
                     'net': lambda: f'{X("pbt")}-{X("tax")}'}[k]()
                if guard: f = f'IF({guard},"",{f})'
                B.fx(ws, r, c, '=' + f, NEG, big, bg, size=10.5 if k == 'net' else 10)
            ws.row_dimensions[r].height = rh + (4 if big else 0)
        elif kind == 'pct':
            k = ln[1]
            B.fx(ws, r, lab_col, ln[2], None, False, None, 'left', lab_w, color=MUTED, size=9)
            ws.cell(r, lab_col).font = F(9, False, MUTED, True)
            for c, catfn, grpfn, guard in cols:
                f = f'IF(N({L(c)}{rowof["Revenue"]})=0,"",N({L(c)}{rowof[k]})/{L(c)}{rowof["Revenue"]})'
                if guard: f = f'IF({guard},"",{f})'
                B.fx(ws, r, c, '=' + f, '0.0%', False, None, color=MUTED, size=9)
            ws.row_dimensions[r].height = rh - 1
        r += 1
    rowof['_end'] = r
    return rowof


DEF_P = 'Full year' if not BLANK else 'January'

# ================================================================== Monthly P&L (12 months across)
ws = S['Monthly P&L']
B.page(ws, 'Monthly P&L', 'Your profit and loss for every month of the year, line by line. Nothing to type here.',
       {**{2: 30}, **{c: 9.3 for c in range(3, 16)}}, ncols=15, nrows=72)
B.text(ws, 7, 2, f'="Amounts in "&{CUR}&" · "&{YR}&" · months with no entries show –"', 9, True, MUTED, w=8)
for j in range(12): B.th(ws, 8, 3 + j, MONTHS[j][:3], 1, 'right')
B.th(ws, 8, 2, 'LINE'); B.th(ws, 8, 15, 'YEAR', 1, 'right')
cols = [(3 + j, (lambda m: (lambda cat: sc(cat, m, m)))(j + 1), (lambda m: (lambda g: sg(g, m, m)))(j + 1), None) for j in range(12)]
cols.append((15, lambda cat: sc(cat, 1, 12), lambda g: sg(g, 1, 12), None))
MR = statement(ws, 9, 2, 1, cols)
for c in range(3, 16):
    ws.conditional_formatting.add(f'{L(c)}{MR["net"]}', FormulaRule(formula=[f'AND(ISNUMBER({L(c)}{MR["net"]}),{L(c)}{MR["net"]}<0)'], font=Font(name=FONT, color=CORAL, bold=True)))
for c in range(3, 16): ws.cell(MR['net'], c).font = F(10.5, True, CHAR)
MPE = MR['_end']
B.text(ws, MPE + 1, 2, 'Each group lists its categories by name (up to 12 operating expenses); totals always count every category. Tax to set aside = profit before tax x your % on Settings (never below 0).',
       8.5, False, MUTED, w=14, italic=True)
B.protect(ws)

# ================================================================== Quarters & Year (with last year)
ws = S['Quarters & Year']
B.page(ws, 'Quarters & year', 'Q1 to Q4, the full year, and how it compares with last year (type last year\'s totals on Settings).',
       {2: 30, 3: 11, 4: 11, 5: 11, 6: 11, 7: 2, 8: 12, 9: 12, 10: 11, 11: 9}, ncols=11, nrows=72)
B.text(ws, 7, 2, f'="Amounts in "&{CUR}&" · "&{YR}', 9, True, MUTED, w=4)
for j, h in enumerate(['Q1', 'Q2', 'Q3', 'Q4']): B.th(ws, 8, 3 + j, h, 1, 'right')
B.th(ws, 8, 2, 'LINE'); B.th(ws, 8, 8, '="YEAR "&' + YR, 1, 'right'); B.th(ws, 8, 9, 'LAST YEAR', 1, 'right'); B.th(ws, 8, 10, 'CHANGE', 1, 'right'); B.th(ws, 8, 11, '%', 1, 'right')
cols = [(3 + j, (lambda a: (lambda cat: sc(cat, a, a + 2)))(3 * j + 1), (lambda a: (lambda g: sg(g, a, a + 2)))(3 * j + 1), None) for j in range(4)]
cols.append((8, lambda cat: sc(cat, 1, 12), lambda g: sg(g, 1, 12), None))
NOLY = f'SUM({LYR})=0'
cols.append((9, lambda cat: f'N(INDEX({LYR},MATCH({cat},{CATR},0)))', lambda g: f'SUMIFS({LYR},{GRPR},"{g}")', NOLY))
QR = statement(ws, 9, 2, 1, cols, last=11)
for r in range(9, QR['_end']):
    lab = ws.cell(r, 2).value
    if ws.cell(r, 8).value is None: continue
    isp = ws.cell(r, 8).number_format == '0.0%'
    if isp:
        B.fx(ws, r, 10, f'=IF(OR(H{r}="",I{r}=""),"",(H{r}-I{r})*100)', '+0.0" pts";-0.0" pts";"–"', color=MUTED, size=9)
        B.fx(ws, r, 11, '', None)
    else:
        bold = ws.cell(r, 8).font.b
        B.fx(ws, r, 10, f'=IF(OR(H{r}="",I{r}=""),"",H{r}-I{r})', '+#,##0;-#,##0;"–"', bold, ws.cell(r, 8).fill.start_color.rgb[-6:] if ws.cell(r, 8).fill.fill_type else None)
        B.fx(ws, r, 11, f'=IF(OR(H{r}="",I{r}="",N(I{r})=0),"",(H{r}-I{r})/ABS(I{r}))', '+0%;-0%;"–"', bold, ws.cell(r, 8).fill.start_color.rgb[-6:] if ws.cell(r, 8).fill.fill_type else None)
B.text(ws, QR['_end'] + 1, 2, '="Last year: "&IF(' + NOLY + ',"type last year\'s full-year totals in Settings to compare (optional).","from the totals you typed on Settings.")',
       8.5, False, MUTED, w=10, italic=True)
qc = Reference(ws, min_col=3, max_col=6, min_row=8)
# chart helper block (hidden columns N:Q)
for j, h in enumerate(['Quarter', 'Revenue', 'Total costs', 'Net profit']): ws.cell(8, 14 + j, h)
for j in range(4):
    r = 9 + j
    ws.cell(r, 14, f'Q{j + 1}')
    ws.cell(r, 15, f'={L(3 + j)}{QR["Revenue"]}')
    ws.cell(r, 16, f'={L(3 + j)}{QR["Cost of sales"]}+{L(3 + j)}{QR["Operating expenses"]}+{L(3 + j)}{QR["Other expenses"]}+{L(3 + j)}{QR["tax"]}')
    ws.cell(r, 17, f'={L(3 + j)}{QR["net"]}')
for r in range(8, 13):
    for c in range(14, 18): ws.cell(r, c).font = F(8, color='A79F92')
bar_chart(ws, f'B{QR["_end"] + 3}', 'Revenue, costs and net profit by quarter', Reference(ws, min_col=14, min_row=9, max_row=12),
          Reference(ws, min_col=15, max_col=17, min_row=8, max_row=12), w=17, h=7.4, colors=['6E8BA3', 'C9B79C', DSAGE])
B.protect(ws)

# ================================================================== P&L Statement (printable, any period)
ws = S['P&L Statement']
B.page(ws, 'Profit and loss statement', 'Pick a period. Prints on one page for your accountant, a lender or your records.',
       {2: 33, 3: 13, 4: 10, 5: 13, 6: 12, 7: 3}, ncols=6, nrows=72)
PI, PS, PE, PPS, PPE, PPT = picker(ws, 7, DEF_P, hc='U')
B.text(ws, 7, 7, '', 9)
B.box(ws, 9, 2, 12, 6, WHITE, WHITE)
B.text(ws, 9, 2, f'=IF({SR["name"]}="","Your business",{SR["name"]})', 18, True, CHAR, w=5, indent=1)
ws.row_dimensions[9].height = 34
B.text(ws, 10, 2, '="Profit and loss statement · "&' + period_name(PI), 12, True, GOLD, w=5, indent=1)
ws.row_dimensions[10].height = 24
B.text(ws, 11, 2, f'="Amounts in "&{CUR}&IF({SR["owner"]}="",""," · prepared by "&{SR["owner"]})&" · "&TEXT(TODAY(),"d mmm yyyy")', 9, False, MUTED, w=5, indent=1)
B.text(ws, 12, 2, '', 6)
ws.row_dimensions[12].height = 6
B.th(ws, 13, 2, 'LINE'); B.th(ws, 13, 3, '="THIS PERIOD"', 1, 'right'); B.th(ws, 13, 4, '% OF REVENUE', 1, 'right')
B.th(ws, 13, 5, f'=IF({PPT}=0,"NO COMPARISON",UPPER({prev_name(PI, PPT)}))', 1, 'right'); B.th(ws, 13, 6, 'CHANGE', 1, 'right')
NOPREV = f'{PPT}=0'
cols = [(3, lambda cat: sc(cat, PS, PE), lambda g: sg(g, PS, PE), None),
        (5, lambda cat: f'IF({PPT}=2,N(INDEX({LYR},MATCH({cat},{CATR},0))),{sc(cat, PPS, PPE)})',
            lambda g: f'IF({PPT}=2,SUMIFS({LYR},{GRPR},"{g}"),{sg(g, PPS, PPE)})', NOPREV)]
PR = statement(ws, 14, 2, 1, cols, small=True, last=6)
for r in range(14, PR['_end']):
    v = ws.cell(r, 3).value
    if v is None: continue
    isp = ws.cell(r, 3).number_format == '0.0%'
    if isp:
        B.fx(ws, r, 4, '', None); B.fx(ws, r, 6, f'=IF(OR(C{r}="",E{r}=""),"",(C{r}-E{r})*100)', '+0.0" pts";-0.0" pts";"–"', color=MUTED, size=9)
    else:
        bold = ws.cell(r, 3).font.b
        bg = ws.cell(r, 3).fill.start_color.rgb[-6:] if ws.cell(r, 3).fill.fill_type else None
        B.fx(ws, r, 4, f'=IF(OR(C{r}="",N(C${PR["Revenue"]})=0),"",C{r}/C${PR["Revenue"]})', '0.0%', bold, bg, color=MUTED, size=9)
        B.fx(ws, r, 6, f'=IF(OR(C{r}="",E{r}=""),"",C{r}-E{r})', '+#,##0;-#,##0;"–"', bold, bg, size=9.5)
ws.conditional_formatting.add(f'C{PR["net"]}', FormulaRule(formula=[f'C{PR["net"]}<0'], font=Font(name=FONT, color=CORAL, bold=True)))
PEND = PR['_end']
B.text(ws, PEND + 1, 2, f'="Tax to set aside: a rough "&TEXT({TAX},"0%")&" of profit before tax (Settings), not a tax calculation."',
       8, False, MUTED, w=5, italic=True, h=2)
ws.row_dimensions[PEND + 1].height = 20; ws.row_dimensions[PEND + 2].height = 20
B.protect(ws)

# ================================================================== Dashboard
ws = S['Dashboard']
B.page(ws, 'Dashboard', '', {c: 8.6 for c in range(2, 19)}, ncols=18, nrows=110)
ws['B2'] = f'=IF({SR["name"]}="","Your business",{SR["name"]})&" · profit and loss · "&{YR}'
ws['B2'].font = F(20, True)
ws['B3'] = f'="Revenue, costs and profit from your own records   ·   amounts in "&{CUR}'
ws['B3'].font = F(10, color=MUTED)
DI, DS, DE, DPS, DPE, DPT = picker(ws, 7, DEF_P, hc='U', note='="Month, quarter, year to date or full year: every card follows."')
# period numbers (hidden W)
hv = {'rev': sg('Revenue', DS, DE), 'cogs': sg('Cost of sales', DS, DE), 'opex': sg('Operating expenses', DS, DE),
      'oi': sg('Other income', DS, DE), 'oe': sg('Other expenses', DS, DE)}
HD = {}
for k, (key, f) in enumerate(list(hv.items()) + [('gross', '=W7-W8'), ('pbt', '=W12-W9+W10-W11'), ('tax', f'=MAX(0,W13)*N({TAX})'), ('net', '=W13-W14'),
                                                  ('prev', f'=IF({DPT}=0,"",IF({DPT}=2,SUMIFS({LYR},{GRPR},"Revenue")-SUMIFS({LYR},{GRPR},"Cost of sales")-SUMIFS({LYR},{GRPR},"Operating expenses")'
                                                           f'+SUMIFS({LYR},{GRPR},"Other income")-SUMIFS({LYR},{GRPR},"Other expenses"),'
                                                           f'{sg("Revenue", DPS, DPE)}-{sg("Cost of sales", DPS, DPE)}-{sg("Operating expenses", DPS, DPE)}+{sg("Other income", DPS, DPE)}-{sg("Other expenses", DPS, DPE)}))'),
                                                  ('prevnet', '=IF(W16="","",W16-MAX(0,W16)*N(' + TAX + '))'),
                                                  ('ytdnet', None)]):
    r = 7 + k; HD[key] = f'Dashboard!$W${r}'
    if key == 'ytdnet':
        f = f'=({sg("Revenue", 1, LASTM)}-{sg("Cost of sales", 1, LASTM)}-{sg("Operating expenses", 1, LASTM)}+{sg("Other income", 1, LASTM)}-{sg("Other expenses", 1, LASTM)})'
        ws.cell(r, 23, f)
        ws.cell(r + 1, 23, f'=W{r}-MAX(0,W{r})*N({TAX})'); HD['ytdnet'] = f'Dashboard!$W${r + 1}'
        ws.cell(r + 1, 23).font = F(7, color='C9C2B6')
    else:
        ws.cell(r, 23, f if str(f).startswith('=') else '=' + f)
    ws.cell(r, 23).font = F(7, color='C9C2B6')
REV, COGS, OPEX, GP, NET, TAXV, PREV = HD['rev'], HD['cogs'], HD['opex'], HD['gross'], HD['net'], HD['tax'], HD['prevnet']
ws.row_dimensions[8].height = 10
for r, h in [(9, 22), (10, 30), (11, 18), (12, 8), (13, 22), (14, 30), (15, 18)]: ws.row_dimensions[r].height = h
B.hero(ws, 9, 2, 7, 7, '="NET PROFIT · "&UPPER(' + period_name(DI) + ')', f'={M(NET)}',
       f'=IF({REV}=0,"Log your sales and costs in Transactions to see your profit.",IF({NET}<0,"Costs were "&{M("-" + NET)}&" more than you brought in. Check the biggest costs below.",'
       f'"Kept "&TEXT({NET}/{REV},"0%")&" of every sale after all costs and "&{M(TAXV)}&" set aside for tax."&IF({PREV}="",""," "&IF({NET}>={PREV},"Up ","Down ")&{M("ABS(" + NET + "-" + PREV + ")")}&" on "&{prev_name(DI, DPT)}&".")))',
       '="Revenue minus every cost, after "&TEXT(' + TAX + ',"0%")&" tax set-aside"')
B.kpi(ws, 9, 10, 'REVENUE', f'={M(REV)}', f'=IF({REV}=0,"no sales logged yet",{M(f"{REV}/MAX(1,{DE}-{DS}+1)")}&" a month on average")', accent='6E8BA3')
B.kpi(ws, 9, 14, 'GROSS PROFIT', f'={M(GP)}', f'=IF({REV}=0,"after cost of sales",TEXT({GP}/{REV},"0%")&" gross margin")', accent=GOLD, w=4)
B.kpi(ws, 13, 10, 'COST OF SALES', f'={M(COGS)}', f'=IF({REV}=0,"materials, packaging, postage",TEXT({COGS}/{REV},"0%")&" of revenue")', accent='9A7550')
B.kpi(ws, 13, 14, 'RUNNING COSTS', f'={M(OPEX)}', f'=IF({REV}=0,"operating expenses",TEXT({OPEX}/{REV},"0%")&" of revenue")', accent=CHAR, w=4)
ws.row_dimensions[16].height = 10
for r, h in [(17, 22), (18, 30), (19, 18)]: ws.row_dimensions[r].height = h
B.kpi(ws, 17, 2, 'NET MARGIN', f'=IF({REV}=0,"–",TEXT({NET}/{REV},"0%"))', '="net profit / revenue"', accent=DSAGE, w=4)
B.kpi(ws, 17, 6, 'TAX TO SET ASIDE', f'={M(TAXV)}', f'=TEXT({TAX},"0%")&" of profit before tax"', accent=CORAL, w=4)
B.kpi(ws, 17, 10, 'PROFIT GOAL', f'=IF(N({SR["goal"]})=0,"–",TEXT(MAX(0,{HD["ytdnet"]})/{SR["goal"]},"0%"))',
      f'=IF(N({SR["goal"]})=0,"set a goal on Settings",{M(HD["ytdnet"])}&" of "&{M(SR["goal"])}&" so far this year")', accent=GOLD, w=4)
B.kpi(ws, 17, 14, 'BEST MONTH', f'=IF(MAX({MPL}!$C${MR["net"]}:$N${MR["net"]})<=0,"–",INDEX({MONTHREF},MATCH(MAX({MPL}!$C${MR["net"]}:$N${MR["net"]}),{MPL}!$C${MR["net"]}:$N${MR["net"]},0)))',
      f'=IF(MAX({MPL}!$C${MR["net"]}:$N${MR["net"]})<=0,"by net profit",{M(f"MAX({MPL}!$C${MR[chr(110)+chr(101)+chr(116)]}:$N${MR[chr(110)+chr(101)+chr(116)]})")}&" net profit")', accent='6E8BA3', w=4)
# where the money went (period)
B.section(ws, 21, 2, '="Where each sale went · "&' + period_name(DI), 8)
for j, h in enumerate(['PART', '', '', 'Amount', 'Of revenue', 'Share of each sale']):
    if h: B.th(ws, 22, 2 + j, h, 3 if j == 0 else (4 if j == 5 else 1), 'left' if j in (0, 5) else 'right')
WM = [('Cost of sales', COGS, '9A7550'), ('Running costs', OPEX, CHAR), ('Other costs (net)', f'({HD["oe"]}-{HD["oi"]})', CORAL),
      ('Tax to set aside', TAXV, 'C9B79C'), ('Net profit (yours)', NET, DSAGE)]
for i, (lab, ref, col) in enumerate(WM):
    r = 23 + i
    B.fx(ws, r, 2, lab, None, True, align='left', w=3, color=col if col not in ('C9B79C',) else '9A7550')
    B.fx(ws, r, 5, f'=MAX(0,{ref})', NUM, True)
    B.fx(ws, r, 6, f'=IF({REV}=0,"",MAX(0,{ref})/{REV})', '0%')
    B.fx(ws, r, 7, f'=IF({REV}=0,"",{bar_f(f"MAX(0,{ref})/{REV}", col, 16)})', None, align='left', w=4, color=col, size=8)
    ws.row_dimensions[r].height = 21
B.bar(ws, 29, 2, 16, 'NEXT STEP',
      f'=IF({REV}=0,"Fill in Settings, then log your sales and costs in Transactions.",IF({NET}<0,"You made a loss in this period. Look at the biggest cost below and one price you could raise.",'
      f'IF({COGS}/{REV}>0.45,"Cost of sales is "&TEXT({COGS}/{REV},"0%")&" of revenue. Check your prices against what each sale costs you.",'
      f'IF({OPEX}/{REV}>0.4,"Running costs are "&TEXT({OPEX}/{REV},"0%")&" of revenue. Pick one to cut or renegotiate.",'
      f'"Healthy: you keep "&TEXT({NET}/{REV},"0%")&" of every sale. Move "&{M(TAXV)}&" into a separate tax pot now."))))')
# top costs (period) helper V
for i in range(NCATROWS):
    r = 7 + i; sr = C0 + i
    ws.cell(r, 22, f'=IF(OR(Settings!$C${sr}="Cost of sales",Settings!$C${sr}="Operating expenses",Settings!$C${sr}="Other expenses"),{sc(f"Settings!$B${sr}", DS, DE)},0)+IF(Settings!$B${sr}="",0,{NCATROWS - i}/1000000)').font = F(7, color='C9C2B6')
for col in 'UVW': ws.column_dimensions[col].hidden = True
TOP0 = 34
B.section(ws, TOP0 - 2, 2, '="Biggest costs · "&' + period_name(DI), 6)
B.th(ws, TOP0 - 1, 2, 'CATEGORY', 3); B.th(ws, TOP0 - 1, 5, 'Line', 1); B.th(ws, TOP0 - 1, 6, 'Spent', 1, 'right'); B.th(ws, TOP0 - 1, 7, 'Of revenue', 1, 'right')
for n in range(8):
    r = TOP0 + n
    mt = f'MATCH(LARGE(Dashboard!$V$7:$V${6 + NCATROWS},{n + 1}),Dashboard!$V$7:$V${6 + NCATROWS},0)'
    B.fx(ws, r, 2, f'=IF(LARGE(Dashboard!$V$7:$V${6 + NCATROWS},{n + 1})<0.5,"",INDEX({CATR},{mt}))', None, align='left', w=3)
    B.fx(ws, r, 5, f'=IF(B{r}="","",IF(INDEX({GRPR},{mt})="Cost of sales","sales",IF(INDEX({GRPR},{mt})="Operating expenses","running","other")))', None, align='left')
    B.fx(ws, r, 6, f'=IF(B{r}="",0,ROUND(LARGE(Dashboard!$V$7:$V${6 + NCATROWS},{n + 1}),0))', NUM, True)
    B.fx(ws, r, 7, f'=IF(OR(B{r}="",{REV}=0),"",F{r}/{REV})', '0%')
bar_chart(ws, f'I{TOP0 - 2}', 'Biggest costs this period', Reference(ws, min_col=2, min_row=TOP0, max_row=TOP0 + 7),
          Reference(ws, min_col=6, min_row=TOP0, max_row=TOP0 + 7), w=15.2, h=6.6, horizontal=True, legend=False, colors=[GOLD], titles_from_data=False)
ws._charts[-1].y_axis.scaling.orientation = 'minMax'; ws._charts[-1].x_axis.scaling.orientation = 'maxMin'
doughnut(ws, 'M21', 'Where each sale went', Reference(ws, min_col=2, min_row=23, max_row=27),
         Reference(ws, min_col=5, min_row=22, max_row=27), w=9.6, h=6.0, colors=['9A7550', CHAR, CORAL, 'C9B79C', DSAGE])
ws._charts[-1].series[0].dLbls = None; ws._charts[-1].dataLabels = None
# month table
MT0 = 47
B.section(ws, MT0 - 2, 2, 'Month by month', 8)
for j, h in enumerate(['MONTH', 'Revenue', 'Cost of sales', 'Running costs', 'Gross profit', 'Net profit', 'Gross margin', 'Net margin', 'Total costs']):
    B.th(ws, MT0 - 1, 2 + j, h, 1, 'left' if j == 0 else 'right')
for i in range(12):
    r = MT0 + i; cl = L(3 + i)
    B.fx(ws, r, 2, MONTHS[i][:3], None, True, align='left')
    B.fx(ws, r, 3, f'={MPL}!{cl}{MR["Revenue"]}', NUM); B.fx(ws, r, 4, f'={MPL}!{cl}{MR["Cost of sales"]}', NUM)
    B.fx(ws, r, 5, f'={MPL}!{cl}{MR["Operating expenses"]}', NUM); B.fx(ws, r, 6, f'={MPL}!{cl}{MR["gross"]}', NUM)
    B.fx(ws, r, 7, f'={MPL}!{cl}{MR["net"]}', NEG, True)
    B.fx(ws, r, 8, f'=IF(C{r}=0,"",F{r}/C{r})', '0%;-0%;"–"'); B.fx(ws, r, 9, f'=IF(C{r}=0,"",G{r}/C{r})', '0%;-0%;"–"')
    B.fx(ws, r, 10, f'=D{r}+E{r}', NUM)
ws.conditional_formatting.add(f'H{MT0}:I{MT0 + 11}', FormulaRule(formula=[f'ISNA(H{MT0})'], font=Font(name=FONT, color=PAGE)))
ws.conditional_formatting.add(f'G{MT0}:G{MT0 + 11}', FormulaRule(formula=[f'G{MT0}<0'], font=Font(name=FONT, color=CORAL, bold=True)))
mc_ = Reference(ws, min_col=2, min_row=MT0, max_row=MT0 + 11)
bar_chart(ws, f'L{MT0 - 2}', 'Revenue vs costs by month', mc_, Reference(ws, min_col=3, max_col=3, min_row=MT0 - 1, max_row=MT0 + 11),
          w=11.2, h=7.4, colors=['6E8BA3'])
c2 = BarChart(); c2.add_data(Reference(ws, min_col=10, min_row=MT0 - 1, max_row=MT0 + 11), titles_from_data=True)
s2 = c2.series[0]; s2.graphicalProperties.solidFill = 'C9B79C'; s2.graphicalProperties.line.solidFill = 'C9B79C'
ws._charts[-1].series.append(s2)
bar_chart(ws, f'B{MT0 + 14}', 'Net profit by month', mc_, Reference(ws, min_col=7, min_row=MT0 - 1, max_row=MT0 + 11),
          w=12.5, h=7.4, colors=[DSAGE], legend=False)
line_chart(ws, f'L{MT0 + 14}', 'Gross and net margin', mc_,
           [Reference(ws, min_col=8, min_row=MT0 - 1, max_row=MT0 + 11), Reference(ws, min_col=9, min_row=MT0 - 1, max_row=MT0 + 11)],
           w=11.2, h=7.4, colors=[GOLD, DSAGE])
ws._charts[-1].y_axis.numFmt = '0%'
B.text(ws, MT0 + 30, 2, 'Way of Wealth Studio · joel@wayofwealthcoaching.com · use the tabs along the bottom to move around', 8.5, False, MUTED, w=16)
B.protect(ws)

# ================================================================== Monthly Money Check-in
ws = S['Monthly Money Check-in']
B.page(ws, 'Monthly Money Check-in', 'Once a month, 15 minutes: your business month in plain words, then 5 questions. No AI needed.',
       {c: 9 for c in range(2, 17)}, ncols=16, nrows=60)
DEFC = 'December' if not BLANK else 'January'
CI, CS, CE, CPS, CPE, CPT = picker(ws, 7, DEFC, hc='S', lab='WHICH MONTH?')
B.text(ws, 7, 7, '="Showing "&' + period_name(CI) + '&". Pick another month (or a quarter) to look back."', 9, False, MUTED, w=10, indent=1)
H = {}
helpers = [('rev', '=' + sg('Revenue', CS, CE)), ('cogs', '=' + sg('Cost of sales', CS, CE)), ('opex', '=' + sg('Operating expenses', CS, CE)),
           ('other', f'={sg("Other expenses", CS, CE)}-{sg("Other income", CS, CE)}'),
           ('pbt', '=R8-R9-R10-R11'), ('tax', f'=MAX(0,R12)*N({TAX})'), ('net', '=R12-R13'),
           ('prev', f'=IF({CPT}<>1,"",{sg("Revenue", CPS, CPE)}-{sg("Cost of sales", CPS, CPE)}-{sg("Operating expenses", CPS, CPE)}-{sg("Other expenses", CPS, CPE)}+{sg("Other income", CPS, CPE)})'),
           ('prevnet', f'=IF(R15="","",R15-MAX(0,R15)*N({TAX}))'),
           ('topc', f'=IF(MAX($T$8:$T$37)<0.5,"",INDEX({CATR},MATCH(MAX($T$8:$T$37),$T$8:$T$37,0)))'),
           ('topv', '=IF(MAX($T$8:$T$37)<0.5,0,MAX($T$8:$T$37))'),
           ('ytd', f'=Dashboard!$W$19'), ('goal', f'=N({SR["goal"]})')]
for i, (k, f) in enumerate(helpers):
    r = 8 + i; H[k] = f'$R${r}'
    ws.cell(r, 17, k).font = F(7, color='C9C2B6'); ws.cell(r, 18, f).font = F(7, color='C9C2B6')
for i in range(NCATROWS):
    sr = C0 + i
    ws.cell(8 + i, 20, f'=IF(OR(Settings!$C${sr}="Cost of sales",Settings!$C${sr}="Operating expenses",Settings!$C${sr}="Other expenses"),{sc(f"Settings!$B${sr}", CS, CE)},-1E+99)-{i}/1000000').font = F(7, color='C9C2B6')
for col in 'QRT': ws.column_dimensions[col].hidden = True
ws.row_dimensions[8].height = 10
B.section(ws, 9, 2, 'Your business month in plain words', 8)
B.text(ws, 9, 11, 'One cell, ready to copy: click it, copy, paste.', 8.5, False, MUTED, w=6, align='right', italic=True)
pct = lambda x: f'TEXT(IF({H["rev"]}=0,0,({x})/{H["rev"]}),"0%")'
summ = (f'=IF({H["rev"]}+{H["cogs"]}+{H["opex"]}=0,"Log some sales and costs for this month and it appears here in plain words.",'
        f'"In "&{period_name(CI)}&" the business brought in "&{M(H["rev"])}&". What you sold cost "&{M(H["cogs"])}&" to make and send ("&{pct(H["cogs"])}&"), '
        f'leaving a gross profit of "&{M(H["rev"] + "-" + H["cogs"])}&". Running costs were "&{M(H["opex"])}&". Your biggest single cost was "&LOWER({H["topc"]})&" at "&{M(H["topv"])}&". '
        f'"&IF({H["net"]}>=0,"After "&{M(H["tax"])}&" set aside for tax you kept "&{M(H["net"])}&", "&{pct(H["net"])}&" of every sale. ","You made a loss of "&{M("-" + H["net"])}&". ")'
        f'&IF({H["prevnet"]}="","","That is "&IF({H["net"]}>={H["prevnet"]},"up ","down ")&{M("ABS(" + H["net"] + "-" + H["prevnet"] + ")")}&" on the month before. ")'
        f'&IF({H["goal"]}=0,"","Year to date you have kept "&{M(H["ytd"])}&", "&TEXT(MAX(0,{H["ytd"]})/{H["goal"]},"0%")&" of your "&{M(H["goal"])}&" profit goal."))')
B.box(ws, 10, 2, 16, 9, GOLDT, 'E6D9B5')
c = B.text(ws, 10, 2, summ, 11.5, False, '4A3F30', w=8, h=7, indent=1)
c.alignment = Alignment(wrap_text=True, vertical='center', indent=1)
for r, h in [(10, 22), (11, 30), (12, 22), (13, 8), (14, 22), (15, 30), (16, 22)]: ws.row_dimensions[r].height = h
B.kpi(ws, 10, 11, 'REVENUE', f'={M(H["rev"])}', '="brought in"', accent='6E8BA3')
B.kpi(ws, 10, 14, 'GROSS MARGIN', f'=IF({H["rev"]}=0,"–",{pct(H["rev"] + "-" + H["cogs"])})', '="after cost of sales"', accent=GOLD)
B.kpi(ws, 14, 11, 'NET PROFIT', f'={M(H["net"])}', '="after tax set-aside"', accent=DSAGE)
B.kpi(ws, 14, 14, 'NET MARGIN', f'=IF({H["rev"]}=0,"–",{pct(H["net"])})', '="kept of each sale"', accent=CHAR)
for r in (17, 18): ws.row_dimensions[r].height = 6
B.section(ws, 19, 2, 'Biggest costs this month', 6)
B.th(ws, 20, 2, 'CATEGORY', 3); B.th(ws, 20, 5, 'Spent', 2, 'right')
for n in range(3):
    r = 21 + n
    v = f'LARGE($T$8:$T$37,{n + 1})'
    B.fx(ws, r, 2, f'=IF({v}<0.5,IF({n}=0,"No costs logged this month",""),INDEX({CATR},MATCH({v},$T$8:$T$37,0)))', None, align='left', w=3)
    B.fx(ws, r, 5, f'=IF({v}<0.5,"",{M(v)})', None, True, align='right', w=2, color=CHAR)
B.section(ws, 19, 9, 'Each sale, split', 8)
B.th(ws, 20, 9, 'PART', 4); B.th(ws, 20, 13, 'Amount', 2, 'right'); B.th(ws, 20, 15, 'Of revenue', 2, 'right')
for n, (lab, k) in enumerate([('Cost of sales', 'cogs'), ('Running costs', 'opex'), ('Other costs (net)', 'other'), ('Tax to set aside', 'tax'), ('Net profit', 'net')]):
    r = 21 + n
    B.fx(ws, r, 9, lab, None, True, align='left', w=4)
    B.fx(ws, r, 13, f'={M(H[k])}', None, w=2); B.fx(ws, r, 15, f'={pct(H[k])}', None, True, w=2)
ws.row_dimensions[26].height = 12
B.section(ws, 27, 2, 'Five questions for your business month', 12)
B.text(ws, 28, 2, 'Read the summary first. Answer in a line or two. Honest beats perfect.', 9.5, False, MUTED, w=15, italic=True)
B.th(ws, 29, 2, 'QUESTION', 6); B.th(ws, 29, 8, 'YOUR ANSWER', 9)
QS = [('Which sale or job this month paid best for the time it took?', 'The boutique restock: one afternoon of pouring for a full week of market takings.'),
      ('Which cost would you not pay again, and why did you say yes to it?', 'The second Christmas fair. I said yes because I was scared of missing out, not because the numbers worked.'),
      ('What was going on the week your spending jumped?', 'I bought jars in a panic when stock ran low. Next time: reorder at 50 left.'),
      ('Did you pay yourself this month, and does the amount feel fair for the work?', 'Yes, but only after everything else. I want a set amount on the 1st.'),
      ("What is one small money habit you'll try in your business next month?", 'Ten minutes every Friday to log receipts and look at this tab.')]
for i, (qq, a) in enumerate(QS):
    r = 30 + i
    c = B.fx(ws, r, 2, qq, None, True, None, 'left', 6); c.alignment = Alignment(wrap_text=True, vertical='center', indent=1)
    cc = B.inp(ws, r, 8, a if not BLANK else None, None, 'left', w=9); cc.alignment = Alignment(wrap_text=True, vertical='center', indent=1)
    ws.row_dimensions[r].height = 44
B.tip(ws, 36, 2, 'Want a second opinion? Copy your summary and these questions into any AI assistant you use (ChatGPT, Gemini, Copilot) '
      'and ask it to reply like a kind, honest money coach.', 15, 1, 34)
B.text(ws, 37, 2, 'Optional. Everything on this tab works on its own, with no AI and no internet: the summary is built by formulas from your own records.',
       8.5, False, MUTED, w=15, italic=True)
B.protect(ws)

# ================================================================== Start Here
ws = S['Start Here']
B.page(ws, 'Start here', 'Set up in 10 minutes. Five steps, written out. No formulas to touch.', {2: 7, 3: 100, 4: 3}, ncols=3, nrows=40)
B.box(ws, 7, 2, 7, 3, GOLDT, GOLDT)
B.text(ws, 7, 2, '="You are looking at the "&IF(COUNT(Transactions!$E$9:$E$20)=0,"BLANK file: yours to fill in. The EXAMPLE file shows a made-up year so you can see every tab working.",'
       '"EXAMPLE file: a made-up year for a small candle business. Look around, then open the BLANK (start here) file for your own numbers.")',
       10, True, '6B5B45', w=2, indent=1)
ws.row_dimensions[7].height = 40
steps = [('1', 'Settings. Type your business name, the year and your currency symbol, a rough % to set aside for tax, and a profit goal if you want one.'),
         ('2', 'Settings, lower down. Check the categories: rename, add or delete them and pick the P&L line for each (Revenue, Cost of sales, Operating expenses, '
               'Other income, Other expenses). Type last year\'s totals if you have them: the comparison column fills in.'),
         ('3', 'Transactions. Log every sale and every cost: date, what, category, amount (always a positive number). Any order is fine. '
               'The P&L line and month fill in for you, and a ✕ shows if a category is missing.'),
         ('4', 'P&L Statement. Pick a month, a quarter, the year to date or the full year: your statement is ready, with % of revenue and the period before. '
               'It prints on one page. Monthly P&L and Quarters & Year show the whole year side by side.'),
         ('5', 'Dashboard for the big picture, and once a month the Monthly Money Check-in: read your business month in plain words and answer 5 short questions.')]
for i, (n, t) in enumerate(steps):
    r = 9 + i * 2
    B.box(ws, r, 2, r, 3); B.text(ws, r, 2, n, 18, True, GOLD, align='center'); B.text(ws, r, 3, t, 10.5, indent=1)
    ws.row_dimensions[r].height = 50; ws.row_dimensions[r + 1].height = 6
B.tip(ws, 20, 2, 'Colours: pale yellow = type or pick here. White = worked out for you (locked so nothing breaks; Excel: Review > Unprotect Sheet, no password).', 2, 1, 30)
B.tip(ws, 22, 2, 'Works in Microsoft Excel (2016 or newer, no Microsoft 365 needed) and Google Sheets. No macros, no add-ins. Google Sheets: upload the .xlsx to '
      'Google Drive, open it, choose File > Save as Google Sheets, and move between tabs with the tab bar along the bottom.', 2, 1, 44)
B.tip(ws, 24, 2, 'Any currency, any country: the statement uses standard P&L lines, not one country\'s tax forms. Tax to set aside is a rough %, not tax advice. '
      'Questions: joel@wayofwealthcoaching.com', 2, 1, 40)
B.text(ws, 26, 2, 'Way of Wealth Studio', 9, True, GOLD, w=2)
B.protect(ws)

for w_ in B.wb.worksheets:
    for c in w_._charts:
        c.roundedCorners = False
        if c.legend is not None: c.legend.overlay = False
        c.visible_cells_only = False
        if hasattr(c, 'x_axis') and c.tagname in ('barChart', 'lineChart'): c.x_axis.tickLblPos = 'low'

AREAS = {'Dashboard': f'A1:R{MT0 + 31}', 'Start Here': 'A1:D27', 'Settings': f'A1:H{C1 + 4}', 'Transactions': f'A1:I{TX0 + 39}',
         'P&L Statement': f'A1:G{PEND + 2}', 'Monthly P&L': f'A1:P{MPE + 2}', 'Quarters & Year': f'A1:L{QR["_end"] + 19}',
         'Monthly Money Check-in': 'A1:Q38'}
TXP = os.environ.get('TXROWS')
if TXP:
    a_, b_ = TXP.split(':'); AREAS['Transactions'] = f'A{a_}:I{b_}'
orig_save = B.wb.save
B.wb.save = lambda p: None
B.save(OUT, AREAS)
if TXP:
    S['Transactions'].print_title_rows = '8:8'
for w_ in B.wb.worksheets:
    w_.oddFooter.center.text = 'Way of Wealth Studio  ·  Profit and Loss Statement Spreadsheet'
    w_.oddFooter.center.size = 8
B.wb.active = 1 if BLANK else 0
if BLANK:
    for _w in B.wb.worksheets: _w.sheet_view.tabSelected = False
    B.wb.worksheets[1].sheet_view.tabSelected = True
orig_save(OUT)
print('saved', OUT, 'tx rows', len(rows))
