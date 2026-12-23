"""10 listing photos for the 50/30/20 Budget Spreadsheet (2000x2000 JPG q90).
Slot order = the TheWeeklyCrew 50/30/20 Budget Planner winning recipe (listing 1532454969): 1 cover, 2 features beside the laptop,
3 dashboard + 3 callouts, 4 needs/wants/savings tables 2x2, 5 customise the split, 6 transactions, 7 any currency,
8 every-expense calendar, 9 goals + Monthly check-in, 10 Google Sheets + Excel cards and 5 reasons to buy from us.
House look = Moving In Together (cream studio, Playfair headline, gold italic subtitle, sparkles, WAY OF WEALTH STUDIO footer).
Scenes: etsy/lib/scenes (reused, 0 new AI images). Screens: real 600-dpi LibreOffice renders of the EXAMPLE file.
Every figure typeset in a photo is read from the recalculated file. Run: python3 photos.py [n ...]"""
import os, sys
from PIL import Image, ImageDraw
from openpyxl import load_workbook
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *  # noqa

P = os.path.join(KIT, 'photos'); os.makedirs(P, exist_ok=True)
tabs(EXAMPLE, 'ex6')
T = lambda n: tab('ex6', n)
DASH, START, SETT, TX, MB, CAL, GOAL, YEAR, CHK = range(1, 10)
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


# ------------------------------------------------------------------ 1 cover
def p01():
    im = lap_zoom()
    shot = fcrop(T(DASH), 0, 0, 0.955, 0.345)
    TRANS.clear(); im, _ = comp(im, [(shot, 'tab')])
    d = ImageDraw.Draw(im)
    spaced(d, S / 2, 46, 'EXCEL  AND  GOOGLE  SHEETS', inter(38, 'SemiBold'), GOLD_D, 7)
    y = title(im, '50/30/20 Budget', 'Split every pay into needs, wants and savings', y=92, hs=158, ss=60, gap=22)
    badge(im, 238, 760, 168, ['5 Steps', 'Start Here', 'guide'])
    badge(im, 238, 1130, 168, ['Easy', 'beginner', 'friendly'])
    dark_box(im, (1240, 1430, 1930, 1590), 'No Microsoft 365 needed', 'Excel 2016+ or free Google Sheets')
    card(im, (330, 1712, 1718, 1806), r=47, shadow=40)
    d = ImageDraw.Draw(im)
    center(d, 1722, 'Works with any currency  ·  12 months in one file', inter(44, 'SemiBold'), INK)
    footer(im)
    return im


# ------------------------------------------------------------------ 2 features beside the laptop
def p02():
    im = background()
    title(im, 'Everything Included', '9 tabs, one job each', y=60, hs=118, ss=62)
    lap = scene('laptop_large')
    lap, _ = comp(lap, [(fcrop(T(START), 0, 0, 1, 0.69), 'tab')])
    dev = cut_laptop(lap, (200, 660, 1850, 1720))
    dev = dev.crop(dev.getbbox())
    k = 1060 / dev.width; dev = dev.resize((int(dev.width * k), int(dev.height * k)), Image.LANCZOS)
    paste_shadow(im, dev, (S - dev.width - 30, 520))
    rows = [('Dashboard', '9 cards, 6 charts, left to spend'), ('Start Here', '5 written steps'), ('Settings', 'Currency, split, categories'),
            ('Transactions', 'Group fills in for you'), ('Monthly Budget', 'Needs, wants, savings tables'), ('Calendar', 'Every expense on its day'),
            ('Goals', 'Goals and sinking funds'), ('Year View', '12 months + net worth'), ('Check-in', 'Your month in plain words')]
    top = 360; h = 128; g = 22; x0 = 80; cw = 820
    for i, (a_, b_) in enumerate(rows):
        y0 = top + i * (h + g)
        pill(im, (x0, y0, x0 + cw, y0 + h), None, None, r=34)
        number_disc(im, x0 + 66, y0 + h / 2, i + 1, r=38)
        d = ImageDraw.Draw(im)
        d.text((x0 + 130, y0 + 14), a_, font=pf(48), fill=INK)
        d.text((x0 + 130, y0 + 72), b_, font=pfi(36), fill=INKS)
    gold_label(im, 1440, 1420, 'Plus a filled EXAMPLE file and a BLANK file', f=inter(36, 'Bold'), h=66)
    d = ImageDraw.Draw(im)
    center(d, 1520, 'Start Here tab shown on the screen', pfi(42), GOLD_D, 1440)
    footer(im)
    return im


