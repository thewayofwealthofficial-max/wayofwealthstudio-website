"""In-use listing video (1080x1080, silent, H.264, 13-15 s) of the real EXAMPLE file, December's second paycheck (24 Dec):
the take-home pay typed digit by digit, then rent typed digit by digit, LEFT TO ASSIGN counting down, the other jobs filled in,
the emergency fund typed digit by digit until LEFT TO ASSIGN is 0 and the card turns green, then the Dashboard before and after.
Every state is a LibreOffice-recalculated render (video_stages.py). A gold box glides to each cell being typed, and the screen
slowly zooms and pans (per-frame crops). Each readable state is held at least 1.5 s. Run after photos.py and video_stages.py."""
import os, sys, shutil, subprocess
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import WORK, KIT, pf, pfi, pfr, INK, GOLD_D, SHEETBG, sparkle, spaced, tab

OUT = 1080; FPS = 30
MP4 = os.path.join(KIT, 'Zero-Based Budget by Paycheck - video.mp4')
SY0, SW, AREA_BOTTOM = 236, 1010, 985
FRAME_SCALE = []


def bg():
    im = Image.new('RGB', (OUT, OUT)); d = ImageDraw.Draw(im)
    for y in range(OUT):
        t = y / OUT; d.line([(0, y), (OUT, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip((252, 244, 236), (244, 232, 216))))
    f = pfr(44); w = spaced(d, OUT / 2, 1012, 'WAY OF WEALTH STUDIO', f, GOLD_D, 6)
    for sx in (OUT / 2 - w / 2 - 34, OUT / 2 + w / 2 + 34): sparkle(im, sx, 1040, 13)
    return im


BG = bg()
PLAIN = Image.new('RGB', (OUT, OUT), (248, 238, 226))   # flat cream for cover <-> screen fades (no footer to double up)
_c = {}
def L(name):
    if name not in _c: _c[name] = Image.open(os.path.join(WORK, name)).convert('RGB')
    return _c[name]


# ---- plan block geometry (600 dpi render of the December block, measured on the render)
HERO = (94, 192, 1276, 1210)          # left-to-assign card
LAB = (1318, 192, 1754, 1210)         # row labels of the paycheck table (trimmed to the longest label)
P2C = (2138, 2518)                    # P2 column x range
NAME = (94, 880)                      # category name column
TH0, R0, RP = 1252, 1376, 103.6       # table header top, first category row top, row pitch


def hstack(parts, gap=0):
    W = sum(p.width for p in parts) + gap * (len(parts) - 1); H = max(p.height for p in parts)
    c = Image.new('RGB', (W, H), SHEETBG); x = 0
    for p in parts: c.paste(p, (x, 0)); x += p.width + gap
    return c


MINI_Y = (192, 1210)
ROWY = {'pay': (433, 553), 'left': (916, 1037)}   # take-home pay row, left-to-assign row (source y)
PADR = 46                                          # cream margin right of the P2 column so no digit touches the frame edge


def padr(im):
    c = Image.new('RGB', (im.width + PADR, im.height), SHEETBG); c.paste(im, (0, 0)); return c


def mini(im):
    return padr(hstack([im.crop((LAB[0], MINI_Y[0], LAB[2], MINI_Y[1])), im.crop((P2C[0], MINI_Y[0], P2C[1], MINI_Y[1]))]))


def hero_view(stage, hl=None):
    """hero card + the paycheck table (labels and P2)"""
    im = L(f'{stage}/p-04.png')
    c = hstack([im.crop(HERO), mini(im)])
    off = HERO[2] - HERO[0]; boxes = []
    if hl == 'hero': boxes.append((0, 0, off, HERO[3] - HERO[1]))
    if hl in ROWY: a, b = ROWY[hl]; boxes.append((off, a - MINI_Y[0], c.width - PADR + 20, b - MINI_Y[0]))
    return c, boxes


NAMEX = (94, 720)
def rows_view(stage, first, last, hl_rows=()):
    """category rows first..last (name + P2 amount) beside the paycheck table, whose LEFT TO ASSIGN row is boxed"""
    im = L(f'{stage}/p-04.png')
    ry = lambda i: round(R0 + i * RP)
    head = hstack([im.crop((NAMEX[0], TH0, NAMEX[1], R0)), im.crop((P2C[0], TH0, P2C[1], R0))])
    body = hstack([im.crop((NAMEX[0], ry(first), NAMEX[1], ry(last + 1))), im.crop((P2C[0], ry(first), P2C[1], ry(last + 1)))])
    rows = padr(Image.new('RGB', (head.width, head.height + body.height)))
    rows.paste(head, (0, 0)); rows.paste(body, (0, head.height))
    rows.paste(SHEETBG, (head.width, 0, rows.width, rows.height))
    mi = mini(im); G = 30
    c = Image.new('RGB', (rows.width + G + mi.width, max(rows.height, mi.height)), SHEETBG)
    yr = (c.height - rows.height) // 2
    c.paste(rows, (0, yr)); c.paste(mi, (rows.width + G, 0))
    boxes = [(0, yr + head.height + round((i - first) * RP), rows.width - PADR + 20, yr + head.height + round((i - first + 1) * RP)) for i in hl_rows]
    a, b = ROWY['left']; boxes.append((rows.width + G, a - MINI_Y[0], c.width - PADR + 20, b - MINI_Y[0]))
    return c, boxes



def rows_geo(first, last):
    """boxes (in rows_view coords) for the P2 cells: 'pay' and 'left' in the paycheck table, and category rows"""
    c, _ = rows_view('a0', first, last)
    namew = NAMEX[1] - NAMEX[0]; p2w = P2C[1] - P2C[0]
    rows_w = namew + p2w + PADR; G = 30
    head_h = R0 - TH0; body_h = round((last - first + 1) * RP); yr = (c.height - head_h - body_h) // 2
    mx = rows_w + G + (LAB[2] - LAB[0])
    geo = {'pay': (mx - 6, ROWY['pay'][0] - MINI_Y[0], mx + p2w + 22, ROWY['pay'][1] - MINI_Y[0]),
           'left': (rows_w + G, ROWY['left'][0] - MINI_Y[0], mx + p2w + 22, ROWY['left'][1] - MINI_Y[0])}
    for i in range(first, last + 1):
        y0 = yr + head_h + round((i - first) * RP)
        geo[i] = (namew - 6, y0, namew + p2w + 22, y0 + round(RP))
        geo[('row', i)] = (0, y0, namew + p2w, y0 + round(RP))
    return c.size, geo


def render(src, title, sub, boxes=(), z=1.0, focus=None):
    """one 1080 frame: headline, the real screen (slowly zoomed z about its centre), gold boxes"""
    im = BG.copy(); d = ImageDraw.Draw(im)
    # cream margin round the screen so the slow zoom (at most 4.5%) only ever trims margin, never text
    mx, my = round(src.width * 0.025), round(src.height * 0.025)
    p = Image.new('RGB', (src.width + 2 * mx, src.height + 2 * my), SHEETBG); p.paste(src, (mx, my)); src = p
    boxes = [(a + mx, b + my, c + mx, e + my) for a, b, c, e in boxes]
    focus = None
    sc0 = min(SW / src.width, (AREA_BOTTOM - SY0) / src.height); vw = round(src.width * sc0); h = round(src.height * sc0)
    X0 = (OUT - vw) // 2; top = SY0 + max(0, (AREA_BOTTOM - SY0 - h) // 2)
    sc = sc0 * z
    fx, fy = focus or (src.width / 2, src.height / 2)
    # window of size (vw, h) in the zoomed image, centred on the focus but kept inside it
    ox = max(0, min(fx * sc - vw / 2, src.width * sc - vw)); oy = max(0, min(fy * sc - h / 2, src.height * sc - h))
    vw, h = min(vw, int(src.width * sc)), min(h, int(src.height * sc))
    crop = (ox / sc, oy / sc, (ox + vw) / sc, (oy + h) / sc)
    view = src.resize((vw, h), Image.LANCZOS, box=crop)
    sh = Image.new('L', (OUT, OUT), 0); ImageDraw.Draw(sh).rounded_rectangle((X0, top + 14, X0 + vw, top + h + 14), 22, fill=90)
    im.paste((150, 115, 70), (0, 0), sh.filter(ImageFilter.GaussianBlur(18)))
    m = Image.new('L', view.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, vw - 1, h - 1), 20, fill=255)
    im.paste(view, (X0, top), m)
    d.rounded_rectangle((X0 - 1, top - 1, X0 + vw + 1, top + h + 1), 21, outline=(214, 192, 160), width=2)
    for a, b, c, e in boxes:
        A, B_ = X0 + (a - crop[0]) * sc, top + (b - crop[1]) * sc
        C, E = X0 + (c - crop[0]) * sc, top + (e - crop[1]) * sc
        d.rounded_rectangle((A + 2, B_ - 2, C - 2, E + 2), 10, outline=(184, 140, 78), width=7)
    for txt, f, yy, col in [(title, pf(62), 50, INK), (sub, pfi(50), 136, GOLD_D)]:
        w = d.textlength(txt, font=f); assert w < OUT - 60, txt
        d.text(((OUT - w) / 2, yy), txt, font=f, fill=col)
    FRAME_SCALE.append(sc)
    return im


