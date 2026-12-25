"""In-use listing video (1080x1080, silent, H.264, 13-15 s) for the Debt Snowball vs Avalanche Calculator, from real LibreOffice renders of
the EXAMPLE file (video_stages.py): the extra per month typed 250 -> 400 on Settings, the debt-free date on the Dashboard moving from
January 2029 to August 2028, Compare showing interest saved, then a bonus payment typed into the Payment Log and the Personal loan getting
its PAID OFF stamp on the Payoff Tracker. Frame helpers copied from the 23 Dec 50/30/20 video.py."""
import os, sys, shutil, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import WORK, KIT, pf, pfi, pfr, INK, GOLD_D, SHEETBG, sparkle, spaced, hcat

OUT = 1080; FPS = 30
ST = os.path.join(WORK, 'stages')
MP4 = os.path.join(KIT, 'Debt Snowball vs Avalanche Calculator - video.mp4')
CREAM = (250, 242, 233)
SY0, SW, AREA_BOTTOM = 236, 1050, 985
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




def C(name, x0, y0, x1, y1):
    """crop a stage render by fractions; returns (image, mapper from full-image fractions to crop pixels)"""
    im = L(name); W, H = im.size
    box = (round(x0 * W), round(y0 * H), round(x1 * W), round(y1 * H))
    return im.crop(box), (lambda a, b, c, e: (a * W - box[0], b * H - box[1], c * W - box[0], e * H - box[1]))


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


SHOTS = []
def shot(img, sec, label):
    FRAMES.append((label, img)); SHOTS.append((img, sec))


def HC(name, xs, bands, hl=None):
    """columns xs [(x0,x1)] and row bands [(y0,y1)] (fractions) cut from a stage render and joined; hl = (y0,y1) fraction band to box"""
    im = L(name); W, H = im.size
    rows = []
    for (y0, y1) in bands:
        rows.append(hcat([im.crop((round(a * W), round(y0 * H), round(b * W), round(y1 * H))) for a, b in xs], bg=SHEETBG))
    out = Image.new('RGB', (rows[0].width, sum(r.height for r in rows)), SHEETBG); y = 0; box = None
    for (y0, y1), r in zip(bands, rows):
        out.paste(r, (0, y))
        if hl and y0 <= hl[0] < y1: box = (0, y + (hl[0] - y0) * H, r.width, y + (hl[1] - y0) * H)
        y += r.height
    return out, box


def HB(bx, name):
    W = L(name).width
    return ((0.020 - 0.010) * W - 14, bx[1] - 14, (0.424 - 0.010) * W + 14, bx[3] + 14)


T1 = 'Your debt-free date today'
HERO = [(0.010, 0.434)], [(0.104, 0.243)], (0.112, 0.235)
v, bx = HC('s0-dash.png', HERO[0], HERO[1], hl=HERO[2]); bx = HB(bx, 's0-dash.png')
shot(frame(v, T1, 'January 2029, paying $250 extra a month', bx), 1.2, 'hero before')
T2 = 'Type a bigger extra amount'
SETC = [(0.005, 0.178), (0.352, 0.445)], [(0.165, 0.43)], (0.258, 0.302)
for st, sec, sub in [('s0', 0.6, 'Extra each month: 250'), ('s4', 0.35, 'Clear the cell...'), ('s5', 0.35, 'Type 4'),
                     ('s6', 0.35, 'Type 40'), ('s1', 0.8, 'Type 400. Press Enter.')]:
    v, bx = HC(f'{st}-set.png', SETC[0], SETC[1], hl=SETC[2])
    shot(frame(v, T2, sub, bx), sec, f'settings {st}')
T3 = 'Your debt-free date moves'
v, bx = HC('s1-dash.png', HERO[0], HERO[1], hl=HERO[2]); bx = HB(bx, 's0-dash.png')
shot(frame(v, T3, 'August 2028: 5 months sooner', bx), 1.6, 'hero after')
v, bx = HC('s1-cmp.png', [(0.02, 0.232), (0.598, 0.722)], [(0.265, 0.575)], hl=(0.343, 0.49))
shot(frame(v, 'Snowball vs avalanche', 'Interest saved vs paying only minimums', bx), 1.5, 'compare')
T4 = 'A bonus? Log the payment'
LB = [(0.0, 0.073), (0.445, 0.878)]
v, bx = HC('s1-log.png', [(0.01, 0.15), (0.155, 0.302)], LB, hl=(0.692, 0.754))
shot(frame(v, T4, 'A new row in the Payment Log', bx), 0.6, 'log blank')
v, bx = HC('s2-log.png', [(0.01, 0.15), (0.155, 0.302)], LB, hl=(0.692, 0.754))
shot(frame(v, T4, '28 Dec: Personal loan', bx), 0.8, 'log date')
v, bx = HC('s3-log.png', [(0.385, 0.65)], LB, hl=(0.692, 0.754))
shot(frame(v, T4, 'Paid in full: new balance 0.00', bx), 1.0, 'log amount')
T5 = 'Paid off: stamped'
for st, sec, sub in [('s2', 0.6, 'Personal loan: still to go'), ('s3', 1.5, 'Personal loan: paid off')]:
    v, bx = HC(f'{st}-trk.png', [(0.015, 0.116), (0.116, 0.335)], [(0.33, 0.346), (0.392, 0.51)], hl=(0.4515, 0.4695))
    shot(frame(v, T5, sub, bx, cap=2.6), sec, f'tracker {st}')

XF = 7   # crossfade frames between shots


def kb(img, k, n, z1=1.035):
    z = 1 + (z1 - 1) * k / max(1, n - 1); c = OUT / z; o = (OUT - c) / 2
    return img.crop((o, o, o + c, o + c)).resize((OUT, OUT), Image.LANCZOS)


zoom(cover, 1.2, 1.0, 1.03)
prev = fr[-1]
for img, sec in SHOTS:
    n = int(round(sec * FPS))
    first = kb(img, 0, n)
    for j in range(1, XF + 1):
        fr.append(Image.blend(prev, first, j / (XF + 1)))
    for k in range(n - XF):
        fr.append(kb(img, k, n - XF))
    prev = fr[-1]
for j in range(1, XF + 1):
    fr.append(Image.blend(prev, cover.resize((OUT, OUT)), j / (XF + 1)))
zoom(cover, 0.9, 1.0, 1.02)

print('seconds', len(fr) / FPS)
SD = os.path.join(WORK, 'steady'); shutil.rmtree(SD, ignore_errors=True); os.makedirs(SD, exist_ok=True)
for k, (lab, img) in enumerate(FRAMES): img.save(os.path.join(SD, f'{k:02d}-{lab.replace(" ", "_")}.png'))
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
