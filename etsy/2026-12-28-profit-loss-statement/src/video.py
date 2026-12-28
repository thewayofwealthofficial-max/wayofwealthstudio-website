"""In-use listing video (1080x1080, silent, H.264, 13-15 s): three spends logged in Transactions of the real EXAMPLE file
(a dinner out typed step by step, the group filling in as Wants; then fuel, a need; then a holiday-pot top-up, a saving), all three
appearing on their day in the Calendar, then Left to spend and the wants % updating on the Dashboard. Frames come from video_stages.py renders (LibreOffice
recalculated, charts kept). Run after photos.py and video_stages.py."""
import os, sys, shutil, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import WORK, KIT, pf, pfi, pfr, INK, GOLD_D, SHEETBG, sparkle, spaced

OUT = 1080; FPS = 30
ST = os.path.join(WORK, 'stages')
MP4 = os.path.join(KIT, 'Profit and Loss Statement Spreadsheet - video.mp4')
CREAM = (250, 242, 233)
SY0, SW, AREA_BOTTOM = 236, 1000, 985
CAP = 2.2
FRAME_SCALE = []


def bg():
    im = Image.new('RGB', (OUT, OUT)); d = ImageDraw.Draw(im)
    for y in range(OUT):
        t = y / OUT; d.line([(0, y), (OUT, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip((252, 244, 236), (244, 232, 216))))
    f = pfr(44); w = spaced(d, OUT / 2, 1012, 'WAY OF WEALTH STUDIO', f, GOLD_D, 6)
    for sx in (OUT / 2 - w / 2 - 34, OUT / 2 + w / 2 + 34): sparkle(im, sx, 1040, 13)
    return im


BG = bg()
_c = {}
def L(name):
    if name not in _c: _c[name] = Image.open(os.path.join(ST, name)).convert('RGB')
    return _c[name]


# ---- transactions geometry (300 dpi render of printed rows 505-521; header row on top)
def grid(img, x=200, y=150):
    a = np.array(img).astype(int)
    hit = lambda p: abs(p[0] - 230) < 14 and abs(p[1] - 217) < 14 and abs(p[2] - 181) < 16
    def groups(vals):
        g = []
        for v in vals:
            if not g or v - g[-1][-1] > 2: g.append([v])
            else: g[-1].append(v)
        return [round(sum(q) / len(q)) for q in g]
    return groups([yy for yy in range(a.shape[0]) if hit(a[yy, x])]), groups([xx for xx in range(a.shape[1]) if hit(a[y, xx])])


RY, CX = grid(L('s4-tx.png'))
NEW = 14                                   # the typed row is the 15th printed data row (row 311)
COLS = {'B': CX[0], 'C': CX[1], 'D': CX[2], 'E': CX[3], 'F': CX[4], 'G': 2330, 'H': CX[5]}


def tx_view(stage, groups, first=10, last=16, new=NEW):
    im = L(f's{stage}-tx.png'); parts = []
    for c0, c1 in groups:
        x0, x1 = COLS[c0], COLS[c1]
        head = im.crop((x0, 0, x1, RY[0])); body = im.crop((x0, RY[first], x1, RY[last + 1]))
        p = Image.new('RGB', (x1 - x0, head.height + body.height), SHEETBG); p.paste(head, (0, 0)); p.paste(body, (0, head.height)); parts.append(p)
    Mg = 24; W = sum(p.width for p in parts) + 2 * Mg
    c = Image.new('RGB', (W, parts[0].height), SHEETBG); x = Mg
    for p in parts: c.paste(p, (x, 0)); x += p.width
    hh = RY[0]
    box = (Mg - 22, hh + RY[new] - RY[first], W - Mg + 22, hh + RY[new + 1] - RY[first])
    return c, box


def find_row(img, x0, x1, y0, y1):
    return (x0, y0, x1, y1)


DASHB = (0, 160, 1430, 680)       # dashboard: picker, hero and the 8 cards
HBD = (28, 88, 630, 360)


def pl_view(img, y0, y1):
    """P&L Statement (600 dpi): the LINE column and the THIS PERIOD column only, side by side, rows y0..y1 (300-dpi units)"""
    a = img.crop((54, 2 * y0, 697, 2 * y1)); b = img.crop((857, 2 * y0, 1116, 2 * y1))
    c = Image.new('RGB', (a.width + b.width + 40, a.height), SHEETBG); c.paste(a, (20, 0)); c.paste(b, (20 + a.width, 0)); return c


def frame(src, title, sub, hl=None, cap=CAP):
    im = BG.copy(); d = ImageDraw.Draw(im)
    sc = min(SW / src.width, cap, (AREA_BOTTOM - SY0) / src.height); vw = round(src.width * sc); h = round(src.height * sc)
    X0 = (OUT - vw) // 2; top = SY0 + max(0, (AREA_BOTTOM - SY0 - h) // 2)
    view = src.resize((vw, h), Image.LANCZOS)
    sh = Image.new('L', (OUT, OUT), 0); ImageDraw.Draw(sh).rounded_rectangle((X0, top + 14, X0 + vw, top + h + 14), 22, fill=90)
    im.paste((150, 115, 70), (0, 0), sh.filter(ImageFilter.GaussianBlur(18)))
    m = Image.new('L', view.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, vw - 1, h - 1), 20, fill=255)
    im.paste(view, (X0, top), m)
    d.rounded_rectangle((X0 - 1, top - 1, X0 + vw + 1, top + h + 1), 21, outline=(214, 192, 160), width=2)
    FRAME_SCALE.append(sc)
    if hl:
        a, b, c, e = hl
        d.rounded_rectangle((X0 + a * sc + 4, top + b * sc - 2, X0 + c * sc - 4, top + e * sc + 2), 10, outline=(184, 140, 78), width=7)
    for txt, f, yy, col in [(title, pf(62), 50, INK), (sub, pfi(50), 136, GOLD_D)]:
        w = d.textlength(txt, font=f); assert w < OUT - 60, txt
        d.text(((OUT - w) / 2, yy), txt, font=f, fill=col)
    return im


