"""10 listing photos for the Etsy Seller Bookkeeping Spreadsheet (2000x2000 JPG q90).
Slot order follows the HeyMorning Etsy Seller Bookkeeping benchmark (hero, tabs list, paste your Etsy CSV, entries,
overview dashboards, how to start) with our own features. Scenes: etsy/lib/scenes (reused, 0 new AI images).
Screens: real 300-dpi LibreOffice renders of the EXAMPLE file (pages in PG). Run: python3 photos.py [n ...]"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *  # noqa

PG = os.environ['ESB_PG']
OUT = os.path.join(KIT, 'photos'); os.makedirs(OUT, exist_ok=True)
pgs = {}
def P(n):
    if n not in pgs: pgs[n] = Image.open(os.path.join(PG, n + '.png')).convert('RGB')
    return pgs[n]
INKS = (92, 78, 62)


def lap_zoom():
    im = scene('laptop_large').crop((110, 400, 1750, 2040)).resize((S, S), Image.LANCZOS)
    a = np.array(im); a[:, 1940:] = a[:, 1940:1941]; return Image.fromarray(a)


def dash_top():
    d = P('p-01'); return d.crop((0, 0, d.width, 1085))


def phone_cards():
    d = P('p-01')
    hero = d.crop((8, 214, 652, 534))
    W = hero.width
    smalls = [d.crop(b) for b in [(654, 214, 960, 386), (960, 214, 1268, 386), (654, 386, 960, 534), (654, 552, 960, 690), (26, 552, 340, 690)]]
    smalls = [x.resize((W, round(x.height * W / x.width)), Image.LANCZOS) for x in smalls]
    c = stack([Image.new('RGB', (W, 14), SHEETBG), hero] + smalls, gap=18)
    return pad(c, 0.453)


def badges(im, items, cy, r=140, gap=40):
    n = len(items); total = n * 2 * r + (n - 1) * gap; x = S / 2 - total / 2 + r
    for lines in items:
        sh = Image.new('L', im.size, 0); ImageDraw.Draw(sh).ellipse((x - r, cy - r + 12, x + r, cy + r + 12), fill=80)
        im.paste((150, 115, 70), (0, 0), sh.filter(ImageFilter.GaussianBlur(16)))
        d = ImageDraw.Draw(im)
        d.ellipse((x - r, cy - r, x + r, cy + r), fill=(255, 251, 246), outline=GOLD, width=7)
        d.ellipse((x - r + 16, cy - r + 16, x + r - 16, cy + r - 16), outline=(226, 205, 170), width=2)
        y = cy - 52; center(d, y, lines[0], pf(56), INK, x); y += 72
        for ln in lines[1:]:
            center(d, y, ln, inter(30, 'SemiBold'), GOLD_D, x); y += 36
        x += 2 * r + gap


def steps_row(im, y, items, w=600):
    n = len(items); gap = (S - n * w) // (n + 1); x = gap
    for i, (h, s) in enumerate(items, 1):
        pill(im, (x, y, x + w, y + 150), None, None, r=34)
        number_disc(im, x + 70, y + 75, i, r=40)
        d = ImageDraw.Draw(im)
        d.text((x + 132, y + 24), h, font=inter(38, 'Bold'), fill=INK)
        d.text((x + 132, y + 80), s, font=pfi(33), fill=INKS)
        x += w + gap


def p01():
    im = scene_nokeys()
    d0 = P('p-01').crop((0, 0, 1717, 1340))
    d0 = hcat([d0, Image.new('RGB', (380, d0.height), SHEETBG)])
    TRANS.clear(); im, _ = comp(im, [(pad(d0, 1.552), 'tab'), (phone_cards(), 'phone')])
    y = title(im, 'Etsy Seller Bookkeeping', 'Paste your Etsy orders. See your real profit.', y=40, hs=128, ss=66, gap=10)
    d = ImageDraw.Draw(im)
    spaced(d, S / 2, y - 4, 'SPREADSHEET \u00b7 FEE CALCULATOR \u00b7 US + UK TAX', inter(32, 'SemiBold'), GOLD_D, 5)
    badges(im, [('12', 'tabs, one', 'job each'), ('CSV', 'paste your', 'Etsy orders'), ('US+UK', 'Schedule C', 'or SA103'),
                ('Excel', '+ Google', 'Sheets')], 1790, r=128, gap=44)
    footer(im); return im

def p02():
    im = background()
    y = title(im, 'What’s Included', '12 tabs, one job each', y=50, hs=112, ss=58)
    rows = [('Dashboard', '12 cards, 4 charts, next step'), ('Start Here', '5 written steps + settings'),
            ('Orders', 'Paste your Etsy CSV in one cell'), ('Manual Sales', 'Craft fairs + custom orders'),
            ('Fee Calculator', 'Every fee + the price you need'), ('Products', 'Cost, profit and profit per hour'),
            ('Expenses', 'Tagged to the right tax line'), ('Monthly', 'Each month + each quarter'),
            ('Annual', 'Your profit and loss'), ('US Tax', 'Schedule C + quarterly payments'),
            ('UK Tax', 'SA103 boxes + tax to set aside'), ('Check-in', 'Your month in plain words')]
    top = y + 10; h = 112; g = 16; cw = 880; xs_ = [(S - 2 * cw - 40) // 2, (S - 2 * cw - 40) // 2 + cw + 40]
    for i, (a_, b_) in enumerate(rows):
        x0 = xs_[i // 6]; y0 = top + (i % 6) * (h + g)
        pill(im, (x0, y0, x0 + cw, y0 + h), None, None, r=30)
        number_disc(im, x0 + 62, y0 + h / 2, i + 1, r=34)
        d = ImageDraw.Draw(im)
        d.text((x0 + 118, y0 + 14), a_, font=pf(42), fill=INK)
        d.text((x0 + 118, y0 + 64), b_, font=pfi(32), fill=INKS)
    sh = P('p-02'); z = sh.crop((0, 0, sh.width, 1000))
    w = 1240; hh = round(z.height * w / z.width); hh = min(hh, 1880 - (top + 6 * (h + g) + 90)); x0 = (S - w) // 2; y0 = top + 6 * (h + g) + 90
    shot_card(im, z, (x0, y0, x0 + w, y0 + hh))
    gold_label(im, S / 2, y0 - 50, 'Start Here: pick your currency and tax country once', f=inter(34, 'Bold'), h=62)
    footer(im); return im


def p03():
    im = lap_zoom()
    vo = P('v_orders'); vo = vo.crop((0, 0, vo.width, round((vo.width + 30) / 1.57))); shot = pad(hcat([Image.new('RGB', (30, vo.height), SHEETBG), vo]), 1.57)
    TRANS.clear(); im, _ = comp(im, [(shot, 'tab')])
    title(im, 'Paste Your Etsy CSV', 'Every order sorted and worked out for you', y=40, hs=116, ss=60)
    steps_row(im, 1690, [('Download', 'Orders CSV from Etsy'), ('Paste', 'into one gold cell'), ('Done', 'fees, costs, profit')], w=580)
    footer(im); return im

def p04():
    im = scene('tablet_coffee')
    f = P('p-06')
    cols = lambda y0, y1: hcat([f.crop((0, y0, 383, y1)), f.crop((383, y0, 579, y1)), f.crop((766, y0, 985, y1))])
    body = stack([f.crop((0, 0, 798, 120)), cols(541, 877), Image.new('RGB', (798, 24), SHEETBG), cols(910, 1400)])
    TRANS.clear(); im, _ = comp(im, [(pad(body, 0.721), 'tab')])
    title(im, 'Etsy Fee Calculator', 'Every fee, your profit, the price you need', y=50, hs=116, ss=60)
    gold_label(im, 330, 800, 'Every Etsy fee', sub='listing, 6.5%,\nprocessing, ads', f=inter(36, 'Bold'), sf=pfi(34))
    gold_label(im, 330, 1200, 'Profit per hour', sub='for each item', f=inter(36, 'Bold'), sf=pfi(34))
    gold_label(im, 1730, 760, 'Verdict', sub='priced well, or\nthe price to charge', f=inter(36, 'Bold'), sf=pfi(34))
    footer(im); return im

def p05():
    im = background()
    title(im, 'Know Your Best Seller', 'Cost, profit and profit per hour for every product', y=50, hs=116, ss=56)
    pr = P('v_products'); w = 1800; h = round(pr.height * w / pr.width); x0 = (S - w) // 2; y0 = 470
    gold_label(im, S / 2, y0 - 20, 'Products tab', f=inter(36, 'Bold'), h=66)
    shot_card(im, pr, (x0, y0 + 80, x0 + w, y0 + 80 + h))
    ch = P('p-01').crop((26, 1335, 862, 1830)); w2 = 1240; h2 = round(ch.height * w2 / ch.width); x2 = (S - w2) // 2; y2 = y0 + 80 + h + 130
    gold_label(im, S / 2, y2 - 80, 'On your Dashboard', f=inter(36, 'Bold'), h=66)
    shot_card(im, ch, (x2, y2, x2 + w2, y2 + h2))
    footer(im); return im

def p06():
    im = lap_zoom()
    shot = pad(hcat([Image.new('RGB', (30, P('v_monthly').height), SHEETBG), P('v_monthly')]), 1.57)
    TRANS.clear(); im, _ = comp(im, [(shot, 'tab')])
    title(im, 'Monthly and Quarterly', 'Sales, fees, profit and tax to set aside', y=40, hs=116, ss=60)
    steps_row(im, 1690, [('Every month', 'profit vs your goal'), ('Every quarter', 'with tax due dates'), ('Your fees', 'or your statement')], w=580)
    footer(im); return im

def p07():
    im = scene('tablet_phone_flowers')
    a = P('p-11'); tab = pad(a.crop((0, 0, 650, 1190)), 0.753)
    TRANS.clear(); im, _ = comp(im, [(tab, 'tab'), (phone_cards(), 'phone')])
    a_ = np.array(im)
    title(im, 'Your Year at a Glance', 'Profit and loss, fees and costs by category', y=60, hs=116, ss=58)
    gold_label(im, 700, 470, 'Annual tab: your profit and loss', f=inter(36, 'Bold'), h=66)
    gold_label(im, 1430, 760, 'Dashboard on your phone', f=inter(34, 'Bold'), h=62)
    footer(im); return im


def p08():
    im = background()
    title(im, 'US or UK Tax, Done', 'Pick your country once. The right tab fills in.', y=50, hs=116, ss=58)
    us, uk = P('p-12'), P('v_uk')
    parts = [(us.crop((20, 261, 657, 805)), us.crop((744, 463, 1448, 771)), 'US: Schedule C + 1040-ES'),
             (uk.crop((0, 558, 1367, 1386)), uk.crop((1455, 872, 3079, 1386)), 'UK: SA103 boxes (in \u00a3)')]
    w = 900; xs = [(S - 2 * w - 60) // 2, (S - 2 * w - 60) // 2 + w + 60]
    for (a, b, lab), x in zip(parts, xs):
        y0 = 440
        gold_label(im, x + w / 2, y0, lab, f=inter(38, 'Bold'), h=70)
        ha = round(a.height * w / a.width); shot_card(im, a, (x, y0 + 100, x + w, y0 + 100 + ha))
        yb = y0 + 100 + ha + 40; hb = round(b.height * w / b.width); shot_card(im, b, (x, yb, x + w, yb + hb))
    d = ImageDraw.Draw(im)
    center(d, 1870, 'Planning estimates, not tax advice. Other countries: set your own %.', pfi(36), INKS)
    footer(im, y=1960); return im


def p09():
    im = lap_zoom()
    c = P('p-14'); shot = pad(c.crop((0, 0, c.width, 950)), 1.57)
    TRANS.clear(); im, _ = comp(im, [(shot, 'tab')])
    title(im, 'Monthly Money Check-in', 'See your month in plain words', y=40, hs=112, ss=62)
    steps_row(im, 1690, [('One cell', 'your month in words'), ('Four numbers', 'sales, profit, fees, tax'), ('5 questions', 'time, pay and tax')], w=580)
    footer(im); return im


def p10():
    im = background()
    y = title(im, 'How It Works', None, y=40, hs=104)
    steps_row(im, y + 10, [('Set up', 'currency + country'), ('Paste', 'your Etsy CSV'), ('Read', 'your real profit')], w=580)
    y = y + 220
    d = ImageDraw.Draw(im); center(d, y, '5 Reasons to Buy From Us', pf(80), INK); y += 130
    reasons = [('Excel and Google Sheets', 'Works in both, no macros. Pick your currency in one dropdown.'),
               ('US and UK tax in one file', 'Schedule C and quarterly payments, or SA103 boxes.'),
               ('Fee calculator built in', 'Every Etsy fee, profit per hour and the price you need.'),
               ('Never lost setting up', 'Written Start Here tab, a filled example and a blank copy.'),
               ('Made by a qualified financial planner', 'Plain words. Estimates, not tax advice.')]
    for h, s in reasons:
        pill(im, (170, y, S - 170, y + 200), None, None, r=36)
        tick(im, 270, y + 100, r=40)
        d = ImageDraw.Draw(im)
        d.text((350, y + 34), h, font=pf(52), fill=INK)
        d.text((350, y + 112), s, font=pfi(36), fill=INKS)
        y += 228
    footer(im); return im


ALL = [p01, p02, p03, p04, p05, p06, p07, p08, p09, p10]
if __name__ == '__main__':
    pick = [int(a) for a in sys.argv[1:]] or range(1, 11)
    for n in pick:
        FRINGE.clear(); im = ALL[n - 1]()
        save(im, os.path.join(OUT, f'{n:02d}.jpg'))
        print('fringe', FRINGE)