fr = []
STEADY = []
def lerp(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b))
def ease(t): return t * t * (3 - 2 * t)
def blend(a, b, sec, mid=None):
    """change of view: fade out to the plain background, then fade the next view in (never two screens on top of each other)"""
    mid = mid or BG
    n = max(2, round(sec * FPS)); h = n // 2
    for i in range(h): fr.append(Image.blend(a, mid, (i + 1) / h))
    for i in range(n - h): fr.append(Image.blend(mid, b, (i + 1) / (n - h)))


cover = Image.open(os.path.join(KIT, 'photos', '01.jpg')).convert('RGB').resize((OUT, OUT), Image.LANCZOS)
def zoomc(img, sec, z0, z1):
    n = int(round(sec * FPS))
    for k in range(n):
        zz = z0 + (z1 - z0) * k / max(1, n - 1); c = OUT / zz; o = (OUT - c) / 2
        fr.append(img.crop((o, o, o + c, o + c)).resize((OUT, OUT), Image.LANCZOS))


T = 'Give every paycheck a job'
# ---- view 1: rows 0-6 (rent) beside the paycheck table
(SZ1, G1) = rows_geo(0, 6)
V = lambda st: rows_view(st, 0, 6)[0]
state = {'z': 1.0, 'box': G1['pay'], 'focus': (SZ1[0] / 2, SZ1[1] / 2)}


