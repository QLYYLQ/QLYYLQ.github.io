# -*- coding: utf-8 -*-
"""Task composition figure, drawn from the site's own content.json taxonomy."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import panel as P
from PIL import ImageDraw

ROOT = Path(__file__).resolve().parents[1]
data = json.loads((ROOT / 'assets/content.json').read_text())
tax = data['taxonomy']
domains = tax['domains']
total = tax['total']
tiers = {t['name']: t['count'] for t in tax['tiers']}
NSUB = sum(len(dm.get('subs', [])) for dm in domains)

W, H = 1600, 950
INK, MUT = P.INK, P.MUT
COL = {'hard': '#b7410e', 'mid': '#206ba5', 'easy': '#09764e', 'pending': '#737873'}
NAME = {'hard': 'Hard', 'mid': 'Mid', 'easy': 'Easy', 'pending': '待定'}

im, d = P.canvas(W, H)
y = P.header(d, W, 'COMPOSITION / ' + data['scale']['as_of'],
             f'{total} 道归档题，五个领域，{NSUB} 类题型',
             '每一行代表一个领域，颜色代表难度。灰色表示尚未定档。右侧列出各题型的数量。')
X0, X1 = 250, 980
maximum = max(dom['count'] for dom in domains)
TOP = int(y) + 40
RH = 104

for i, dom in enumerate(domains):
    cy = TOP + i * RH
    label = {'Joint':'联合', 'Firmware':'固件', 'SPICE-RF':'SPICE/RF'}.get(dom['name'], dom['name'])
    P.text(d, (44, cy + 6), label, 26, INK)
    P.text(d, (44, cy + 40), '%d 题' % dom['count'], 17, MUT)
    x = X0
    span = X1 - X0
    for t in ('hard', 'mid', 'easy', 'pending'):
        n = dom['tier_split'][t]
        if not n:
            continue
        w = span * n / maximum
        d.rectangle([x, cy, x + w - 2, cy + 46], fill=COL[t])
        if w > 26:
            P.text(d, (x + 8, cy + 12), str(n), 20, (250, 250, 250), 'mono')
        else:
            P.text(d, (x + w + 6, cy + 12), str(n), 20, COL[t], 'mono')
        x += w
    # sub-types on the right
    subs = dom.get('subs', [])
    sx = 1010
    for j, sub in enumerate(subs):
        P.text(d, (sx + (j//3)*267, cy + 2 + (j%3)*25), '%s %d' % (sub['name'], sub['count']), 18, MUT)

# legend
ly = TOP + len(domains) * RH + 8
d.line([44, ly, 1556, ly], fill=P.LINE, width=1)
lx = 44
for t in ('hard', 'mid', 'easy', 'pending'):
    d.rectangle([lx, ly + 22, lx + 16, ly + 38], fill=COL[t])
    P.text(d, (lx + 24, ly + 20), '%s %d' % (NAME[t], tiers.get(t, 0)), 18, INK)
    lx += 170
P.footer(d, W, H, [
    '每道题只计一次，难度以最近一次确认的结果为准。',
    '逐题数据见 assets/mix.json。打开 Omnifex 项目介绍的 06 / MIX，可以筛选难度并查找题目。',
])
P.save(im, 'taxonomy.png')
