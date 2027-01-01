"""8-10 listing photos for the Zero-Based Budget Spreadsheet by Paycheck (2000x2000 JPG q90).
Slot order = the LowStressLife benchmark (Etsy 1393705558): 1 cover (title, feature strip, laptop dashboard, round badges),
2 everything included beside the laptop (infographic 1), 3 customisable settings / categories, 4 the budget plan with 3 callouts
(our Paycheck Plan), 5 monthly dashboard + feature list, 6 transactions tab, 7 annual view, then our extras: 8 Bill Calendar,
9 Monthly check-in + sinking funds, 10 what else you get: Sheets + Excel and 5 reasons / 5 fixes (infographic 2).
House look = Moving In Together (cream studio, Playfair headline, gold italic subtitle, sparkles, WAY OF WEALTH STUDIO footer).
Scenes: etsy/lib/scenes (reused, 0 new AI images). Screens: real 600-dpi LibreOffice renders of the EXAMPLE file.
Every figure typeset in a photo is read from the recalculated file. Run: python3 photos.py [n ...]"""
import os, sys
from PIL import Image, ImageDraw, ImageFilter
from openpyxl import load_workbook
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *  # noqa

P = os.path.join(KIT, 'photos'); os.makedirs(P, exist_ok=True)
tabs(EXAMPLE, 'ex1')
T = lambda n: tab('ex1', n)
DASH, START, SETT, PLAN, TX, CAL, SF, YEAR, CHK = range(1, 10)
V = load_workbook(EXAMPLE, data_only=True)
INKS = (92, 78, 62)
LAPZ = (110, 400, 1750, 2040)          # laptop_large zoom 1.25, cup cropped out


def lap_zoom():
    import numpy as np
    im = scene('laptop_large').crop(LAPZ).resize((S, S), Image.LANCZOS)
    a = np.array(im); a[:, 1940:] = a[:, 1939:1940]; return Image.fromarray(a)


def clear_box(im, x0, y0, y1, horizon):
    """remove a prop cut by the right frame edge: rows y0..y1, columns x0..edge take each row's colour at x0-2 (copied from the 19 Nov kit)"""
    import numpy as np
    a = np.array(im).astype(float)
    a[y0:y1, x0:] = a[y0:y1, x0 - 2:x0 - 1]
    out = Image.fromarray(a.clip(0, 255).astype('uint8'))
    soft = out.crop((x0 - 4, y0 - 4, im.width, y1 + 4)).filter(ImageFilter.GaussianBlur(2))
    out.paste(soft, (x0 - 4, y0 - 4)); return out


def cut_laptop(img, box):
    """laptop (dark lid + neutral silver base) cut from a cream scene: neutral or dark pixels, largest blob, holes filled"""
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


def no_plant(im, x0=1785, xs=60, feather=40):
    """laptop_phone scene: paint out the plant right of the phone. Each row right of x0 takes the plain backdrop colour of the
    same row at the far left (wall and table run level across the scene), feathered into the original."""
    import numpy as np
    a = np.array(im).astype(float)
    fillc = a[:, xs:xs + 1, :]
    w = np.clip((np.arange(a.shape[1]) - x0) / feather, 0, 1)[None, :, None]
    a = a * (1 - w) + fillc * w
    return Image.fromarray(a.clip(0, 255).astype('uint8'))


def variant_tab(name, edits, n=1):
    """render a copy of the EXAMPLE with some cells changed; returns the tab cropped to content (charts dropped by openpyxl)"""
    from PIL import ImageChops
    out = render_variant(EXAMPLE, name, edits, [n], dpi=600)
    im = Image.open(out[n]).convert('RGB')
    return im.crop(ImageChops.difference(im, Image.new('RGB', im.size, (255, 255, 255))).getbbox())


def badge(im, cx, cy, r, lines, dark=False):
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




def snap_rows(src, fy, x_frac=0.06):
    """y fraction of the last input-row border line at or above fy (no half rows)"""
    import numpy as np
    a = np.array(src).astype(int)[:, round(x_frac * src.width)]
    ys = [y for y in range(len(a)) if abs(a[y][0] - 230) < 14 and abs(a[y][1] - 217) < 14 and abs(a[y][2] - 181) < 16]
    ok = [y for y in ys if y <= fy * src.height]
    return (max(ok) + 2) / src.height if ok else fy


