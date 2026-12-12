# -*- coding: utf-8 -*-
"""Case 2 figure B: the two rectangles on the GDEY0213B74 drawing and what each model picked.
All rectangles are numbers the judge measured or the manual gives; nothing is sketched by eye."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import panel as P
from PIL import ImageDraw

W, H = 1600, 1200
INK, MUT, GREEN, RED = P.INK, P.MUT, P.GREEN, P.RED

GLASS = (3.10, 1.675, 62.30, 30.875)     # 59.20 x 29.20 module, M09 detail glass_origin_xy
AA = (5.80, 4.42, 54.35, 28.13)          # 48.55 x 23.71 active area, M09 aa_xy
REF_W = (5.40, 4.12, 54.75, 28.625)      # reference: AA + margins [0.4, 0.4, 0.3, 0.495]
SON_W = (7.275, 3.975, 56.625, 28.475)   # Sonnet delivery, M09 window_xy

PX, PY, PW, PH = 44, 250, 1000, 500
SC = min((PW - 80) / 66.0, (PH - 70) / 32.0)


def g(x, y):
    return (PX + 44 + x * SC, PY + PH - 40 - y * SC)


def rect(dr, box, **kw):
    a, b = g(box[0], box[1]), g(box[2], box[3])
    dr.rectangle([min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])], **kw)


im, d = P.canvas(W, H)
y = P.header(d, W, 'CASE 2 / mid / epaper_logger_213_18650',
             '问题在哪：手册上两个矩形，选错一个就是 0 分',
             'GDEY0213B74 的机械图印着两个框：视窗区 Viewing Area 49.35 × 24.50，有效显示区 Active Area 48.55 × 23.71，'
             '两者在非 FPC 端相差 0.40 mm。参考解把 49.35 × 24.50 的窗口对有效区居中，四边留 0.4 / 0.4 / 0.3 / 0.495 mm；'
             'Sonnet 5.5 的交付按视窗区摆，结果窗口左边缘切进有效区 1.475 mm。')

P.panel(im, (PX, PY, PW, PH))
d = ImageDraw.Draw(im)
rect(d, GLASS, outline=(120, 128, 138), width=2)
rect(d, AA, fill=(58, 62, 68), outline=INK, width=2)
rect(d, REF_W, outline=GREEN, width=3)
rect(d, SON_W, outline=RED, width=3)

x0 = g(AA[0], 0)[0]
y0 = g(0, AA[3])[1]
y1 = g(0, AA[1])[1]
P.hatch(d, (x0, y0, g(SON_W[0], 0)[0], y1), step=6, color=(226, 156, 142), width=2)

P.text(d, (g(GLASS[0], GLASS[3])[0] + 4, g(GLASS[0], GLASS[3])[1] + 6), 'GDEY0213B74 模块 59.20 × 29.20', 16, MUT)
P.text(d, (g(29, 16)[0], g(29, 16)[1]), '有效显示区 AA 48.55 × 23.71', 19, (240, 242, 245), 'cjk', 'mm')

ly = PY + PH + 12
d.rectangle([PX, ly + 4, PX + 18, ly + 18], fill=(58, 62, 68))
P.text(d, (PX + 26, ly), '有效显示区 48.55 × 23.71', 18, INK)
d.rectangle([PX + 290, ly + 4, PX + 308, ly + 18], outline=GREEN, width=3)
P.text(d, (PX + 316, ly), '参考解窗口（四边留 0.4）', 18, GREEN)
d.rectangle([PX + 620, ly + 4, PX + 638, ly + 18], outline=RED, width=3)
P.text(d, (PX + 646, ly), 'Sonnet 窗口；斜线是它切掉的有效区', 18, RED)

ZX, ZY, ZW, ZH = 44, ly + 48, 470, 300
P.panel(im, (ZX, ZY, ZW, ZH))
d = ImageDraw.Draw(im)
zx0, zx1 = 4.3, 11.6
zy0, zy1 = 24.0, 29.4
S2 = min((ZW - 70) / (zx1 - zx0), (ZH - 60) / (zy1 - zy0))


def g2(x, y):
    return (ZX + 36 + (x - zx0) * S2, ZY + ZH - 30 - (y - zy0) * S2)


def zr(dr, xa, xb, **kw):
    a, b = g2(xa, zy0), g2(xb, zy1)
    dr.rectangle([min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])], **kw)


zr(d, GLASS[0], zx1, outline=(120, 128, 138), width=2)
zr(d, AA[0], zx1, fill=(58, 62, 68))
P.hatch(d, (g2(AA[0], zy0)[0], g2(AA[0], zy1)[1], g2(SON_W[0], zy0)[0], g2(AA[0], zy0)[1]),
        step=5, color=(226, 156, 142), width=2)
d.line([g2(REF_W[0], zy0), g2(REF_W[0], zy1)], fill=GREEN, width=3)
d.line([g2(SON_W[0], zy0), g2(SON_W[0], zy1)], fill=RED, width=3)

P.dim(d, (g2(AA[0], 0)[0], g2(0, 27.4)[1]), (g2(SON_W[0], 0)[0], g2(0, 27.4)[1]), 46, '1.475', RED, 16, side=1)
P.dim(d, (g2(REF_W[0], 0)[0], g2(0, 25.2)[1]), (g2(AA[0], 0)[0], g2(0, 25.2)[1]), 26, '0.40', GREEN, 16)
P.text(d, (ZX + 22, ZY + 8), '左边局部放大', 16, MUT)
P.text(d, (ZX + 22, ZY + ZH - 26), '深色 = 有效区；灰竖线 = 模块边', 15, MUT)

LX = 560
P.text(d, (LX, ZY - 4), '同一张手册图，两组读数', 21, INK)
rows = [
    ('有效显示区 AA', '48.55 × 23.71 mm', 'M09 aa_xy'),
    ('视窗区 VA', '49.35 × 24.50 mm', '与非 FPC 端 AA 差 0.40'),
    ('参考解窗口', '49.35 × 24.50 mm', '余量 0.4 / 0.4 / 0.3 / 0.495；最大误差 0.10'),
    ('Sonnet 窗口', '49.35 × 24.50 mm', '余量 −1.475 / 2.275 / 0.45 / 0.345'),
]
ry = ZY + 32
for k, v, note in rows:
    P.text(d, (LX, ry), k, 16, MUT)
    P.text(d, (LX + 150, ry - 3), v, 19, INK, 'mono')
    P.text(d, (LX + 390, ry), note, 15, MUT)
    ry += 34

P.note(d, (LX, ry + 10), ['裁切量 31.6456 mm³（限值 ≤ 0.02）→ M09 fail；',
                        '同一次交付另外 15 项必过全过、品味 86.67；挂一项即 0 分。'], 18, RED)

P.footer(d, W, H, [
    '这是重绘的尺寸图，不是渲染：矩形全部取自判分器对 Sonnet 交付的实测（M09 detail 的 aa_xy / window_xy）与参考解实测余量，没有目测描图。',
    '出处：tiering_kit/results/epaper_logger_213_18650.report.json#checks.M09、#checks.TS01；参考解 constants.scad 的 WindowLength / WindowOffsetNonFPC。',
])
P.save(im, 'epaper-02-window.png')
