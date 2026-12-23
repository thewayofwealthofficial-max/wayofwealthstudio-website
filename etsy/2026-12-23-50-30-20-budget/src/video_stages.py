"""Typing stages for the in-use video: full rebuilds of the EXAMPLE file (charts kept) with three spends logged on 19 Dec
(dinner out typed step by step, then fuel, then a holiday-pot top-up), recalculated and rendered by LibreOffice.
Per stage: Transactions (printed rows around the new row), Dashboard and Calendar pages at 300 dpi.
Run: python3 video_stages.py"""
import os, sys, glob, json, subprocess, re
from PIL import Image, ImageChops
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import WORK
from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
R = glob.glob('/root/.claude/skills/synced/*/xlsx/scripts/recalc.py')[0]
OUT = os.path.join(WORK, 'stages'); os.makedirs(OUT, exist_ok=True)
D1 = {'B': '2026-12-19', 'C': 'Dinner with Jo', 'D': 'Eating out', 'E': 64}
D2 = {'B': '2026-12-19', 'C': 'Fuel', 'D': 'Transport', 'E': 45}
D3 = {'B': '2026-12-19', 'C': 'Holiday pot top-up', 'D': 'Holiday fund', 'E': 50}
STEPS = [[], [{'B': D1['B'], 'C': D1['C']}], [{'B': D1['B'], 'C': D1['C'], 'D': D1['D']}], [D1], [D1, D2], [D1, D2, D3]]


def crop(f):
    im = Image.open(f).convert('RGB')
    return im.crop(ImageChops.difference(im, Image.new('RGB', im.size, (255, 255, 255))).getbbox())


ROW = None
for i, ex in enumerate(STEPS):
    name = f's{i}'
    if glob.glob(f'{OUT}/{name}-tx.png'): continue
    f = os.path.join(OUT, name + '.xlsx')
    env = dict(os.environ, EXTRA=json.dumps(ex), TXROWS='505:521')
    subprocess.run(['python3', os.path.join(HERE, 'build_xlsx.py'), f], check=True, env=env, capture_output=True)
    subprocess.run(['python3', R, f, '120'], check=True, capture_output=True)
    subprocess.run(['soffice', '--headless', '--convert-to', 'pdf', '--outdir', OUT, f], check=True, capture_output=True)
    pdf = f[:-5] + '.pdf'
    for p, tag in [(1, 'dash'), (4, 'tx'), (6, 'cal')]:
        subprocess.run(['pdftoppm', '-r', '300', '-png', '-singlefile', '-f', str(p), '-l', str(p), pdf, f'{OUT}/{name}-{tag}'], check=True)
        crop(f'{OUT}/{name}-{tag}.png').save(f'{OUT}/{name}-{tag}.png')
    v = load_workbook(f, data_only=True)
    print(name, 'left', v['Dashboard']['B10'].value, 'wants', v['Dashboard']['J14'].value, 'groups 518-520', [v['Transactions'][f'F{r}'].value for r in (518, 519, 520)])
