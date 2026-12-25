"""10 listing photos for the Debt Snowball vs Avalanche Calculator (2000x2000 JPG q90).
Slot order = the SheetLab "Debt Payoff Tracker Debt Snowball Spreadsheet" recipe (listing 1461393322, 303 reviews, 10 photos + video):
1 cover, 2 everything included beside the laptop, 3 dashboard + callouts, 4 set up: your debts (they: up to 30 debts), 5 set up: pick your
method (they: snowball / avalanche / custom), 6 compare side by side (they: dashboard callouts), 7 month-by-month payment plan (they: payment plans),
8 payment log (+ our tracker), 9 monthly check-in (our behaviour layer; they: 3 steps after you order), 10 3 steps + 5 reasons (they: important info).
House look = Moving In Together (cream studio, Playfair headline, gold italic subtitle, sparkles, WAY OF WEALTH STUDIO footer).
Scenes: etsy/lib/scenes (reused, 0 new AI images). Screens: real 600-dpi LibreOffice renders of the EXAMPLE file.
Every figure typeset in a photo is read from the recalculated file. Run: python3 photos.py [n ...]"""
import os, sys
from PIL import Image, ImageDraw
from openpyxl import load_workbook
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *  # noqa

P = os.path.join(KIT, 'photos'); os.makedirs(P, exist_ok=True)
tabs(EXAMPLE, 'ex1')
T = lambda n: tab('ex1', n)
START, DASH, SETT, DEBTS, SB, AV, CU, CMP, LOG, TRK, CHK = range(1, 12)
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




def callout(im, cx, y, text, target, via='h', f=None):
    """gold label at (cx, y) with a leader line to target (px, py)"""
    b = gold_label(im, cx, y, text, f=f or inter(36, 'Bold'), h=66)
    px, py = target
    if via == 'v':
        leader(im, [(cx, b[3]), (cx, b[3] + 24), (px, b[3] + 24), (px, py)])
    elif via == 'up':
        leader(im, [(cx, b[1]), (cx, b[1] - 24), (px, b[1] - 24), (px, py)])
    else:
        sx = b[0] - 4 if px < b[0] else b[2] + 4
        my = (b[1] + b[3]) / 2
        leader(im, [(sx, my), (px, my), (px, py)] if abs(py - my) > 4 else [(sx, my), (px, py)])
    return b


def mapper(src, X0, Y0):
    tx0, ty0, sc, pl, pt = TRANS[0]
    return lambda fx, fy: (tx0 + ((fx - X0) * src.width + pl) * sc, ty0 + ((fy - Y0) * src.height + pt) * sc)


def bottom_card(im, y, line, sub=None, x0=150, x1=1898, big=False):
    h = 160 if sub else 92
    card(im, (x0, y, x1, y + h), r=40 if sub else 45, shadow=40)
    d = ImageDraw.Draw(im)
    if sub:
        center(d, y + 18, line, pf(58), INK); center(d, y + 92, sub, pfi(42), GOLD_D)
    else:
        center(d, y + 12, line, pfi(46), GOLD_D)


dv, cv = V['Dashboard'], V['Compare']
FREE = dv['B10'].value                      # e.g. January 2029
SAVED = dv['N14'].value                     # interest saved vs minimums
AV_SAVES = round(cv['F10'].value - cv['F11'].value)
CUR = V['Settings']['C8'].value


# ------------------------------------------------------------------ 1 cover
def p01():
    im = lap_zoom()
    shot = fcrop(T(DASH), 0, 0, 0.918, 0.336)
    TRANS.clear(); im, _ = comp(im, [(shot, 'tab')])
    d = ImageDraw.Draw(im)
    spaced(d, S / 2, 46, 'EXCEL  AND  GOOGLE  SHEETS', inter(38, 'SemiBold'), GOLD_D, 7)
    title(im, 'Debt Snowball vs Avalanche', 'See your debt-free date, both ways', y=96, hs=126, ss=60, gap=14)
    badge(im, 238, 820, 168, ['20', 'debts', 'any currency'])
    badge(im, 238, 1190, 168, ['Both', 'methods', 'side by side'])
    dark_box(im, (1240, 1430, 1930, 1590), 'No Microsoft 365 needed', 'Excel 2016+ or free Google Sheets')
    card(im, (330, 1712, 1790, 1806), r=47, shadow=40)
    d = ImageDraw.Draw(im)
    center(d, 1722, 'Month-by-month plan  ·  interest saved  ·  payoff tracker', inter(42, 'SemiBold'), INK, cx=1060)
    wow_badge(im, 180, 1760, 108)
    footer(im)
    return im


