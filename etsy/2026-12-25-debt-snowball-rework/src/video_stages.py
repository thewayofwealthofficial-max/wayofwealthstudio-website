"""Typing stages for the in-use video: full rebuilds of the EXAMPLE file (charts kept), recalculated and rendered by LibreOffice.
s0 = the EXAMPLE as shipped; s1 = extra per month typed 250 -> 400 on Settings; s2 = a bonus payment being typed in the Payment Log
(date + debt); s3 = amount + new balance 0 typed -> the Personal loan gets its PAID OFF stamp on the Payoff Tracker.
Per stage: Dashboard, Settings, Compare, Payment Log (printed rows around the new row) and Payoff Tracker at 300 dpi.
Run: python3 video_stages.py"""
import os, sys, glob, json, subprocess
from PIL import Image, ImageChops
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import WORK
from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
R = glob.glob('/root/.claude/skills/synced/*/xlsx/scripts/recalc.py')[0]
OUT = os.path.join(WORK, 'stages'); os.makedirs(OUT, exist_ok=True)
ROW = ['2026-12-28', 'Personal loan']
STEPS = [({}, []), ({'extra': 400}, []), ({'extra': 400}, [ROW + [None, None, None]]),
         ({'extra': 400}, [ROW + [2266.03, 0, 'Christmas bonus']]),
         ({'extra': None}, []), ({'extra': 4}, []), ({'extra': 40}, [])]     # s4-s6: the 250 -> 400 typing steps (Settings only)


def crop(f):
    im = Image.open(f).convert('RGB')
    return im.crop(ImageChops.difference(im, Image.new('RGB', im.size, (255, 255, 255))).getbbox())


for i, (ovr, add) in enumerate(STEPS):
    name = f's{i}'
    if glob.glob(f'{OUT}/{name}-set.png'): continue
    f = os.path.join(OUT, name + '.xlsx')
    env = dict(os.environ, OVR=json.dumps(ovr), LOGADD=json.dumps(add), LOGROWS='72:86', CMPAREA='A7:J16')
    subprocess.run(['python3', os.path.join(HERE, 'build_xlsx.py'), f], check=True, env=env, capture_output=True)
    subprocess.run(['python3', R, f, '200'], check=True, capture_output=True)
    subprocess.run(['soffice', '--headless', '--convert-to', 'pdf', '--outdir', OUT, f], check=True, capture_output=True)
    pdf = f[:-5] + '.pdf'
    for p, tag in ([(2, 'dash'), (3, 'set'), (8, 'cmp'), (9, 'log'), (10, 'trk')] if i < 4 else [(3, 'set')]):
        subprocess.run(['pdftoppm', '-r', '300', '-png', '-singlefile', '-f', str(p), '-l', str(p), pdf, f'{OUT}/{name}-{tag}'], check=True)
        crop(f'{OUT}/{name}-{tag}.png').save(f'{OUT}/{name}-{tag}.png')
    v = load_workbook(f, data_only=True)
    print(name, 'free by', v['Dashboard']['B10'].value, 'months', v['Dashboard']['N10'].value, 'saved', v['Dashboard']['N14'].value,
          'tracker PL', v['Payoff Tracker']['J25'].value, v['Payoff Tracker']['G25'].value)
