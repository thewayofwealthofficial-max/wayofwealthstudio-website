"""Typing stages for the in-use video: full rebuilds of the EXAMPLE file (charts kept) with a wholesale sale typed step by step
on 30 Dec, then its packaging cost, recalculated and rendered by LibreOffice. Per stage: Transactions (rows around the new row),
Dashboard and P&L Statement pages at 300 dpi. Run: python3 video_stages.py"""
import os, sys, glob, json, subprocess
from PIL import Image, ImageChops
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import WORK
from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
R = glob.glob('/root/.claude/skills/synced/*/xlsx/scripts/recalc.py')[0]
OUT = os.path.join(WORK, 'stages'); os.makedirs(OUT, exist_ok=True)
D1 = {'B': '2026-12-28', 'C': 'Gift shop: spring order', 'D': 'Wholesale orders', 'E': 1350}
D2 = {'B': '2026-12-28', 'C': 'Jars for gift shop order', 'D': 'Jars and packaging', 'E': 210}
P = {'B': D1['B'], 'C': D1['C'], 'D': D1['D']}
STEPS = [[], [{'B': D1['B'], 'C': D1['C']}], [P], [dict(P, E=1)], [dict(P, E=13)], [dict(P, E=135)], [D1], [D1, D2]]


def crop(f):
    im = Image.open(f).convert('RGB')
    return im.crop(ImageChops.difference(im, Image.new('RGB', im.size, (255, 255, 255))).getbbox())


for i, ex in enumerate(STEPS):
    name = f's{i}'
    f = os.path.join(OUT, name + '.xlsx')
    env = dict(os.environ, EXTRA=json.dumps(ex), TXROWS='297:313')
    subprocess.run(['python3', os.path.join(HERE, 'build_xlsx.py'), f], check=True, env=env, capture_output=True)
    subprocess.run(['python3', R, f, '120'], check=True, capture_output=True)
    subprocess.run(['soffice', '--headless', '--convert-to', 'pdf', '--outdir', OUT, f], check=True, capture_output=True)
    pdf = f[:-5] + '.pdf'
    for p, tag in [(1, 'dash'), (4, 'tx'), (5, 'pls')]:
        subprocess.run(['pdftoppm', '-r', '600' if tag == 'pls' else '300', '-png', '-singlefile', '-f', str(p), '-l', str(p), pdf, f'{OUT}/{name}-{tag}'], check=True)
        crop(f'{OUT}/{name}-{tag}.png').save(f'{OUT}/{name}-{tag}.png')
    v = load_workbook(f, data_only=True)
    print(name, 'net', v['Dashboard']['B10'].value, 'rev', v['Dashboard']['J10'].value, 'lines 311-312', [v['Transactions'][f'F{r}'].value for r in (311, 312)])
