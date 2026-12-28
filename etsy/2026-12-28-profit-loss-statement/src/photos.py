"""10 listing photos for the Profit and Loss Statement Spreadsheet (2000x2000 JPG q90), 28 Dec 2026.
No verified slot-by-slot recipe for this product type (Etsy pages for the top P&L listings could not be read this run), so the
slot order follows the shop's Photo Blueprint (etsy-growth skill) and the Moving In Together standard:
1 cover, 2 everything included, 3 dashboard + callouts, 4 the printable statement, 5 monthly P&L, 6 quarters vs last year,
7 transactions + phone, 8 any currency, 9 monthly check-in, 10 Sheets + Excel and 5 reasons.
House look = Moving In Together (cream studio, Playfair headline, gold italic subtitle, sparkles, WAY OF WEALTH STUDIO footer).
Scenes: etsy/lib/scenes (reused, 0 new AI images). Screens: real 600-dpi LibreOffice renders of the EXAMPLE file.
Every figure typeset in a photo is read from the recalculated file. Run: python3 photos.py [n ...]"""
import os, sys
from PIL import Image, ImageDraw
from openpyxl import load_workbook
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *  # noqa
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '2026-12-23-50-30-20-budget', 'src'))

P = os.path.join(KIT, 'photos'); os.makedirs(P, exist_ok=True)
tabs(EXAMPLE, 'ex1')
T = lambda n: tab('ex1', n)
DASH, START, SETT, TX, PLS, MPL, QY, CHK = range(1, 9)
V = load_workbook(EXAMPLE, data_only=True)
INKS = (92, 78, 62)
LAPZ = (110, 400, 1750, 2040)


def lap_zoom():
    import numpy as np
    im = scene('laptop_large').crop(LAPZ).resize((S, S), Image.LANCZOS)
    a = np.array(im); a[:, 1940:] = a[:, 1939:1940]; return Image.fromarray(a)


def cut_laptop(img, box):
    import numpy as np
    from scipy import ndimage
    c = img.crop(box); a = np.array(c).astype(int)
    neutral = ((a.max(2) - a.min(2)) < 12) & (a.mean(2) < 242)
    d = neutral | (a.max(2) < 100)
    d = ndimage.binary_opening(d, iterations=2)
    lab, n = ndimage.label(d); sizes = ndimage.sum(d, lab, range(1, n + 1)); d = lab == (1 + int(np.argmax(sizes)))
    d = ndimage.binary_closing(d, iterations=6); d = ndimage.binary_fill_holes(d)
    m = Image.fromarray((d * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.2))
    c = c.convert('RGBA'); c.putalpha(m); return c


def variant_tab(name, edits, n=1):
    from PIL import ImageChops
    out = render_variant(EXAMPLE, name, edits, [n], dpi=600)
    im = Image.open(out[n]).convert('RGB')
    return im.crop(ImageChops.difference(im, Image.new('RGB', im.size, (255, 255, 255))).getbbox())


def badge(im, cx, cy, r, lines):
    sh = Image.new('L', im.size, 0); ImageDraw.Draw(sh).ellipse((cx - r, cy - r + 12, cx + r, cy + r + 12), fill=90)
    im.paste((150, 115, 70), (0, 0), sh.filter(ImageFilter.GaussianBlur(16)))
    d = ImageDraw.Draw(im)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 251, 246), outline=GOLD, width=7)
    d.ellipse((cx - r + 16, cy - r + 16, cx + r - 16, cy + r - 16), outline=(226, 205, 170), width=2)
    f0, f1 = pf(int(r * .36)), inter(int(r * .2), 'SemiBold')
    hh = int(r * .36 * 1.2) + int(r * .2 * 1.25) * (len(lines) - 1)
    y = cy - hh / 2 - 6
    center(d, y, lines[0], f0, INK, cx); y += int(r * .36 * 1.25)
    for ln in lines[1:]:
        center(d, y, ln, f1, GOLD_D, cx); y += int(r * .2 * 1.25)


