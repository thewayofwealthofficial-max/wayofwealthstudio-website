"""Zero-Based Budget Spreadsheet by Paycheck - Way of Wealth Studio (1 Jan 2027, full rework of listing 4551300756).
Give every dollar, pound or euro a job, paycheck by paycheck, until LEFT TO ASSIGN is exactly 0.
Pay frequency switch (weekly, biweekly, semi-monthly, monthly: up to 5 paychecks a month), any currency (one symbol cell
drives every money-in-words formula), 12 month plans on one Paycheck Plan tab, transactions with the paycheck filled in
automatically, a Bill Calendar that shows which paycheck pays each bill, sinking funds, year view and a Monthly Money Check-in.
Cells-only skin (etsy/lib/skin.py): works in Excel 2016+ and Google Sheets.
python3 build_xlsx.py out.xlsx [blank]
Env VSTAGE='{"m":12,"j":2,"pay":null,"cats":{"Rent or mortgage":1095}}' replaces one paycheck column of the plan (video stages).
Env PLANROWS='a:b' sets the Paycheck Plan print area rows (photos / video renders).
No XLOOKUP / FILTER / SORT / UNIQUE / LET / TEXTJOIN / IFS, no shapes, no data bars, no TEXT() with date codes (locale safe).
"""
import sys, os, json, random, calendar, datetime as dt
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lib'))
import skin
from skin import *
from openpyxl.chart import Reference, BarChart
from openpyxl.chart.series import SeriesLabel
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Font, Alignment, Border, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import Rule
from openpyxl.styles.differential import DifferentialStyle
from openpyxl.styles.numbers import NumberFormat

CHAR = '3D3D3D'
skin.NAVY = CHAR
OUT = sys.argv[1]; BLANK = len(sys.argv) > 2 and sys.argv[2] == 'blank'
VSTAGE = json.loads(os.environ.get('VSTAGE', 'null') or 'null')
NUM = '#,##0;-#,##0;"–"'
NUM2 = '#,##0.00;-#,##0.00;"–"'
DATE = 'd mmm yyyy'
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
GROUPS = ['Bills', 'Everyday', 'Sinking funds', 'Savings', 'Debt']
FREQS = ['Weekly', 'Every 2 weeks (biweekly)', 'Twice a month (semi-monthly)', 'Monthly']
CURRENCIES = ['$', '£', '€', 'A$', 'C$', 'NZ$', '₹', 'R', 'kr', 'CHF', '¥', '₱', 'RM', 'S$', 'AED', '₦', 'zł']
GCOL = {'Bills': CHAR, 'Everyday': GOLD, 'Sinking funds': '6E8BA3', 'Savings': DSAGE, 'Debt': CORAL}
GTXT = {'Bills': CHAR, 'Everyday': '9A7550', 'Sinking funds': '4F6E86', 'Savings': '5F7A57', 'Debt': 'B5574A'}
OKG, AMB, RED = '6F8F63', 'C08A3E', 'C4604F'     # hero fills: every $ has a job / still to assign / over-assigned

TABS = [('Dashboard', GOLD), ('Start Here', GOLD), ('Settings', DSAGE), ('Paycheck Plan', GOLD), ('Transactions', DSAGE),
        ('Bill Calendar', DSAGE), ('Sinking Funds', GOLD), ('Year View', CHAR), ('Monthly Money Check-in', CORAL)]
B = Book(TABS, BLANK)
S = B.s
PP, TRN, BC, SF, YV, MC = "'Paycheck Plan'", "Transactions", "'Bill Calendar'", "'Sinking Funds'", "'Year View'", "'Monthly Money Check-in'"

# ================================================================== example data
YEAR_EX = 2027
CATS = [('Rent or mortgage', 'Bills', 1, 1095), ('Energy', 'Bills', 8, 120), ('Water', 'Bills', 12, 35), ('Phone and internet', 'Bills', 15, 60),
        ('Insurance', 'Bills', 18, 48), ('Subscriptions', 'Bills', 22, 24), ('Gym', 'Bills', 3, 29),
        ('Groceries', 'Everyday', None, 480), ('Transport and fuel', 'Everyday', None, 180), ('Eating out', 'Everyday', None, 140),
        ('Household', 'Everyday', None, 60), ('Personal care', 'Everyday', None, 45), ('Fun money', 'Everyday', None, 100), ('Pets', 'Everyday', None, 40),
        ('Christmas and gifts', 'Sinking funds', None, 60), ('Car repairs', 'Sinking funds', None, 50), ('Holiday', 'Sinking funds', None, 120),
        ('Medical and dental', 'Sinking funds', None, 30), ('Home repairs', 'Sinking funds', None, 40),
        ('Emergency fund', 'Savings', None, 250), ('Investing', 'Savings', None, 150),
        ('Credit card', 'Debt', 20, 75), ('Car loan', 'Debt', 25, 210), ('Extra debt payment', 'Debt', None, 150)]
NCAT = 32
FIRST_PAY = dt.date(2027, 1, 8)
PAYDAYS = [FIRST_PAY + dt.timedelta(days=14 * k) for k in range(30)]
PAYDAYS = [d for d in PAYDAYS if d.year == YEAR_EX]
PAY_OF = {}   # (m, j) -> typed take-home pay
EXTRA_OF = {(4, 2): 310, (7, 1): 120, (9, 2): 180, (11, 1): 95}
for m in range(1, 13):
    pds = [d for d in PAYDAYS if d.month == m]
    for j, d in enumerate(pds, 1):
        PAY_OF[(m, j)] = 1850 if m < 7 else 1905
PAY_OF[(12, 2)] = 1980          # Christmas overtime
PAY_OF[(3, 1)] = 1872


def example_plan():
    """zero-based plan per month and paycheck: bills go to the paycheck that lands on or before their due date (or the month's
    last paycheck sets them aside for next month); everything else is shared out by each paycheck's room; the rest of every
    paycheck goes to the emergency fund / extra debt so each paycheck ends at exactly 0."""
    plan = {}
    for m in range(1, 13):
        pds = [d for d in PAYDAYS if d.month == m]; k = len(pds)
        inc = [PAY_OF[(m, j)] + EXTRA_OF.get((m, j), 0) for j in range(1, k + 1)]
        a = {c[0]: [0] * 5 for c in CATS}
        for name, grp, due, tgt in CATS:
            if due:
                dd = dt.date(YEAR_EX, m, min(due, calendar.monthrange(YEAR_EX, m)[1]))
                js = [j for j, p in enumerate(pds) if p <= dd]
                a[name][js[-1] if js else k - 1] += tgt
        cap = [inc[j] - sum(a[c][j] for c in a) for j in range(k)]
        C = sum(cap)
        for name, grp, due, tgt in CATS:
            if not due and name not in ('Emergency fund', 'Extra debt payment'):
                for j in range(k): a[name][j] += round(tgt * cap[j] / C)
        for j in range(k):
            rem = inc[j] - sum(a[c][j] for c in a)
            if k == 3 and rem > 400:
                half = round(rem * 0.5 / 5) * 5; a['Extra debt payment'][j] += half; rem -= half
            a['Emergency fund'][j] += rem
        plan[m] = a
    return plan


PLAN = example_plan()


def example_tx():
    rnd = random.Random(101)
    tx = []
    def add(d, what, cat, amt):
        tx.append((dt.datetime(d.year, d.month, d.day), what, cat, round(amt, 2)))
    for m in range(1, 13):
        dim = calendar.monthrange(YEAR_EX, m)[1]
        D = lambda day: dt.date(YEAR_EX, m, min(day, dim))
        pds = [d for d in PAYDAYS if d.month == m]
        add(D(1), 'Rent', 'Rent or mortgage', 1095)
        add(D(3), 'Gym membership', 'Gym', 29)
        add(D(8), 'Energy bill', 'Energy', 120 + (48 if m in (1, 2, 12) else 0) + rnd.randint(-12, 10))
        add(D(12), 'Water', 'Water', 35)
        add(D(15), 'Phone + broadband', 'Phone and internet', 60)
        add(D(18), 'Car and home insurance', 'Insurance', 48)
        add(D(22), 'Streaming + cloud storage', 'Subscriptions', 24 if m != 6 else 27)
        add(D(20), 'Card payment', 'Credit card', 75)
        add(D(25), 'Car loan', 'Car loan', 210)
        for j, p in enumerate(pds):
            for c, what in [('Emergency fund', 'To emergency fund'), ('Investing', 'Index fund'), ('Extra debt payment', 'Card overpayment')]:
                v = PLAN[m][c][j]
                if v: add(p, what, c, v)
        for day in (2, 9, 16, 23, 29):
            if day <= dim: add(D(day + rnd.randint(0, 1)), rnd.choice(['Weekly food shop', 'Supermarket', 'Food shop', 'Market']), 'Groceries', rnd.uniform(74, 104) if day != 29 else rnd.uniform(20, 45))
        for day in (5, 13, 21, 27):
            add(D(day), rnd.choice(['Fuel', 'Bus pass top-up', 'Train ticket', 'Parking']), 'Transport and fuel', rnd.uniform(32, 52))
        for _ in range(rnd.randint(3, 6) + (2 if m == 12 else 0)):
            add(D(rnd.randint(2, 28)), rnd.choice(['Pizza night', 'Coffee with Jo', 'Lunch out', 'Takeaway', 'Brunch']), 'Eating out', rnd.uniform(9, 42))
        for _ in range(rnd.randint(1, 3)):
            add(D(rnd.randint(3, 27)), rnd.choice(['Cleaning supplies', 'Light bulbs', 'Storage boxes', 'Bedding']), 'Household', rnd.uniform(9, 30))
        add(D(rnd.randint(6, 26)), 'Haircut', 'Personal care', rnd.choice([28, 35, 42]))
        for _ in range(rnd.randint(2, 4)):
            add(D(rnd.randint(3, 28)), rnd.choice(['Cinema', 'Concert tickets', 'Books', 'Bowling', 'Board game cafe']), 'Fun money', rnd.uniform(12, 38))
        add(D(rnd.randint(4, 24)), 'Pet food', 'Pets', rnd.uniform(28, 46))
    # sinking funds doing their job
    for d, what, c, v in [((3, 17), 'New tyres', 'Car repairs', 380), ((6, 9), 'Dentist check-up', 'Medical and dental', 95),
                          ((8, 3), 'Flights', 'Holiday', 860), ((8, 14), 'Holiday cottage', 'Holiday', 540), ((9, 22), 'Boiler repair', 'Home repairs', 260),
                          ((10, 6), 'New glasses', 'Medical and dental', 160), ((4, 11), 'Birthday presents', 'Christmas and gifts', 85),
                          ((11, 20), 'Christmas presents', 'Christmas and gifts', 190), ((12, 5), 'Christmas presents', 'Christmas and gifts', 245),
                          ((12, 12), 'Wrapping and cards', 'Christmas and gifts', 28), ((12, 16), 'Christmas food', 'Christmas and gifts', 110),
                          ((11, 2), 'Car service', 'Car repairs', 190)]:
        add(dt.date(YEAR_EX, *d), what, c, v)
    tx.sort(key=lambda t: t[0])
    return tx


TX = example_tx()
TX0 = 9; TXN = 800; TX1 = TX0 + TXN - 1
M = lambda x: f'IF(({x})<0,"-","")&Settings!$C$9&FIXED(ABS({x}),0)'   # money in words (FIXED follows the computer's own separators)
MON3 = lambda mexpr: f'LEFT(INDEX(Settings!$J$7:$J$18,{mexpr}),3)'
DSTR = lambda d: f'DAY({d})&" "&{MON3("MONTH(" + d + ")")}'           # "9 Jan" without TEXT date codes (any Excel language)
JOB = '"Every "&Settings!$C$9&" has a job"'
LEFTF = lambda a, b: f'ROUND(({a})-({b}),2)'   # to the cent, so spent and left always agree (spent and left show cents)
NUMC = '#,##0.00;-#,##0.00;"–"'
SINKC = '4F6E86'
SINKFMT = '#,##0.00;"↓ "#,##0.00;"–"'
SINKFMT0 = '#,##0;"↓ "#,##0;"–"'                       # sinking fund money spent from savings: "↓ 323", blue


