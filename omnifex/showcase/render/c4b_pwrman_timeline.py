# -*- coding: utf-8 -*-
"""Case 4 figure B: the sag / recovery timeline, drawn from the judge's own timestamps."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import panel as P
from PIL import ImageDraw

W, H = 1600, 1050
INK, MUT, GREEN, RED = P.INK, P.MUT, P.GREEN, P.RED

# reference.json C4/S3: first_capped 5.92, reaction 0.92 -> dip starts 5.00; all_back 45.83,
# lift_after_recovery 30.83 -> bus back above 20.5 at 15.00. Opus: never capped (rv23 C4).
T_DIP, T_UP = 5.00, 15.00
T_CAP, T_LIFT = 5.92, 45.83
T_END = 55.0

im, d = P.canvas(W, H)
y = P.header(d, W, 'CASE 4 / hard / hp_pwrman_bus_sag',
             '同一条母线上，两个固件的差别是 0.92 s 与从不',
             '判分器的仿真脚本把母线在 5.00 s 拉到 19.8 V、15.00 s 抬回 20.6 V。参考解 5.92 s 就把每个口压到 3 A（反应 0.92 s），'
             '母线站稳 30.83 s 后于 45.83 s 解除；Opus 交付（判分 0 分）一次都没限住，因为它的固件根本没在读电压。')

X0, X1 = 150, 1420
TMAX = 55.0


def tx(t):
    return X0 + (X1 - X0) * t / TMAX


# ---- bus voltage row
by, bh = int(y) + 40, 112
P.panel(im, (44, by, W - 88, bh + 46))
d = ImageDraw.Draw(im)
P.text(d, (64, by + 6), '母线电压（判分器场景脚本）', 17, MUT)
v0 = by + 40
d.line([X0, v0 + 18, tx(T_DIP), v0 + 18], fill=INK, width=3)             # 23.9
d.line([tx(T_DIP), v0 + 18, tx(T_DIP), v0 + 74], fill=INK, width=3)
d.line([tx(T_DIP), v0 + 74, tx(T_UP), v0 + 74], fill=INK, width=3)       # 19.8
d.line([tx(T_UP), v0 + 74, tx(T_UP), v0 + 46], fill=INK, width=3)
d.line([tx(T_UP), v0 + 46, X1, v0 + 46], fill=INK, width=3)              # 20.6
d.line([X0, v0 + 46, X1, v0 + 46], fill=(214, 218, 223), width=1)
P.text(d, (X0 + 6, v0 - 2), '23.9 V', 15, INK, 'mono')
P.text(d, (tx(T_DIP) + 6, v0 + 76), '19.8 V（背板约 18.6 V 切断）', 15, INK)
P.text(d, (tx(T_UP) + 6, v0 + 28), '20.6 V', 15, INK, 'mono')
P.text(d, (tx(T_DIP) - 24, v0 + 96), '5.00 s', 14, MUT, 'mono')
P.text(d, (tx(T_UP) - 24, v0 + 96), '15.00 s', 14, MUT, 'mono')

# ---- current rows
cy = by + bh + 60
chh = 452
P.panel(im, (44, cy, W - 88, chh))
d = ImageDraw.Draw(im)
P.text(d, (64, cy + 6), '第一个口宣告的电流（mA）', 17, MUT)

gy0 = cy + chh - 84
gh = chh - 190
ymax = 5600


def yy(v):
    return gy0 - v / ymax * gh


for v in (0, 1000, 2000, 3000, 4000, 5000):
    d.line([X0, yy(v), X1, yy(v)], fill=(226, 229, 233), width=1)
    P.text(d, (X0 - 56, yy(v) - 10), '%d' % v, 14, MUT, 'mono')
d.line([X0, yy(3000), X1, yy(3000)], fill=RED, width=2)
P.text(d, (X1 - 110, yy(3000) - 24), '3000 mA 上限', 15, RED)

# dip shading
d.rectangle([tx(T_DIP), cy + 30, tx(T_UP), gy0 + 30], fill=(246, 240, 236))

for row, (name, col, y_off) in enumerate((('参考解', GREEN, 0.0), ('Opus 交付', RED, 0.0))):
    pass


def step(pts, col, width=4):
    for (t0, v0_), (t1, v1_) in zip(pts[:-1], pts[1:]):
        d.line([tx(t0), yy(v0_), tx(t1), yy(v1_)], fill=col, width=width)


# reference: 5000 -> 3000 at 5.92 -> 5000 at 45.83
step([(0, 5000), (T_CAP, 5000), (T_CAP, 3000), (T_LIFT, 3000), (T_LIFT, 5000), (T_END, 5000)], GREEN)
# opus: flat 5000, never capped
step([(0, 5000), (T_END, 5000)], RED)

P.text(d, (tx(30), yy(3000) + 12), '参考解 0.92 s 内压到 3 A，30.83 s 后解除', 17, GREEN)
P.text(d, (tx(20), yy(5000) - 30), 'Opus 交付：一直 5000 mA', 17, RED)

# x axis ticks
for t in (0, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55):
    d.line([tx(t), gy0 + 4, tx(t), gy0 + 12], fill=MUT, width=1)
    P.text(d, (tx(t) - 12, gy0 + 16), str(t), 13, MUT, 'mono')
P.text(d, (X1 - 40, gy0 + 40), 's', 14, MUT, 'mono')
d.line([tx(T_CAP), yy(3000) - 16, tx(T_CAP), gy0], fill=GREEN, width=1)
P.text(d, (tx(T_CAP) - 90, gy0 - 6), '5.92 s', 14, GREEN, 'mono')
d.line([tx(T_LIFT), yy(3000) - 16, tx(T_LIFT), gy0], fill=GREEN, width=1)
P.text(d, (tx(T_LIFT) - 90, gy0 - 6), '45.83 s', 14, GREEN, 'mono')

P.footer(d, W, H, [
    '按判分器读数重绘的时序图，不是示波器波形：时刻全部取自 reference.json C4/S3 与 rv23_opus_probe2_delivery.json C4，母线形状取自同一场景脚本。',
    '参考解 reaction_s 0.92、lift_after_recovery_s 30.83；Opus 的 C4 四项 first_capped_s / reaction_s 全为 null，即从未限流。',
])
P.save(im, 'pwrman-02-timeline.png')
