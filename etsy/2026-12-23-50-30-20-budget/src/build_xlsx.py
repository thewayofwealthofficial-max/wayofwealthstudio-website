"""50/30/20 Budget Spreadsheet - Way of Wealth Studio (23 Dec 2026).
Monthly budget on the 50/30/20 method (needs / wants / savings & debt) with a split switch (50/30/20, 70/20/10, 60/20/20, custom),
any currency (one symbol cell drives every TEXT format), 12 months in one file + a year view, every-expense calendar,
goals and sinking funds, net worth, and a Monthly Money Check-in. Cells-only skin (etsy/lib/skin.py): works in Excel and Google Sheets.
python3 build_xlsx.py out.xlsx [blank]
Env EXTRA='[{"B":"2026-12-18","C":"...","D":"...","E":64}, ...]' appends typed transactions (video stages);
env TXROWS='a:b' prints only those Transactions rows (video stages).
Excel 2016+ / Google Sheets: no XLOOKUP / FILTER / SORT / UNIQUE / LET / TEXTJOIN, no shapes, no data bars.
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
DATE = 'd mmm yyyy'
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
BUCKETS = ['Income', 'Needs', 'Wants', 'Savings & debt']
SPLITS = [('50/30/20', .5, .3, .2), ('70/20/10', .7, .2, .1), ('60/20/20', .6, .2, .2), ('Custom', None, None, None)]
CURRENCIES = ['$', '£', '€', 'A$', 'C$', 'NZ$', '₹', 'R', 'kr', 'CHF', '¥', '₱', 'RM', 'S$', 'AED', '₦', 'zł']
BCOL = {'Needs': CHAR, 'Wants': GOLD, 'Savings & debt': DSAGE, 'Income': '6E8BA3'}
SYM = {'Needs': '■', 'Wants': '●', 'Savings & debt': '▲'}

TABS = [('Dashboard', GOLD), ('Start Here', GOLD), ('Settings', DSAGE), ('Transactions', DSAGE), ('Monthly Budget', DSAGE),
        ('Calendar', DSAGE), ('Goals & Sinking Funds', GOLD), ('Year View', CHAR), ('Monthly Money Check-in', CORAL)]
B = Book(TABS, BLANK)
S = B.s
TRN, MB, CAL, GL, YV, MC = "Transactions", "'Monthly Budget'", "Calendar", "'Goals & Sinking Funds'", "'Year View'", "'Monthly Money Check-in'"

# ================================================================== example data
CATS = [('Salary', 'Income', 3750), ('Side income', 'Income', 150),
        ('Rent or mortgage', 'Needs', 1050), ('Utilities', 'Needs', 150), ('Groceries', 'Needs', 340), ('Transport', 'Needs', 140),
        ('Insurance', 'Needs', 45), ('Phone and internet', 'Needs', 55), ('Minimum debt payments', 'Needs', 75), ('Health', 'Needs', 30),
        ('Eating out', 'Wants', 240), ('Shopping', 'Wants', 180), ('Subscriptions', 'Wants', 45), ('Entertainment', 'Wants', 110),
        ('Personal care', 'Wants', 55), ('Gifts', 'Wants', 60), ('Travel and holidays', 'Wants', 150), ('Hobbies', 'Wants', 70),
        ('Emergency fund', 'Savings & debt', 400), ('Holiday fund', 'Savings & debt', 100), ('Investing', 'Savings & debt', 175),
        ('Extra debt payments', 'Savings & debt', 120), ('Christmas fund', 'Savings & debt', 50)]
NCATROWS = 30
YEAR_EX = 2026
LAST_DAY = dt.date(2026, 12, 31)


def example_tx():
    rnd = random.Random(23)
    tx = []
    def add(d, what, cat, amt):
        if d <= LAST_DAY: tx.append((dt.datetime(d.year, d.month, d.day), what, cat, round(amt, 2)))
    for m in range(1, 13):
        D = lambda day: dt.date(YEAR_EX, m, min(day, calendar.monthrange(YEAR_EX, m)[1]))
        add(D(1), 'Pay day', 'Salary', 3750 if m < 7 else 3870)
        if m in (2, 4, 5, 7, 9, 10, 11, 12): add(D(rnd.randint(8, 24)), rnd.choice(['Etsy shop sales', 'Weekend tutoring', 'Sold old bike', 'Freelance edit']), 'Side income', rnd.choice([120, 180, 240, 95, 310]))
        add(D(2), 'Rent', 'Rent or mortgage', 1050 if m < 9 else 1095)
        add(D(2), 'To emergency fund', 'Emergency fund', 400)
        add(D(2), 'Index fund', 'Investing', 175)
        add(D(3), 'Gym membership', 'Subscriptions', 29)
        add(D(5), 'Streaming', 'Subscriptions', 11.99)
        add(D(8), 'Energy bill', 'Utilities', 150 + (60 if m in (1, 2, 12) else 0) + rnd.randint(-15, 15))
        add(D(10), 'Water', 'Utilities', 32)
        add(D(12), 'Phone + broadband', 'Phone and internet', 55)
        add(D(15), 'Car insurance', 'Insurance', 45)
        add(D(18), 'Card minimum', 'Minimum debt payments', 75)
        add(D(20), 'Card overpayment', 'Extra debt payments', 120 if m not in (8, 12) else 40)
        add(D(21), 'Holiday pot', 'Holiday fund', 100)
        add(D(22), 'Christmas pot', 'Christmas fund', 50 if m < 12 else 0) if m < 12 else None
        for day in (4, 11, 18, 25):
            add(D(day + rnd.randint(0, 2)), rnd.choice(['Weekly food shop', 'Supermarket', 'Food shop', 'Farmers market']), 'Groceries', rnd.uniform(68, 98))
        add(D(rnd.randint(13, 16)), 'Top-up shop', 'Groceries', rnd.uniform(18, 34))
        for day in (6, 14, 23, 29):
            add(D(day), rnd.choice(['Fuel', 'Bus pass top-up', 'Train ticket', 'Parking']), 'Transport', rnd.uniform(28, 52))
        if rnd.random() < .5: add(D(rnd.randint(5, 26)), rnd.choice(['Pharmacy', 'Dentist', 'Opticians']), 'Health', rnd.choice([12.5, 24, 65]))
        for k in range(rnd.randint(6, 9) + (3 if m == 12 else 0)):
            add(D(rnd.randint(3, 31)), rnd.choice(['Pizza night', 'Coffee with Sam', 'Lunch out', 'Takeaway', 'Brunch', 'Dinner with Jo']), 'Eating out', rnd.uniform(9, 48))
        for k in range(rnd.randint(3, 5)):
            add(D(rnd.randint(3, 31)), rnd.choice(['New jeans', 'Homeware', 'Online order', 'Shoes', 'Books']), 'Shopping', rnd.uniform(18, 75))
        for k in range(rnd.randint(2, 4)):
            add(D(rnd.randint(5, 27)), rnd.choice(['Cinema', 'Concert tickets', 'Bowling', 'Board game cafe']), 'Entertainment', rnd.uniform(14, 46))
        add(D(rnd.randint(6, 26)), 'Haircut', 'Personal care', rnd.choice([28, 35, 42]))
        if m in (3, 6, 9, 10): add(D(rnd.randint(8, 26)), 'Birthday present', 'Gifts', rnd.uniform(25, 55))
        if m == 12:
            for day, w, a in [(6, 'Christmas presents', 145), (9, 'Wrapping and cards', 22), (13, 'Secret Santa', 20), (15, 'Christmas presents', 118)]:
                add(D(day), w, 'Gifts', a)
            add(D(16), 'Work party', 'Eating out', 48)
        if m == 8:
            add(D(9), 'Flights', 'Travel and holidays', 420); add(D(12), 'Hotel', 'Travel and holidays', 380)
        if m in (4, 10): add(D(rnd.randint(10, 20)), 'Weekend away', 'Travel and holidays', rnd.uniform(140, 220))
        for k in range(rnd.randint(1, 2)): add(D(rnd.randint(4, 27)), rnd.choice(['Pottery class', 'Yarn and supplies', 'Climbing session']), 'Hobbies', rnd.uniform(15, 48))
    tx.sort(key=lambda t: t[0])
    return tx


TX = example_tx()
TX0 = 9; TXN = 1000; TX1 = TX0 + TXN - 1
if isinstance(EXTRA, dict): EXTRA = [EXTRA]
EXTRA = [e for e in (EXTRA or []) if any(e.values())]

# ================================================================== Settings
ws = S['Settings']
B.page(ws, 'Settings', 'Step 1: fill in the yellow boxes once. Currency, split and categories here drive every tab.',
       {2: 34, 3: 18, 4: 13, 5: 3, 6: 62}, ncols=6, nrows=60)
B.th(ws, 6, 2, 'ABOUT YOUR BUDGET'); B.th(ws, 6, 3, 'TYPE OR PICK', 2); B.th(ws, 6, 6, 'WHAT IT MEANS')
SET = [('name', 'Your name (optional)', 'Sam', None, False, 'Shown on the Dashboard. Nothing is sent anywhere.'),
       ('yr', 'Budget year', 2026 if not BLANK else 2027, '0', True, 'Type the year. Transactions count only dates in this year.'),
       ('cur', 'Currency symbol', '$', None, True, 'Pick from the list or type your own (e.g. Fr, Kč). Every amount in words, card and summary uses it.'),
       ('split', 'Your split', '50/30/20', None, True, '50/30/20 = needs 50%, wants 30%, savings & debt 20%. 70/20/10 = needs 70%, wants 20%, savings & debt 10%. '
                                                       '60/20/20 = needs 60%, wants 20%, savings & debt 20%. Or pick Custom.'),
       ('cn', 'Custom split: needs %', .5, '0%', True, 'Only used when your split is Custom. The three must add up to 100%.'),
       ('cw', 'Custom split: wants %', .3, '0%', True, ''),
       ('cs', 'Custom split: savings & debt %', .2, '0%', True, ''),
       ('pay', 'Expected take-home pay per month', 3750, NUM, False, 'Used for a month until you log its income in Transactions.'),
       ('start', 'Savings at the start of the year', 2400, NUM, False, 'Your starting point for the savings growth line.'),
       ('week', 'Calendar weeks start on', 'Monday', None, True, 'Monday or Sunday.')]
SR = {}
for i, (k, lab, v, fmt, keep, hlp) in enumerate(SET):
    r = 7 + i; SR[k] = f'Settings!$C${r}'
    B.text(ws, r, 2, lab, 10, True); B.inp(ws, r, 3, v, fmt, keep=keep, w=2); B.text(ws, r, 6, hlp, 9, color=MUTED)
    ws.row_dimensions[r].height = 40 if len(hlp) > 95 else 26
YR, CUR = SR['yr'], SR['cur']
# lists (hidden helper columns H..N)
for i, m in enumerate(MONTHS): ws.cell(7 + i, 10, m).font = F(8, color='A79F92')
for i, b_ in enumerate(BUCKETS): ws.cell(7 + i, 11, b_).font = F(8, color='A79F92')
for i, s_ in enumerate(SPLITS): ws.cell(7 + i, 12, s_[0]).font = F(8, color='A79F92')
for i, c_ in enumerate(CURRENCIES): ws.cell(7 + i, 13, c_).font = F(8, color='A79F92')
for i, c_ in enumerate(['Monday', 'Sunday']): ws.cell(7 + i, 14, c_).font = F(8, color='A79F92')
MONTHREF = 'Settings!$J$7:$J$18'
B.dv(ws, 'C10', ref='=Settings!$L$7:$L$10')
B.dv(ws, 'C16', ref='=Settings!$N$7:$N$8')
dvc = DataValidation(type='list', formula1='=Settings!$M$7:$M$23', allow_blank=True, showErrorMessage=False)
ws.add_data_validation(dvc); dvc.add('C9')
# money in words: symbol + FIXED() (follows the computer's own thousands/decimal separators, so comma-decimal Excel is fine)
M = lambda x: f'IF(({x})<0,"-","")&Settings!$C$9&FIXED(ABS({x}),0)'   # FIXED follows the computer\'s own separators (comma-decimal Excel safe)
# split in use
B.section(ws, 18, 2, 'Your split in use', 4)
B.th(ws, 19, 2, 'BUCKET'); B.th(ws, 19, 3, 'Target %', 1, 'right'); B.th(ws, 19, 4, 'Of pay', 1, 'right')
for i, (lab, ci) in enumerate([('Needs', 'cn'), ('Wants', 'cw'), ('Savings & debt', 'cs')]):
    r = 20 + i
    B.fx(ws, r, 2, lab, None, True, align='left')
    B.fx(ws, r, 3, f'=IF(C10="Custom",N({SR[ci]}),INDEX({{{",".join(str(s_[1 + i]) for s_ in SPLITS[:3])}}},MATCH(C10,{{"50/30/20","70/20/10","60/20/20"}},0)))', '0%', True)
    B.fx(ws, r, 4, f'=IFERROR({M("C" + str(r) + "*C14")},"")', None)
B.text(ws, 23, 2, '=IF(ABS(C20+C21+C22-1)>0.001,"✕ Your custom split adds up to "&TEXT(C20+C21+C22,"0%")&". Make it 100%.","✓ Adds up to 100%")', 9, True, DSAGE, w=3)
ws.conditional_formatting.add('B23', FormulaRule(formula=['LEFT(B23,1)="✕"'], font=Font(name=FONT, color=CORAL, bold=True)))
TN, TW, TS_ = 'Settings!$C$20', 'Settings!$C$21', 'Settings!$C$22'
TGT = {'Needs': TN, 'Wants': TW, 'Savings & debt': TS_}
# categories
C0 = 27; C1 = C0 + NCATROWS - 1
B.section(ws, 25, 2, 'Your categories and monthly plan', 4)
B.th(ws, 26, 2, 'CATEGORY'); B.th(ws, 26, 3, 'Group'); B.th(ws, 26, 4, '="PLAN ("&C9&")"', 1, 'right')
B.text(ws, 26, 6, 'Rename, add or delete categories. Group: Income, Needs (must-pay), Wants (nice to have) or Savings & debt (saving, investing, paying debt off early).',
       9, False, MUTED, h=3, valign='top')
for i in range(NCATROWS):
    r = C0 + i
    c = CATS[i] if i < len(CATS) else (None, None, None)
    B.inp(ws, r, 2, c[0], keep=True); B.inp(ws, r, 3, c[1], keep=True); B.inp(ws, r, 4, c[2], NUM, 'right')
    ws.cell(r, 8, f'=IF(OR(B{r}="",C{r}=""),"",C{r}&"|"&COUNTIFS(C${C0}:C{r},C{r},B${C0}:B{r},"<>"))').font = F(8, color='A79F92')
    ws.row_dimensions[r].height = 19
B.dv(ws, f'C{C0}:C{C1}', ref='=Settings!$K$7:$K$10')
CATR, GRPR, PLANR, KEYR = (f'Settings!$B${C0}:$B${C1}', f'Settings!$C${C0}:$C${C1}', f'Settings!$D${C0}:$D${C1}', f'Settings!$H${C0}:$H${C1}')
B.tip(ws, C1 + 2, 2, 'Questions about the file: joel@wayofwealthcoaching.com  ·  Way of Wealth Studio', 5, 1, 26)
for col in 'HIJKLMN': ws.column_dimensions[col].hidden = True
B.protect(ws)

# ================================================================== Transactions
ws = S['Transactions']
B.page(ws, 'Transactions', 'Step 2: log every payment in and out, in any order. Pick a category: the group and month fill in.',
       {2: 14, 3: 30, 4: 24, 5: 13, 6: 16, 7: 9, 8: 24}, ncols=8, nrows=TX1 + 2)
B.text(ws, 7, 2, f'="Counted for "&{YR}&": "&COUNTIFS(J{TX0}:J{TX1},">0",F{TX0}:F{TX1},"<>Income")&" expenses, "&COUNTIFS(J{TX0}:J{TX1},">0",F{TX0}:F{TX1},"Income")&" income payments   ·   rows that need a look: "&COUNTIF(F{TX0}:F{TX1},"✕*")',
       9, True, DSAGE, w=7)
B.th(ws, 8, 2, 'DATE'); B.th(ws, 8, 3, 'WHAT'); B.th(ws, 8, 4, 'CATEGORY'); B.th(ws, 8, 5, '="AMOUNT ("&Settings!$C$9&")"', 1, 'right')
B.th(ws, 8, 6, 'GROUP (auto)'); B.th(ws, 8, 7, 'MONTH'); B.th(ws, 8, 8, 'NOTE')
rows = list(TX)
for e in EXTRA:
    rows.append((dt.datetime.strptime(e['B'], '%Y-%m-%d') if e.get('B') else None, e.get('C'), e.get('D'), e.get('E')))
for i in range(TXN):
    r = TX0 + i
    t = rows[i] if i < len(rows) else (None, None, None, None)
    B.inp(ws, r, 2, t[0], DATE); B.inp(ws, r, 3, t[1]); B.inp(ws, r, 4, t[2]); B.inp(ws, r, 5, t[3], NUM2, 'right'); B.inp(ws, r, 8, None)
    B.fx(ws, r, 6, f'=IF(D{r}="","",IFERROR(INDEX({GRPR},MATCH(D{r},{CATR},0)),"✕ pick a category"))', None, align='left')
    B.fx(ws, r, 7, f'=IF(J{r}=0,IF(B{r}="","","– other year"),LEFT(INDEX({MONTHREF},J{r}),3))', None, align='left')
    ws.cell(r, 10, f'=IF(ISNUMBER(B{r}),IF(YEAR(B{r})={YR},MONTH(B{r}),0),0)')
    ws.cell(r, 11, f'=IF(OR(J{r}=0,F{r}="",F{r}="Income",LEFT(F{r},1)="✕"),"",B{r}*100+COUNTIFS(B${TX0}:B{r},B{r},J${TX0}:J{r},">0",F${TX0}:F{r},"<>Income"))')
    for cc in (10, 11): ws.cell(r, cc).font = F(7, color='C9C2B6')
    ws.row_dimensions[r].height = 19
B.dv(ws, f'D{TX0}:D{TX1}', ref='=' + CATR)
ws.conditional_formatting.add(f'F{TX0}:F{TX1}', FormulaRule(formula=[f'LEFT(F{TX0},1)="✕"'], font=Font(name=FONT, color=CORAL, bold=True)))
for b_, col in [('Needs', CHAR), ('Wants', '9A7550'), ('Savings & debt', '6F8A66'), ('Income', '4F6E86')]:
    ws.conditional_formatting.add(f'F{TX0}:F{TX1}', FormulaRule(formula=[f'F{TX0}="{b_}"'], font=Font(name=FONT, color=col, bold=True)))
ws.column_dimensions['J'].hidden = True; ws.column_dimensions['K'].hidden = True
T_D, T_W, T_C, T_A, T_G, T_M, T_K = (f'{TRN}!${c}${TX0}:${c}${TX1}' for c in 'BCDEFJK')
B.protect(ws)


def sum_b(bucket, m):   # bucket total for month m (expression)
    return f'SUMIFS({T_A},{T_G},"{bucket}",{T_M},{m})'


def sum_c(cat, m):
    return f'SUMIFS({T_A},{T_C},{cat},{T_M},{m})'


def bar_f(pct, color, n=12):
    p = f'MAX(0,MIN(1,{pct}))'
    return (f'IFERROR(SPARKLINE({p},{{"charttype","bar";"max",1;"color1","#{color}"}}),'
            f'REPT("█",ROUND({p}*{n},0))&REPT("░",{n}-ROUND({p}*{n},0)))')


def picker(ws, r, default, note=True):
    B.text(ws, r, 2, 'WHICH MONTH?', 8, True, MUTED, w=2, indent=1)
    B.inp(ws, r, 4, default, None, 'left', w=3, keep=True)
    B.dv(ws, f'D{r}', ref='=' + MONTHREF)
    if note:
        B.text(ws, r, 7, f'="Pick any month of "&{YR}&" from the list. Everything on this tab follows it."', 9, False, MUTED, w=8, indent=1)
    ws.row_dimensions[r].height = 26


DEF_M = 'December' if not BLANK else 'January'

# ================================================================== Year View
ws = S['Year View']
B.page(ws, 'Year view', '12 months in one place: your split month by month, savings growth and net worth.',
       {c: 9.2 for c in range(2, 16)}, ncols=15, nrows=70)
Y0 = 9
B.section(ws, 7, 2, 'Your split, month by month', 10)
hd = ['MONTH', 'Income', 'Needs', 'Wants', 'Savings & debt', 'Left over', 'Needs %', 'Wants %', 'Savings %', 'On your split?']
for j, h in enumerate(hd):
    if j == 9: B.th(ws, Y0 - 1, 11, h, 3)
    else: B.th(ws, Y0 - 1, 2 + j, h, 1, 'left' if j == 0 else 'right')
for i in range(12):
    r = Y0 + i; m = i + 1
    B.fx(ws, r, 2, MONTHS[i][:3], None, True, align='left')
    B.fx(ws, r, 3, f'=IF({sum_b("Income", m)}>0,{sum_b("Income", m)},IF({sum_b("Needs", m)}+{sum_b("Wants", m)}+{sum_b("Savings & debt", m)}>0,N({SR["pay"]}),0))', NUM)
    for j, b_ in enumerate(['Needs', 'Wants', 'Savings & debt']):
        B.fx(ws, r, 4 + j, f'={sum_b(b_, m)}', NUM)
    B.fx(ws, r, 7, f'=C{r}-D{r}-E{r}-F{r}', NUM)
    for j in range(3):
        B.fx(ws, r, 8 + j, f'=IF(C{r}=0,"",{"DEF"[j]}{r}/C{r})', '0%')
    B.fx(ws, r, 11, f'=IF(C{r}=0,"",IF(ABS({TN}+{TW}+{TS_}-1)>0.001,"✕ check your split (Settings)",IF(AND(H{r}<={TN}+0.005,I{r}<={TW}+0.005,J{r}>={TS_}-0.005),"✓ on your split",'
                    f'IF(H{r}>{TN}+0.005,"▲ needs over","")&IF(I{r}>{TW}+0.005,IF(H{r}>{TN}+0.005," · ","")&"▲ wants over","")'
                    f'&IF(AND(H{r}<={TN}+0.005,I{r}<={TW}+0.005),"▼ saved under target",""))))', None, align='left', w=3)
YT = Y0 + 12
B.fx(ws, YT, 2, 'Year', None, True, TINT, 'left')
for c in range(3, 8): B.fx(ws, YT, c, f'=SUM({L(c)}{Y0}:{L(c)}{YT - 1})', NUM, True, TINT)
for j in range(3): B.fx(ws, YT, 8 + j, f'=IF(C{YT}=0,"",{"DEF"[j]}{YT}/C{YT})', '0%', True, TINT)
B.fx(ws, YT, 11, '', None, False, TINT, w=3)
ws.conditional_formatting.add(f'K{Y0}:K{YT - 1}', FormulaRule(formula=[f'LEFT(K{Y0},1)="▲"'], font=Font(name=FONT, color=CORAL, bold=True)))
ws.conditional_formatting.add(f'K{Y0}:K{YT - 1}', FormulaRule(formula=[f'LEFT(K{Y0},1)="✕"'], font=Font(name=FONT, color=CORAL, bold=True)))
ws.conditional_formatting.add(f'K{Y0}:K{YT - 1}', FormulaRule(formula=[f'LEFT(K{Y0},1)="✓"'], font=Font(name=FONT, color=DSAGE, bold=True)))
ws.conditional_formatting.add(f'K{Y0}:K{YT - 1}', FormulaRule(formula=[f'LEFT(K{Y0},1)="▼"'], font=Font(name=FONT, color='9A7550', bold=True)))
B.text(ws, Y0 - 1, 14, '="Amounts in "&Settings!$C$9', 8, True, MUTED)
# net worth
N0 = YT + 4
B.section(ws, N0 - 2, 2, 'Savings growth and net worth', 7)
B.text(ws, N0 - 2, 9, 'Once a month, type what you own and what you owe (yellow). Rough is fine.', 9, False, MUTED, w=6, italic=True)
for j, h in enumerate(['MONTH', 'Saved this month', 'Saved so far', 'Savings growth', 'What you own', 'What you owe', 'Net worth', 'Change']):
    B.th(ws, N0 - 1, 2 + j, h, 1, 'left' if j == 0 else 'right')
OWN = [2700 + 430 * i + (180 if i > 6 else 0) for i in range(12)]
OWE = [8200 - 205 * i for i in range(12)]
for i in range(12):
    r = N0 + i
    B.fx(ws, r, 2, MONTHS[i][:3], None, True, align='left')
    B.fx(ws, r, 3, f'=F{Y0 + i}', NUM)
    B.fx(ws, r, 4, f'=SUM($C${N0}:C{r})', NUM)
    B.fx(ws, r, 5, f'=N({SR["start"]})+D{r}', NUM)
    B.inp(ws, r, 6, OWN[i], NUM, 'right'); B.inp(ws, r, 7, OWE[i], NUM, 'right')
    B.fx(ws, r, 8, f'=IF(AND(F{r}="",G{r}=""),"",N(F{r})-N(G{r}))', NUM, True)
    B.fx(ws, r, 9, f'=IF(OR(H{r}="",H{r - 1}=""),"",H{r}-H{r - 1})', '+#,##0;-#,##0;"–"') if i else B.fx(ws, r, 9, '=""', None)
    ws.cell(r, 16, f'=IF(ISNUMBER(H{r}),{i + 1},0)').font = F(7, color='C9C2B6')
ws.column_dimensions['P'].hidden = True
NWLAST = f'{YV}!$P${N0}:$P${N0 + 11}'
LATEST_NW = f'IF(MAX({NWLAST})=0,0,INDEX({YV}!$H${N0}:$H${N0 + 11},MAX({NWLAST})))'
FIRST_NW = f'IFERROR(INDEX({YV}!$H${N0}:$H${N0 + 11},MATCH(1,{YV}!$P${N0}:$P${N0 + 11},0)),0)'
cats = Reference(ws, min_col=2, min_row=Y0, max_row=Y0 + 11)
bar_chart(ws, f'B{N0 + 14}', 'Needs, wants and savings by month', cats, Reference(ws, min_col=4, max_col=6, min_row=Y0 - 1, max_row=Y0 + 11),
          w=12.2, h=7.4, colors=[CHAR, GOLD, DSAGE], stacked=True)
line_chart(ws, f'I{N0 + 14}', 'Savings growth and net worth', Reference(ws, min_col=2, min_row=N0, max_row=N0 + 11),
           [Reference(ws, min_col=5, min_row=N0 - 1, max_row=N0 + 11), Reference(ws, min_col=8, min_row=N0 - 1, max_row=N0 + 11)],
           w=12.2, h=7.4, colors=[DSAGE, GOLD])
B.protect(ws)

# ================================================================== Monthly Budget
ws = S['Monthly Budget']
B.page(ws, 'Monthly budget', 'Plan vs actual for one month, in your four groups. Pick a month: every table follows it.',
       {**{c: 8.6 for c in range(2, 19)}, 10: 2.5}, ncols=18, nrows=60)
picker(ws, 7, DEF_M)
B.text(ws, 7, 15, '="Amounts in "&Settings!$C$9', 8, True, MUTED, w=3, align='right')
MM = "'Monthly Budget'!$U$7"
ws['U7'] = '=IFERROR(MATCH(D7,' + MONTHREF + ',0),0)'; ws['U7'].font = F(7, color='C9C2B6'); ws.column_dimensions['U'].hidden = True
ws['U8'] = f"=INDEX({YV}!$C${Y0}:$C${Y0 + 11},MAX(1,U7))"; ws['U8'].font = F(7, color='C9C2B6')
INC_M = "'Monthly Budget'!$U$8"
for r, h in [(9, 22), (10, 30), (11, 18)]: ws.row_dimensions[r].height = h
ws.row_dimensions[8].height = 10
B.kpi(ws, 9, 2, 'INCOME', f'={M("U8")}', f'=IF({sum_b("Income", "U7")}>0,"logged this month","expected (Settings)")', w=4, accent='6E8BA3')
for b_, c0 in [('Needs', 6), ('Wants', 11), ('Savings & debt', 15)]:
    B.kpi(ws, 9, c0, b_.upper(), f'=IF(U8=0,"–",TEXT({sum_b(b_, "U7")}/U8,"0%"))',
          f'="target "&TEXT({TGT[b_]},"0%")&" · "&{M("U8*" + TGT[b_])}', w=4, accent=BCOL[b_])
ws.row_dimensions[12].height = 8
B.bar(ws, 13, 2, 17, 'LEFT', f'="Left to spend in "&D7&": "&{M("U8-" + sum_b("Needs", "U7") + "-" + sum_b("Wants", "U7") + "-" + sum_b("Savings & debt", "U7"))}&"   ·   income minus needs, wants and savings & debt"')
ws.row_dimensions[14].height = 10
GRID = [('Income', 2, 16), ('Needs', 11, 16), ('Wants', 2, 30), ('Savings & debt', 11, 30)]
NROW = 9
for b_, c0, r0 in GRID:
    B.box(ws, r0 - 1, c0, r0 - 1, c0 + 7, BCOL[b_] if b_ != 'Wants' else 'B8956E', BCOL[b_])
    lab = {'Income': 'INCOME', 'Needs': '="NEEDS · TARGET "&TEXT(' + TN + ',"0%")&" OF INCOME"', 'Wants': '="WANTS · TARGET "&TEXT(' + TW + ',"0%")&" OF INCOME"',
           'Savings & debt': '="SAVINGS & DEBT · TARGET "&TEXT(' + TS_ + ',"0%")&" OF INCOME"'}[b_]
    B.text(ws, r0 - 1, c0, lab, 9, True, WHITE, w=8, indent=1)
    ws.row_dimensions[r0 - 1].height = 24
    B.th(ws, r0, c0, 'CATEGORY', 3); B.th(ws, r0, c0 + 3, 'Plan', 1, 'right'); B.th(ws, r0, c0 + 4, 'Received' if b_ == 'Income' else 'Actual', 1, 'right')
    B.th(ws, r0, c0 + 5, '+/-' if b_ == 'Income' else 'Left', 1, 'right'); B.th(ws, r0, c0 + 6, 'Progress', 2)
    for n in range(1, NROW + 1):
        r = r0 + n; cat = f'{L(c0)}{r}'
        B.fx(ws, r, c0, f'=IFERROR(INDEX({CATR},MATCH("{b_}|{n}",{KEYR},0)),"")', None, align='left', w=3)
        B.fx(ws, r, c0 + 3, f'=IF({cat}="","",N(INDEX({PLANR},MATCH({cat},{CATR},0))))', NUM)
        B.fx(ws, r, c0 + 4, f'=IF({cat}="","",{sum_c(cat, MM)})', NUM)
        P_, A_ = f'{L(c0 + 3)}{r}', f'{L(c0 + 4)}{r}'
        B.fx(ws, r, c0 + 5, f'=IF({cat}="","",{A_}-{P_})' if b_ == 'Income' else f'=IF({cat}="","",{P_}-{A_})', '+#,##0;-#,##0;"–"' if b_ == 'Income' else NUM)
        B.fx(ws, r, c0 + 6, f'=IF(OR({cat}="",N({P_})=0),"",{bar_f(f"{A_}/{P_}", BCOL[b_] if A_ else GOLD, 10)})', None, align='left', w=2, color=BCOL[b_], size=8)
        ws.row_dimensions[r].height = 19
        if b_ != 'Income':
            ws.conditional_formatting.add(f'{L(c0 + 5)}{r}', FormulaRule(formula=[f'AND(ISNUMBER({L(c0 + 5)}{r}),{L(c0 + 5)}{r}<0)'], font=Font(name=FONT, color=CORAL, bold=True)))
            ws.conditional_formatting.add(f'{L(c0 + 6)}{r}', FormulaRule(formula=[f'AND(ISNUMBER({P_}),{A_}>{P_})'], font=Font(name=FONT, color=CORAL, size=8)))
    rt = r0 + NROW + 1
    B.fx(ws, rt, c0, 'Total', None, True, TINT, 'left', 3)
    B.fx(ws, rt, c0 + 3, f'=SUMIFS({PLANR},{GRPR},"{b_}")', NUM, True, TINT)
    B.fx(ws, rt, c0 + 4, f'={sum_b(b_, MM)}', NUM, True, TINT)
    B.fx(ws, rt, c0 + 5, f'={L(c0 + 4)}{rt}-{L(c0 + 3)}{rt}' if b_ == 'Income' else f'={L(c0 + 3)}{rt}-{L(c0 + 4)}{rt}', NUM, True, TINT)
    if b_ == 'Income':
        B.fx(ws, rt, c0 + 6, '', None, False, TINT, w=2)
    else:
        B.fx(ws, rt, c0 + 6, f'=IF({INC_M}=0,"",TEXT({L(c0 + 4)}{rt}/{INC_M},"0%")&" of income")', None, True, TINT, 'left', 2, size=8.5)
B.text(ws, 41, 2, 'Plan amounts come from Settings. Each table shows the first 9 categories of its group; totals count every category.',
       8.5, False, MUTED, w=17, italic=True)
B.protect(ws)

# ================================================================== Calendar
ws = S['Calendar']
B.page(ws, 'Spending calendar', 'Every expense, on the day you spent it: needs, wants and savings, not just bills.',
       {c: 9.6 for c in range(2, 16)}, ncols=15, nrows=62)
picker(ws, 7, DEF_M, note=False)
ws['T7'] = '=IFERROR(MATCH(D7,' + MONTHREF + ',0),1)'
ws['T8'] = f'=DATE({YR},T7,1)-WEEKDAY(DATE({YR},T7,1),IF({SR["week"]}="Sunday",1,2))+1'
for c in ('T7', 'T8'): ws[c].font = F(7, color='C9C2B6')
ws.column_dimensions['T'].hidden = True
CM, CSTART = 'Calendar!$T$7', 'Calendar!$T$8'
B.text(ws, 7, 7, f'=COUNTIFS({T_M},{CM},{T_G},"<>Income",{T_G},"<>")&" expenses in "&D7&" · "&{M(f"SUMIFS({T_A},{T_M},{CM},{T_G},\"<>Income\")")}&" spent and saved"',
       10, True, CHAR, w=5, indent=1)
B.text(ws, 7, 12, '■ needs   ● wants   ▲ savings & debt', 9, True, MUTED, w=4, align='right')
for j in range(7):
    c = 2 + 2 * j
    B.text(ws, 9, c, f'=CHOOSE(WEEKDAY({CSTART}+{j}),"SUNDAY","MONDAY","TUESDAY","WEDNESDAY","THURSDAY","FRIDAY","SATURDAY")', 8, True, MUTED, w=2, align='center')
    ws.cell(9, c).fill = fill(WHITE); ws.cell(9, c + 1).fill = fill(WHITE)
ws.row_dimensions[9].height = 22
ITEMS = 4
for wk in range(6):
    r0 = 10 + wk * (ITEMS + 2)
    for j in range(7):
        c = 2 + 2 * j
        dref = f'{L(c)}{r0}'
        B.box(ws, r0, c, r0 + ITEMS + 1, c + 1, WHITE, 'DDD3C2')
        cell = ws.cell(r0, c, f'={CSTART}+{wk * 7 + j}'); cell.number_format = 'd'; cell.font = F(10, True, CHAR)
        cell.alignment = Alignment(horizontal='left', vertical='center', indent=1)
        tot = f'SUMIFS({T_A},{T_D},{dref},{T_M},">0",{T_G},"<>Income")'
        t = ws.cell(r0, c + 1, f'=IF(MONTH({dref})<>{CM},"",IF({tot}=0,"",{M(tot)}))'); t.font = F(8, True, MUTED)
        t.alignment = Alignment(horizontal='right', vertical='center', indent=1)
        for n in range(1, ITEMS + 1):
            mt = f'MATCH({dref}*100+{n},{T_K},0)'
            f = (f'=IF(MONTH({dref})<>{CM},"",IFERROR(INDEX({{"■","●","▲"}},MATCH(INDEX({T_G},{mt}),{{"Needs","Wants","Savings & debt"}},0))&" "'
                 f'&LEFT(INDEX({T_W},{mt}),18)&" "&FIXED(INDEX({T_A},{mt}),0),""))')
            x = ws.cell(r0 + n, c, f); x.font = F(7.5, color=CHAR); x.alignment = Alignment(horizontal='left', vertical='center', indent=1, shrink_to_fit=True)
            ws.merge_cells(start_row=r0 + n, start_column=c, end_row=r0 + n, end_column=c + 1)
            ws.row_dimensions[r0 + n].height = 15
        cnt = f'COUNTIFS({T_D},{dref},{T_M},">0",{T_G},"<>Income",{T_G},"<>")'
        x = ws.cell(r0 + ITEMS + 1, c, f'=IF(MONTH({dref})<>{CM},"",IF({cnt}>{ITEMS},"+"&({cnt}-{ITEMS})&" more that day",""))')
        x.font = F(7.5, True, CORAL); x.alignment = Alignment(horizontal='left', vertical='center', indent=1)
        ws.merge_cells(start_row=r0 + ITEMS + 1, start_column=c, end_row=r0 + ITEMS + 1, end_column=c + 1)
        ws.row_dimensions[r0].height = 20; ws.row_dimensions[r0 + ITEMS + 1].height = 13
        ws.conditional_formatting.add(dref, FormulaRule(formula=[f'MONTH({dref})<>{CM}'], font=Font(name=FONT, color='D3CBBE')))
        rng = f'{L(c)}{r0 + 1}:{L(c)}{r0 + ITEMS}'
        ws.conditional_formatting.add(rng, FormulaRule(formula=[f'LEFT({L(c)}{r0 + 1},1)="●"'], font=Font(name=FONT, color='9A7550')))
        ws.conditional_formatting.add(rng, FormulaRule(formula=[f'LEFT({L(c)}{r0 + 1},1)="▲"'], font=Font(name=FONT, color='5F7A57')))
CALEND = 10 + 6 * (ITEMS + 2)
B.text(ws, CALEND + 1, 2, 'Every expense you log in Transactions shows on its day (up to 4 per day, then "+ more"). Amounts in your currency.',
       8.5, False, MUTED, w=14, italic=True)
B.protect(ws)

# ================================================================== Goals & Sinking Funds
ws = S['Goals & Sinking Funds']
B.page(ws, 'Goals & sinking funds', 'Link each goal to a savings category: every payment you log in Transactions fills its bar.',
       {2: 27, 3: 13, 4: 20, 5: 11, 6: 12, 7: 11, 8: 11, 9: 18, 10: 11, 11: 24}, ncols=11, nrows=50)
B.th(ws, 8, 2, 'GOAL'); B.th(ws, 8, 3, 'TYPE'); B.th(ws, 8, 4, 'LINKED CATEGORY'); B.th(ws, 8, 5, 'Target', 1, 'right')
B.th(ws, 8, 6, 'Target date', 1, 'right'); B.th(ws, 8, 7, 'Had at start', 1, 'right'); B.th(ws, 8, 8, 'Saved now', 1, 'right')
B.th(ws, 8, 9, 'PROGRESS'); B.th(ws, 8, 10, 'Per month', 1, 'right'); B.th(ws, 8, 11, 'STATUS')
GOALS = [('Emergency fund: 3 months', 'Goal', 'Emergency fund', 6000, dt.datetime(2027, 6, 30), 1200),
         ('Summer holiday', 'Sinking fund', 'Holiday fund', 1500, dt.datetime(2027, 7, 1), 250),
         ('Christmas presents', 'Sinking fund', 'Christmas fund', 600, dt.datetime(2026, 12, 1), 0),
         ('Credit card paid off', 'Debt', 'Extra debt payments', 2400, dt.datetime(2027, 9, 30), 0),
         ('First investing pot', 'Goal', 'Investing', 2500, dt.datetime(2026, 12, 31), 400)]
G0 = 9; GN = 10
for i in range(GN):
    r = G0 + i
    g = GOALS[i] if i < len(GOALS) else (None,) * 6
    B.inp(ws, r, 2, g[0]); B.inp(ws, r, 3, g[1]); B.inp(ws, r, 4, g[2]); B.inp(ws, r, 5, g[3], NUM, 'right')
    B.inp(ws, r, 6, g[4], 'mmm yyyy', 'right'); B.inp(ws, r, 7, g[5], NUM, 'right')
    B.fx(ws, r, 8, f'=IF(B{r}="","",N(G{r})+IF(D{r}="",0,SUMIFS({T_A},{T_C},D{r},{T_M},">0")))', NUM, True)
    B.fx(ws, r, 9, f'=IF(OR(B{r}="",N(E{r})=0),"",{bar_f(f"H{r}/E{r}", DSAGE, 12)})', None, align='left', color=DSAGE, size=8)
    B.fx(ws, r, 10, f'=IF(OR(B{r}="",N(E{r})=0,H{r}>=E{r}),"",IF(N(F{r})=0,"",(E{r}-H{r})/MAX(1,(YEAR(F{r})-YEAR(TODAY()))*12+MONTH(F{r})-MONTH(TODAY()))))', NUM)
    B.fx(ws, r, 11, f'=IF(OR(B{r}="",N(E{r})=0),"",IF(H{r}>=E{r},"✓ reached!",TEXT(H{r}/E{r},"0%")&" · "&{M(f"E{r}-H{r}")}&" to go"))', None, align='left')
    ws.row_dimensions[r].height = 24
B.dv(ws, f'C{G0}:C{G0 + GN - 1}', ['Goal', 'Sinking fund', 'Debt'])
B.dv(ws, f'D{G0}:D{G0 + GN - 1}', ref='=' + CATR)
ws.conditional_formatting.add(f'K{G0}:K{G0 + GN - 1}', FormulaRule(formula=[f'LEFT(K{G0},1)="✓"'], font=Font(name=FONT, color=DSAGE, bold=True)))
B.text(ws, 7, 2, f'="Saved towards your goals: "&{M(f"SUM(H{G0}:H{G0 + GN - 1})")}&" of "&{M(f"SUM(E{G0}:E{G0 + GN - 1})")}&"   ·   goals reached: "&COUNTIF(K{G0}:K{G0 + GN - 1},"✓*")',
       9, True, DSAGE, w=8)
B.tip(ws, G0 + GN + 1, 2, 'Sinking fund = money you put aside a little each month for a cost you know is coming (Christmas, car service, a holiday). '
      '"Per month" shows what to put aside from now to reach the target by its date.', 10, 1, 36)
gc = Reference(ws, min_col=2, min_row=G0, max_row=G0 + len(GOALS) - 1)
bar_chart(ws, f'B{G0 + GN + 4}', 'Saved vs target', gc, Reference(ws, min_col=5, max_col=5, min_row=8, max_row=G0 + len(GOALS) - 1),
          w=16, h=7, colors=[SAGE], horizontal=True)
gch = ws._charts[-1]
c2 = BarChart(); c2.add_data(Reference(ws, min_col=8, min_row=8, max_row=G0 + len(GOALS) - 1), titles_from_data=True)
s2 = c2.series[0]; s2.graphicalProperties.solidFill = GOLD; s2.graphicalProperties.line.solidFill = GOLD
gch.series.append(s2); gch.series[0].tx = SeriesLabel(v='Target'); gch.series[1].tx = SeriesLabel(v='Saved now')
B.protect(ws)

# ================================================================== Dashboard
ws = S['Dashboard']
B.page(ws, 'Dashboard', '', {c: 8.6 for c in range(2, 19)}, ncols=18, nrows=110)
ws['B2'] = f'=IF({SR["name"]}="","Your",{SR["name"]}&"\'s")&" budget · "&ROUND({TN}*100,0)&"/"&ROUND({TW}*100,0)&"/"&ROUND({TS_}*100,0)&" · "&{YR}'
ws['B2'].font = F(20, True)
ws['B3'] = f'="Your split: needs "&TEXT({TN},"0%")&" · wants "&TEXT({TW},"0%")&" · savings & debt "&TEXT({TS_},"0%")&"   ·   amounts in "&{CUR}'
ws['B3'].font = F(10, color=MUTED)
picker(ws, 7, DEF_M)
ws['U7'] = '=IFERROR(MATCH(D7,' + MONTHREF + ',0),1)'
DM = 'Dashboard!$U$7'
ws['U8'] = f"=INDEX({YV}!$C${Y0}:$C${Y0 + 11},{DM})"            # income
ws['U9'] = f'={sum_b("Needs", DM)}'; ws['U10'] = f'={sum_b("Wants", DM)}'; ws['U11'] = f'={sum_b("Savings & debt", DM)}'
ws['U12'] = '=U8-U9-U10-U11'
for r in range(7, 13): ws.cell(r, 21).font = F(7, color='C9C2B6')
ws.row_dimensions[8].height = 10
INC, NEED, WANT, SAV, LEFT = 'Dashboard!$U$8', 'Dashboard!$U$9', 'Dashboard!$U$10', 'Dashboard!$U$11', 'Dashboard!$U$12'
for r, h in [(9, 22), (10, 30), (11, 18), (12, 8), (13, 22), (14, 30), (15, 18)]: ws.row_dimensions[r].height = h
B.hero(ws, 9, 2, 7, 7, '="LEFT TO SPEND IN "&UPPER(D7)', f'={M(LEFT)}',
       f'=IF({INC}=0,"Add your pay in Settings or Transactions to see your month.",IF({LEFT}<0,"You have gone "&{M("-" + LEFT)}&" past your income this month. Look at wants first.",'
       f'"After needs, wants and "&{M(SAV)}&" to savings and debt. Spend it, or move it to a goal."))',
       '="Income "&' + M(INC) + '&" minus everything logged in "&D7')
B.kpi(ws, 9, 10, 'INCOME', f'={M(INC)}', f'=IF({sum_b("Income", DM)}>0,"logged in "&D7,"expected (Settings)")', accent='6E8BA3')
B.kpi(ws, 9, 14, 'NEEDS', f'=IF({INC}=0,"–",TEXT({NEED}/{INC},"0%"))', f'="target "&TEXT({TN},"0%")&" · "&{M(INC + "*" + TN)}', accent=CHAR, w=4)
B.kpi(ws, 13, 10, 'WANTS', f'=IF({INC}=0,"–",TEXT({WANT}/{INC},"0%"))', f'="target "&TEXT({TW},"0%")&" · "&{M(INC + "*" + TW)}', accent=GOLD)
B.kpi(ws, 13, 14, 'SAVINGS & DEBT', f'=IF({INC}=0,"–",TEXT({SAV}/{INC},"0%"))', f'="target "&TEXT({TS_},"0%")&" · "&{M(INC + "*" + TS_)}', accent=DSAGE, w=4)
ws.row_dimensions[16].height = 10
for r, h in [(17, 22), (18, 30), (19, 18)]: ws.row_dimensions[r].height = h
SAVED_YR = f'{YV}!$F${YT}'
B.kpi(ws, 17, 2, 'SAVED THIS YEAR', f'={M(SAVED_YR)}', f'="savings & debt, Jan to "&LEFT(INDEX({MONTHREF},MAX(1,MAX({T_M}))),3)', accent=DSAGE, w=4)
B.kpi(ws, 17, 6, 'NET WORTH', f'=IF(MAX({NWLAST})=0,"–",{M(LATEST_NW)})',
      f'=IF(MAX({NWLAST})=0,"type it on Year View",IF({LATEST_NW}-{FIRST_NW}>=0,"▲ ","▼ ")&{M(f"ABS({LATEST_NW}-{FIRST_NW})")}&" this year")', accent=GOLD, w=4)
B.kpi(ws, 17, 10, 'MONTHS ON YOUR SPLIT', f'=IF(ABS({TN}+{TW}+{TS_}-1)>0.001,"Check split",COUNTIF({YV}!$K${Y0}:$K${Y0 + 11},"✓*")&" of "&COUNTIF({YV}!$K${Y0}:$K${Y0 + 11},"?*"))',
      f'=IF(ABS({TN}+{TW}+{TS_}-1)>0.001,"your custom split does not add up to 100%","needs and wants under, savings met")', accent=CHAR, w=4)
B.kpi(ws, 17, 14, 'GOALS', f'=TEXT(IFERROR(SUM({GL}!$H${G0}:$H${G0 + GN - 1})/SUM({GL}!$E${G0}:$E${G0 + GN - 1}),0),"0%")',
      f'="saved of "&{M(f"SUM({GL}!$E${G0}:$E${G0 + GN - 1})")}&" in targets"', accent=CORAL, w=4)
# split table
B.section(ws, 21, 2, '="Your split in "&D7', 8)
for j, h in enumerate(['GROUP', '', 'Target %', 'Actual %', 'Target', 'Actual', 'Progress to target', '', '', 'How it went']):
    if h: B.th(ws, 22, 2 + j, h, 2 if j == 0 else (4 if j == 9 else (3 if j == 6 else 1)), 'left' if j in (0, 6, 9) else 'right')
for i, (b_, ref) in enumerate([('Needs', NEED), ('Wants', WANT), ('Savings & debt', SAV)]):
    r = 23 + i
    B.fx(ws, r, 2, b_, None, True, align='left', w=2, color=BCOL[b_] if b_ != 'Wants' else '9A7550')
    B.fx(ws, r, 4, f'={TGT[b_]}', '0%'); B.fx(ws, r, 5, f'=IF({INC}=0,0,{ref}/{INC})', '0%', True)
    B.fx(ws, r, 6, f'={INC}*{TGT[b_]}', NUM); B.fx(ws, r, 7, f'={ref}', NUM, True)
    B.fx(ws, r, 8, f'=IF(F{r}=0,"",{bar_f(f"G{r}/F{r}", BCOL[b_], 16)})', None, align='left', w=3, color=BCOL[b_], size=8)
    if b_ == 'Savings & debt':
        B.fx(ws, r, 11, f'=IF(F{r}=0,"",IF(G{r}>=F{r},"✓ target met, "&{M(f"G{r}-F{r}")}&" extra","▼ "&{M(f"F{r}-G{r}")}&" short of target"))', None, align='left', w=4)
    else:
        B.fx(ws, r, 11, f'=IF(F{r}=0,"",IF(G{r}<=F{r},"✓ "&{M(f"F{r}-G{r}")}&" under target","▲ "&{M(f"G{r}-F{r}")}&" over target"))', None, align='left', w=4)
    ws.row_dimensions[r].height = 22
ws.conditional_formatting.add('K23:K25', FormulaRule(formula=['LEFT(K23,1)="▲"'], font=Font(name=FONT, color=CORAL, bold=True)))
ws.conditional_formatting.add('K23:K25', FormulaRule(formula=['LEFT(K23,1)="▼"'], font=Font(name=FONT, color='9A7550', bold=True)))
ws.conditional_formatting.add('K23:K25', FormulaRule(formula=['LEFT(K23,1)="✓"'], font=Font(name=FONT, color=DSAGE, bold=True)))
# next step bar
B.bar(ws, 26, 2, 16, 'NEXT STEP',
      f'=IF(ABS({TN}+{TW}+{TS_}-1)>0.001,"Fix your split in Settings first: your custom split does not add up to 100%.",IF({INC}=0,"Fill in Settings, then log your first transactions.",IF(G24>F24,"Wants are "&{M("G24-F24")}&" over target in "&D7&". Pause one want this week.",'
      f'IF(G23>F23,"Needs are "&{M("G23-F23")}&" over target in "&D7&". Check one bill you could switch or cut.",IF(G25<F25,"Move "&{M("F25-G25")}&" to savings or debt to hit your "&TEXT(D25,"0%")&".",'
      f'"You are on your split in "&D7&". Move what is left to a goal.")))))')
# top categories helper (hidden V:W): one row per Settings category
for i in range(NCATROWS):
    r = 7 + i; sr = C0 + i
    ws.cell(r, 22, f'=IF(OR(Settings!$C${sr}="Needs",Settings!$C${sr}="Wants"),SUMIFS({T_A},{T_C},Settings!$B${sr},{T_M},{DM}),0)+IF(Settings!$B${sr}="",0,{NCATROWS - i}/1000000)').font = F(7, color='C9C2B6')
for col in 'TUVW': ws.column_dimensions[col].hidden = True
TOP0 = 30
B.section(ws, TOP0 - 2, 2, '="Top spending in "&D7', 6)
B.th(ws, TOP0 - 1, 2, 'CATEGORY', 3); B.th(ws, TOP0 - 1, 5, 'Group', 1); B.th(ws, TOP0 - 1, 6, 'Spent', 1, 'right'); B.th(ws, TOP0 - 1, 7, 'Plan', 1, 'right')
for n in range(8):
    r = TOP0 + n
    mt = f'MATCH(LARGE(Dashboard!$V$7:$V${6 + NCATROWS},{n + 1}),Dashboard!$V$7:$V${6 + NCATROWS},0)'
    B.fx(ws, r, 2, f'=IF(LARGE(Dashboard!$V$7:$V${6 + NCATROWS},{n + 1})<0.5,"",INDEX({CATR},{mt}))', None, align='left', w=3)
    B.fx(ws, r, 5, f'=IF(B{r}="","",INDEX({GRPR},{mt}))', None, align='left')
    B.fx(ws, r, 6, f'=IF(B{r}="",0,ROUND(LARGE(Dashboard!$V$7:$V${6 + NCATROWS},{n + 1}),2))', NUM, True)
    B.fx(ws, r, 7, f'=IF(B{r}="","",N(INDEX({PLANR},{mt})))', NUM)
bar_chart(ws, f'I{TOP0 - 2}', '="Top spending in "&D7', Reference(ws, min_col=2, min_row=TOP0, max_row=TOP0 + 7),
          Reference(ws, min_col=6, min_row=TOP0, max_row=TOP0 + 7), w=15.2, h=6.6, horizontal=True, legend=False, colors=[GOLD], titles_from_data=False)
ws._charts[-1].title = 'Top spending this month'
ws._charts[-1].y_axis.scaling.orientation = 'minMax'; ws._charts[-1].x_axis.scaling.orientation = 'maxMin'
# chart data: split table (rows 23-25) + month table
SPL0 = 41
cats = Reference(ws, min_col=2, min_row=23, max_row=25)
bar_chart(ws, f'B{SPL0}', 'Target vs actual split this month', cats, Reference(ws, min_col=6, max_col=7, min_row=22, max_row=25),
          w=12.5, h=7.4, colors=[SAGE, CHAR])
ch = ws._charts[-1]; ch.series[0].tx = SeriesLabel(v='Target'); ch.series[1].tx = SeriesLabel(v='Actual')
from openpyxl.chart.series import DataPoint
for k, col in enumerate([CHAR, GOLD, DSAGE]):
    p = DataPoint(idx=k); p.graphicalProperties.solidFill = col; p.graphicalProperties.line.solidFill = col; ch.series[1].dPt.append(p)
doughnut(ws, f'K{SPL0}', 'How your spending split', Reference(ws, min_col=2, min_row=23, max_row=25),
         Reference(ws, min_col=7, min_row=22, max_row=25), w=10.5, h=7.4, colors=[CHAR, GOLD, DSAGE])
MT0 = 60
B.section(ws, MT0 - 2, 2, 'Month by month', 8)
for j, h in enumerate(['MONTH', 'Income', 'Needs', 'Wants', 'Savings & debt', 'Left over', 'Savings growth', 'Net worth']):
    B.th(ws, MT0 - 1, 2 + j, h, 1, 'left' if j == 0 else 'right')
for i in range(12):
    r = MT0 + i
    B.fx(ws, r, 2, MONTHS[i][:3], None, True, align='left')
    for j, col in enumerate('CDEFG'):
        B.fx(ws, r, 3 + j, f'={YV}!{col}{Y0 + i}', NUM)
    B.fx(ws, r, 8, f'={YV}!E{N0 + i}', NUM); B.fx(ws, r, 9, f'=IF({YV}!H{N0 + i}="","",{YV}!H{N0 + i})', NUM, True)
mc_ = Reference(ws, min_col=2, min_row=MT0, max_row=MT0 + 11)
bar_chart(ws, f'K{MT0 - 2}', 'Needs, wants and savings by month', mc_, Reference(ws, min_col=4, max_col=6, min_row=MT0 - 1, max_row=MT0 + 11),
          w=12.0, h=7.4, colors=[CHAR, GOLD, DSAGE], stacked=True)
line_chart(ws, f'B{MT0 + 14}', 'Savings growth and net worth', mc_,
           [Reference(ws, min_col=8, min_row=MT0 - 1, max_row=MT0 + 11), Reference(ws, min_col=9, min_row=MT0 - 1, max_row=MT0 + 11)],
           w=12.5, h=7.4, colors=[DSAGE, GOLD])
bar_chart(ws, f'K{MT0 + 14}', 'Income vs left over', mc_, Reference(ws, min_col=3, max_col=3, min_row=MT0 - 1, max_row=MT0 + 11),
          w=12.0, h=7.4, colors=['C9B79C'])
lc = ws._charts[-1]
c3 = BarChart(); c3.add_data(Reference(ws, min_col=7, min_row=MT0 - 1, max_row=MT0 + 11), titles_from_data=True)
s3 = c3.series[0]; s3.graphicalProperties.solidFill = DSAGE; s3.graphicalProperties.line.solidFill = DSAGE
lc.series.append(s3)
B.text(ws, MT0 + 30, 2, 'Way of Wealth Studio · joel@wayofwealthcoaching.com · use the tabs along the bottom to move around', 8.5, False, MUTED, w=16)
B.protect(ws)

# ================================================================== Monthly Money Check-in
ws = S['Monthly Money Check-in']
B.page(ws, 'Monthly Money Check-in', 'Once a month, 15 minutes: see your month in plain words, then answer 5 questions. No AI needed.',
       {c: 9 for c in range(2, 17)}, ncols=16, nrows=60)
picker(ws, 7, DEF_M, note=False)
B.text(ws, 7, 7, '="Showing "&D7&" "&' + YR + '&". Pick another month to look back."', 9, False, MUTED, w=10, indent=1)
H = {}
helpers = [('m', '=IFERROR(MATCH(D7,' + MONTHREF + ',0),1)'),
           ('inc', f"=INDEX({YV}!$C${Y0}:$C${Y0 + 11},R8)"),
           ('need', f'={sum_b("Needs", "R8")}'), ('want', f'={sum_b("Wants", "R8")}'), ('sav', f'={sum_b("Savings & debt", "R8")}'),
           ('left', '=R9-R10-R11-R12'),
           ('maxover', '=IF(MAX($T$8:$T$37)>0.5,MAX($T$8:$T$37),0)'),
           ('overcat', f'=IF(R14=0,"",INDEX({CATR},MATCH(MAX($T$8:$T$37),$T$8:$T$37,0)))'),
           ('nover', '=COUNTIF($T$8:$T$37,">0.5")'),
           ('goal', f'=IFERROR(INDEX({GL}!$B${G0}:$B${G0 + GN - 1},1),"")'),
           ('gpct', f'=IFERROR({GL}!$H${G0}/{GL}!$E${G0},0)'),
           ('gleft', f'=IFERROR({GL}!$E${G0}-{GL}!$H${G0},0)')]
for i, (k, f) in enumerate(helpers):
    r = 8 + i; H[k] = f'$R${r}'
    ws.cell(r, 17, k).font = F(7, color='C9C2B6'); ws.cell(r, 18, f).font = F(7, color='C9C2B6')
for i in range(NCATROWS):
    sr = C0 + i
    ws.cell(8 + i, 20, f'=IF(OR(Settings!$C${sr}="Needs",Settings!$C${sr}="Wants"),SUMIFS({T_A},{T_C},Settings!$B${sr},{T_M},$R$8)-N(Settings!$D${sr}),-1E+99)-{i}/1000000').font = F(7, color='C9C2B6')
for col in 'QRST': ws.column_dimensions[col].hidden = True
ws.row_dimensions[8].height = 10
B.section(ws, 9, 2, 'Your month in plain words', 8)
B.text(ws, 9, 11, 'One cell, ready to copy: click it, copy, paste.', 8.5, False, MUTED, w=6, align='right', italic=True)
pct = lambda x: f'TEXT(IF({H["inc"]}=0,0,{x}/{H["inc"]}),"0%")'
summ = (f'=IF({H["inc"]}+{H["need"]}+{H["want"]}+{H["sav"]}=0,"Log some income and spending for this month and it appears here in plain words.",'
        f'"In "&D7&" you earned "&{M(H["inc"])}&". You spent "&{M(H["need"])}&" on needs ("&{pct(H["need"])}&", target "&TEXT({TN},"0%")&"), "'
        f'&{M(H["want"])}&" on wants ("&{pct(H["want"])}&", target "&TEXT({TW},"0%")&") and put "&{M(H["sav"])}&" towards savings and debt ("&{pct(H["sav"])}&", target "&TEXT({TS_},"0%")&"). "'
        f'&IF({H["maxover"]}>0,"Your biggest overspend was "&LOWER({H["overcat"]})&", "&{M(H["maxover"])}&" over plan"&IF({H["nover"]}>1," ("&{H["nover"]}&" categories went over)","")&". ","Every needs and wants category stayed within plan. ")'
        f'&IF({H["left"]}>=0,"You have "&{M(H["left"])}&" left. ","You went "&{M("-" + H["left"])}&" past your income. ")'
        f'&IF({H["goal"]}="","",IF({H["gleft"]}<=0,"Goal reached: "&{H["goal"]}&".",{H["goal"]}&" is "&TEXT({H["gpct"]},"0%")&" of the way there, "&{M(H["gleft"])}&" to go."))&"")')
B.box(ws, 10, 2, 16, 9, GOLDT, 'E6D9B5')
summ = '=IF(ABS(' + TN + '+' + TW + '+' + TS_ + '-1)>0.001,"(Check your split: your custom split does not add up to 100%.) ","")&' + summ[1:]
c = B.text(ws, 10, 2, summ, 11.5, False, '4A3F30', w=8, h=7, indent=1)
c.alignment = Alignment(wrap_text=True, vertical='center', indent=1)
for r, h in [(10, 22), (11, 30), (12, 22), (13, 8), (14, 22), (15, 30), (16, 22)]: ws.row_dimensions[r].height = h
B.kpi(ws, 10, 11, 'YOU EARNED', f'={M(H["inc"])}', '="income this month"', accent='6E8BA3')
B.kpi(ws, 10, 14, 'NEEDS', f'={pct(H["need"])}', f'="target "&TEXT({TN},"0%")', accent=CHAR)
B.kpi(ws, 14, 11, 'WANTS', f'={pct(H["want"])}', f'="target "&TEXT({TW},"0%")', accent=GOLD)
B.kpi(ws, 14, 14, 'SAVINGS & DEBT', f'={pct(H["sav"])}', f'="target "&TEXT({TS_},"0%")', accent=DSAGE)
for r in (17, 18): ws.row_dimensions[r].height = 6
B.section(ws, 19, 2, 'Biggest overspends', 6)
B.th(ws, 20, 2, 'CATEGORY', 3); B.th(ws, 20, 5, 'Over plan by', 2, 'right')
for n in range(3):
    r = 21 + n
    v = f'LARGE($T$8:$T$37,{n + 1})'
    B.fx(ws, r, 2, f'=IF({v}<0.5,IF({n}=0,"Nothing over plan this month","") ,INDEX({CATR},MATCH({v},$T$8:$T$37,0)))', None, align='left', w=3)
    B.fx(ws, r, 5, f'=IF({v}<0.5,"",{M(v)})', None, True, align='right', w=2, color=CORAL)
B.section(ws, 19, 9, 'Your split this month', 8)
B.th(ws, 20, 9, 'GROUP', 2); B.th(ws, 20, 11, 'Target', 2, 'right'); B.th(ws, 20, 13, 'Actual', 2, 'right'); B.th(ws, 20, 15, 'Gap', 2, 'right')
for n, (b_, k) in enumerate([('Needs', 'need'), ('Wants', 'want'), ('Savings & debt', 'sav')]):
    r = 21 + n
    B.fx(ws, r, 9, b_, None, True, align='left', w=2)
    B.fx(ws, r, 11, f'={M(H["inc"] + "*" + TGT[b_])}', None, w=2); B.fx(ws, r, 13, f'={M(H[k])}', None, w=2)
    B.fx(ws, r, 15, f'={M(H[k] + "-" + H["inc"] + "*" + TGT[b_])}', None, True, w=2)
ws.row_dimensions[24].height = 12
B.section(ws, 25, 2, 'Five questions for your month', 12)
B.text(ws, 26, 2, 'Read the summary first. Answer in a line or two. Honest beats perfect.', 9.5, False, MUTED, w=15, italic=True)
B.th(ws, 27, 2, 'QUESTION', 6); B.th(ws, 27, 8, 'YOUR ANSWER', 9)
QS = [('Which want this month was worth it, and which was not?',
       'Worth it: dinner with the old team. Not worth it: the second online order I never opened.'),
      ('Where did your needs grow without you choosing it?', 'Energy went up in the cold snap, and rent rose in September.'),
      ('="What is your "&TEXT(Settings!$C$22,"0%")&" for, in one sentence?"', 'Three months of bills in the bank, so a bad month is just a bad month.'),
      ('If you broke the split, what was going on that week?', 'Christmas shopping in one go when I was tired. Next year: a list in November.'),
      ("What is one small habit you'll try next month?", 'Check the calendar tab every Sunday with a cup of tea.')]
for i, (qq, a) in enumerate(QS):
    r = 28 + i
    c = B.fx(ws, r, 2, qq, None, True, None, 'left', 6); c.alignment = Alignment(wrap_text=True, vertical='center', indent=1)
    cc = B.inp(ws, r, 8, a, None, 'left', w=9); cc.alignment = Alignment(wrap_text=True, vertical='center', indent=1)
    ws.row_dimensions[r].height = 44
B.tip(ws, 34, 2, 'Want a second opinion? Copy your summary and these questions into any AI assistant you use (ChatGPT, Gemini, Copilot) '
      'and ask it to reply like a kind, honest money coach.', 15, 1, 34)
B.text(ws, 35, 2, 'Optional. Everything on this tab works on its own, with no AI and no internet: the summary is built by formulas from your own transactions.',
       8.5, False, MUTED, w=15, italic=True)
B.protect(ws)

# ================================================================== Start Here
ws = S['Start Here']
B.page(ws, 'Start here', 'Set up in 10 minutes. Five steps, written out. No formulas to touch.', {2: 7, 3: 100, 4: 3}, ncols=3, nrows=40)
B.box(ws, 7, 2, 7, 3, GOLDT, GOLDT)
B.text(ws, 7, 2, '=IF(Settings!$C$7="","Two files: EXAMPLE (filled in) shows a made-up year so you can see every tab working. BLANK (start here) is yours.",'
       '"You are looking at the EXAMPLE file: a made-up year for Sam. Look around, then open the BLANK (start here) file for your own numbers.")',
       10, True, '6B5B45', w=2, indent=1)
ws.row_dimensions[7].height = 40
steps = [('1', 'Settings. Pick your currency symbol and your split (50/30/20, 70/20/10, 60/20/20 or your own custom split). Type the year, your usual take-home pay '
               'and your savings at the start of the year.'),
         ('2', 'Settings, lower down. Check the categories: rename, add or delete them, put each in a group (Income, Needs, Wants, Savings & debt) '
               'and type a monthly plan for each.'),
         ('3', 'Transactions. Log every payment in and out: date, what, category, amount. Any order is fine. The group and month fill in for you, '
               'and a ✕ shows if a category is missing.'),
         ('4', 'Pick a month at the top of the Dashboard, Monthly Budget, Calendar or Check-in. See your split, what is left to spend, every expense on its day '
               'and your goals filling up. Once a month, type what you own and owe on Year View for your net worth.'),
         ('5', 'Once a month, open the Monthly Money Check-in: read your month in plain words and answer 5 short questions. Then start the next month: '
               'same file, all 12 months in one place.')]
for i, (n, t) in enumerate(steps):
    r = 9 + i * 2
    B.box(ws, r, 2, r, 3); B.text(ws, r, 2, n, 18, True, GOLD, align='center'); B.text(ws, r, 3, t, 10.5, indent=1)
    ws.row_dimensions[r].height = 50; ws.row_dimensions[r + 1].height = 6
B.tip(ws, 20, 2, 'Colours: pale yellow = type or pick here. White = worked out for you (locked so nothing breaks; Excel: Review > Unprotect Sheet, no password). '
      '■ needs, ● wants, ▲ savings & debt.', 2, 1, 40)
B.tip(ws, 22, 2, 'Works in Microsoft Excel (2016 or newer, no Microsoft 365 needed) and Google Sheets. No macros, no add-ins. Google Sheets: upload the .xlsx to '
      'Google Drive, open it, choose File > Save as Google Sheets, and move between tabs with the tab bar along the bottom.', 2, 1, 44)
B.tip(ws, 24, 2, 'Any currency and any Excel language: change the symbol on Settings and every card, summary and calendar follows, using your computer\'s own number separators (e.g. 1.234 or 1,234). Questions: joel@wayofwealthcoaching.com', 2, 1, 40)
B.text(ws, 26, 2, 'Way of Wealth Studio', 9, True, GOLD, w=2)
B.protect(ws)

for w_ in B.wb.worksheets:
    for c in w_._charts:
        c.roundedCorners = False
        if c.legend is not None: c.legend.overlay = False
        if hasattr(c, 'x_axis') and c.tagname in ('barChart', 'lineChart'): c.x_axis.tickLblPos = 'low'

# ================================================================== save
TXP = os.environ.get('TXROWS')
AREAS = {'Dashboard': f'A1:R{MT0 + 31}', 'Start Here': 'A1:D27', 'Settings': f'A1:G{C1 + 3}', 'Transactions': f'A1:I{TX0 + 39}',
         'Monthly Budget': 'A1:S42', 'Calendar': f'A1:P{CALEND + 2}', 'Goals & Sinking Funds': f'A1:L{G0 + GN + 20}',
         'Year View': f'A1:O{N0 + 30}', 'Monthly Money Check-in': 'A1:Q36'}
if TXP:
    a_, b_ = TXP.split(':'); AREAS['Transactions'] = f'A{a_}:I{b_}'
orig_save = B.wb.save
B.wb.save = lambda p: None
B.save(OUT, AREAS)
if TXP:
    S['Transactions'].print_title_rows = '8:8'
for w_ in B.wb.worksheets:
    w_.oddFooter.center.text = 'Way of Wealth Studio  ·  50/30/20 Budget Spreadsheet'
    w_.oddFooter.center.size = 8
B.wb.active = 1 if BLANK else 0
if BLANK:
    for _w in B.wb.worksheets: _w.sheet_view.tabSelected = False
    B.wb.worksheets[1].sheet_view.tabSelected = True
orig_save(OUT)
print('saved', OUT, 'tx rows', len(rows))