def SINKRULE(formula, fmt=None):
    """negative LEFT on a sinking-fund row: blue "↓ 323" (Excel/LibreOffice; Google Sheets keeps the blue)"""
    return Rule(type='expression', formula=[formula], stopIfTrue=True,
                dxf=DifferentialStyle(font=Font(name=FONT, color=SINKC, bold=True), numFmt=NumberFormat(numFmtId=200, formatCode=fmt or SINKFMT)))



# ================================================================== Settings
ws = S['Settings']
B.page(ws, 'Settings', 'Step 1: fill in the yellow boxes once. Currency, pay frequency and categories here drive every tab.',
       {2: 30, 3: 15, 4: 10, 5: 12, 6: 3, 7: 60}, ncols=7, nrows=60)
B.th(ws, 6, 2, 'ABOUT YOUR PAY'); B.th(ws, 6, 3, 'TYPE OR PICK', 3); B.th(ws, 6, 7, 'WHAT IT MEANS')
SET = [('name', 'Your name (optional)', 'Alex', None, False, 'Shown on the Dashboard. Nothing is sent anywhere.'),
       ('yr', 'Budget year', YEAR_EX if not BLANK else 2027, '0', True, 'Type the year. Paychecks and transactions count only dates in this year.'),
       ('cur', 'Currency symbol', '$', None, True, 'Pick from the list or type your own (e.g. Fr, Kč). "Every $ has a job" and every amount in words follow it.'),
       ('freq', 'How often are you paid?', FREQS[1], None, True, 'Weekly, every 2 weeks (biweekly), twice a month (semi-monthly) or monthly. The plan gives you a column for each paycheck (up to 5 a month).'),
       ('fp', 'A payday date (your first of the year)', dt.datetime(2027, 1, 8), DATE, True,
        'Type any real payday. Weekly and biweekly count on from it. Semi-monthly and monthly use its day of the month.'),
       ('d2', 'Semi-monthly only: second payday (day)', 20, '0', True, 'e.g. paid on the 5th and the 20th: type 20 here and a 5th as your payday above.'),
       ('pay', 'Usual take-home pay per paycheck', 1905, NUM, False, 'Used for every paycheck until you type the real amount on the Paycheck Plan.'),
       ('week', 'Calendar weeks start on', 'Monday', None, True, 'Monday or Sunday.')]
SR = {}
for i, (k, lab, v, fmt, keep, hlp) in enumerate(SET):
    r = 7 + i; SR[k] = f'Settings!$C${r}'
    B.text(ws, r, 2, lab, 10, True); B.inp(ws, r, 3, v, fmt, keep=keep, w=3); B.text(ws, r, 7, hlp, 9, color=MUTED)
    ws.row_dimensions[r].height = 40 if len(hlp) > 100 else 28
YR, CUR, FREQ, FP, D2, PAY = SR['yr'], SR['cur'], SR['freq'], SR['fp'], SR['d2'], SR['pay']
for i, m in enumerate(MONTHS): ws.cell(7 + i, 10, m).font = F(8, color='A79F92')
for i, g in enumerate(GROUPS): ws.cell(7 + i, 11, g).font = F(8, color='A79F92')
for i, f_ in enumerate(FREQS): ws.cell(7 + i, 12, f_).font = F(8, color='A79F92')
for i, c_ in enumerate(CURRENCIES): ws.cell(7 + i, 13, c_).font = F(8, color='A79F92')
for i, c_ in enumerate(['Monday', 'Sunday']): ws.cell(7 + i, 14, c_).font = F(8, color='A79F92')
MONTHREF = 'Settings!$J$7:$J$18'
B.dv(ws, 'C10', ref='=Settings!$L$7:$L$10')
B.dv(ws, 'C14', ref='=Settings!$N$7:$N$8')
dvc = DataValidation(type='list', formula1='=Settings!$M$7:$M$23', allow_blank=True, showErrorMessage=False)
ws.add_data_validation(dvc); dvc.add('C9')
# ---- paydays of the year (hidden P:R): date, month (0 = other year), key = month*10 + paycheck number in that month
PD0, PDN = 7, 60
PD1 = PD0 + PDN - 1
for k in range(PDN):
    r = PD0 + k
    wk = f'$C$11+{{p}}*(MAX(0,ROUNDUP((DATE($C$8,1,1)-$C$11)/{{p}},0))+{k})'
    semi = (f'DATE($C$8,1+INT({k}/2),MIN(IF(MOD({k},2)=0,MIN(DAY($C$11),N($C$12)),MAX(DAY($C$11),N($C$12))),'
            f'DAY(EOMONTH(DATE($C$8,1+INT({k}/2),1),0))))')
    mon = f'DATE($C$8,1+{k},MIN(DAY($C$11),DAY(EOMONTH(DATE($C$8,1+{k},1),0))))'
    f = (f'=IF(OR(N($C$11)=0,ISNA(MATCH($C$10,$L$7:$L$10,0))),0,CHOOSE(MATCH($C$10,$L$7:$L$10,0),{wk.format(p=7)},{wk.format(p=14)},'
         f'IF(N($C$12)=0,0,{semi}),{mon}))')
    if k >= 24:   # semi-monthly needs 24, monthly 12; later rows only matter for weekly / biweekly
        f = (f'=IF(OR(N($C$11)=0,ISNA(MATCH($C$10,$L$7:$L$10,0))),0,IF(MATCH($C$10,$L$7:$L$10,0)=1,{wk.format(p=7)},'
             f'IF(MATCH($C$10,$L$7:$L$10,0)=2,{wk.format(p=14)},2958465)))')
    ws.cell(r, 16, f).number_format = DATE
    ws.cell(r, 17, f'=IF(P{r}=0,0,IF(YEAR(P{r})=$C$8,MONTH(P{r}),0))')
    ws.cell(r, 18, f'=IF(Q{r}=0,"",Q{r}*10+COUNTIF(Q${PD0}:Q{r},Q{r}))')
    for cc in (16, 17, 18): ws.cell(r, cc).font = F(7, color='C9C2B6')
PDR, PQR, PKR = f'Settings!$P${PD0}:$P${PD1}', f'Settings!$Q${PD0}:$Q${PD1}', f'Settings!$R${PD0}:$R${PD1}'
# as-of month for sinking funds (this year: this month; past year: December) or the latest month with a transaction
ws['S7'] = f'=MIN(12,MAX(IF($C$8<YEAR(TODAY()),12,IF($C$8=YEAR(TODAY()),MONTH(TODAY()),0)),MAX(Transactions!$K${TX0}:$K${TX1})))'
ws['S7'].font = F(7, color='C9C2B6')
ASOF = 'Settings!$S$7'
# ---- categories
C0 = 19; C1 = C0 + NCAT - 1
B.section(ws, 16, 2, 'Your categories: give every one a monthly target', 4)
B.th(ws, 17, 2, 'CATEGORY'); B.th(ws, 17, 3, 'Group'); B.th(ws, 17, 4, 'Due day', 1, 'right'); B.th(ws, 17, 5, '="TARGET ("&C9&"/mo)"', 1, 'right')
ws.row_dimensions[18].height = 4
B.text(ws, 17, 7, 'Rename any row, or add a category in a spare row: every row is already wired into every tab. To remove one, clear its row here: '
       'the Paycheck Plan keeps that row (names never shift) and flags it if amounts are still typed there. Groups: Bills, Everyday, Sinking funds, '
       'Savings, Debt. Due day (1-31) puts a bill on the Bill Calendar.', 9, False, MUTED, h=3, valign='top')
for i in range(NCAT):
    r = C0 + i
    c = CATS[i] if i < len(CATS) else (None, None, None, None)
    B.inp(ws, r, 2, c[0], keep=True); B.inp(ws, r, 3, c[1], keep=True); B.inp(ws, r, 4, c[2], '0', 'right', keep=True); B.inp(ws, r, 5, c[3], NUM, 'right')
    ws.cell(r, 8, f'=IF(OR(B{r}="",C{r}=""),"",COUNTIFS(C${C0}:C{r},"<>",B${C0}:B{r},"<>"))').font = F(8, color='A79F92')
    ws.row_dimensions[r].height = 19
B.dv(ws, f'C{C0}:C{C1}', ref='=Settings!$K$7:$K$11')
dvd = DataValidation(type='whole', operator='between', formula1='1', formula2='31', allow_blank=True)
ws.add_data_validation(dvd); dvd.add(f'D{C0}:D{C1}')
CATR, GRPR, DUER, TGTR, KEYR = (f'Settings!${c}${C0}:${c}${C1}' for c in 'BCDEH')
B.text(ws, C1 + 1, 2, f'=COUNTA(B{C0}:B{C1})&" categories in use · "&({NCAT}-COUNTA(B{C0}:B{C1}))&" spare rows ready · monthly targets add up to "&{M(f"SUM(E{C0}:E{C1})")}',
       9, True, DSAGE, w=5)
B.tip(ws, C1 + 3, 2, 'Questions about the file: joel@wayofwealthcoaching.com  ·  Way of Wealth Studio', 6, 1, 26)
for col in 'HIJKLMNOPQRS': ws.column_dimensions[col].hidden = True
B.protect(ws)


def payday(m, n):       # date of paycheck n in month m ("" if none)
    return f'IFERROR(INDEX({PDR},MATCH({m}*10+{n},{PKR},0)),"")'


def paypos(m, n):
    return f'IFERROR(MATCH({m}*10+{n},{PKR},0),0)'


def npay(m):
    return f'COUNTIF({PQR},{m})'


def bar_f(pct, color, n=12):
    p = f'MAX(0,MIN(1,{pct}))'
    return (f'IFERROR(SPARKLINE({p},{{"charttype","bar";"max",1;"color1","#{color}"}}),'
            f'REPT("█",ROUND({p}*{n},0))&REPT("░",{n}-ROUND({p}*{n},0)))')


def status(left, inc):  # words for a left-to-assign amount
    return (f'IF(AND(N({inc})=0,N({left})=0),"",IF(ABS({left})<0.005,"✓ "&{JOB},IF({left}>0,{M(left)}&" still to assign","Over-assigned by "&{M("-" + left)})))')


def picker(ws, r, default, note=True, c0=2):
    B.text(ws, r, c0, 'WHICH MONTH?', 8, True, MUTED, w=2, indent=1)
    B.inp(ws, r, c0 + 2, default, None, 'left', w=3, keep=True)
    B.dv(ws, f'{L(c0 + 2)}{r}', ref='=' + MONTHREF)
    if note:
        B.text(ws, r, c0 + 5, f'="Pick any month of "&{YR}&" from the list. Everything on this tab follows it."', 9, False, MUTED, w=8, indent=1)
    ws.row_dimensions[r].height = 26


DEF_M = 'December' if not BLANK else 'January'

# ================================================================== Transactions
ws = S['Transactions']
B.page(ws, 'Transactions', 'Step 3: log every spend and bill, in any order. Pick a category: the group, month and paycheck fill in for you.',
       {2: 14, 3: 28, 4: 22, 5: 13, 6: 15, 7: 19, 8: 9, 9: 20}, ncols=9, nrows=TX1 + 2)
B.text(ws, 7, 2, f'="Counted for "&{YR}&": "&COUNTIF(K{TX0}:K{TX1},">0")&" payments · "&{M(f"SUMIFS(E{TX0}:E{TX1},K{TX0}:K{TX1},\">0\")")}&" in all   ·   rows that need a look: "&COUNTIF(F{TX0}:F{TX1},"✕*")',
       9, True, DSAGE, w=8)