# ------------------------------------------------------------------ 3 dashboard + 3 callouts
def p03():
    im = lap_zoom()
    X0, Y0, X1, Y1 = 0, 0.485, 1.0, 0.812
    src = T(DASH); shot = fcrop(src, X0, Y0, X1, Y1)
    TRANS.clear(); im, _ = comp(im, [(shot, 'tab')])
    tx0, ty0, sc, pl, pt = TRANS[0]
    P_ = lambda fx, fy: (tx0 + ((fx - X0) * src.width + pl) * sc, ty0 + ((fy - Y0) * src.height + pt) * sc)
    title(im, '50/30/20 Dashboard', 'Target vs actual, worked out for you', y=34, hs=118, ss=60, gap=6)
    for cx, t, (px, py) in [(430, 'Target vs actual split', P_(0.25, 0.489)), (1060, 'How your spending split', P_(0.70, 0.489))]:
        b = gold_label(im, cx, 300, t, f=inter(36, 'Bold'), h=66)
        leader(im, [(cx, b[3]), (cx, b[3] + 30), (px, b[3] + 30), (px, py)])
    b = gold_label(im, 1700, 300, 'All 12 months', f=inter(36, 'Bold'), h=66)
    px, py = P_(0.925, 0.66)
    leader(im, [(1790, b[3]), (1790, py), (px, py)])
    card(im, (150, 1560, 1898, 1720), r=40, shadow=40)
    d = ImageDraw.Draw(im)
    dv = V['Dashboard']
    center(d, 1578, f'Sam\u2019s December: {dv["B10"].value} left to spend', pf(60), INK)
    center(d, 1652, 'Plus 9 live cards, top spending and a savings growth line', pfi(42), GOLD_D)
    footer(im)
    return im


