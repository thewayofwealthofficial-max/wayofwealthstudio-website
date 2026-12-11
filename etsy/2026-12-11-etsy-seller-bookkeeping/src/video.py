"""14 s silent 1080x1080 video of the real file in use: blank Orders tab -> CSV pasted (rows fill in) -> dashboard
before/after -> fee calculator verdict -> monthly check-in. Every screen is a LibreOffice render of the real BLANK or
EXAMPLE file. Run: python3 video.py <pg dir> <blank orders png> <blank dashboard png> <out.mp4>"""
import os, sys, subprocess, shutil
from PIL import Image, ImageDraw, ImageFont
PG, OB, DB, OUTMP4 = sys.argv[1:5]
F = '/home/claude/fonts/'
H1 = ImageFont.truetype(F + 'PF-700-normal.ttf', 66)
H2 = ImageFont.truetype(F + 'PF-400-italic.ttf', 40)
FOOT = ImageFont.truetype(F + 'PF-400-normal.ttf', 22)
INK, GOLD = (42, 38, 32), (160, 122, 74)
BG = (251, 244, 236); SHEET = (246, 241, 234)
W = 1080; FPS = 30
WORK = os.path.join(os.path.dirname(OUTMP4), '_frames'); shutil.rmtree(WORK, ignore_errors=True); os.makedirs(WORK)
n = [0]


def P(name): return Image.open(os.path.join(PG, name + '.png')).convert('RGB')


def hcat(parts):
    w = sum(p.width for p in parts); h = max(p.height for p in parts); c = Image.new('RGB', (w, h), SHEET); x = 0
    for p in parts: c.paste(p, (x, 0)); x += p.width
    return c


def col(img, y0, ys, y1, hx, dx):
    """one column: header row cropped with window hx, data rows with window dx, both right-aligned"""
    h = img.crop((hx[0], y0, hx[1], ys)); d = img.crop((dx[0], ys, dx[1], y1))
    w = max(h.width, d.width); c = Image.new('RGB', (w, h.height + d.height), SHEET)
    c.paste(h, (w - h.width, 0)); c.paste(d, (w - d.width, h.height)); return c


def frame(head, sub, shot, box=None, maxw=1000, top=250):
    im = Image.new('RGB', (W, W), BG); d = ImageDraw.Draw(im)
    d.text((W / 2 - d.textlength(head, font=H1) / 2, 60), head, font=H1, fill=INK)
    d.text((W / 2 - d.textlength(sub, font=H2) / 2, 150), sub, font=H2, fill=GOLD)
    k = min(maxw / shot.width, (W - top - 80) / shot.height)
    s = shot.resize((round(shot.width * k), round(shot.height * k)), Image.LANCZOS)
    x0 = (W - s.width) // 2
    d.rounded_rectangle((x0 - 8, top - 8, x0 + s.width + 8, top + s.height + 8), 14, fill=(255, 255, 255), outline=(214, 196, 168), width=3)
    im.paste(s, (x0, top))
    if box:
        bx = [round(v * k) for v in box]
        d.rounded_rectangle((x0 + bx[0] - 6, top + bx[1] - 6, x0 + bx[2] + 6, top + bx[3] + 6), 10, outline=(184, 149, 110), width=7)
    t = 'WAY OF WEALTH STUDIO'; d.text((W / 2 - d.textlength(t, font=FOOT) / 2, W - 44), t, font=FOOT, fill=GOLD)
    return im


def emit(im, secs):
    for _ in range(round(secs * FPS)):
        im.save(os.path.join(WORK, f'{n[0]:05d}.png')); n[0] += 1


cover = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'photos', '01.jpg')).convert('RGB').resize((W, W), Image.LANCZOS)
emit(cover, 1.3)

# 2 blank orders tab
def padtop(im, t=24):
    c = Image.new('RGB', (im.width, im.height + t), SHEET); c.paste(im, (0, t)); return c
pz = P('v_paste'); pz = pz.crop((0, 150, 1300, pz.height))
emit(frame('Download your Etsy CSV', 'then paste it into the gold cell', pz, box=(255, 100, 560, 210)), 1.8)

full = padtop(P('o-ex'))
rowh = 62.5; y_first = 149
steps = 12
for i in range(steps + 1):
    f = full.copy(); cut = min(full.height, y_first + round(round(i / steps * 13) * rowh))
    ImageDraw.Draw(f).rectangle((0, cut, f.width, f.height), fill=SHEET)
    emit(frame('Paste it in one cell', 'Every order worked out for you', f), 2.0 / (steps + 1))
emit(frame('Paste it in one cell', 'Fees, cost and profit on every order', full, box=(full.width - 200, y_first - 4, full.width, full.height - 4)), 0.9)

# 4 dashboard before / after
db = Image.open(DB).convert('RGB'); de = P('p-01')
crop = (26, 214, 960, 534)
emit(frame('Your dashboard updates', 'Before you paste', db.crop(crop)), 1.2)
emit(frame('Your dashboard updates', 'Your real profit, after every fee', de.crop(crop), box=(0, 0, 626, 320)), 1.8)

# 5 fee calculator verdict
_f = P('p-06'); fc = hcat([_f.crop((0, 1255, 383, 1400)), _f.crop((766, 1255, 985, 1400))])
emit(frame('Price it right', 'Profit per hour and the price you need', fc, box=(0, 107, 602, 145)), 1.6)

# 6 check-in
c14 = P('p-14')
emit(frame('Your month at a glance', 'The Monthly Money Check-in', c14.crop((28, 605, 732, 756))), 1.6)
qa = []
for y0, y1 in [(830, 924), (924, 1017)]:
    qa += [c14.crop((28, y0, 550, y1)), c14.crop((552, y0, 1278, y1)), Image.new('RGB', (726, 20), SHEET)]
W2 = max(i.width for i in qa); qs = Image.new('RGB', (W2, sum(i.height for i in qa)), SHEET); y = 0
for i in qa: qs.paste(i, (0, y)); y += i.height
emit(frame('Five questions a month', 'Time, pay and tax, in your words', qs), 1.6)
emit(cover, 0.9)

subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', os.path.join(WORK, '%05d.png'), '-c:v', 'libx264',
                '-preset', 'veryfast', '-crf', '24', '-pix_fmt', 'yuv420p', '-an', OUTMP4], check=True)
shutil.rmtree(WORK)
print(OUTMP4, os.path.getsize(OUTMP4), 'frames', n[0], 'seconds', n[0] / FPS)