B.th(ws, 8, 2, 'DATE'); B.th(ws, 8, 3, 'WHAT'); B.th(ws, 8, 4, 'CATEGORY'); B.th(ws, 8, 5, '="AMOUNT ("&Settings!$C$9&")"', 1, 'right')
B.th(ws, 8, 6, 'GROUP (auto)'); B.th(ws, 8, 7, 'PAYCHECK (auto)'); B.th(ws, 8, 8, 'MONTH'); B.th(ws, 8, 9, 'NOTE')
for i in range(TXN):
    r = TX0 + i
    t = TX[i] if (i < len(TX) and not BLANK) else (None, None, None, None)
    B.inp(ws, r, 2, t[0], DATE); B.inp(ws, r, 3, t[1]); B.inp(ws, r, 4, t[2]); B.inp(ws, r, 5, t[3], NUM2, 'right'); B.inp(ws, r, 9, None)
    B.fx(ws, r, 6, f'=IF(D{r}="","",IFERROR(INDEX({GRPR},MATCH(D{r},{CATR},0)),"✕ pick a category"))', None, align='left')
    B.fx(ws, r, 7, f'=IF(K{r}=0,"",IF(L{r}=0,"before 1st payday","P"&MOD(INDEX({PKR},L{r}),10)&" · "&{DSTR(f"INDEX({PDR},L{r})")}))', None, align='left')
    B.fx(ws, r, 8, f'=IF(K{r}=0,IF(B{r}="","","– other year"),LEFT(INDEX({MONTHREF},K{r}),3))', None, align='left')
    ws.cell(r, 11, f'=IF(ISNUMBER(B{r}),IF(YEAR(B{r})={YR},MONTH(B{r}),0),0)')
    ws.cell(r, 12, f'=IF(K{r}=0,0,IFERROR(IF(INDEX({PQR},MATCH(B{r},{PDR},1))=0,0,MATCH(B{r},{PDR},1)),0))')
    for cc in (11, 12): ws.cell(r, cc).font = F(7, color='C9C2B6')
    ws.row_dimensions[r].height = 19
B.dv(ws, f'D{TX0}:D{TX1}', ref='=' + CATR)
ws.conditional_formatting.add(f'F{TX0}:F{TX1}', FormulaRule(formula=[f'LEFT(F{TX0},1)="✕"'], font=Font(name=FONT, color=CORAL, bold=True)))
for g in GROUPS:
    ws.conditional_formatting.add(f'F{TX0}:F{TX1}', FormulaRule(formula=[f'F{TX0}="{g}"'], font=Font(name=FONT, color=GTXT[g], bold=True)))
ws.column_dimensions['K'].hidden = True; ws.column_dimensions['L'].hidden = True
T_D, T_W, T_C, T_A, T_G, T_M, T_P = (f'{TRN}!${c}${TX0}:${c}${TX1}' for c in 'BCDEFKL')
B.protect(ws)

# ================================================================== Paycheck Plan
ws = S['Paycheck Plan']
BASE, BLK, CR = 26, 46, 12        # first month block row, rows per block, first category row offset
PLAN_END = BASE + 12 * BLK - 1
B.page(ws, 'Paycheck plan', 'Step 2: give every paycheck a job. Type amounts into the yellow columns until LEFT TO ASSIGN shows 0.',
       {2: 24, 3: 13, 4: 15, 5: 12, 6: 12, 7: 12, 8: 12, 9: 12, 10: 12, 11: 11, 12: 11, 13: 3}, ncols=12, nrows=PLAN_END + 4)
bstart = lambda m: BASE + (m - 1) * BLK
PLANJ = f'{PP}!$J$1:$J${PLAN_END}'
PLANP = f'{PP}!$E$1:$I${PLAN_END}'
P_CAT, P_GRP, P_TOT, P_MON = (f'{PP}!${c}$1:${c}${PLAN_END}' for c in 'BCJN')


def pref(col, off, mexpr):      # a cell in month block mexpr
    return f'INDEX({PP}!${col}$1:${col}${PLAN_END},{BASE}+({mexpr}-1)*{BLK}+{off})'


def prow(off, mexpr, n):        # paycheck n cell in a block row
    return f'INDEX({PLANP},{BASE}+({mexpr}-1)*{BLK}+{off},{n})'


# year at a glance
B.section(ws, 7, 2, 'Your year at a glance: every month should end at 0', 8)
for j, (h, al) in enumerate([('MONTH', 'left'), ('Paychecks', 'right'), ('To assign', 'right'), ('Assigned', 'right'), ('Left to assign', 'right'),
                             ('STATUS', 'left'), ('', 'left'), ('Block starts', 'right')]):
    if h: B.th(ws, 8, 2 + j, h, 2 if h == 'STATUS' else 1, al)
for i in range(12):
    r = 9 + i; b0 = bstart(i + 1)
    B.fx(ws, r, 2, MONTHS[i], None, True, align='left')
    B.fx(ws, r, 3, f'={npay(i + 1)}', '0')
    B.fx(ws, r, 4, f'=J{b0 + 6}', NUM); B.fx(ws, r, 5, f'=J{b0 + 7}', NUM); B.fx(ws, r, 6, f'=J{b0 + 8}', NUM, True)
    B.fx(ws, r, 7, '=' + status(f'F{r}', f'D{r}'), None, True, align='left', w=2, size=9)
    B.fx(ws, r, 9, f'="row {b0}"', None, align='right', color=MUTED, size=9)
ws.conditional_formatting.add('G9:G20', FormulaRule(formula=['LEFT(G9,1)="✓"'], font=Font(name=FONT, color=OKG, bold=True, size=9)))
ws.conditional_formatting.add('G9:G20', FormulaRule(formula=['LEFT(G9,4)="Over"'], font=Font(name=FONT, color=RED, bold=True, size=9)))
ws.conditional_formatting.add('G9:G20', FormulaRule(formula=['AND(G9<>"",LEFT(G9,1)<>"✓",LEFT(G9,4)<>"Over")'], font=Font(name=FONT, color=AMB, bold=True, size=9)))
B.fx(ws, 21, 2, 'Year', None, True, TINT, 'left')
for c in (3, 4, 5, 6): B.fx(ws, 21, c, f'=SUM({L(c)}9:{L(c)}20)', NUM if c > 3 else '0', True, TINT)
B.fx(ws, 21, 7, f'=COUNTIF(G9:G20,"✓*")&" of "&COUNTIF(G9:G20,"?*")&" months at 0"', None, True, TINT, 'left', 2, size=9)
B.fx(ws, 21, 9, '', None, False, TINT)
B.text(ws, 8, 11, 'How it works', 9, True, GOLD, w=2)
B.text(ws, 9, 11, '="Each month below has a column for every paycheck (dates fill in from Settings). Type the real take-home pay if it differs, '
       'then give every "&Settings!$C$9&" a job down the column. The card turns green at 0. Grey columns = no paycheck that month. '
       'Blue ↓ in LEFT = spent from a sinking fund you saved up earlier (not an overspend). '
       'Scroll down to the month you want (row numbers on the left)."', 8.5, False, MUTED, w=2, h=11, valign='top')
ws.row_dimensions[22].height = 10
B.tip(ws, 23, 2, f'="Zero-based: income minus everything you assign = 0. Not spending it all: savings, debt and sinking funds are jobs too. '
      f'Left a little over? Give it a job (emergency fund). Over-assigned? Take it from a want."', 11, 1, 32)