def seg(stage_img, title, sub, sec, box_to=None, extra=(), z_to=None, focus_to=None, label=None, move=0.25):
    """hold one screen state for sec seconds; the box glides to box_to and zoom/focus drift smoothly"""
    n = int(round(sec * FPS)); nm = max(1, int(round(move * FPS)))
    b0, z0, f0 = state['box'], state['z'], state['focus']
    b1 = box_to or b0; z1 = z_to or z0; f1 = focus_to or f0
    last = None
    for k in range(n):
        t = ease(min(1, (k + 1) / nm)); tz = ease((k + 1) / n)
        last = render(stage_img, title, sub, [lerp(b0, b1, t)] + list(extra), z0 + (z1 - z0) * tz, lerp(f0, f1, tz))
        fr.append(last)
    state.update(box=b1, z=z1, focus=f1)
    if label: STEADY.append((label, last))
    return last


zoomc(cover, 0.5, 1.0, 1.02)
first = render(V('a0'), T, 'Paycheck 2, 24 Dec: $1,905 waiting', [G1['left']])
blend(fr[-1], first, 0.3, PLAIN)
state['box'] = G1['left']
seg(V('a0'), T, 'Paycheck 2, 24 Dec: $1,905 waiting', 1.25, G1['left'], z_to=1.04, label='a0 blank')
seg(V('a0'), T, 'Paycheck 2, 24 Dec: $1,905 waiting', 0.25, G1['pay'], move=0.25)
for k in range(1, 5):   # pay typed digit by digit
    seg(V(f'a{k}'), T, 'Type the real pay: $1,980', 0.15, G1['pay'], move=0.1)
seg(V('a4'), T, 'Type the real pay: $1,980', 1.5, G1['left'], extra=[G1['pay']], z_to=1.045, focus_to=(SZ1[0] * 0.75, SZ1[1] * 0.45), label='a4 pay')
seg(V('a4'), T, 'Rent first: type 1,095', 0.3, G1[0], move=0.3)
for k in range(1, 5):   # rent typed digit by digit
    seg(V(f'b{k}'), T, 'Rent first: type 1,095', 0.15, G1[0], move=0.1)