# ------------------------------------------------------------------ 2 everything included (infographic 1)
def p02():
    im = background()
    title(im, 'Everything Included', '11 tabs, one job each', y=60, hs=118, ss=62)
    z = fcrop(T(TRK), 0.005, 0.086, 0.885, 0.282)
    W_ = 960; hA = round(z.height * W_ / z.width)
    shot_card(im, z, (990, 330, 990 + W_, 330 + hA))
    z2 = fcrop(T(TRK), 0.005, snap(T(TRK), 0.322, row_edges(T(TRK), 0.12)), 0.435, snap(T(TRK), 0.4505, row_edges(T(TRK), 0.12)))
    hB = round(z2.height * W_ / z2.width)
    shot_card(im, z2, (990, 330 + hA + 40, 990 + W_, 330 + hA + 40 + hB))
    capy = 330 + hA + 40 + hB + 26
    rows = [('Start Here', '5 written steps'), ('Dashboard', '8 cards, 5 charts, debt-free date'), ('Settings', 'Currency, extra, method check'),
            ('Debts', 'Up to 20 debts'), ('Snowball Plan', 'Smallest balance first'), ('Avalanche Plan', 'Highest rate first'),
            ('Custom Plan', 'Your own order'), ('Compare', 'Side by side, interest saved'), ('Payment Log', 'Every payment you make'),
            ('Payoff Tracker', 'Countdown + paid-off stamps'), ('Check-in', 'Your month in plain words')]
    top = 318; h = 112; g = 22; x0 = 50; cw = 860
    for i, (a_, b_) in enumerate(rows):
        y0 = top + i * (h + g)
        pill(im, (x0, y0, x0 + cw, y0 + h), None, None, r=34)
        number_disc(im, x0 + 60, y0 + h / 2, i + 1, r=36)
        d = ImageDraw.Draw(im)
        d.text((x0 + 122, y0 + 10), a_, font=pf(44), fill=INK)
        d.text((x0 + 122, y0 + 62), b_, font=pfi(34), fill=INKS)
    d = ImageDraw.Draw(im)
    center(d, capy, 'Real Payoff Tracker tab, from the EXAMPLE file', pfi(36), GOLD_D, 1470)
    files = [('EXAMPLE file', 'filled in, see it working'), ('BLANK file', 'yours to fill in'), ('README', 'set-up help + support')]
    for i, (a_, b_) in enumerate(files):
        y0 = capy + 110 + i * 175
        card(im, (1000, y0, 1960, y0 + 124), r=34, shadow=40)
        tick(im, 1070, y0 + 62, 30); d = ImageDraw.Draw(im)
        d.text((1125, y0 + 14), a_, font=pf(48), fill=INK)
        d.text((1125, y0 + 72), b_, font=pfi(34), fill=INKS)
    footer(im)
    return im


# ------------------------------------------------------------------ 3 dashboard + callouts
def p03():
    im = lap_zoom()
    X0, Y0, X1, Y1 = 0, 0.335, 0.988, 0.752
    src = T(DASH); shot = fcrop(src, X0, Y0, X1, Y1)
    TRANS.clear(); im, _ = comp(im, [(shot, 'tab')])
    P_ = mapper(src, X0, Y0)
    title(im, 'Your Debt Dashboard', 'The order to pay, and what it costs', y=34, hs=118, ss=60, gap=6)
    for cx, t, (fx, fy) in [(400, 'Payoff order and dates', (0.12, 0.343)), (1040, 'Snowball vs avalanche, over time', (0.76, 0.3465))]:
        b = gold_label(im, cx, 300, t, f=inter(36, 'Bold'), h=66)
        px, py = P_(fx, fy)
        leader(im, [(cx, b[3]), (cx, b[3] + 30), (px, b[3] + 30), (px, py)])
    b = gold_label(im, 1700, 300, 'Interest by method', f=inter(36, 'Bold'), h=66)
    px, py = P_(0.983, 0.62)
    leader(im, [(1700, b[3]), (1700, b[3] + 30), (1990, b[3] + 30), (1990, py), (px, py)])
    bottom_card(im, 1560, f'Sam\u2019s plan: debt-free by {FREE}', f'{SAVED} less interest than paying only the minimums')
    footer(im)
    return im