for m in range(1, 13):
    b0 = bstart(m)
    blank_ex = BLANK
    # o0 band
    B.box(ws, b0, 2, b0, 12, CHAR, CHAR)
    B.text(ws, b0, 2, f'=UPPER(Settings!$J${6 + m})&" "&{YR}', 11, True, WHITE, w=3, indent=1)
    B.text(ws, b0, 5, f'={npay(m)}&IF({npay(m)}=1," paycheck"," paychecks")&" this month   ·   "&{status(f"J{b0 + 8}", f"J{b0 + 6}")}', 9.5, True, 'E3C7A6', w=8, align='right', indent=1)
    ws.row_dimensions[b0].height = 26
    ws.row_dimensions[b0 + 1].height = 8
    # hero (B:C, o2..o9)
    hb = b0 + 2
    B.box(ws, hb, 2, hb + 7, 3, CHAR, CHAR)
    B.text(ws, hb, 2, f'="LEFT TO ASSIGN IN "&UPPER(Settings!$J${6 + m})', 8, True, 'F3E3C8', w=2, indent=1, valign='bottom')
    B.text(ws, hb + 1, 2, f'={M(f"J{b0 + 8}")}', 30, True, WHITE, w=2, h=3, indent=1)
    B.text(ws, hb + 4, 2, f'=IF(N(N{hb + 5})>0,"⚠ "&{M(f"N{hb + 5}")}&" assigned in a paycheck column this month no longer has. Move it to a real paycheck.",IF(N(J{b0 + 6})=0,"Add your pay in Settings to start.",IF(ABS(J{b0 + 8})<0.005,"✓ "&{JOB}&". Well done.",IF(J{b0 + 8}>0,{M(f"J{b0 + 8}")}&" still to assign. Give it a job.","Over-assigned by "&{M(f"-J{b0 + 8}")}&". Take it from a want."))))',
           10, True, WHITE, w=2, h=2, indent=1, valign='top')
    B.text(ws, hb + 6, 2, '="Income "&' + M(f'J{b0 + 6}') + '&" minus "&' + M(f'J{b0 + 7}') + '&" assigned"', 8, False, 'F0E6D8', w=2, h=2, indent=1, italic=True, valign='top')
    rng = f'B{hb}:C{hb + 7}'
    ws.conditional_formatting.add(rng, FormulaRule(formula=[f'AND(N($J${b0 + 6})>0,ABS($J${b0 + 8})<0.005)'], fill=PatternFill('solid', start_color=OKG, end_color=OKG), stopIfTrue=True))
    ws.conditional_formatting.add(rng, FormulaRule(formula=[f'$J${b0 + 8}>=0.005'], fill=PatternFill('solid', start_color=AMB, end_color=AMB), stopIfTrue=True))
    ws.conditional_formatting.add(rng, FormulaRule(formula=[f'$J${b0 + 8}<=-0.005'], fill=PatternFill('solid', start_color=RED, end_color=RED), stopIfTrue=True))
    # paycheck mini table (labels in D, P1..P5 in E:I, month in J)
    labels = ['', 'Payday', 'Take-home pay', 'Extra money in', 'To assign', 'Assigned', 'Left to assign', '']
    for o, lab in enumerate(labels):
        r = hb + o
        if lab: B.text(ws, r, 4, lab, 8.5, True, MUTED, align='right', indent=1)
        ws.row_dimensions[r].height = 21
    ws.row_dimensions[hb + 7].height = 30
    for n in range(1, 6):
        c = 4 + n; col = L(c)
        B.th(ws, hb, c, f'P{n}', 1, 'right')
        dcell = ws.cell(hb + 1, c, f'=IF({payday(m, n)}="","–",{payday(m, n)})'); dcell.number_format = 'd mmm'
        dcell.font = F(10, True, CHAR); dcell.alignment = Alignment(horizontal='right', vertical='center', indent=1); dcell.fill = fill(WHITE)
        pay_v = PAY_OF.get((m, n)) if not BLANK else None
        ex_v = EXTRA_OF.get((m, n)) if not BLANK else None
        if VSTAGE and VSTAGE['m'] == m and VSTAGE['j'] == n:
            pay_v = VSTAGE.get('pay'); ex_v = VSTAGE.get('extra')
        B.inp(ws, hb + 2, c, pay_v, NUM, 'right'); B.inp(ws, hb + 3, c, ex_v, NUM, 'right')
        B.fx(ws, hb + 4, c, f'=IF({col}{hb + 1}="–",0,IF(ISNUMBER({col}{hb + 2}),{col}{hb + 2},N({PAY}))+N({col}{hb + 3}))', NUM, True, WHITE)
        B.fx(ws, hb + 5, c, f'=SUM({col}{b0 + CR}:{col}{b0 + CR + NCAT - 1})', NUM, False, WHITE)
        B.fx(ws, hb + 6, c, f'={col}{hb + 4}-{col}{hb + 5}', NUM, True, WHITE, size=11)
        rm = f'{col}{hb + 5}'
        st = B.fx(ws, hb + 7, c, f'=IF(AND({col}{hb + 1}="–",{rm}>0),"⚠ Paycheck removed: "&{M(rm)}&" still assigned here",' + status(f'{col}{hb + 6}', f'{col}{hb + 4}') + ')', None, True, WHITE, 'center', size=7.5)
        st.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.conditional_formatting.add(f'{col}{hb + 2}', FormulaRule(formula=[f'AND(NOT(ISNUMBER({col}{hb + 2})),{col}{hb + 1}<>"–")'],
                                                                   font=Font(name=FONT, color='B9AE9C', italic=True)))
    ws.cell(hb + 5, 14, f'=SUMPRODUCT((E{hb + 1}:I{hb + 1}="–")*1,E{hb + 5}:I{hb + 5})').font = F(7, color='C9C2B6')
    ws.cell(hb + 6, 14, f'=SUMIF(B{b0 + CR}:B{b0 + CR + NCAT - 1},"⚠*",J{b0 + CR}:J{b0 + CR + NCAT - 1})').font = F(7, color='C9C2B6')
    # month column J
    B.th(ws, hb, 10, 'MONTH', 1, 'right')
    B.fx(ws, hb + 1, 10, f'={npay(m)}&" pay"', None, True, TINT)
    B.fx(ws, hb + 2, 10, '', None, False, TINT); B.fx(ws, hb + 3, 10, '', None, False, TINT)
    for o in (4, 5, 6):
        B.fx(ws, hb + o, 10, f'=SUM(E{hb + o}:I{hb + o})', NUM, True, TINT, size=11 if o == 6 else 10)
    st = B.fx(ws, hb + 7, 10, '=' + status(f'J{hb + 6}', f'J{hb + 4}'), None, True, TINT, 'center', size=7.5)
    st.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    # show the paycheck expected from Settings in the empty take-home cell (as a note in K)
    B.text(ws, hb + 2, 11, '="blank = "&' + M(PAY), 7.5, False, MUTED, w=2, italic=True, indent=1)
    B.text(ws, hb + 3, 11, 'side jobs, refunds', 7.5, False, MUTED, w=2, italic=True, indent=1)
    lrng = f'E{hb + 6}:J{hb + 7}'
    ws.conditional_formatting.add(lrng, FormulaRule(formula=[f'AND(N(E${hb + 4})>0,ABS(N(E${hb + 6}))<0.005)'], font=Font(name=FONT, color=OKG, bold=True), stopIfTrue=True))
    ws.conditional_formatting.add(lrng, FormulaRule(formula=[f'N(E${hb + 6})>=0.005'], font=Font(name=FONT, color=AMB, bold=True), stopIfTrue=True))
    ws.conditional_formatting.add(lrng, FormulaRule(formula=[f'N(E${hb + 6})<=-0.005'], font=Font(name=FONT, color=RED, bold=True), stopIfTrue=True))
    ws.row_dimensions[b0 + 10].height = 8
    # category table
    th = b0 + CR - 1
    B.th(ws, th, 2, 'CATEGORY'); B.th(ws, th, 3, 'GROUP'); B.th(ws, th, 4, 'TARGET / MONTH', 1, 'right')
    for n in range(1, 6):
        B.th(ws, th, 4 + n, f'=IF({L(4 + n)}{hb + 1}="–","P{n} · –","P{n} · "&{DSTR(f"{L(4 + n)}{hb + 1}")})', 1, 'right')
    B.th(ws, th, 10, 'ASSIGNED', 1, 'right'); B.th(ws, th, 11, 'SPENT', 1, 'right'); B.th(ws, th, 12, 'LEFT', 1, 'right')
    ws.row_dimensions[th].height = 22
    for i in range(NCAT):
        r = b0 + CR + i; cat = f'B{r}'
        B.fx(ws, r, 2, f'=IF(Settings!$B${C0 + i}="",IF(SUM(E{r}:I{r})>0,"⚠ Category cleared: amounts still here",""),Settings!$B${C0 + i})', None, align='left')
        B.fx(ws, r, 3, f'=IF(Settings!$B${C0 + i}="","",Settings!$C${C0 + i}&"")', None, align='left', size=9)
        B.fx(ws, r, 4, f'=IF(Settings!$B${C0 + i}="","",N(Settings!$E${C0 + i}))', NUM, color=MUTED)
        name = CATS[i][0] if i < len(CATS) else None
        for n in range(1, 6):
            v = None
            if name and not BLANK:
                v = PLAN[m][name][n - 1] or None
            if VSTAGE and VSTAGE['m'] == m and VSTAGE['j'] == n:
                v = VSTAGE['cats'].get(name) if name else None
            B.inp(ws, r, 4 + n, v, NUM, 'right')
        B.fx(ws, r, 10, f'=SUM(E{r}:I{r})', NUM, True)
        B.fx(ws, r, 11, f'=IF(Settings!$B${C0 + i}="","",SUMIFS({T_A},{T_C},{cat},{T_M},{m}))', NUMC)
        B.fx(ws, r, 12, f'=IF(Settings!$B${C0 + i}="","",{LEFTF(f"J{r}", f"K{r}")})', NUMC)
        ws.cell(r, 14, m).font = F(7, color='C9C2B6')
        ws.row_dimensions[r].height = 18
    r0, r1 = b0 + CR, b0 + CR + NCAT - 1
    for g in GROUPS:
        ws.conditional_formatting.add(f'C{r0}:C{r1}', FormulaRule(formula=[f'C{r0}="{g}"'], font=Font(name=FONT, color=GTXT[g], bold=True, size=9)))
    ws.conditional_formatting.add(f'L{r0}:L{r1}', FormulaRule(formula=[f'AND(ISNUMBER(L{r0}),L{r0}<-0.005,C{r0}<>"Sinking funds")'], font=Font(name=FONT, color=RED, bold=True)))
    ws.conditional_formatting.add(f'L{r0}:L{r1}', SINKRULE(f'AND(ISNUMBER(L{r0}),L{r0}<-0.005,C{r0}="Sinking funds")'))
    ws.conditional_formatting.add(f'E{r0}:I{r1}', FormulaRule(formula=[f'E${hb + 1}="–"'], fill=PatternFill('solid', start_color='ECE7DF', end_color='ECE7DF')))
    rt = r1 + 1
    B.fx(ws, rt, 2, 'Total', None, True, TINT, 'left')
    B.fx(ws, rt, 3, '', None, False, TINT)
    for c in range(4, 13): B.fx(ws, rt, c, f'=SUM({L(c)}{r0}:{L(c)}{r1})', NUMC if c in (11, 12) else NUM, True, TINT)
    ws.conditional_formatting.add(f'B{r0}:B{r1}', FormulaRule(formula=[f'LEFT(B{r0},1)="⚠"'], font=Font(name=FONT, color=RED, bold=True, size=9), fill=PatternFill('solid', start_color='FBE3DE', end_color='FBE3DE')))
    ws.row_dimensions[rt + 1].height = 14
for col in 'N': ws.column_dimensions[col].hidden = True
B.protect(ws)

# ================================================================== Year View
ws = S['Year View']
B.page(ws, 'Year view', '12 months in one place: income, what you assigned, what you spent, and every month at 0.',
       {2: 9, **{c: 9.6 for c in range(3, 14)}, 14: 22}, ncols=14, nrows=70)
Y0 = 9
B.section(ws, 7, 2, 'Month by month', 10)
hd = ['MONTH', 'Paychecks', 'To assign', 'Assigned', 'Left to assign', 'Spent', 'Bills', 'Everyday', 'Sinking funds', 'Savings', 'Debt', 'Saved + debt %', '="EVERY "&Settings!$C$9&" HAS A JOB?"']
for j, h in enumerate(hd):
    B.th(ws, Y0 - 1, 2 + j, h, 1, 'left' if j in (0, 12) else 'right')
sum_g = lambda g, m: f'SUMIFS({T_A},{T_G},"{g}",{T_M},{m})'
for i in range(12):
    r = Y0 + i; m = i + 1
    B.fx(ws, r, 2, MONTHS[i][:3], None, True, align='left')
    B.fx(ws, r, 3, f'={npay(m)}', '0')
    B.fx(ws, r, 4, f'={PP}!J{bstart(m) + 6}', NUM); B.fx(ws, r, 5, f'={PP}!J{bstart(m) + 7}', NUM); B.fx(ws, r, 6, f'=D{r}-E{r}', NUM, True)
    B.fx(ws, r, 7, f'=SUMIFS({T_A},{T_M},{m},{T_G},"<>")', NUM, True)
    for j, g in enumerate(GROUPS):
        B.fx(ws, r, 8 + j, f'={sum_g(g, m)}', NUM)
    B.fx(ws, r, 13, f'=IF(D{r}=0,"",(K{r}+L{r})/D{r})', '0%')
    B.fx(ws, r, 14, '=' + status(f'F{r}', f'D{r}'), None, True, align='left', size=9)
YT = Y0 + 12
B.fx(ws, YT, 2, 'Year', None, True, TINT, 'left')
for c in range(3, 13): B.fx(ws, YT, c, f'=SUM({L(c)}{Y0}:{L(c)}{YT - 1})', NUM if c > 3 else '0', True, TINT)
B.fx(ws, YT, 13, f'=IF(D{YT}=0,"",(K{YT}+L{YT})/D{YT})', '0%', True, TINT)
B.fx(ws, YT, 14, f'=COUNTIF(N{Y0}:N{YT - 1},"✓*")&" of "&COUNTIF(N{Y0}:N{YT - 1},"?*")&" months"', None, True, TINT, 'left', size=9)
ws.conditional_formatting.add(f'N{Y0}:N{YT - 1}', FormulaRule(formula=[f'LEFT(N{Y0},1)="✓"'], font=Font(name=FONT, color=OKG, bold=True, size=9)))
ws.conditional_formatting.add(f'N{Y0}:N{YT - 1}', FormulaRule(formula=[f'LEFT(N{Y0},4)="Over"'], font=Font(name=FONT, color=RED, bold=True, size=9)))
ws.conditional_formatting.add(f'N{Y0}:N{YT - 1}', FormulaRule(formula=[f'AND(N{Y0}<>"",LEFT(N{Y0},1)<>"✓",LEFT(N{Y0},4)<>"Over")'], font=Font(name=FONT, color=AMB, bold=True, size=9)))
B.text(ws, 7, 12, '="Amounts in "&Settings!$C$9', 8, True, MUTED, w=3, align='right')
cats = Reference(ws, min_col=2, min_row=Y0, max_row=Y0 + 11)
bar_chart(ws, f'B{YT + 3}', 'Spending by group, month by month', cats, Reference(ws, min_col=8, max_col=12, min_row=Y0 - 1, max_row=Y0 + 11),
          w=12.6, h=7.6, colors=[GCOL[g] for g in GROUPS], stacked=True)
line_chart(ws, f'I{YT + 3}', 'To assign, assigned and spent', cats,
           [Reference(ws, min_col=4, min_row=Y0 - 1, max_row=Y0 + 11), Reference(ws, min_col=5, min_row=Y0 - 1, max_row=Y0 + 11),
            Reference(ws, min_col=7, min_row=Y0 - 1, max_row=Y0 + 11)], w=14.5, h=7.6, colors=['C9B79C', GOLD, CHAR])
B.protect(ws)

# ================================================================== Sinking Funds
ws = S['Sinking Funds']
B.page(ws, 'Sinking funds', 'Money you set aside a little each paycheck for costs you know are coming. Link each fund to its category.',
       {2: 24, 3: 20, 4: 11, 5: 12, 6: 11, 7: 12, 8: 11, 9: 11, 10: 17, 11: 11, 12: 22}, ncols=12, nrows=50)
for j, (h, al) in enumerate([('FUND', 'left'), ('LINKED CATEGORY', 'left'), ('Target', 'right'), ('Target date', 'right'), ('Had at start', 'right'),
                             ('Assigned so far', 'right'), ('Spent from it', 'right'), ('Balance', 'right'), ('PROGRESS', 'left'), ('Per month', 'right'), ('STATUS', 'left')]):
    B.th(ws, 8, 2 + j, h, 1, al)
FUNDS = [('Christmas and gifts', 'Christmas and gifts', 720, dt.datetime(2028, 12, 1), 150),
         ('Car repairs and service', 'Car repairs', 1200, dt.datetime(2028, 6, 30), 350),
         ('Summer holiday', 'Holiday', 2000, dt.datetime(2028, 7, 15), 200),
         ('Dentist and glasses', 'Medical and dental', 500, dt.datetime(2028, 3, 31), 100),
         ('Home repairs', 'Home repairs', 800, dt.datetime(2028, 9, 30), 0)]