def dark_box(im, box, text, sub=None):
    x0, y0, x1, y1 = box
    sh = Image.new('L', im.size, 0); ImageDraw.Draw(sh).rounded_rectangle((x0, y0 + 14, x1, y1 + 14), 26, fill=110)
    im.paste((90, 70, 45), (0, 0), sh.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(im); d.rounded_rectangle(box, 26, fill=(42, 38, 32), outline=GOLD, width=3)
    cx = (x0 + x1) / 2
    if sub:
        center(d, y0 + 26, text, inter(46, 'Bold'), (255, 248, 236), cx); center(d, y0 + 92, sub, pfi(38), (226, 200, 160), cx)
    else:
        center(d, (y0 + y1) / 2 - 30, text, inter(46, 'Bold'), (255, 248, 236), cx)


def pills(im, y, labels, f=None, gap=24, h=72, solid=False):
    d = ImageDraw.Draw(im); f = f or inter(36, 'SemiBold')
    ws = [tw(d, t, f) + 70 for t in labels]; x = S / 2 - (sum(ws) + gap * (len(ws) - 1)) / 2
    for t, w in zip(labels, ws):
        if solid: pill(im, (x, y, x + w, y + h), t, f, fill=GOLD, border=GOLD, tc=(255, 255, 255), bw=1)
        else: pill(im, (x, y, x + w, y + h), t, f)
        x += w + gap


def bottom_line(im, text, y=1800, f=None):
    card(im, (150, y, 1898, y + 92), r=45, shadow=40)
    d = ImageDraw.Draw(im); f = f or pfi(46)
    while tw(d, text, f) > 1680: f = pfi(f.size - 2)
    center(d, y + 14, text, f, GOLD_D)


def white_boxes(src, top_frac=0.45, minw=300, minh=150):
    import numpy as np
    from scipy import ndimage
    a = np.array(src).astype(int); lab, _ = ndimage.label(a.min(2) >= 252); out = []
    for sl in ndimage.find_objects(lab):
        if sl[0].stop - sl[0].start > minh and sl[1].stop - sl[1].start > minw and sl[0].start < top_frac * a.shape[0]:
            out.append((sl[1].start, sl[0].start, sl[1].stop, sl[0].stop))
    return sorted(out, key=lambda b: (b[1], b[0]))


def phone_dash(aspect=0.465, src=None):
    """phone screen = one column of the real Dashboard KPI cards (white boxes), filling the screen top to bottom"""
    src = src or T(DASH)
    wb = [b for b in white_boxes(src, 0.3) if b[2] - b[0] > 0.18 * src.width]
    cards = [src.crop((b[0] - 6, b[1] - 12, b[2] + 6, b[3] + 6)) for b in wb]
    W = max(c.width for c in cards)
    cards = [pad(c, c.width / c.height) if c.width == W else c.resize((W, round(c.height * W / c.width)), Image.LANCZOS) for c in cards]
    c = stack(cards[:7] + [Image.new('RGB', (W, 70), SHEETBG)], gap=14)
    return pad(c, aspect, align='center')


# ------------------------------------------------------------------ 1 cover
def p01():
    im = lap_zoom()
    shot = fcrop(T(DASH), 0, 0, 1.0, 0.31)
    TRANS.clear(); im, _ = comp(im, [(shot, 'tab')])
    d = ImageDraw.Draw(im)
    spaced(d, S / 2, 46, 'EXCEL  AND  GOOGLE  SHEETS', inter(38, 'SemiBold'), GOLD_D, 7)
    title(im, 'Profit & Loss Statement', 'See what your business really keeps', y=92, hs=150, ss=60, gap=22)
    badge(im, 238, 760, 168, ['Monthly', 'quarterly', 'and yearly'])
    badge(im, 238, 1130, 168, ['Print', 'it for your', 'accountant'])
    dark_box(im, (1240, 1430, 1930, 1590), 'No Microsoft 365 needed', 'Excel 2016+ or free Google Sheets')
    card(im, (330, 1712, 1718, 1806), r=47, shadow=40)
    d = ImageDraw.Draw(im)
    center(d, 1722, 'Any currency  ·  any small business', inter(44, 'SemiBold'), INK)
    footer(im)
    return im


# ------------------------------------------------------------------ 2 everything included
def p02():
    im = background()
    title(im, 'Everything Included', '8 tabs, one job each', y=60, hs=118, ss=62)
    lap = scene('laptop_large')
    lap, _ = comp(lap, [(fcrop(T(START), 0, 0, 1, 0.69), 'tab')])
    dev = cut_laptop(lap, (200, 660, 1850, 1720)); dev = dev.crop(dev.getbbox())
    k = 1060 / dev.width; dev = dev.resize((int(dev.width * k), int(dev.height * k)), Image.LANCZOS)
    paste_shadow(im, dev, (S - dev.width - 30, 560))
    rows = [('Dashboard', '9 cards, 5 charts, any period'), ('Start Here', '5 written steps'), ('Settings', 'Name, currency, categories'),
            ('Transactions', 'Your P&L line fills in'), ('P&L Statement', 'Prints on one page'), ('Monthly P&L', '12 months side by side'),
            ('Quarters & Year', 'Q1 to Q4 vs last year'), ('Check-in', 'Your month in plain words')]
    top = 380; h = 140; g = 26; x0 = 80; cw = 820
    for i, (a_, b_) in enumerate(rows):
        y0 = top + i * (h + g)
        pill(im, (x0, y0, x0 + cw, y0 + h), None, None, r=36)
        number_disc(im, x0 + 68, y0 + h / 2, i + 1, r=40)
        d = ImageDraw.Draw(im)
        d.text((x0 + 134, y0 + 16), a_, font=pf(50), fill=INK)
        d.text((x0 + 134, y0 + 80), b_, font=pfi(38), fill=INKS)
    gold_label(im, 1440, 1460, 'Plus a filled EXAMPLE file and a BLANK file', f=inter(36, 'Bold'), h=66)
    d = ImageDraw.Draw(im)
    center(d, 1560, 'Start Here tab shown on the screen', pfi(42), GOLD_D, 1440)
    footer(im)
    return im


# ------------------------------------------------------------------ 3 dashboard + callouts
def p03():
    im = lap_zoom()
    X0, Y0, X1, Y1 = 0, 0.0, 1.0, 0.465
    src = T(DASH); shot = fcrop(src, X0, Y0, X1, Y1)
    TRANS.clear(); im, _ = comp(im, [(shot, 'tab')])
    tx0, ty0, sc, pl, pt = TRANS[0]
    P_ = lambda fx, fy: (tx0 + ((fx - X0) * src.width + pl) * sc, ty0 + ((fy - Y0) * src.height + pt) * sc)
    title(im, 'Profit Dashboard', 'Pick a month, a quarter or the year', y=34, hs=118, ss=60, gap=6)
    for cx, t, (px, py) in [(430, 'Net profit, in words', P_(0.2, 0.12)), (1120, 'Margins worked out', P_(0.73, 0.165))]:
        b = gold_label(im, cx, 300, t, f=inter(36, 'Bold'), h=66)
        leader(im, [(cx, b[3]), (cx, b[3] + 30), (px, b[3] + 30), (px, py)])
    dv = V['Dashboard']
    card(im, (150, 1560, 1898, 1720), r=40, shadow=40)
    d = ImageDraw.Draw(im)
    center(d, 1578, f'Example year: {dv["B10"].value} net profit, {dv["B18"].value} margin', pf(60), INK)
    center(d, 1652, 'Where each sale went, biggest costs and 5 charts', pfi(42), GOLD_D)
    footer(im)
    return im


# ------------------------------------------------------------------ 4 printable statement (tablet)
def p04():
    im = background()
    title(im, 'Your P&L Statement', 'Ready to print or send, for any period', y=50, hs=118, ss=58)
    pills(im, 330, ['Month, quarter or year', '% of revenue on every line', 'vs the period before'], f=inter(34, 'SemiBold'))
    src = T(PLS)
    z = fcrop(src, 0.0, 0.135, 1.0, 0.56)
    H_ = 1300; w = round(z.width * H_ / z.height)
    if w > 1640: w = 1640; H_ = round(z.height * w / z.width)
    x0 = (S - w) // 2; y0 = 450
    shot_card(im, z, (x0, y0, x0 + w, y0 + H_))
    bottom_line(im, 'For your accountant, a lender, a landlord or your own records', y=1810)
    footer(im)
    return im


# ------------------------------------------------------------------ 5 monthly P&L
def p05():
    im = lap_zoom()
    src = T(MPL)
    TRANS.clear(); im, _ = comp(im, [(fcrop(src, 0, 0.0, 1.0, 0.62), 'tab')])
    title(im, 'Monthly P&L', 'Every month of the year, line by line', y=40, hs=118, ss=60)
    z = stack([fcrop(src, 0.0, 0.1048, 1.0, 0.117), fcrop(src, 0.0, 0.873, 1.0, 0.962)])
    W_ = 1780; h = round(z.height * W_ / z.width); x0 = (S - W_) // 2; y0 = 1520
    shot_card(im, z, (x0, y0, x0 + W_, y0 + h))
    gold_label(im, S / 2, y0 - 92, 'Zoom: profit before tax, tax set-aside, net profit, margin', f=inter(34, 'Bold'), h=62)
    footer(im)
    return im


# ------------------------------------------------------------------ 6 quarters vs last year
def p06():
    im = background()
    title(im, 'Quarters and Year', 'Q1 to Q4, and how you did against last year', y=60, hs=112, ss=58)
    src = T(QY)
    z1 = fcrop(src, 0.0, 0.0885, 1.0, 0.372)
    z2 = stack([fcrop(src, 0.0, 0.0885, 1.0, 0.101), fcrop(src, 0.0, 0.7505, 1.0, 0.808)])
    w = 1800; x0 = (S - w) // 2; y0 = 300
    h1 = round(z1.height * w / z1.width); shot_card(im, z1, (x0, y0, x0 + w, y0 + h1))
    y2 = y0 + h1 + 110; h2 = round(z2.height * w / z2.width)
    gold_label(im, S / 2, y2 - 80, 'and the bottom line', f=inter(34, 'Bold'), h=62)
    shot_card(im, z2, (x0, y2, x0 + w, y2 + h2))
    qv = V['Quarters & Year']
    r = next(r for r in range(9, 80) if qv.cell(r, 2).value == 'NET PROFIT')
    ch = qv.cell(r, 11).value
    bottom_line(im, f'Example: net profit up {ch:.0%} on last year, worked out for you' if isinstance(ch, (int, float)) else 'Last year column fills in from your totals', y=1790)
    footer(im)
    return im


# ------------------------------------------------------------------ 7 transactions + phone
def p07():
    im = scene('tablet_phone_flowers')
    src = T(TX)
    tabshot = fcrop(src, 0.0, 0.0, 0.72, 0.75)
    im, _ = comp(im, [(pad(tabshot, 819 / 1088), 'tab'), (phone_dash(), 'phone')])
    title(im, 'Log Sales and Costs', 'Pick a category. The P&L line fills in.', y=60, hs=118, ss=62)
    pills(im, 340, ['Dropdown categories', 'Cost of sales or running cost: auto', 'Any order'], f=inter(34, 'SemiBold'))
    bottom_line(im, '1,200 rows for the year. Your figures on your phone too.', y=1808)
    footer(im)
    return im


# ------------------------------------------------------------------ 8 any currency
def p08():
    im = lap_zoom()
    eur = variant_tab('cur_eur', [('Settings', 'C10', '€'), ('P&L Statement', 'D7', 'Q4 (Oct-Dec)')], n=5)
    gbp = variant_tab('cur_gbp', [('Settings', 'C10', '£')], n=1)
    TRANS.clear(); im, _ = comp(im, [(fcrop(eur, 0, 0.135, 1.0, 0.6), 'tab')])
    ph, _ = comp(scene('phone_large'), [(phone_dash(src=gbp), 'phone')])
    phone = cut_device(ph, (720, 590, 1330, 1860))
    phone = phone.resize((int(phone.width * .58), int(phone.height * .58)), Image.LANCZOS)
    paste_shadow(im, phone, (50, 1660 - phone.height))
    y = title(im, 'Works With Any Currency', 'Type your symbol once: every amount follows', y=24, hs=104, ss=54, gap=20)
    pills(im, y + 4, ['$', '£', '€', '₹', 'A$', 'C$', 'R', 'kr', '¥', '+ your own'], f=inter(34, 'Bold'), gap=14, h=60)
    bottom_line(im, 'Laptop: Q4 statement in euros. Phone: the year in pounds.', y=1730)
    footer(im, y=1958)
    return im


# ------------------------------------------------------------------ 9 monthly check-in
def p09():
    im = lap_zoom()
    src = T(CHK)
    TRANS.clear(); im, _ = comp(im, [(fcrop(src, 0, 0.17, 1.0, 0.9), 'tab')])
    y = title(im, 'Monthly Check-in', 'See your business month in plain words', y=24, hs=116, ss=60, gap=16)
    d = ImageDraw.Draw(im)
    spaced(d, S / 2, y + 6, 'PLUS 5 GUIDED REFLECTION QUESTIONS', inter(32, 'SemiBold'), GOLD_D, 5)
    bottom_line(im, 'Which job paid best for the time? Which cost would you not pay again?', y=1730)
    footer(im, y=1958)
    return im


# ------------------------------------------------------------------ 10 Sheets + Excel, 5 reasons
def p10():
    im = background()
    title(im, 'Made for Real Small Businesses', 'Etsy sellers, makers, freelancers, salons and shops', y=46, hs=100, ss=56)
    cw = 820; top = 300; hh = 330
    for i, (name, lines) in enumerate([('Google Sheets', ['Free, opens in your browser', 'Works on phone and tablet']),
                                       ('Microsoft Excel', ['Excel 2016 or newer', 'No Microsoft 365 needed'])]):
        x = S / 2 - cw - 30 + i * (cw + 60)
        card(im, (x, top, x + cw, top + hh), r=34)
        d = ImageDraw.Draw(im)
        gx, gy = x + 60, top + 60
        d.rounded_rectangle((gx, gy, gx + 110, gy + 130), 14, fill=(143, 165, 133) if i == 0 else (61, 61, 61))
        for k in range(1, 4): d.line([(gx + 16, gy + 16 + k * 26), (gx + 94, gy + 16 + k * 26)], fill=(255, 255, 255), width=5)
        d.line([(gx + 46, gy + 42), (gx + 46, gy + 112)], fill=(255, 255, 255), width=5)
        d.text((x + 210, top + 58), name, font=pf(60), fill=INK)
        yy = top + 160
        for ln in lines:
            tick(im, x + 236, yy + 26, 22); d = ImageDraw.Draw(im)
            d.text((x + 280, yy + 4), ln, font=inter(36, 'Medium'), fill=INK); yy += 70
    d = ImageDraw.Draw(im)
    center(d, 700, '5 Reasons to Buy From Us', pf(84), INK)
    rows = [('A real statement, not just a log', 'Gross profit, operating profit and net profit, with margins'),
            ('Any period in one click', 'Month, quarter, year to date or full year, vs the one before'),
            ('Works in Excel and Google Sheets', 'Locked formulas, 0 errors, no macros, any currency'),
            ('A filled EXAMPLE and a BLANK file', 'See a full year working before you type a thing'),
            ('Know what to set aside for tax', 'Your own %, shown on every statement')]
    top = 820; h = 196; g = 24
    for i, (a, b) in enumerate(rows):
        y0 = top + i * (h + g)
        pill(im, (150, y0, 1898, y0 + h), None, None, r=46)
        tick(im, 255, y0 + h / 2, 42)
        d = ImageDraw.Draw(im)
        d.text((340, y0 + 34), a, font=pf(56), fill=INK)
        d.text((340, y0 + 114), b, font=pfi(42), fill=(140, 104, 58))
    footer(im, y=1950)
    return im


if __name__ == '__main__':
    which = [int(a) for a in sys.argv[1:]] or range(1, 11)
    for n in which:
        FRINGE.clear()
        save(globals()[f'p{n:02d}'](), os.path.join(P, f'{n:02d}.jpg'))
        print('   screen-edge green-dominant pixels after defringe:', FRINGE or 'no screens')