# ------------------------------------------------------------------ 4 set up: your debts
def p04():
    im = background()
    title(im, 'Room for 20 Debts', 'Cards, loans, store cards, any currency', y=60, hs=118, ss=60)
    src = T(DEBTS)
    FY0, FY1 = 0.135, 0.79
    z = fcrop(src, 0.0, FY0, 0.955, FY1)
    W_ = 1840; h = round(z.height * W_ / z.width); x0 = (S - W_) // 2; y0 = 470
    shot_card(im, z, (x0, y0, x0 + W_, y0 + h))
    yy = lambda fy: y0 + (fy - FY0) / (FY1 - FY0) * h
    xx = lambda fx: x0 + fx / 0.955 * W_
    for cx, t, fx in [(560, 'Balance, APR and minimum', 0.42), (1500, 'Each minimum checked', 0.79)]:
        b = gold_label(im, cx, 368, t, f=inter(34, 'Bold'), h=62)
        leader(im, [(cx, b[3]), (cx, b[3] + 14), (xx(fx), b[3] + 14), (xx(fx), yy(0.165))])
    bx = gold_label(im, 1500, yy(0.56), '12 rows still free', f=inter(34, 'Bold'), h=62)
    bottom_card(im, y0 + h + 150, 'Paid one off? Its payment rolls on', 'to the next debt every month: that is the snowball')
    footer(im, y=1952)
    return im


# ------------------------------------------------------------------ 5 set up: pick your method
def p05():
    im = background()
    title(im, 'Pick Your Method', 'Not sure? Five questions suggest one', y=60, hs=118, ss=60)
    ms = [('Snowball', 'smallest balance first'), ('Avalanche', 'highest rate first'), ('My Order', 'you choose')]
    cw, g = 560, 34; x0 = (S - (3 * cw + 2 * g)) / 2; top = 330
    for i, (a, b) in enumerate(ms):
        x = x0 + i * (cw + g)
        card(im, (x, top, x + cw, top + 210), r=34)
        d = ImageDraw.Draw(im)
        center(d, top + 30, a, pf(76), INK, x + cw / 2)
        center(d, top + 132, b, pfi(42), GOLD_D, x + cw / 2)
    src = T(SETT)
    FY0, FY1 = 0.145, 0.884
    z = fcrop(src, 0.0, FY0, 0.555, FY1)
    W_ = 1060; h = round(z.height * W_ / z.width); y0 = 620; x0 = 90
    shot_card(im, z, (x0, y0, x0 + W_, y0 + h))
    yy = lambda fy: y0 + (fy - FY0) / (FY1 - FY0) * h
    xr = x0 + W_ + 6; xv = 1215
    for lab, sub, fy, ly in [('Your currency', 'every amount follows', 0.235, 610), ('Extra each month', 'moves your debt-free date', 0.29, 830),
                             ('Your method', 'switch any time', 0.355, 1050), ('5-question check', 'which method fits you', 0.62, 1270),
                             ('Your answer', 'with your real numbers', 0.845, 1490)]:
        ry = yy(fy)
        bx = gold_label(im, 1610, ly, lab, sub, f=inter(36, 'Bold'), h=66)
        my = (bx[1] + bx[3]) / 2
        leader(im, [(bx[0] - 4, my), (xv, my), (xv, ry), (xr, ry)])
    bottom_card(im, 1690, 'Switch methods any time: every tab follows')
    footer(im, y=1952)
    return im


