# -*- coding: utf-8 -*-
"""130-task composition figure, drawn from the site's own content.json taxonomy."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import panel as P
from PIL import ImageDraw

ROOT = Path(__file__).resolve().parents[1]
tax = json.load(open(ROOT / 'assets/content.json'))['taxonomy']
domains = tax['domains']
total = tax['total']
tiers = {t['name']: t['count'] for t in tax['tiers']}
NSUB = sum(len(dm.get('subs', [])) for dm in domains)

W, H = 1600, 950
INK, MUT = P.INK, P.MUT
COL = {'hard': (150, 62, 48), 'mid': (196, 146, 74), 'easy': (126, 158, 132), 'unrated': (176, 182, 190)}
NAME = {'hard': 'hard', 'mid': 'mid', 'easy': 'easy', 'unrated': '未定'}

im, d = P.canvas(W, H)
y = P.header(d, W, 'COMPOSITION / 2026-12-11',
             '130 道题怎么构成：五个领域、%d 类题型、三档难度' % NSUB,
             '数据取自站点 content.json 的 taxonomy（与 RELEASED 台账 130/130 对齐）。'
             '每一行是一个领域，条内按难度分段，右侧是它下面的题型和题数。')

X0, X1 = 250, 980          # bar span in px for 0..40
TOP = int(y) + 40
RH = 104

for i, dom in enumerate(domains):
    cy = TOP + i * RH
    P.text(d, (44, cy + 6), dom['name'], 26, INK)
    P.text(d, (44, cy + 40), '%d 题' % dom['count'], 17, MUT)
    x = X0
    span = X1 - X0
    for t in ('hard', 'mid', 'easy', 'unrated'):
        n = dom['tier_split'][t]
        if not n:
            continue
        w = span * n / 40
        d.rectangle([x, cy, x + w - 2, cy + 46], fill=COL[t])
        if w > 26:
            P.text(d, (x + 8, cy + 12), str(n), 20, (250, 250, 250), 'mono')
        x += w
    # sub-types on the right
    subs = dom.get('subs', [])
    sx = 1010
    for j, sub in enumerate(subs):
        if j >= 3:
            break
        P.text(d, (sx, cy + 2 + j * 16), '%s %d' % (sub['name'], sub['count']), 14, MUT)
    if len(subs) > 3:
        P.text(d, (sx, cy + 50), '… 共 %d 类' % len(subs), 13, MUT)

# legend
ly = TOP + len(domains) * RH + 8
d.line([44, ly, 1556, ly], fill=P.LINE, width=1)
lx = 44
for t in ('hard', 'mid', 'easy', 'unrated'):
    d.rectangle([lx, ly + 22, lx + 16, ly + 38], fill=COL[t])
    P.text(d, (lx + 24, ly + 20), '%s %d' % (NAME[t], tiers.get(t, 0)), 18, INK)
    lx += 170
P.text(d, (44, ly + 54), '合计 %d 题。tier 来自 Harbor tasks_meta；与 RELEASED 台账 130/130 对齐。' % total, 17, MUT)

P.footer(d, W, H, [
    '纯数据图，不是渲染：数值读自 omnifex/showcase/assets/content.json#taxonomy，绘制脚本 render/c6_taxonomy.py。',
    '站上另有一张 1991×1500 的 Sankey（fig-taxonomy-sankey.png）画的是领域→题型→难度的完整流向；这张是它的紧凑版，1600 px，适合卡片和窄栏。',
])
P.save(im, 'taxonomy-130.png')