def white_boxes(src, top_frac=0.45, minw=300, minh=150):
    """white card interiors (exact pixel boxes) found in the render, top to bottom, left to right"""
    import numpy as np
    from scipy import ndimage
    a = np.array(src).astype(int); lab, _ = ndimage.label(a.min(2) >= 252); out = []
    for sl in ndimage.find_objects(lab):
        if sl[0].stop - sl[0].start > minh and sl[1].stop - sl[1].start > minw and sl[0].start < top_frac * a.shape[0]:
            out.append((sl[1].start, sl[0].start, sl[1].stop, sl[0].stop))
    return sorted(out, key=lambda b: (b[1], b[0]))


def card_crop(src, b, e=6, top=12):
    return src.crop((b[0] - e, b[1] - top, b[2] + e, b[3] + e))


def phone_dash(aspect=0.465, src=None, n=6, align='center'):
    """phone screen = ONE column of real Dashboard KPI cards at one big scale: income, assigned, spent, sinking funds, savings rate, months at zero"""
    src = src or T(DASH)
    wb = [b for b in white_boxes(src, 0.3) if 500 < b[2] - b[0] < 620]          # the eight 555-px KPI cards, top to bottom
    cards = [card_crop(src, wb[i]) for i in PHONE_CARDS[:n]]
    W = cards[0].width
    c = stack(cards + [Image.new('RGB', (W, 70), SHEETBG)], gap=14)     # cream foot so the rounded screen corner clips nothing
    return pad(c, aspect, align=align)




def money(v): return f'${v:,.0f}'


# ------------------------------------------------------------------ 1 cover
def p01():
    im = lap_zoom()
    shot = fcrop(T(DASH), 0, 0, 0.955, 0.305)
    TRANS.clear(); im, _ = comp(im, [(shot, 'tab')])
    d = ImageDraw.Draw(im)
    spaced(d, S / 2, 46, 'EXCEL  AND  GOOGLE  SHEETS', inter(38, 'SemiBold'), GOLD_D, 7)
    y = title(im, 'Zero-Based Budget', 'Give every paycheck a job until it hits 0', y=92, hs=150, ss=60, gap=22)
    badge(im, 238, 760, 168, ['Any', 'pay', 'schedule'])
    badge(im, 238, 1130, 168, ['5 Steps', 'Start Here', 'setup guide'])
    dark_box(im, (1240, 1430, 1930, 1590), 'No Microsoft 365 needed', 'Excel 2016+ or free Google Sheets')
    card(im, (250, 1712, 1798, 1806), r=47, shadow=40)
    d = ImageDraw.Draw(im)
    center(d, 1722, 'Bill calendar  ·  Sinking funds  ·  Any currency', inter(44, 'SemiBold'), INK)
    footer(im)
    return im


# ------------------------------------------------------------------ 2 everything included (infographic 1)
def p02():
    im = background()
    title(im, 'Everything Included', '9 tabs, one job each', y=60, hs=118, ss=62)
    lap = scene('laptop_large')
    lap, _ = comp(lap, [(fcrop(T(START), 0, 0, 1, 0.70), 'tab')])
    dev = cut_laptop(lap, (200, 660, 1850, 1720))
    dev = dev.crop(dev.getbbox())
    k = 1080 / dev.width; dev = dev.resize((int(dev.width * k), int(dev.height * k)), Image.LANCZOS)
    paste_shadow(im, dev, (S - dev.width - 20, 330))
    rows = [('Dashboard', '9 cards, 4 charts, live tables'), ('Start Here', '5 written setup steps'), ('Settings', 'Pay frequency, currency, categories'),
            ('Paycheck Plan', 'A column for every paycheck'), ('Transactions', 'The paycheck fills in for you'), ('Bill Calendar', 'Which paycheck pays each bill'),
            ('Sinking Funds', 'Up to 10 funds with progress'), ('Year View', '12 months, every one at 0'), ('Check-in', 'Your month in plain words')]
    top = 318; h = 104; g = 12; x0 = 70; cw = 830
    for i, (a_, b_) in enumerate(rows):
        y0 = top + i * (h + g)
        pill(im, (x0, y0, x0 + cw, y0 + h), None, None, r=30)
        number_disc(im, x0 + 62, y0 + h / 2, i + 1, r=36)
        d = ImageDraw.Draw(im)
        d.text((x0 + 122, y0 + 4), a_, font=pf(44), fill=INK)
        d.text((x0 + 122, y0 + 58), b_, font=pfi(33), fill=INKS)
    gold_label(im, 1470, 1020, 'Plus a filled EXAMPLE file and a BLANK file', f=inter(34, 'Bold'), h=62)
    d = ImageDraw.Draw(im)
    center(d, 1100, 'Start Here tab shown on the screen', pfi(40), GOLD_D, 1470)
    z = fcrop(T(START), 0.02, 0.228, 0.98, 0.4215)
    W_ = 1720; hh = round(z.height * W_ / z.width); xx = (S - W_) // 2; yy = 1440
    shot_card(im, z, (xx, yy, xx + W_, yy + hh))
    gold_label(im, S / 2, yy - 40, 'Zoom: the first 2 of 5 setup steps', f=inter(34, 'Bold'), h=62)
    footer(im, y=1958)
    return im