# ------------------------------------------------------------------ 6 compare side by side
def p06():
    im = background()
    title(im, 'Snowball vs Avalanche', 'Side by side: dates, interest, months saved', y=40, hs=116, ss=58, gap=6)
    src = T(CMP)
    X0, Y0, X1, Y1 = 0.005, 0.088, 0.4895, snap(T(CMP), 0.1512, row_edges(T(CMP), 0.1))
    z = fcrop(src, X0, Y0, X1, Y1)
    W_ = 1840; h = round(z.height * W_ / z.width); x0 = (S - W_) // 2; y0 = 420
    shot_card(im, z, (x0, y0, x0 + W_, y0 + h))
    xx = lambda fx: x0 + (fx - X0) / (X1 - X0) * W_
    yy = lambda fy: y0 + (fy - Y0) / (Y1 - Y0) * h
    for cx, t, fx in [(420, 'Debt-free date', 0.144), (1030, 'Interest saved', 0.315), (1620, 'Months saved', 0.367)]:
        b = gold_label(im, cx, 300, t, f=inter(34, 'Bold'), h=62)
        leader(im, [(cx, b[3]), (cx, b[3] + 22), (xx(fx), b[3] + 22), (xx(fx), y0 + 2)])
    c1 = fcrop(src, 0.481, 0.0735, 0.792, 0.252); c2 = fcrop(src, 0.481, 0.3135, 0.792, 0.4855)
    W2 = 920; gy = y0 + h + 110
    for k, (c, lab) in enumerate([(c1, 'Debt left over time'), (c2, 'Total interest by method')]):
        x = (S - 2 * W2 - 40) // 2 + k * (W2 + 40); hh = round(c.height * W2 / c.width)
        shot_card(im, c, (x, gy, x + W2, gy + hh))
    ce = row_edges(src, 0.1)
    pz = fcrop(src, 0.005, snap(src, 0.2165, ce), 0.393, snap(src, 0.2765, ce))
    WP = 1600; hp = round(pz.height * WP / pz.width); yp = gy + hh + 120
    shot_card(im, pz, ((S - WP) // 2, yp, (S - WP) // 2 + WP, yp + hp))
    gold_label(im, S / 2, yp - 82, 'Payoff month for every debt, every method', f=inter(32, 'Bold'), h=60)
    sb_first = cv['I10'].value; av_first = cv['I11'].value
    bottom_card(im, yp + hp + 50, f'Avalanche saves {CUR}{AV_SAVES:,} in interest', f'Snowball clears the first debt sooner ({sb_first.lower()} vs {av_first.lower()})')
    footer(im, y=1952)
    return im


# ------------------------------------------------------------------ 7 month-by-month plan
def row_edges(src, x_frac=0.02):
    """y positions (px) where the banded row fill changes (white <-> band) in a column of the render"""
    import numpy as np
    col = np.array(src).astype(int)[:, round(x_frac * src.width)]
    lum = col.sum(1)
    return [y for y in range(1, len(lum)) if abs(lum[y] - lum[y - 1]) > 6]


def snap(src, fy, edges):
    y = fy * src.height
    return min(edges, key=lambda e: abs(e - y)) / src.height


def p07():
    im = background()
    title(im, 'Month-by-Month Plan', 'Every month, every debt, in the order to pay', y=40, hs=116, ss=58, gap=6)
    src = T(SB)
    ed = row_edges(src, 0.02)
    Y0 = snap(src, 0.4355, ed); Y1 = snap(src, 0.5285, ed)
    c1 = fcrop(src, 0.006, Y0, 0.302, Y1)
    c2 = fcrop(src, 0.306, Y0, 0.5875, Y1)
    W_ = 1840; x0 = (S - W_) // 2
    h1 = round(c1.height * W_ / c1.width); y1 = 430
    shot_card(im, c1, (x0, y1, x0 + W_, y1 + h1))
    gold_label(im, S / 2, y1 - 84, 'Each month: owed, interest, paid, and where the extra goes', f=inter(34, 'Bold'), h=62)
    h2 = round(c2.height * W_ / c2.width); y2 = y1 + h1 + 130
    shot_card(im, c2, (x0, y2, x0 + W_, y2 + h2))
    gold_label(im, S / 2, y2 - 84, 'Each debt, each month, in payoff order', f=inter(34, 'Bold'), h=62)
    bottom_card(im, y2 + h2 + 60, 'Snowball, avalanche and your own order: three full plans, up to 360 months')
    footer(im)
    return im


# ------------------------------------------------------------------ 8 payment log + tracker
def phone_tracker(aspect=0.465):
    src = T(TRK)
    hero = fcrop(src, 0.02, 0.098, 0.365, 0.248)
    kpis = fcrop(src, 0.445, 0.098, 0.845, 0.248)
    names = fcrop(src, 0.02, 0.33, 0.20, 0.515)
    stat = fcrop(src, 0.84, 0.33, 0.98, 0.515)
    tbl = hcat([names, stat])
    W = max(hero.width, kpis.width, tbl.width)
    parts = [pad(p, W / p.height, align='center') if p.width < W else p for p in (hero, kpis, tbl)]
    c = stack([hero, kpis, tbl, Image.new('RGB', (W, 60), SHEETBG)], gap=30)
    return pad(c, aspect, align='center')


def p08():
    im = lap_zoom()
    src = T(TRK)
    ed = row_edges(src, 0.12)
    Y0 = snap(src, 0.322, ed); Y1 = snap(src, 0.515, ed)
    TRANS.clear(); im, _ = comp(im, [(fcrop(src, 0.008, Y0, 0.435, Y1), 'tab')])
    title(im, 'Log It, Watch It Shrink', 'Payoff tracker: balance now and paid-off stamps', y=34, hs=118, ss=56, gap=6)
    lg = T(LOG)
    le = row_edges(lg, 0.6)
    a = snap(lg, 0.108, le); c = snap(lg, 0.131 + 5 * 0.01866, le)
    z = fcrop(lg, 0.015, a, 0.655, c)
    W_ = 1500; h = round(z.height * W_ / z.width); x0 = (S - W_) // 2; y0 = 1890 - h
    shot_card(im, z, (x0, y0, x0 + W_, y0 + h))
    gold_label(im, S / 2, y0 - 86, 'Payment Log: every payment, plus your statement balance', f=inter(34, 'Bold'), h=62)
    footer(im)
    return im


# ------------------------------------------------------------------ 9 monthly check-in
def p09():
    im = lap_zoom()
    src = T(CHK)
    TRANS.clear(); im, _ = comp(im, [(fcrop(src, 0, 0.2, 1.0, 0.905), 'tab')])
    y = title(im, 'Monthly Check-in', 'See your month in plain words', y=24, hs=116, ss=60, gap=16)
    d = ImageDraw.Draw(im)
    spaced(d, S / 2, y + 6, 'PLUS 5 GUIDED REFLECTION QUESTIONS', inter(32, 'SemiBold'), GOLD_D, 5)
    g = fcrop(T(TRK), 0.0, 0.088, 0.89, 0.282)
    W_ = 1000; h = round(g.height * W_ / g.width); x0 = (S - W_) // 2; y0 = 1600
    shot_card(im, g, (x0, y0, x0 + W_, y0 + h))
    gold_label(im, S / 2, y0 - 88, 'And a debt-free countdown', f=inter(36, 'Bold'), h=66)
    footer(im, y=1958)
    return im


# ------------------------------------------------------------------ 10 3 steps + 5 reasons (infographic 2)
def p10():
    im = background()
    title(im, 'Made to Get You Debt-Free', 'Fixed: the 5 things buyers complain about', y=46, hs=104, ss=56)
    steps = [('Download', 'the 2 files'), ('List your debts', 'and one extra amount'), ('Follow the plan', 'and log payments')]
    cw = 560; g = 40; x0 = (S - 3 * cw - 2 * g) / 2; top = 300
    for i, (a, b) in enumerate(steps):
        x = x0 + i * (cw + g)
        card(im, (x, top, x + cw, top + 200), r=34)
        number_disc(im, x + 80, top + 100, i + 1, r=46)
        d = ImageDraw.Draw(im)
        d.text((x + 150, top + 42), a, font=pf(50), fill=INK)
        d.text((x + 150, top + 112), b, font=pfi(38), fill=GOLD_D)
    d = ImageDraw.Draw(im)
    center(d, 552, '5 Reasons to Buy From Us', pf(80), INK)
    rows = [('It tells you when you\u2019ll be debt-free', 'A full month-by-month plan with a date for each method'),
            ('Snowball AND avalanche, side by side', 'Interest saved and months saved for both, plus your own order'),
            ('Room for 20 debts', 'Cards, loans, store cards, overdrafts, in any currency'),
            ('Formulas that don\u2019t break', 'Locked, recalculated with 0 errors, Excel 2016+ and Google Sheets'),
            ('Easy to set up', 'Start Here in 5 steps, a filled EXAMPLE file and a short video')]
    top = 680; h = 176; g = 22
    for i, (a, b) in enumerate(rows):
        y0 = top + i * (h + g)
        pill(im, (130, y0, 1918, y0 + h), None, None, r=46)
        tick(im, 235, y0 + h / 2, 42)
        d = ImageDraw.Draw(im)
        d.text((320, y0 + 24), a, font=pf(54), fill=INK)
        d.text((320, y0 + 100), b, font=pfi(40), fill=(140, 104, 58))
    gy = top + 5 * (h + g) + 14
    card(im, (130, gy, 1918, gy + 150), r=34, fill=(42, 38, 32), border=GOLD, shadow=60)
    d = ImageDraw.Draw(im)
    center(d, gy + 20, 'GOOD TO KNOW', inter(30, 'Bold'), (226, 200, 160))
    center(d, gy + 70, 'Instant download  \u00b7  Excel 2016+ or free Google Sheets  \u00b7  Help: joel@wayofwealthcoaching.com', inter(36, 'Medium'), (255, 248, 236))
    footer(im, y=1950)
    return im


if __name__ == '__main__':
    which = [int(a) for a in sys.argv[1:]] or range(1, 11)
    for n in which:
        FRINGE.clear()
        save(globals()[f'p{n:02d}'](), os.path.join(P, f'{n:02d}.jpg'))
        print('   screen-edge green-dominant pixels after defringe:', FRINGE or 'no screens')