G0 = 9; GN = 10
for i in range(GN):
    r = G0 + i
    g = FUNDS[i] if i < len(FUNDS) else (None,) * 5
    B.inp(ws, r, 2, g[0], keep=False); B.inp(ws, r, 3, g[1]); B.inp(ws, r, 4, g[2], NUM, 'right')
    B.inp(ws, r, 5, g[3], 'mmm yyyy', 'right'); B.inp(ws, r, 6, g[4], NUM, 'right')
    B.fx(ws, r, 7, f'=IF(C{r}="","",SUMIFS({P_TOT},{P_CAT},C{r},{P_MON},"<="&{ASOF}))', NUM)
    B.fx(ws, r, 8, f'=IF(C{r}="","",SUMIFS({T_A},{T_C},C{r},{T_M},">0",{T_M},"<="&{ASOF}))', NUM)
    B.fx(ws, r, 9, f'=IF(AND(B{r}="",C{r}=""),"",N(F{r})+N(G{r})-N(H{r}))', NUM, True)
    B.fx(ws, r, 10, f'=IF(OR(B{r}="",N(D{r})=0),"",{bar_f(f"I{r}/D{r}", DSAGE, 12)})', None, align='left', color=DSAGE, size=8)
    B.fx(ws, r, 11, f'=IF(OR(B{r}="",N(D{r})=0,N(I{r})>=N(D{r}),N(E{r})=0),"",(D{r}-I{r})/MAX(1,(YEAR(E{r})-{YR})*12+MONTH(E{r})-{ASOF}))', NUM)
    B.fx(ws, r, 12, f'=IF(OR(B{r}="",N(D{r})=0),"",IF(N(I{r})>=N(D{r}),"✓ fully funded",TEXT(I{r}/D{r},"0%")&" · "&{M(f"D{r}-I{r}")}&" to go"))', None, align='left')
    ws.row_dimensions[r].height = 24
B.dv(ws, f'C{G0}:C{G0 + GN - 1}', ref='=' + CATR)
ws.conditional_formatting.add(f'L{G0}:L{G0 + GN - 1}', FormulaRule(formula=[f'LEFT(L{G0},1)="✓"'], font=Font(name=FONT, color=OKG, bold=True)))
ws.conditional_formatting.add(f'I{G0}:I{G0 + GN - 1}', FormulaRule(formula=[f'AND(ISNUMBER(I{G0}),I{G0}<0)'], font=Font(name=FONT, color=RED, bold=True)))
SFBAL = f'SUM({SF}!$I${G0}:$I${G0 + GN - 1})'
B.text(ws, 7, 2, f'="In your sinking funds now: "&{M(f"SUM(I{G0}:I{G0 + GN - 1})")}&" of "&{M(f"SUM(D{G0}:D{G0 + GN - 1})")}&" in targets   ·   up to the end of "&IF({ASOF}=0,"–",INDEX({MONTHREF},MAX(1,{ASOF})))&"   ·   fully funded: "&COUNTIF(L{G0}:L{G0 + GN - 1},"✓*")',
       9, True, DSAGE, w=11)
B.tip(ws, G0 + GN + 1, 2, 'Assigned so far = what you gave this category on the Paycheck Plan. Spent from it = payments logged in Transactions under the same category. '
      '"Per month" = what to set aside each month from now to hit the target by its date. Up to 10 funds.', 11, 1, 36)
gc = Reference(ws, min_col=2, min_row=G0, max_row=G0 + len(FUNDS) - 1)
bar_chart(ws, f'B{G0 + GN + 4}', 'Sinking funds: balance vs target', gc, Reference(ws, min_col=4, max_col=4, min_row=8, max_row=G0 + len(FUNDS) - 1),
          w=17, h=7, colors=[SAGE], horizontal=True)
gch = ws._charts[-1]
c2 = BarChart(); c2.add_data(Reference(ws, min_col=9, min_row=8, max_row=G0 + len(FUNDS) - 1), titles_from_data=True)
s2 = c2.series[0]; s2.graphicalProperties.solidFill = GOLD; s2.graphicalProperties.line.solidFill = GOLD
gch.series.append(s2); gch.series[0].tx = SeriesLabel(v='Target'); gch.series[1].tx = SeriesLabel(v='Balance')
B.protect(ws)

# ================================================================== Bill Calendar
ws = S['Bill Calendar']
B.page(ws, 'Bill calendar', 'Every bill on its due day, every payday, and which paycheck pays each bill. Pick a month.',
       {c: 11.2 for c in range(2, 16)}, ncols=15, nrows=90)
picker(ws, 7, DEF_M, note=False)
ws['Z7'] = '=IFERROR(MATCH(D7,' + MONTHREF + ',0),1)'
ws['Z8'] = f'=DATE({YR},Z7,1)-WEEKDAY(DATE({YR},Z7,1),IF({SR["week"]}="Sunday",1,2))+1'
ws['Z9'] = f'=DAY(EOMONTH(DATE({YR},Z7,1),0))'
ws['Z10'] = f'={npay("Z7")}'
ws['Z11'] = f'={payday("Z7", 1)}'
for c in ('Z7', 'Z8', 'Z9', 'Z10', 'Z11'): ws[c].font = F(7, color='C9C2B6')
CM, CSTART, CDIM, CNP, CP1 = "'Bill Calendar'!$Z$7", "'Bill Calendar'!$Z$8", "'Bill Calendar'!$Z$9", "'Bill Calendar'!$Z$10", "'Bill Calendar'!$Z$11"
# helper per Settings category row (hidden AA:AC): effective due day this month, day key, sort key
for i in range(NCAT):
    r = 7 + i; sr = C0 + i
    ws.cell(r, 27, f'=IF(OR(Settings!$B${sr}="",N(Settings!$D${sr})=0),"",MIN(Settings!$D${sr},$Z$9))')
    ws.cell(r, 28, f'=IF(AA{r}="","",AA{r}*100+COUNTIF(AA$7:AA{r},AA{r}))')
    ws.cell(r, 29, f'=IF(AA{r}="","",AA{r}*100+{i + 1})')
    for cc in (27, 28, 29): ws.cell(r, cc).font = F(7, color='C9C2B6')
BK_EFF, BK_KEY, BK_SORT = "'Bill Calendar'!$AA$7:$AA$38", "'Bill Calendar'!$AB$7:$AB$38", "'Bill Calendar'!$AC$7:$AC$38"
for col in ('Z', 'AA', 'AB', 'AC'): ws.column_dimensions[col].hidden = True
B.text(ws, 7, 7, f'=CNP_&" paydays · "&COUNT(AA7:AA38)&" bills due · "&{M(f"SUMPRODUCT((AA7:AA38<>\"\")*1,Settings!$E${C0}:$E${C1})")}&" of bills"'.replace('CNP_', 'Z10'),
       10, True, CHAR, w=5, indent=1)
B.text(ws, 7, 12, '★ payday   ·   P1, P2 = which paycheck pays it', 9, True, MUTED, w=4, align='right')
for j in range(7):
    c = 2 + 2 * j
    B.text(ws, 9, c, f'=CHOOSE(WEEKDAY({CSTART}+{j}),"SUNDAY","MONDAY","TUESDAY","WEDNESDAY","THURSDAY","FRIDAY","SATURDAY")', 8, True, MUTED, w=2, align='center')
    ws.cell(9, c).fill = fill(WHITE); ws.cell(9, c + 1).fill = fill(WHITE)
ws.row_dimensions[9].height = 22
ITEMS = 3


def paid_from_n(catrow_expr, mexpr):
    """first paycheck number (1-5) with an amount for the category in plan row; 0 if none"""
    rr = f'{BASE}+({mexpr}-1)*{BLK}+{CR}-1+{catrow_expr}'
    v = lambda n: f'N(INDEX({PLANP},{rr},{n}))'
    return f'IF({v(1)}>0,1,IF({v(2)}>0,2,IF({v(3)}>0,3,IF({v(4)}>0,4,IF({v(5)}>0,5,0)))))'


for wk in range(6):
    r0 = 10 + wk * (ITEMS + 3)
    for j in range(7):
        c = 2 + 2 * j
        dref = f'{L(c)}{r0}'
        B.box(ws, r0, c, r0 + ITEMS + 2, c + 1, WHITE, 'DDD3C2')
        cell = ws.cell(r0, c, f'={CSTART}+{wk * 7 + j}'); cell.number_format = 'd'; cell.font = F(10, True, CHAR)
        cell.alignment = Alignment(horizontal='left', vertical='center', indent=1)
        pm = f'MATCH({dref},{PDR},0)'
        t = ws.cell(r0, c + 1, f'=IF(MONTH({dref})<>{CM},"",IFERROR(IF(INDEX({PQR},{pm})=0,"","★ P"&MOD(INDEX({PKR},{pm}),10)),""))')
        t.font = F(8.5, True, '9A7550'); t.alignment = Alignment(horizontal='right', vertical='center', indent=1)
        for n in range(1, ITEMS + 1):
            mt = f'MATCH(DAY({dref})*100+{n},{BK_KEY},0)'
            catx = f'INDEX(Settings!$B${C0}:$B${C1},{mt})'
            pf_ = paid_from_n(mt, CM)
            f = (f'=IF(MONTH({dref})<>{CM},"",IFERROR(IF(LEN({catx})>19,LEFT({catx},17)&"…",{catx})&" "&FIXED(INDEX(Settings!$E${C0}:$E${C1},{mt}),0)'
                 f'&IF({pf_}=0," · ✕",IF(AND({dref}<{CP1},{pf_}={CNP})," · last month"," · P"&{pf_})),""))')
            x = ws.cell(r0 + n, c, f); x.font = F(7.5, color=CHAR); x.alignment = Alignment(horizontal='left', vertical='center', indent=1, shrink_to_fit=True)
            ws.merge_cells(start_row=r0 + n, start_column=c, end_row=r0 + n, end_column=c + 1)
            ws.row_dimensions[r0 + n].height = 15
        cnt = f'COUNTIF({BK_EFF},DAY({dref}))'
        spent = f'SUMIFS({T_A},{T_D},{dref},{T_M},">0",{T_G},"<>Bills")'
        nsp = f'COUNTIFS({T_D},{dref},{T_M},">0",{T_G},"<>Bills",{T_G},"<>")'
        x = ws.cell(r0 + ITEMS + 1, c, f'=IF(MONTH({dref})<>{CM},"",IF({cnt}>{ITEMS},"+"&({cnt}-{ITEMS})&" more bills",""))')
        x.font = F(7, True, CORAL); x.alignment = Alignment(horizontal='left', vertical='center', indent=1)
        ws.merge_cells(start_row=r0 + ITEMS + 1, start_column=c, end_row=r0 + ITEMS + 1, end_column=c + 1)
        x = ws.cell(r0 + ITEMS + 2, c, f'=IF(MONTH({dref})<>{CM},"",IF({nsp}=0,"",{nsp}&IF({nsp}=1," spend · "," spends · ")&FIXED({spent},0)))')
        x.font = F(7, False, MUTED, True); x.alignment = Alignment(horizontal='left', vertical='center', indent=1, shrink_to_fit=True)
        ws.merge_cells(start_row=r0 + ITEMS + 2, start_column=c, end_row=r0 + ITEMS + 2, end_column=c + 1)
        ws.row_dimensions[r0].height = 20; ws.row_dimensions[r0 + ITEMS + 1].height = 11; ws.row_dimensions[r0 + ITEMS + 2].height = 13
        ws.conditional_formatting.add(dref, FormulaRule(formula=[f'MONTH({dref})<>{CM}'], font=Font(name=FONT, color='D3CBBE')))
        ws.conditional_formatting.add(f'{dref}:{L(c + 1)}{r0}', FormulaRule(formula=[f'${L(c + 1)}${r0}<>""'], fill=PatternFill('solid', start_color='F4E6CF', end_color='F4E6CF')))
        rng = f'{L(c)}{r0 + 1}:{L(c)}{r0 + ITEMS}'
        ws.conditional_formatting.add(rng, FormulaRule(formula=[f'RIGHT({L(c)}{r0 + 1},1)="✕"'], font=Font(name=FONT, color=CORAL, bold=True, size=7.5)))