seg(V('b4'), T, 'Rent first: $885 left to assign', 1.5, G1['left'], extra=[G1[0]], z_to=1.05, focus_to=(SZ1[0] * 0.55, SZ1[1] * 0.45), label='b4 rent')
# ---- view 2: rows 17-23 (emergency fund, row 19)
(SZ2, G2) = rows_geo(17, 23)
V2 = lambda st: rows_view(st, 17, 23)[0]
nxt = render(V2('c0'), T, 'The other jobs: $167 left', [G2['left']], 1.0, (SZ2[0] / 2, SZ2[1] / 2))
blend(fr[-1], nxt, 0.3)
state.update(z=1.0, box=G2['left'], focus=(SZ2[0] / 2, SZ2[1] / 2))
seg(V2('c0'), T, 'The other jobs: $167 left', 1.5, G2['left'], z_to=1.04, focus_to=(SZ2[0] * 0.5, SZ2[1] * 0.5), label='c0 167')
seg(V2('c0'), T, 'Emergency fund: type 167', 0.3, G2[19], move=0.3)
for k in range(1, 4):
    seg(V2(f'd{k}'), T, 'Emergency fund: type 167', 0.15, G2[19], move=0.1)
# ---- hero view: green at 0
hv, hb = hero_view('d3', 'hero')
state.update(z=1.0, box=hb[0], focus=(hv.width / 2, hv.height / 2))
g = render(hv, 'Every dollar has a job', 'Left to assign: $0, the card turns green', hb)
blend(fr[-1], g, 0.3)
seg(hv, 'Every dollar has a job', 'Left to assign: $0, the card turns green', 1.5, hb[0], z_to=1.04, label='d3 zero')


def dash_view(name):
    """Dashboard at 1200 dpi: the LEFT TO ASSIGN hero on top, the INCOME and ASSIGNED cards under it"""
    im = L(name); ox, oy = 80, 790
    hero = im.crop((ox + 12, oy + 12, ox + 1975, oy + 895))
    inc = im.crop((ox + 2248, oy + 16, ox + 3352, oy + 444)); asg = im.crop((ox + 3352, oy + 16, ox + 4476, oy + 444))
    row = hstack([inc, asg])
    G = 40; W = max(hero.width, row.width)
    c = Image.new('RGB', (W, hero.height + G + row.height), SHEETBG)
    c.paste(hero, ((W - hero.width) // 2, 0)); c.paste(row, ((W - row.width) // 2, hero.height + G))
    hx = (W - hero.width) // 2; rx = (W - row.width) // 2
    return c, [(hx, 0, hx + hero.width, hero.height), (rx + inc.width, hero.height + G, rx + row.width, hero.height + G + row.height)]


d0, db = dash_view('a0d/p-01.png'); d1, _ = dash_view('d3d/p-01.png')
state.update(z=1.0, box=db[0], focus=(d0.width / 2, d0.height / 2))
x = render(d0, 'Your dashboard updates', 'Before: $1,905 left to assign, amber', db)
blend(fr[-1], x, 0.3)
seg(d0, 'Your dashboard updates', 'Before: $1,905 left to assign, amber', 1.5, db[0], extra=[db[1]], z_to=1.03, label='dash before')
state['z'] = 1.0
y = render(d1, 'Your dashboard updates', 'After: $0 left, green, $3,885 assigned', db)
blend(fr[-1], y, 0.25)
seg(d1, 'Your dashboard updates', 'After: $0 left, green, $3,885 assigned', 1.5, db[0], extra=[db[1]], z_to=1.03, label='dash after')
blend(fr[-1], cover, 0.3, PLAIN)

print('seconds', len(fr) / FPS, 'frames', len(fr))
import capmeasure
worst = []
for lab, img in STEADY:
    caps = capmeasure.lines_cap(img, (0, 230, OUT, 990))
    m = min(c for _, c in caps); med = sorted(c for _, c in caps)[len(caps) // 2]; worst.append((m, lab))
    print(f'  {lab:12s} smallest cap height {m:5.1f} px   median {med:5.1f}')
FD = os.path.join(WORK, 'vframes'); shutil.rmtree(FD, ignore_errors=True); os.makedirs(FD)
for i, im in enumerate(fr): im.save(f'{FD}/{i:04d}.png')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', f'{FD}/%04d.png', '-c:v', 'libx264', '-preset', 'slow',
                '-crf', '24', '-pix_fmt', 'yuv420p', '-an', '-movflags', '+faststart', MP4], check=True)
idx = list(range(0, len(fr), max(1, len(fr) // 24)))[:24]
cs = Image.new('RGB', (6 * 360, 4 * 360), 'white')
for j, i in enumerate(idx): cs.paste(fr[i].resize((360, 360)), ((j % 6) * 360, (j // 6) * 360))
cs.save(os.path.join(KIT, 'review', 'video_contact.jpg'), quality=85)
for lab, img in STEADY: img.save(os.path.join(WORK, 'vf_' + lab.replace(' ', '_') + '.png'))
print(MP4, os.path.getsize(MP4))