fr = []
def hold(img, sec): fr.extend([img] * int(round(sec * FPS)))
def zoom(img, sec, z0, z1):
    n = int(sec * FPS)
    for k in range(n):
        z = z0 + (z1 - z0) * k / max(1, n - 1); c = OUT / z; o = (OUT - c) / 2
        fr.append(img.crop((o, o, o + c, o + c)).resize((OUT, OUT), Image.LANCZOS))


cover = Image.open(os.path.join(KIT, 'photos', '01.jpg')).convert('RGB').resize((OUT, OUT), Image.LANCZOS)
FRAMES = []
def show(img, sec, label):
    FRAMES.append((label, img)); hold(img, sec)


zoom(cover, 0.8, 1.0, 1.02)
T1 = 'Log a sale'
v, r = tx_view(0, [('B', 'D')]); show(frame(v, T1, 'A wholesale order on the 28th', r), 0.7, 'blank row')
v, r = tx_view(1, [('B', 'D')]); show(frame(v, T1, 'Date and what it was', r), 0.9, 'date + what')
v, r = tx_view(1, [('D', 'E'), ('F', 'G')]); show(frame(v, T1, 'Pick a category', r), 0.5, 'category blank')
v, r = tx_view(2, [('D', 'E'), ('F', 'G')]); show(frame(v, T1, 'The P&L line fills in: Revenue', r), 1.0, 'category + line')
for k, t in [(3, 0.18), (4, 0.18), (5, 0.18)]:
    v, r = tx_view(k, [('E', 'G')]); show(frame(v, T1, 'Then the amount', r), t, f'typing {k}')
v, r = tx_view(6, [('E', 'G')]); show(frame(v, T1, 'Then the amount: $1,350', r), 0.8, 'amount typed')
v, r = tx_view(7, [('D', 'E'), ('F', 'G')], new=NEW + 1); show(frame(v, 'Log its cost', 'Jars: $210, cost of sales', r), 1.1, 'cost')
T2 = 'Your P&L updates'
WROW = (8, 234, 940, 300)
show(frame(pl_view(L('s0-pls.png'), 510, 792), T2, 'Before: wholesale $6,640', WROW), 0.8, 'statement before')
show(frame(pl_view(L('s7-pls.png'), 510, 792), T2, 'After: $7,990, revenue $51,112', WROW), 1.3, 'statement after')
NROW = (8, 166, 940, 224)
show(frame(pl_view(L('s0-pls.png'), 2135, 2290), 'Net profit, worked out', 'Before: $16,589 for the year', NROW), 0.8, 'net before')
show(frame(pl_view(L('s7-pls.png'), 2135, 2290), 'Net profit, worked out', 'After: $17,501, tax set-aside too', NROW), 1.3, 'net after')
show(frame(L('s7-dash.png').crop(DASHB), 'Your dashboard follows', 'Every card updates for you', HBD, cap=1.0), 2.0, 'dashboard after')
zoom(cover, 0.8, 1.02, 1.0)

print('seconds', len(fr) / FPS)
import capmeasure
worst = []
for lab, img in FRAMES:
    caps = capmeasure.lines_cap(img, (0, 30, OUT, OUT))
    m = min(c for _, c in caps); worst.append((m, lab))
    print(f'  {lab:18s} smallest cap height {m:5.1f} px   (lines: {[c for _, c in caps]})')
print('MINIMUM cap height over all steady frames:', min(worst))
FD = os.path.join(WORK, 'vframes'); shutil.rmtree(FD, ignore_errors=True); os.makedirs(FD)
for i, im in enumerate(fr): im.save(f'{FD}/{i:04d}.png')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', f'{FD}/%04d.png', '-c:v', 'libx264', '-preset', 'slow',
                '-crf', '26', '-pix_fmt', 'yuv420p', '-an', '-movflags', '+faststart', MP4], check=True)
idx = list(range(0, len(fr), max(1, len(fr) // 24)))[:24]
cs = Image.new('RGB', (6 * 360, 4 * 360), 'white')
for j, i in enumerate(idx): cs.paste(fr[i].resize((360, 360)), ((j % 6) * 360, (j // 6) * 360))
cs.save(os.path.join(KIT, 'review', 'video_contact.jpg'), quality=85)
print(MP4, os.path.getsize(MP4))