CALEND = 10 + 6 * (ITEMS + 3)
# bill list
LB = CALEND + 2
B.section(ws, LB, 2, '="Bills in "&D7&", in due-date order, and the paycheck that pays each one"', 14)
cols = [(2, 1, 'DUE', 'left'), (3, 3, 'BILL', 'left'), (6, 2, 'GROUP', 'left'), (8, 1, 'Target', 'right'), (9, 1, 'Assigned', 'right'),
        (10, 2, 'PAID FROM', 'left'), (12, 4, 'CHECK', 'left')]
for c, w_, h, al in cols: B.th(ws, LB + 1, c, h, w_, al)
NB = 14
for n in range(1, NB + 1):
    r = LB + 1 + n
    sk = f'SMALL({BK_SORT},{n})'
    idx = f'MOD({sk},100)'
    has = f'COUNT({BK_SORT})>={n}'
    catn = idx
    pfn = paid_from_n(catn, '$Z$7')
    B.fx(ws, r, 2, f'=IF({has},{DSTR(f"DATE({YR},$Z$7,INT({sk}/100))")},"")', None, True, align='left')
    B.fx(ws, r, 3, f'=IF({has},INDEX(Settings!$B${C0}:$B${C1},{idx}),"")', None, align='left', w=3)
    B.fx(ws, r, 6, f'=IF({has},INDEX(Settings!$C${C0}:$C${C1},{idx}),"")', None, align='left', w=2, size=9)
    B.fx(ws, r, 8, f'=IF({has},N(INDEX(Settings!$E${C0}:$E${C1},{idx})),"")', NUM)
    B.fx(ws, r, 9, f'=IF({has},N(INDEX({PLANJ},{BASE}+($Z$7-1)*{BLK}+{CR}-1+{catn})),"")', NUM, True)
    ws.cell(r, 17, f'=IF({has},{pfn},"")').font = F(7, color='C9C2B6')                  # Q: paycheck number
    ws.cell(r, 18, f'=IF(OR(Q{r}="",Q{r}=0),"",{payday("$Z$7", f"Q{r}")})').font = F(7, color='C9C2B6')   # R: its payday
    ws.cell(r, 19, f'=IF({has},DATE({YR},$Z$7,INT({sk}/100)),"")').font = F(7, color='C9C2B6')          # S: due date
    B.fx(ws, r, 10, f'=IF(Q{r}="","",IF(Q{r}=0,"–",IF(AND(S{r}<$Z$11,Q{r}=$Z$10),"Last month: final pay","P"&Q{r}&IF(R{r}="",""," · "&{DSTR(f"R{r}")}))))', None, align='left', w=2)
    B.fx(ws, r, 12, f'=IF(Q{r}="","",IF(Q{r}=0,"✕ not in this month\'s plan yet",IF(R{r}="","⚠ no P"&Q{r}&" this month",IF(R{r}<=S{r},"✓ paid on time",'
                    f'IF(AND(S{r}<$Z$11,Q{r}=$Z$10),"✓ "&IF(R{r}="","","P"&Q{r}&" ("&{DSTR(f"R{r}")}&") ")&"sets it aside for next month","⚠ this paycheck lands after the due date")))))', None, True, align='left', w=4, size=9)
    ws.row_dimensions[r].height = 20
for col in 'QRS': ws.column_dimensions[col].hidden = True
rr = f'L{LB + 2}:L{LB + 1 + NB}'
ws.conditional_formatting.add(rr, FormulaRule(formula=[f'LEFT(L{LB + 2},1)="✓"'], font=Font(name=FONT, color=OKG, bold=True, size=9)))
ws.conditional_formatting.add(rr, FormulaRule(formula=[f'LEFT(L{LB + 2},1)="✕"'], font=Font(name=FONT, color=RED, bold=True, size=9)))
ws.conditional_formatting.add(rr, FormulaRule(formula=[f'LEFT(L{LB + 2},1)="⚠"'], font=Font(name=FONT, color=AMB, bold=True, size=9)))
B.tip(ws, LB + NB + 3, 2, 'A bill due before the month\'s first payday (like rent on the 1st) is best set aside from the month\'s last paycheck: the check shows it. '
      'Bills come from Settings (any row with a due day). Each day also shows the spends you logged that day.', 14, 1, 34)
BCEND = LB + NB + 4
B.protect(ws)

# ================================================================== Dashboard
ws = S['Dashboard']
B.page(ws, 'Dashboard', '', {c: 8.6 for c in range(2, 19)}, ncols=18, nrows=110)
ws['B2'] = f'=IF({SR["name"]}="","Your",{SR["name"]}&"\'s")&" zero-based budget · "&{YR}'
ws['B2'].font = F(20, True)
ws['B3'] = f'="Paid: "&LOWER({FREQ})&"   ·   amounts in "&{CUR}&"   ·   the goal: every paycheck ends at 0"'
ws['B3'].font = F(10, color=MUTED)
picker(ws, 7, DEF_M)
ws['U7'] = '=IFERROR(MATCH(D7,' + MONTHREF + ',0),1)'
DM = 'Dashboard!$U$7'
ws['U8'] = '=' + pref('J', 6, DM)          # to assign
ws['U9'] = '=' + pref('J', 7, DM)          # assigned
ws['U10'] = '=U8-U9'                       # left
ws['U11'] = f'=SUMIFS({T_A},{T_M},{DM},{T_G},"<>")'   # spent
ws['U12'] = f'={npay(DM)}'
ws['U13'] = f'=SUMIFS({T_A},{T_G},"Debt",{T_M},">0",{T_M},"<="&{DM})'
ws['U14'] = f'=SUMIFS({P_TOT},{P_GRP},"Savings",{P_MON},{DM})'
ws['U15'] = '=' + pref('N', 7, DM)      # amounts in a removed paycheck column
ws['U16'] = '=' + pref('N', 8, DM)      # amounts on a cleared category row
for r in range(7, 17): ws.cell(r, 21).font = F(7, color='C9C2B6')
INC, ASG, LEFT, SPT, NP, DEBT, SAVA = (f'Dashboard!$U${r}' for r in range(8, 15))
ws.row_dimensions[8].height = 10
for r, h in [(9, 22), (10, 30), (11, 18), (12, 8), (13, 22), (14, 30), (15, 18)]: ws.row_dimensions[r].height = h
B.hero(ws, 9, 2, 7, 7, '="LEFT TO ASSIGN IN "&UPPER(D7)', f'={M(LEFT)}',
       f'=IF({INC}=0,"Add your pay in Settings to see your month.",IF(ABS({LEFT})<0.005,"✓ "&{JOB}&". Every paycheck in "&D7&" ends at 0.",'
       f'IF({LEFT}>0,{M(LEFT)}&" still to assign. Open the Paycheck Plan and give it a job.","Over-assigned by "&{M("-" + LEFT)}&". Take it from a want on the Paycheck Plan.")))',
       '="Income "&' + M(INC) + '&" minus "&' + M(ASG) + '&" assigned"')
hr = 'B9:H15'
ws.conditional_formatting.add(hr, FormulaRule(formula=['AND(N($U$8)>0,ABS($U$10)<0.005)'], fill=PatternFill('solid', start_color=OKG, end_color=OKG), stopIfTrue=True))
ws.conditional_formatting.add(hr, FormulaRule(formula=['$U$10>=0.005'], fill=PatternFill('solid', start_color=AMB, end_color=AMB), stopIfTrue=True))
ws.conditional_formatting.add(hr, FormulaRule(formula=['$U$10<=-0.005'], fill=PatternFill('solid', start_color=RED, end_color=RED), stopIfTrue=True))
B.kpi(ws, 9, 10, 'INCOME THIS MONTH', f'={M(INC)}', f'={NP}&IF({NP}=1," paycheck"," paychecks")&" + extra money in"', accent='6E8BA3', w=4)
B.kpi(ws, 9, 14, 'ASSIGNED', f'={M(ASG)}', f'=IF({INC}=0,"–",IF(ABS({LEFT})<0.005,"100% of income has a job",TEXT({ASG}/{INC},"0.0%")&" of income has a job"))', accent=GOLD, w=4)
B.kpi(ws, 13, 10, 'SPENT', f'={M(SPT)}', f'=IF({ASG}=0,"–",IF({SPT}<={ASG},{M(ASG + "-" + SPT)}&" of what you assigned still unspent",{M(SPT + "-" + ASG)}&" more than you assigned"))', accent=CHAR, w=4)
B.kpi(ws, 13, 14, 'PAYDAYS', f'={payday(DM, 1)}', f'=IF({NP}<2,"",IF({NP}=2,"and ","then ")&{DSTR(payday(DM, 2))})&IF({NP}>=3," and "&{DSTR(payday(DM, 3))},"")&IF({NP}>=4," +"&({NP}-3),"")', accent=DSAGE, w=4)
ws['N14'].number_format = 'd mmmm'
ws.row_dimensions[16].height = 10
for r, h in [(17, 22), (18, 30), (19, 18)]: ws.row_dimensions[r].height = h
B.kpi(ws, 17, 2, 'SINKING FUNDS', f'={M(SFBAL)}', f'="set aside in "&COUNTIF({SF}!$B${G0}:$B${G0 + GN - 1},"?*")&" funds"', accent='6E8BA3', w=4)
B.kpi(ws, 17, 6, 'SAVINGS RATE', f'=IF({INC}=0,"–",TEXT({SAVA}/{INC},"0%"))', f'={M(SAVA)}&" assigned to savings"', accent=DSAGE, w=4)
B.kpi(ws, 17, 10, 'DEBT PAID THIS YEAR', f'={M(DEBT)}', f'="Jan to "&LEFT(D7,3)&", from Transactions"', accent=CORAL, w=4)
B.kpi(ws, 17, 14, 'MONTHS AT ZERO', f'=COUNTIF({PP}!$G$9:$G$20,"✓*")&" of "&COUNTIF({PP}!$G$9:$G$20,"?*")', '="months where every paycheck had a job"', accent=OKG, w=4)
# group table
B.section(ws, 21, 2, '="Where every "&Settings!$C$9&" went in "&D7', 9)
for c, w_, h, al in [(2, 2, 'GROUP', 'left'), (4, 1, 'Assigned', 'right'), (5, 1, 'Spent', 'right'), (6, 1, 'Left', 'right'), (7, 3, 'Spent of assigned', 'left'),
                     (10, 1, 'Share', 'right')]:
    B.th(ws, 22, c, h, w_, al)
for i, g in enumerate(GROUPS):
    r = 23 + i
    B.fx(ws, r, 2, g, None, True, align='left', w=2, color=GTXT[g])
    B.fx(ws, r, 4, f'=SUMIFS({P_TOT},{P_GRP},"{g}",{P_MON},{DM})', NUM, True)
    B.fx(ws, r, 5, f'=ROUND(SUMIFS({T_A},{T_G},"{g}",{T_M},{DM}),0)', NUM)   # whole units here, so assigned - spent = left as shown
    B.fx(ws, r, 6, f'=D{r}-E{r}', NUM if g != 'Sinking funds' else SINKFMT0, color=INK if g != 'Sinking funds' else SINKC, bold=g == 'Sinking funds')
    B.fx(ws, r, 7, f'=IF(D{r}=0,"",{bar_f(f"E{r}/D{r}", GCOL[g], 14)})', None, align='left', w=3, color=GCOL[g], size=8)
    B.fx(ws, r, 10, f'=IF({ASG}=0,"",D{r}/{ASG})', '0%')
    ws.row_dimensions[r].height = 21
    ws.conditional_formatting.add(f'F{r}', FormulaRule(formula=[f'AND(F{r}<-0.005,"{g}"<>"Sinking funds")'], font=Font(name=FONT, color=RED, bold=True)))