# ------------------------------------------------------------------ 4 needs / wants / savings tables 2x2
def p04():
    im = background()
    title(im, 'Needs, Wants and Savings', 'Every category, plan vs actual, each month', y=60, hs=112, ss=60)
    src = T(MB)
    boxes = [(0.02, 0.342, 0.477, 0.648, 'Your income'), (0.488, 0.342, 0.948, 0.648, 'Plan your needs'),
             (0.02, 0.682, 0.477, 0.985, 'Watch your wants'), (0.488, 0.682, 0.948, 0.985, 'Grow savings, pay off debt')]
    W_ = 880; gx = 60; x0s = [(S - 2 * W_ - gx) // 2, (S - 2 * W_ - gx) // 2 + W_ + gx]
    ys = [430, 1160]
    for i, (a, b, c, e, lab) in enumerate(boxes):
        z = fcrop(src, a, b, c, e); h = round(z.height * W_ / z.width)
        x0 = x0s[i % 2]; y0 = ys[i // 2]
        shot_card(im, z, (x0, y0, x0 + W_, y0 + h))
        gold_label(im, x0 + W_ / 2, y0 - 80, lab, f=inter(34, 'Bold'), h=62)
    card(im, (220, 1800, 1828, 1890), r=45, shadow=40)
    d = ImageDraw.Draw(im)
    center(d, 1812, 'Red shows the moment a category goes over plan', pfi(46), GOLD_D)
    footer(im, y=1952)
    return im


# ------------------------------------------------------------------ 5 customise the split
def p05():
    im = background()
    title(im, 'Customise Your Split', 'Not a 50/30/20 month? Pick the ratio that fits', y=60, hs=112, ss=60)
    splits = [('50/30/20', 'the classic'), ('70/20/10', 'high rent'), ('60/20/20', 'in between'), ('Custom', 'your own %')]
    cw, g = 400, 36; x0 = (S - (4 * cw + 3 * g)) / 2; top = 330
    for i, (a, b) in enumerate(splits):
        x = x0 + i * (cw + g)
        card(im, (x, top, x + cw, top + 230), r=34)
        d = ImageDraw.Draw(im)
        center(d, top + 34, a, pf(78), INK, x + cw / 2)
        center(d, top + 140, b, pfi(42), GOLD_D, x + cw / 2)
    src = T(SETT)
    FY0, FY1 = 0.078, 0.44
    z = fcrop(src, 0.0, FY0, 0.487, FY1)
    W_ = 1000; h = round(z.height * W_ / z.width); y0 = 640; x0 = 110
    shot_card(im, z, (x0, y0, x0 + W_, y0 + h))
    yy = lambda fy: y0 + (fy - FY0) / (FY1 - FY0) * h
    xr = x0 + W_ + 6; xv = 1235
    for lab, sub, fy, dy in [('Pick your currency', 'every amount follows', 0.151, -190), ('Pick your split', '50/30/20, 70/20/10,\n60/20/20 or Custom', 0.186, 70),
                             ('Targets update', 'on every tab', 0.40, -36)]:
        ry = yy(fy)
        bx = gold_label(im, 1610, ry + dy, lab, sub, f=inter(38, 'Bold'), h=70)
        my = (bx[1] + bx[3]) / 2
        leader(im, [(bx[0] - 4, my), (xv, my), (xv, ry), (xr, ry)])
    card(im, (150, 1800, 1898, 1890), r=45, shadow=40)
    d = ImageDraw.Draw(im)
    center(d, 1812, 'Custom split checks your three numbers add up to 100%', pfi(46), GOLD_D)
    footer(im, y=1952)
    return im


# ------------------------------------------------------------------ 6 transactions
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


def phone_dash(aspect=0.465, src=None):
    """phone screen = ONE column of real Dashboard KPI cards at one big scale, filling the screen top to bottom:
    needs and savings & debt (with their targets), saved this year, net worth, months on your split, goals"""
    src = src or T(DASH)
    wb = [b for b in white_boxes(src, 0.3) if 560 < b[2] - b[0] < 700]          # the six 602-px KPI cards, top to bottom
    cards = [card_crop(src, b) for b in wb[:6]]
    W = cards[0].width
    c = stack(cards + [Image.new('RGB', (W, 70), SHEETBG)], gap=14)     # cream foot so the rounded screen corner clips nothing
    return pad(c, aspect, align='center')


def p06():
    im = scene('tablet_phone_flowers')
    src = T(TX)
    tabshot = fcrop(src, 0.0, 0.0, 0.708, snap_rows(src, 0.86))
    im, _ = comp(im, [(pad(tabshot, 819 / 1088), 'tab'), (phone_dash(), 'phone')])
    title(im, 'Transactions', 'Log it once. The group fills in for you.', y=60, hs=118, ss=62)
    pills(im, 340, ['Dropdown categories', 'Needs, wants or savings: auto', 'Any order'])
    card(im, (170, 1808, 1878, 1898), r=45, shadow=40)
    d = ImageDraw.Draw(im)
    center(d, 1822, '1,000 rows for the year. Your dashboard updates on your phone too.', pfi(44), GOLD_D)
    footer(im)
    return im


# ------------------------------------------------------------------ 7 any currency
def p07():
    im = lap_zoom()
    eur = variant_tab('cur_eur', [('Settings', 'C9', '€')])
    gbp = variant_tab('cur_gbp', [('Settings', 'C9', '£')])
    TRANS.clear(); im, _ = comp(im, [(fcrop(eur, 0, 0, 0.955, 0.345), 'tab')])
    ph, _ = comp(scene('phone_large'), [(phone_dash(src=gbp), 'phone')])
    phone = cut_device(ph, (720, 590, 1330, 1860))
    phone = phone.resize((int(phone.width * .58), int(phone.height * .58)), Image.LANCZOS)
    paste_shadow(im, phone, (50, 1660 - phone.height))
    y = title(im, 'Works With Any Currency', 'Type your symbol once: every amount follows', y=24, hs=104, ss=54, gap=20)
    pills(im, y + 4, ['$', '£', '€', '₹', 'A$', 'C$', 'R', 'kr', '¥', '+ your own'], f=inter(34, 'Bold'), gap=14, h=60)
    card(im, (170, 1730, 1878, 1820), r=45, shadow=40)
    d = ImageDraw.Draw(im)
    center(d, 1742, 'Laptop in euros, phone in pounds: the same real file', pfi(46), GOLD_D)
    footer(im, y=1958)
    return im


# ------------------------------------------------------------------ 8 every-expense calendar
def p08():
    im = lap_zoom()
    src = T(CAL)
    TRANS.clear(); im, _ = comp(im, [(fcrop(src, 0, 0, 0.955, 0.715), 'tab')])
    title(im, 'Every-Expense Calendar', 'Every spend on its day, not only bills', y=40, hs=112, ss=60)
    z = fcrop(src, 0.285, 0.222, 0.947, 0.345)
    W_ = 1780; h = round(z.height * W_ / z.width); x0 = (S - W_) // 2; y0 = 1500
    shot_card(im, z, (x0, y0, x0 + W_, y0 + h))
    gold_label(im, S / 2, y0 - 50, 'Zoom: real days from the calendar  ■ needs  ● wants  ▲ savings', f=inter(34, 'Bold'), h=62)
    footer(im)
    return im


# ------------------------------------------------------------------ 9 goals + monthly check-in
def p09():
    im = lap_zoom()
    src = T(CHK)
    TRANS.clear(); im, _ = comp(im, [(fcrop(src, 0, 0.185, 1.0, 0.915), 'tab')])
    y = title(im, 'Monthly Check-in', 'See your month in plain words', y=24, hs=116, ss=60, gap=16)
    d = ImageDraw.Draw(im)
    spaced(d, S / 2, y + 6, 'PLUS 5 GUIDED REFLECTION QUESTIONS', inter(32, 'SemiBold'), GOLD_D, 5)
    g = fcrop(T(GOAL), 0.0, 0.165, 0.93, 0.36)
    W_ = 1780; h = round(g.height * W_ / g.width); x0 = (S - W_) // 2; y0 = 1630
    shot_card(im, g, (x0, y0, x0 + W_, y0 + h))
    gold_label(im, S / 2, y0 - 92, 'Goals and sinking funds fill as you save', f=inter(36, 'Bold'), h=66)
    footer(im, y=1958)
    return im


# ------------------------------------------------------------------ 10 Sheets + Excel cards, 5 reasons
def p10():
    im = background()
    title(im, 'Made for Real Everyday Use', 'Fixed: the 5 things buyers complain about', y=46, hs=104, ss=56)
    cw = 820; top = 300; hh = 330
    for i, (name, lines) in enumerate([('Google Sheets', ['Free, opens in your browser', 'Works on phone and tablet']),
                                       ('Microsoft Excel', ['Excel 2016 or newer', 'No Microsoft 365 needed'])]):
        x = S / 2 - cw - 30 + i * (cw + 60)
        card(im, (x, top, x + cw, top + hh), r=34)
        d = ImageDraw.Draw(im)
        # simple drawn grid icon (no logos)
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
    rows = [('Never lost setting up', 'Start Here tab with 5 numbered steps, plus a short demo video'),
            ('Formulas that just work', 'Locked formulas, recalculated with 0 errors, no macros'),
            ('A filled EXAMPLE and a BLANK file', 'See a full year working before you type a thing'),
            ('A calendar of every expense', 'Needs, wants and savings on their day, not just bills'),
            ('See your money grow', 'Savings growth line and net worth, month by month')]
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