# ------------------------------------------------------------------ 3 set it up your way (settings: pay frequency, categories)
def p03():
    im = background()
    title(im, 'Set It Up Your Way', 'However often you are paid, in any currency', y=60, hs=112, ss=58)
    fr = [('Weekly', '4 or 5 a month'), ('Biweekly', 'every 2 weeks'), ('Semi-monthly', 'twice a month'), ('Monthly', 'once a month')]
    cw, g = 410, 30; x0 = (S - (4 * cw + 3 * g)) / 2; top = 320
    for i, (a, b) in enumerate(fr):
        x = x0 + i * (cw + g)
        card(im, (x, top, x + cw, top + 200), r=34)
        d = ImageDraw.Draw(im)
        fs = 64
        while tw(d, a, pf(fs)) > cw - 40: fs -= 2
        center(d, top + 30 + (64 - fs) // 2, a, pf(fs), INK, x + cw / 2)
        center(d, top + 118, b, pfi(42), GOLD_D, x + cw / 2)
    src = T(SETT)
    FY0, FY1 = 0.083, 0.3105
    z = fcrop(src, 0.0, FY0, 0.53, FY1)
    W_ = 1040; h = round(z.height * W_ / z.width); y0 = 580; x0 = 90
    shot_card(im, z, (x0, y0, x0 + W_, y0 + h))
    yy = lambda fy: y0 + (fy - FY0) / (FY1 - FY0) * h
    xr = x0 + W_ + 6; xv = 1200
    for lab, sub, fy, dy in [('Any currency', 'every amount follows', 0.1663, -150), ('Pick how often', 'you are paid', 0.2031, 0),
                             ('Type one payday', 'the whole year fills in', 0.2399, 150)]:
        ry = yy(fy)
        bx = gold_label(im, 1620, ry + dy, lab, sub, f=inter(38, 'Bold'), h=70)
        my = (bx[1] + bx[3]) / 2
        leader(im, [(bx[0] - 4, my), (xv, my), (xv, ry), (xr, ry)])
    # categories strip
    z2 = fcrop(src, 0.0, 0.352, 0.53, 0.4975)
    W2 = 1040; h2 = round(z2.height * W2 / z2.width); y2 = y0 + h + 70
    shot_card(im, z2, (x0, y2, x0 + W2, y2 + h2))
    bx = gold_label(im, 1620, y2 + 130, '32 category rows', 'spare rows already wired in:\nadd one and nothing breaks', f=inter(38, 'Bold'), h=70)
    card(im, (150, 1800, 1898, 1890), r=45, shadow=40)
    d = ImageDraw.Draw(im)
    center(d, 1812, 'Bills, everyday spending, sinking funds, savings and debt', pfi(46), GOLD_D)
    footer(im, y=1952)
    return im


# ------------------------------------------------------------------ 4 paycheck plan + 3 callouts (the zero-based engine)
PLAN_DEC = None
def plan_dec():
    global PLAN_DEC
    if PLAN_DEC is None:
        PLAN_DEC = render_build('plan_dec', {'PLANROWS': '532:577'}, [4])[4]
    return PLAN_DEC


def p04():
    im = lap_zoom()
    X0, Y0, X1, Y1 = 0, 0, 1.0, 0.63
    src = plan_dec(); shot = fcrop(src, X0, Y0, X1, Y1)
    TRANS.clear(); im, _ = comp(im, [(shot, 'tab')])
    tx0, ty0, sc, pl, pt = TRANS[0]
    P_ = lambda fx, fy: (tx0 + ((fx - X0) * src.width + pl) * sc, ty0 + ((fy - Y0) * src.height + pt) * sc)
    title(im, 'Paycheck Plan', 'Assign each paycheck until LEFT TO ASSIGN is 0', y=34, hs=118, ss=58, gap=6)
    for cx, t, (px, py) in [(330, 'Turns green at 0', P_(0.205, 0.125)), (1000, 'A column per paycheck', P_(0.473, 0.03))]:
        b = gold_label(im, cx, 300, t, f=inter(36, 'Bold'), h=66)
        leader(im, [(cx, b[3]), (cx, b[3] + 30), (px, b[3] + 30), (px, py)])
    b = gold_label(im, 1680, 300, 'Assigned vs spent', f=inter(36, 'Bold'), h=66)
    px0, py = P_(0.8475, 0.2745); py -= 18          # just above the ASSIGNED / SPENT headers
    px1 = P_(0.903, 0.2745)[0]                       # SPENT column
    leader(im, [(1858, b[3]), (1858, py), (px1, py)])
    dd = ImageDraw.Draw(im)   # gold bracket over the ASSIGNED and SPENT headers (measured on the 2048 canvas)
    dd.line([(1540, py), (px1 - 14, py)], fill=GOLD_D, width=5); dd.line([(1540, py), (1540, py + 14)], fill=GOLD_D, width=5)
    card(im, (150, 1700, 1898, 1860), r=40, shadow=40)
    d = ImageDraw.Draw(im)
    pv = V['Paycheck Plan']
    center(d, 1718, f'December: {money(pv["D20"].value)} across 2 paychecks, $0 left', pf(58), INK)
    center(d, 1792, 'Amber while money waits for a job, red if you over-assign', pfi(42), GOLD_D)
    footer(im)
    return im


# ------------------------------------------------------------------ 5 dashboard + feature list
def p05():
    im = background()
    title(im, 'Your Dashboard', 'Every number worked out for you', y=60, hs=118, ss=62)
    lap = scene('laptop_large')
    lap, _ = comp(lap, [(fcrop(T(DASH), 0, 0.0, 0.955, 0.305), 'tab')])
    dev = cut_laptop(lap, (200, 660, 1850, 1720)); dev = dev.crop(dev.getbbox())
    k = 1150 / dev.width; dev = dev.resize((int(dev.width * k), int(dev.height * k)), Image.LANCZOS)
    paste_shadow(im, dev, (S - dev.width - 30, 400))
    z = fcrop(T(DASH), 0.016, 0.4795, 0.953, 0.6155)
    W_ = 1150; h = round(z.height * W_ / z.width); xx = S - W_ - 30; yy0 = 400 + dev.height + 110
    shot_card(im, z, (xx, yy0, xx + W_, yy0 + h))
    gold_label(im, xx + W_ / 2, yy0 - 86, 'Zoom: 2 of the 4 live charts', f=inter(34, 'Bold'), h=62)
    x0, y0, x1 = 70, 380, 820
    rows = [('Left to assign', 'one big number, green at 0'), ('Income, assigned, spent', 'for the month you pick'),
            ('Every paycheck', 'side by side, with its status'), ('Sinking funds', 'and debt paid this year'),
            ('4 live charts', 'plus top spending and next step')]
    h = 196; g = 22
    card(im, (x0, y0, x1, y0 + 5 * h + 4 * g + 40), r=36)
    for i, (a, b) in enumerate(rows):
        yy = y0 + 20 + i * (h + g)
        tick(im, x0 + 70, yy + 64, 30)
        d = ImageDraw.Draw(im)
        d.text((x0 + 125, yy + 26), a, font=pf(50), fill=INK)
        d.text((x0 + 125, yy + 98), b, font=pfi(38), fill=INKS)
        if i < 4: d.line([(x0 + 40, yy + h + g / 2 + 10), (x1 - 40, yy + h + g / 2 + 10)], fill=(226, 212, 190), width=2)
    card(im, (150, 1800, 1898, 1890), r=45, shadow=40)
    d = ImageDraw.Draw(im)
    dv = V['Dashboard']
    center(d, 1812, f'Alex\u2019s December: {dv["J10"].value} in, every dollar with a job', pfi(46), GOLD_D)
    footer(im, y=1952)
    return im


# ------------------------------------------------------------------ 6 transactions (tablet + phone)
PHONE_CARDS = [0, 1, 2, 4, 5, 7]     # income, assigned, spent, sinking funds, savings rate, months at zero


def p06():
    im = scene('tablet_phone_flowers')
    src = T(TX)
    tabshot = fcrop(src, 0.0, 0.0, 0.815, snap_rows(src, 0.80))
    im, _ = comp(im, [(pad(tabshot, 819 / 1088), 'tab'), (phone_dash(n=4, align='top'), 'phone')])
    title(im, 'Transactions', 'Log it once. The paycheck fills in for you.', y=60, hs=118, ss=62)
    pills(im, 430, ['Dropdown categories', 'Group and paycheck: auto', 'Any order'])
    # zoom card: real rows where the paycheck changes from "before 1st payday" to P1 (header + 7 rows)
    hd = fcrop(src, 0.0, 0.1350, 0.815, 0.1519); bd = fcrop(src, 0.0, 0.1519 + 6 * 0.02118, 0.815, 0.1519 + 11 * 0.02118)
    z = stack([hd, bd])
    W_ = 1840; hh = round(z.height * W_ / z.width); xx = (S - W_) // 2; yy = 1890 - hh
    shot_card(im, z, (xx, yy, xx + W_, yy + hh))
    gold_label(im, 1420, yy - 84, 'Zoom: paycheck fills in', f=inter(34, 'Bold'), h=62)
    footer(im)
    return im


# ------------------------------------------------------------------ 7 year view
def p07():
    im = lap_zoom()
    src = T(YEAR)
    X0, Y0, X1, Y1 = 0, 0.16, 0.975, 0.935
    TRANS.clear(); im, _ = comp(im, [(fcrop(src, X0, Y0, X1, Y1), 'tab')])
    tx0, ty0, sc, pl, pt = TRANS[0]
    P_ = lambda fx, fy: (tx0 + ((fx - X0) * src.width + pl) * sc, ty0 + ((fy - Y0) * src.height + pt) * sc)
    title(im, 'Year View', '12 months at a glance, every one at 0', y=34, hs=118, ss=58, gap=6)
    b = gold_label(im, 520, 300, 'Income vs assigned', f=inter(36, 'Bold'), h=66)
    px, py = P_(0.235, 0.19)
    leader(im, [(520, b[3]), (520, b[3] + 30), (px, b[3] + 30), (px, py)])
    b = gold_label(im, 1500, 300, 'Every month checked', f=inter(36, 'Bold'), h=66)
    px, py = P_(0.86, 0.19)
    leader(im, [(1500, b[3]), (1500, b[3] + 30), (px, b[3] + 30), (px, py)])
    card(im, (150, 1700, 1898, 1860), r=40, shadow=40)
    d = ImageDraw.Draw(im)
    yv = V['Year View']
    center(d, 1718, f'{yv["C21"].value} paychecks, {money(yv["D21"].value)} given a job', pf(58), INK)
    center(d, 1792, 'Spending by group and month, charted for you', pfi(42), GOLD_D)
    footer(im)
    return im


# ------------------------------------------------------------------ 8 bill calendar
def p08():
    im = lap_zoom()
    src = T(CAL)
    TRANS.clear(); im, _ = comp(im, [(fcrop(src, 0, 0.086, 0.958, 0.5535), 'tab')])
    title(im, 'Bill Calendar', 'See which paycheck pays every bill', y=40, hs=118, ss=60)
    z = fcrop(src, 0.0, 0.6785, 0.958, 0.8555)
    W_ = 1800; h = round(z.height * W_ / z.width); x0 = (S - W_) // 2; y0 = 1480
    shot_card(im, z, (x0, y0, x0 + W_, y0 + h))
    gold_label(im, S / 2, y0 - 84, 'Zoom: every bill, its paycheck and a check', f=inter(34, 'Bold'), h=62)
    footer(im)
    return im


# ------------------------------------------------------------------ 9 sinking funds + monthly check-in
def p09():
    im = lap_zoom()
    src = T(CHK)
    TRANS.clear(); im, _ = comp(im, [(fcrop(src, 0, 0.185, 1.0, 0.915), 'tab')])
    y = title(im, 'Monthly Check-in', 'See your month in plain words', y=24, hs=116, ss=60, gap=16)
    d = ImageDraw.Draw(im)
    spaced(d, S / 2, y + 6, 'PLUS 5 GUIDED REFLECTION QUESTIONS', inter(32, 'SemiBold'), GOLD_D, 5)
    g = fcrop(T(SF), 0.0, 0.137, 0.99, 0.3685)
    W_ = 1800; h = round(g.height * W_ / g.width); x0 = (S - W_) // 2; y0 = 1585
    shot_card(im, g, (x0, y0, x0 + W_, y0 + h))
    gold_label(im, S / 2, y0 - 92, 'Sinking funds fill as you assign', f=inter(36, 'Bold'), h=66)
    footer(im, y=1958)
    return im


# ------------------------------------------------------------------ 10 Sheets + Excel, 5 fixes / 5 reasons (infographic 2)
def p10():
    im = background()
    title(im, 'Made for Real Paychecks', 'Fixed: the 5 things buyers complain about', y=46, hs=104, ss=56)
    cw = 820; top = 300; hh = 300
    for i, (name, lines) in enumerate([('Google Sheets', ['Free, opens in your browser', 'Works on phone and tablet']),
                                       ('Microsoft Excel', ['Excel 2016 or newer', 'No Microsoft 365 needed'])]):
        x = S / 2 - cw - 30 + i * (cw + 60)
        card(im, (x, top, x + cw, top + hh), r=34)
        d = ImageDraw.Draw(im)
        gx, gy = x + 60, top + 55
        d.rounded_rectangle((gx, gy, gx + 110, gy + 130), 14, fill=(143, 165, 133) if i == 0 else (61, 61, 61))
        for k in range(1, 4): d.line([(gx + 16, gy + 16 + k * 26), (gx + 94, gy + 16 + k * 26)], fill=(255, 255, 255), width=5)
        d.line([(gx + 46, gy + 42), (gx + 46, gy + 112)], fill=(255, 255, 255), width=5)
        d.text((x + 210, top + 50), name, font=pf(60), fill=INK)
        yy = top + 150
        for ln in lines:
            tick(im, x + 236, yy + 26, 22); d = ImageDraw.Draw(im)
            d.text((x + 280, yy + 4), ln, font=inter(36, 'Medium'), fill=INK); yy += 66
    d = ImageDraw.Draw(im)
    center(d, 660, '5 Reasons to Buy From Us', pf(84), INK)
    rows = [('"Google Sheets only"', 'Works in Excel and Google Sheets, same file'),
            ('"Hard to set up"', 'Start Here tab + README, 5 easy steps'),
            ('"Formulas broke when I added a category"', 'Spare rows wired in; locked in Excel, Sheets tips in README'),
            ('"Only monthly, I\u2019m paid biweekly"', 'Pay-frequency switch: a plan for every paycheck'),
            ('"Bills not tied to paychecks"', 'Bill Calendar shows which paycheck pays each bill')]
    top = 790; h = 200; g = 22
    for i, (a, b) in enumerate(rows):
        y0 = top + i * (h + g)
        pill(im, (120, y0, 1928, y0 + h), None, None, r=46)
        tick(im, 225, y0 + h / 2, 42)
        d = ImageDraw.Draw(im)
        d.text((310, y0 + 30), b, font=pf(54), fill=INK)
        d.text((310, y0 + 112), 'Common complaint: ' + a, font=pfi(42), fill=(140, 104, 58))
    footer(im, y=1950)
    return im


if __name__ == '__main__':
    which = [int(a) for a in sys.argv[1:]] or range(1, 11)
    for n in which:
        FRINGE.clear()
        save(globals()[f'p{n:02d}'](), os.path.join(P, f'{n:02d}.jpg'))
        print('   screen-edge green-dominant pixels after defringe:', FRINGE or 'no screens')