B.fx(ws, 28, 2, 'Total', None, True, TINT, 'left', 2)
for c in (4, 5, 6): B.fx(ws, 28, c, f'=SUM({L(c)}23:{L(c)}27)', NUM, True, TINT)
B.fx(ws, 28, 7, '', None, False, TINT, w=3); B.fx(ws, 28, 10, f'=SUM(J23:J27)', '0%', True, TINT)
B.text(ws, 29, 2, '↓ in blue = spent from a sinking fund\'s savings (money set aside earlier), not an overspend. Red = over what you assigned.', 7.5, False, MUTED, w=15, italic=True)
ws.row_dimensions[29].height = 14
# top categories (right of the group table) - helper V
B.section(ws, 21, 12, '="Top spending in "&D7', 6)
B.th(ws, 22, 12, 'CATEGORY', 3); B.th(ws, 22, 15, 'Assigned', 1, 'right'); B.th(ws, 22, 16, 'Spent', 1, 'right'); B.th(ws, 22, 17, 'Left', 1, 'right')
for i in range(NCAT):
    r = 7 + i; sr = C0 + i
    ws.cell(r, 22, f'=IF(OR(Settings!$B${sr}="",Settings!$C${sr}="Savings",Settings!$C${sr}="Debt"),0,SUMIFS({T_A},{T_C},Settings!$B${sr},{T_M},{DM}))+IF(Settings!$B${sr}="",0,{NCAT - i}/1000000)').font = F(7, color='C9C2B6')
TOPR = f'Dashboard!$V$7:$V${6 + NCAT}'
for n in range(6):
    r = 23 + n
    mt = f'MATCH(LARGE({TOPR},{n + 1}),{TOPR},0)'
    B.fx(ws, r, 12, f'=IF(LARGE({TOPR},{n + 1})<0.5,"",INDEX({CATR},{mt}))', None, align='left', w=3)
    B.fx(ws, r, 15, f'=IF(L{r}="","",SUMIFS({P_TOT},{P_CAT},L{r},{P_MON},{DM}))', NUM)
    B.fx(ws, r, 16, f'=IF(L{r}="","",ROUND(LARGE({TOPR},{n + 1}),0))', NUM, True)
    B.fx(ws, r, 17, f'=IF(L{r}="","",O{r}-P{r})', NUM)
    ws.conditional_formatting.add(f'Q{r}', FormulaRule(formula=[f'AND(ISNUMBER(Q{r}),Q{r}<-0.005,INDEX({GRPR},MATCH(L{r},{CATR},0))<>"Sinking funds")'], font=Font(name=FONT, color=RED, bold=True)))
    ws.conditional_formatting.add(f'Q{r}', SINKRULE(f'AND(ISNUMBER(Q{r}),Q{r}<-0.005,INDEX({GRPR},MATCH(L{r},{CATR},0))="Sinking funds")', SINKFMT0))
# next step
B.bar(ws, 30, 2, 16, 'NEXT STEP',
      f'=IF(N(Dashboard!$U$16)>0,"⚠ A cleared category still holds "&{M("Dashboard!$U$16")}&" in "&D7&" (counted in Assigned, not in the table above). See the Paycheck Plan.",IF(N(Dashboard!$U$15)>0,"⚠ "&{M("Dashboard!$U$15")}&" is assigned in a paycheck column "&D7&" no longer has (pay frequency changed). See the Paycheck Plan.",IF({INC}=0,"Fill in Settings (pay, payday, frequency), then give your first paycheck a job on the Paycheck Plan.",'
      f'IF({LEFT}>=0.005,"Give the last "&{M(LEFT)}&" a job on the Paycheck Plan: your emergency fund or a sinking fund are good homes.",'
      f'IF({LEFT}<=-0.005,"You assigned "&{M("-" + LEFT)}&" more than you have. Trim a want on the Paycheck Plan until it shows 0.",'
      f'IF(MIN(F23:F24)<-0.005,"Bills or everyday spending went past what you assigned. Move money from a want next paycheck, or raise the target in Settings.",'
      f'"Every "&Settings!$C$9&" has a job and spending is on plan. Check the Bill Calendar before your next payday."))))))')
# paycheck table
B.section(ws, 32, 2, '="Paychecks in "&D7', 9)
for c, w_, h, al in [(2, 1, 'PAY', 'left'), (3, 2, 'Payday', 'left'), (5, 1, 'To assign', 'right'), (6, 1, 'Assigned', 'right'), (7, 1, 'Spent', 'right'),
                     (8, 1, 'Left', 'right'), (9, 3, 'STATUS', 'left')]:
    B.th(ws, 33, c, h, w_, al)
for n in range(1, 6):
    r = 33 + n
    B.fx(ws, r, 2, f'P{n}', None, True, align='left')
    B.fx(ws, r, 3, f'=IF({payday(DM, n)}="","–",{DSTR(payday(DM, n))})', None, align='left', w=2)
    B.fx(ws, r, 5, '=' + prow(6, DM, n), NUM)
    B.fx(ws, r, 6, '=' + prow(7, DM, n), NUM)
    B.fx(ws, r, 7, f'=IF({paypos(DM, n)}=0,0,SUMIFS({T_A},{T_P},{paypos(DM, n)}))', NUM)
    B.fx(ws, r, 8, '=E{0}-F{0}'.format(r), NUM, True)
    B.fx(ws, r, 9, '=' + status(f'H{r}', f'E{r}'), None, True, align='left', w=3, size=9)
    ws.row_dimensions[r].height = 21
ws.conditional_formatting.add('I34:I38', FormulaRule(formula=['LEFT(I34,1)="✓"'], font=Font(name=FONT, color=OKG, bold=True, size=9)))
ws.conditional_formatting.add('I34:I38', FormulaRule(formula=['LEFT(I34,4)="Over"'], font=Font(name=FONT, color=RED, bold=True, size=9)))
ws.conditional_formatting.add('I34:I38', FormulaRule(formula=['AND(I34<>"",LEFT(I34,1)<>"✓",LEFT(I34,4)<>"Over")'], font=Font(name=FONT, color=AMB, bold=True, size=9)))
# upcoming bills this month (right of paycheck table)
B.section(ws, 32, 12, '="Bills in "&D7', 6)
B.th(ws, 33, 12, 'DUE', 1); B.th(ws, 33, 13, 'BILL', 3); B.th(ws, 33, 16, 'PAID FROM', 2)
for n in range(5):
    r = 34 + n
    src = f"{BC}!$B${LB + 2 + n}"
    B.fx(ws, r, 12, f'=IF({BC}!$D$7<>D7,"",{BC}!B{LB + 2 + n})', None, True, align='left', size=9)
    B.fx(ws, r, 13, f'=IF({BC}!$D$7<>D7,IF({n}=0,"Pick "&D7&" on the Bill Calendar",""),{BC}!C{LB + 2 + n})', None, align='left', w=3, size=9)
    B.fx(ws, r, 16, f'=IF({BC}!$D$7<>D7,"",{BC}!J{LB + 2 + n})', None, align='left', w=2, size=9)
# charts
CH0 = 41
bar_chart(ws, f'B{CH0}', 'Assigned vs spent by group', Reference(ws, min_col=2, min_row=23, max_row=27),
          Reference(ws, min_col=4, max_col=5, min_row=22, max_row=27), w=12.5, h=7.4, colors=[SAGE, CHAR])
bar_chart(ws, f'K{CH0}', 'Income vs assigned vs spent by paycheck', Reference(ws, min_col=2, min_row=34, max_row=38),
          Reference(ws, min_col=5, max_col=7, min_row=33, max_row=38), w=12.0, h=7.4, colors=['C9B79C', GOLD, CHAR])
MT0 = 60
B.section(ws, MT0 - 2, 2, 'Month by month', 8)
for j, h in enumerate(['MONTH', 'To assign', 'Assigned', 'Spent', 'Bills', 'Everyday', 'Sinking funds', 'Savings', 'Debt']):
    B.th(ws, MT0 - 1, 2 + j, h, 1, 'left' if j == 0 else 'right')
for i in range(12):
    r = MT0 + i
    B.fx(ws, r, 2, MONTHS[i][:3], None, True, align='left')
    for j, col in enumerate('DEGHIJKL'):
        B.fx(ws, r, 3 + j, f'={YV}!{col}{Y0 + i}', NUM)
mc_ = Reference(ws, min_col=2, min_row=MT0, max_row=MT0 + 11)
bar_chart(ws, f'L{MT0 - 2}', 'Month-by-month spending', mc_, Reference(ws, min_col=6, max_col=10, min_row=MT0 - 1, max_row=MT0 + 11),
          w=11.5, h=7.4, colors=[GCOL[g] for g in GROUPS], stacked=True)
SFC = MT0 + 16
B.section(ws, SFC - 2, 2, 'Sinking fund progress', 8)
B.th(ws, SFC - 1, 2, 'FUND', 3); B.th(ws, SFC - 1, 5, 'Target', 1, 'right'); B.th(ws, SFC - 1, 6, 'Balance', 1, 'right'); B.th(ws, SFC - 1, 7, 'PROGRESS', 3)
for n in range(5):
    r = SFC + n; s = G0 + n
    B.fx(ws, r, 2, f'=IF({SF}!B{s}="","",{SF}!B{s})', None, align='left', w=3)
    B.fx(ws, r, 5, f'=IF(B{r}="","",N({SF}!D{s}))', NUM)
    B.fx(ws, r, 6, f'=IF(B{r}="","",N({SF}!I{s}))', NUM, True)
    B.fx(ws, r, 7, f'=IF(OR(B{r}="",N(E{r})=0),"",{bar_f(f"F{r}/E{r}", "6E8BA3", 14)})', None, align='left', w=3, color='6E8BA3', size=8)
bar_chart(ws, f'L{SFC - 2}', 'Sinking fund progress', Reference(ws, min_col=2, min_row=SFC, max_row=SFC + 4),
          Reference(ws, min_col=5, max_col=6, min_row=SFC - 1, max_row=SFC + 4), w=11.5, h=7.4, colors=[SAGE, '6E8BA3'], horizontal=True)
B.text(ws, SFC + 17, 2, 'Way of Wealth Studio · joel@wayofwealthcoaching.com · use the tabs along the bottom to move around', 8.5, False, MUTED, w=16)
for col in 'TUVW': ws.column_dimensions[col].hidden = True
B.protect(ws)

# ================================================================== Monthly Money Check-in
ws = S['Monthly Money Check-in']
B.page(ws, 'Monthly Money Check-in', 'Once a month, 15 minutes: see your month in plain words, then answer 5 questions. No AI needed.',
       {c: 9 for c in range(2, 17)}, ncols=16, nrows=60)
picker(ws, 7, DEF_M, note=False)
B.text(ws, 7, 7, '="Showing "&D7&" "&' + YR + '&". Pick another month to look back."', 9, False, MUTED, w=10, indent=1)
H = {}
helpers = [('m', '=IFERROR(MATCH(D7,' + MONTHREF + ',0),1)'),
           ('inc', '=' + pref('J', 6, '$R$8')), ('asg', '=' + pref('J', 7, '$R$8')), ('left', '=R9-R10'),
           ('spent', f'=SUMIFS({T_A},{T_M},$R$8,{T_G},"<>")'),
           ('bills', f'=SUMIFS({T_A},{T_G},"Bills",{T_M},$R$8)'), ('every', f'=SUMIFS({T_A},{T_G},"Everyday",{T_M},$R$8)'),
           ('sink', f'=SUMIFS({T_A},{T_G},"Sinking funds",{T_M},$R$8)'),
           ('maxover', '=IF(MAX($T$8:$T$39)>0.5,MAX($T$8:$T$39),0)'),
           ('overcat', f'=IF(R16=0,"",INDEX({CATR},MATCH(MAX($T$8:$T$39),$T$8:$T$39,0)))'),
           ('nover', '=COUNTIF($T$8:$T$39,">0.5")'),
           ('np', f'={npay("$R$8")}'),
           ('sfbal', '=' + SFBAL),
           ('sav', f'=SUMIFS({P_TOT},{P_GRP},"Savings",{P_MON},$R$8)'),
           ('debt', f'=SUMIFS({T_A},{T_G},"Debt",{T_M},">0",{T_M},"<="&$R$8)')]
for i, (k, f) in enumerate(helpers):
    r = 8 + i; H[k] = f'$R${r}'
    ws.cell(r, 17, k).font = F(7, color='C9C2B6'); ws.cell(r, 18, f).font = F(7, color='C9C2B6')
for i in range(NCAT):
    sr = C0 + i
    ws.cell(8 + i, 20, f'=IF(OR(Settings!$C${sr}="Bills",Settings!$C${sr}="Everyday"),SUMIFS({T_A},{T_C},Settings!$B${sr},{T_M},$R$8)'
                       f'-SUMIFS({P_TOT},{P_CAT},Settings!$B${sr},{P_MON},$R$8),-1E+99)-{i}/1000000').font = F(7, color='C9C2B6')
for col in 'QRST': ws.column_dimensions[col].hidden = True
ws.row_dimensions[8].height = 10
B.section(ws, 9, 2, 'Your month in plain words', 8)
B.text(ws, 9, 11, 'One cell, ready to copy: click it, copy, paste.', 8.5, False, MUTED, w=6, align='right', italic=True)
summ = (f'=IF({H["inc"]}+{H["spent"]}=0,"Give a paycheck a job and log some spending for this month, and it appears here in plain words.",'
        f'"In "&D7&" you had "&{M(H["inc"])}&" to give a job across "&{H["np"]}&IF({H["np"]}=1," paycheck"," paychecks")&", and "'
        f'&IF(ABS({H["left"]})<0.005,"every "&Settings!$C$9&" got one. ",IF({H["left"]}>0,{M(H["left"])}&" is still waiting for a job. ","you assigned "&{M("-" + H["left"])}&" more than you had. "))'
        f'&"You spent "&{M(H["spent"])}&" of the "&{M(H["asg"])}&" you assigned: "&{M(H["bills"])}&" on bills, "&{M(H["every"])}&" on everyday spending and "&{M(H["sink"])}&" from sinking funds. "'
        f'&IF({H["maxover"]}>0,"Your biggest overspend was "&LOWER({H["overcat"]})&", "&{M(H["maxover"])}&" more than you assigned"&IF({H["nover"]}>1," ("&{H["nover"]}&" categories went over)","")&". ","Every bill and everyday category stayed within what you assigned. ")'
        f'&"Your sinking funds now hold "&{M(H["sfbal"])}&", you gave "&{M(H["sav"])}&" to savings this month"&IF({H["debt"]}>0," and you have paid "&{M(H["debt"])}&" off debt this year.",".")'
        f')')
B.box(ws, 10, 2, 16, 9, GOLDT, 'E6D9B5')
c = B.text(ws, 10, 2, summ, 11, False, '4A3F30', w=8, h=7, indent=1)
c.alignment = Alignment(wrap_text=True, vertical='center', indent=1)
for r, h in [(10, 22), (11, 30), (12, 22), (13, 8), (14, 22), (15, 30), (16, 22)]: ws.row_dimensions[r].height = h
B.kpi(ws, 10, 11, 'TO ASSIGN', f'={M(H["inc"])}', f'={H["np"]}&" paychecks + extra"', accent='6E8BA3')
B.kpi(ws, 10, 14, 'LEFT TO ASSIGN', f'={M(H["left"])}', f'=IF(AND(N({H["inc"]})=0,N({H["asg"]})=0),"Add your pay to start",IF(ABS({H["left"]})<0.005,"✓ "&{JOB},IF({H["left"]}>0,"still to assign","over-assigned")))', accent=OKG)
B.kpi(ws, 14, 11, 'SPENT', f'={M(H["spent"])}', f'="of "&{M(H["asg"])}&" assigned"', accent=CHAR)
B.kpi(ws, 14, 14, 'SINKING FUNDS', f'={M(H["sfbal"])}', '="set aside for later"', accent=GOLD)
for r in (17, 18): ws.row_dimensions[r].height = 6
B.section(ws, 19, 2, 'Biggest overspends', 6)
B.th(ws, 20, 2, 'CATEGORY', 3); B.th(ws, 20, 5, 'Over what you assigned', 3, 'right')
for n in range(3):
    r = 21 + n
    v = f'LARGE($T$8:$T$39,{n + 1})'
    B.fx(ws, r, 2, f'=IF({v}<0.5,IF({n}=0,"Nothing went over this month","") ,INDEX({CATR},MATCH({v},$T$8:$T$39,0)))', None, align='left', w=3)
    B.fx(ws, r, 5, f'=IF({v}<0.5,"",{M(v)})', None, True, align='right', w=3, color=CORAL)
B.section(ws, 19, 9, 'Where it went', 8)
B.th(ws, 20, 9, 'GROUP', 2); B.th(ws, 20, 11, 'Assigned', 2, 'right'); B.th(ws, 20, 13, 'Spent', 2, 'right'); B.th(ws, 20, 15, 'Left', 2, 'right')
for n, (g, k) in enumerate([('Bills', 'bills'), ('Everyday', 'every'), ('Sinking funds', 'sink')]):
    r = 21 + n
    a_ = f'SUMIFS({P_TOT},{P_GRP},"{g}",{P_MON},$R$8)'
    B.fx(ws, r, 9, g, None, True, align='left', w=2, color=GTXT[g])
    B.fx(ws, r, 11, f'={M(a_)}', None, w=2); B.fx(ws, r, 13, f'={M(H[k])}', None, w=2)
    lf = a_ + '-' + H[k]
    B.fx(ws, r, 15, (f'=IF(({lf})<-0.5,"↓ "&{M("-(" + lf + ")")},{M(lf)})' if g == 'Sinking funds' else f'={M(lf)}'), None, True, w=2, color=SINKC if g == 'Sinking funds' else INK)
ws.row_dimensions[24].height = 12
B.section(ws, 25, 2, 'Five questions for your month', 12)
B.text(ws, 26, 2, 'Read the summary first. Answer in a line or two. Honest beats perfect.', 9.5, False, MUTED, w=15, italic=True)
B.th(ws, 27, 2, 'QUESTION', 6); B.th(ws, 27, 8, 'YOUR ANSWER', 9)
QS = [("Which job did you give your money this month that you're proud of?", '$694 to the emergency fund: the most I have ever put away in one month.'),
      ('Where did money slip through without a job?', 'Takeaways on the two late nights at work. They were not in the plan.'),
      ('Which sinking fund saved you from a stressful moment?', 'The Christmas fund: presents were already paid for, no card needed.'),
      ("What was going on the week you overspent?", 'The cold snap: energy came in $39 over what I had given it.'),
      ("What is one small habit you'll try next paycheck?", 'Give every paycheck its jobs on payday morning, before I spend a thing.')]
for i, (qq, a) in enumerate(QS):
    r = 28 + i
    c = B.fx(ws, r, 2, qq, None, True, None, 'left', 6); c.alignment = Alignment(wrap_text=True, vertical='center', indent=1)
    cc = B.inp(ws, r, 8, a, None, 'left', w=9); cc.alignment = Alignment(wrap_text=True, vertical='center', indent=1)
    ws.row_dimensions[r].height = 44
B.tip(ws, 34, 2, 'Want a second opinion? Copy your summary and these questions into any AI assistant you use (ChatGPT, Gemini, Copilot) '
      'and ask it to reply like a kind, honest money coach.', 15, 1, 34)
B.text(ws, 35, 2, 'Optional. Everything on this tab works on its own, with no AI and no internet: the summary is built by formulas from your own plan and transactions.',
       8.5, False, MUTED, w=15, italic=True)
B.protect(ws)

# ================================================================== Start Here
ws = S['Start Here']
B.page(ws, 'Start here', 'Set up in 10 minutes. Five steps, written out. No formulas to touch.', {2: 7, 3: 82, 4: 3}, ncols=3, nrows=40)
B.box(ws, 7, 2, 7, 3, GOLDT, GOLDT)
B.text(ws, 7, 2, '=IF(Settings!$C$7="","Two files: EXAMPLE (filled in) shows a made-up year so you can see every tab working. BLANK (start here) is yours.",'
       '"You are looking at the EXAMPLE file: a made-up year for Alex, paid every 2 weeks. Look around, then open the BLANK (start here) file for your own numbers.")',
       10, True, '6B5B45', w=2, indent=1)
ws.row_dimensions[7].height = 40
steps = [('1', 'Settings. Pick your currency symbol and how often you are paid (weekly, every 2 weeks, twice a month or monthly). Type one payday date '
               'and your usual take-home pay. Every payday of the year appears by itself.'),
         ('2', 'Settings, lower down. Check the categories: rename them, put each in a group (Bills, Everyday, Sinking funds, Savings, Debt), '
               'type a monthly target and, for bills, the day it is due. Add new ones in the spare rows. To remove one, clear its row (the plan flags any amounts left in it).'),
         ('3', '="Paycheck Plan. On each payday, go to that month and type the real take-home pay (blank uses your usual pay). Then give every "&Settings!$C$9&" a job '
               'down that paycheck\'s column until LEFT TO ASSIGN shows 0 and the card turns green."'),
         ('4', 'Transactions. Log each spend and bill: date, what, category, amount. The group, month and paycheck fill in for you. '
               'The Bill Calendar shows every bill on its day and which paycheck pays it; Sinking Funds fill as you save.'),
         ('5', 'Once a month, pick the month on the Dashboard and open the Monthly Money Check-in: read your month in plain words and answer 5 short '
               'questions. All 12 months live in this one file.')]
for i, (n, t) in enumerate(steps):
    r = 9 + i * 2
    B.box(ws, r, 2, r, 3); B.text(ws, r, 2, n, 18, True, GOLD, align='center'); B.text(ws, r, 3, t, 10.5, indent=1)
    ws.row_dimensions[r].height = 58; ws.row_dimensions[r + 1].height = 6
B.tip(ws, 20, 2, 'Colours: pale yellow = type or pick here. White = worked out for you (locked so nothing breaks; Excel: Review > Unprotect Sheet, no password). '
      'Green card = "Every $ has a job" (with your own currency symbol). Amber = still to assign. Red = over-assigned.', 2, 1, 40)
B.tip(ws, 22, 2, 'Works in Microsoft Excel (2016 or newer, no Microsoft 365 needed) and Google Sheets. No macros, no add-ins. Google Sheets: upload the .xlsx to '
      'Google Drive, open it, choose File > Save as Google Sheets, and move between tabs with the tab bar along the bottom (links between tabs do not carry over to Sheets).', 2, 1, 44)
B.tip(ws, 24, 2, 'Any currency and any Excel language: change the symbol on Settings and every card, summary and "Every $ has a job" line follows, using your computer\'s own number separators. Questions: joel@wayofwealthcoaching.com', 2, 1, 40)
B.text(ws, 26, 2, 'Way of Wealth Studio', 9, True, GOLD, w=2)
B.protect(ws)

for w_ in B.wb.worksheets:
    for c in w_._charts:
        c.roundedCorners = False
        if c.legend is not None: c.legend.overlay = False
        if hasattr(c, 'x_axis') and c.tagname in ('barChart', 'lineChart'): c.x_axis.tickLblPos = 'low'

# ================================================================== save
PR = os.environ.get('PLANROWS')
AREAS = {'Dashboard': f'A1:R{SFC + 18}', 'Start Here': 'A1:D27', 'Settings': f'A1:H{C1 + 4}', 'Paycheck Plan': f'A1:M{BASE + BLK - 1}',
         'Transactions': f'A1:J{TX0 + 39}', 'Bill Calendar': f'A1:P{BCEND}', 'Sinking Funds': f'A1:M{G0 + GN + 20}',
         'Year View': f'A1:O{YT + 20}', 'Monthly Money Check-in': 'A1:Q36'}
if PR:
    a_, b_ = PR.split(':'); AREAS['Paycheck Plan'] = f'A{a_}:M{b_}'
orig_save = B.wb.save
B.wb.save = lambda p: None
B.save(OUT, AREAS)
for w_ in B.wb.worksheets:
    w_.oddFooter.center.text = 'Way of Wealth Studio  ·  Zero-Based Budget Spreadsheet by Paycheck'
    w_.oddFooter.center.size = 8
B.wb.active = 1 if BLANK else 0
if BLANK:
    for _w in B.wb.worksheets: _w.sheet_view.tabSelected = False
    B.wb.worksheets[1].sheet_view.tabSelected = True
orig_save(OUT)
print('saved', OUT, 'tx rows', len(TX) if not BLANK else 0)
