# -*- coding: utf-8 -*-
"""Case 1 figure B: a true horizontal section through the Opus delivery at the pin_guide
height, plus the drive-bay ledger. All geometry is cut from the delivered STEPs."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import build123d as bd
from PIL import Image, ImageDraw
import panel as P
import studio

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else '.').resolve()
OPUS = ROOT / 'data/hard_tasks_20261204/relay_hackberry/layer2b/grader_only/samples/opus_layer2b_new/hand'

W, H = 1600, 1100
Z0 = -11.0
XL, XR = 9.0, 40.0
YB, YT = -110.0, -84.0

PALM = (214, 218, 224)
PALM_H = (196, 202, 210)
PIN = (78, 88, 104)

PX, PY, PW, PH = 44, 250, 1010, 660
S = min((PW - 70) / (XR - XL), (PH - 70) / (YT - YB))


def to_px(p):
    return 35 + (p[0] - XL) * S, PH - 35 - (p[1] - YB) * S


def loops(shape, z0, n=1200):
    sec = bd.section(shape, bd.Plane.XY.offset(z0))
    out = []
    for f in sec.faces():
        def pts(w):
            return np.array([[p.X, p.Y] for p in (w.position_at(t)
                                                  for t in np.linspace(0, 1, n, endpoint=False))])
        out.append((pts(f.outer_wire()), [pts(w) for w in f.inner_wires()]))
    return out


palm = bd.import_step(str(OPUS / 'palm.step'))
pin = bd.import_step(str(OPUS / 'pin_guide.step'))
L_palm = loops(palm, Z0)
L_pin = loops(pin, Z0)
print('palm faces', len(L_palm), 'pin faces', len(L_pin))


def hatch_layer(size, step, colour, mask):
    m = Image.new('L', size, 0)
    md = ImageDraw.Draw(m)
    for k in range(-size[1], size[0] + size[1], step):
        md.line([(k, 0), (k + size[1], size[1])], fill=255, width=1)
    return Image.composite(Image.new('RGB', size, colour), Image.new('RGB', size, P.PANEL),
                           Image.composite(m, Image.new('L', size, 0), mask))


def draw_shape(layer, lay, fill, hatch_col, step=9):
    mask = Image.new('L', layer.size, 0)
    md = ImageDraw.Draw(mask)
    for outer, holes in lay:
        md.polygon([to_px(p) for p in outer], fill=255)
        for h in holes:
            md.polygon([to_px(p) for p in h], fill=0)
    layer.paste(Image.new('RGB', layer.size, fill), (0, 0), mask)
    if hatch_col:
        layer.paste(hatch_layer(layer.size, step, hatch_col, mask), (0, 0), mask)
    dd = ImageDraw.Draw(layer)
    for outer, holes in lay:
        dd.line([to_px(p) for p in outer] + [to_px(outer[0])], fill=(58, 68, 80), width=2)
        for h in holes:
            dd.line([to_px(p) for p in h] + [to_px(h[0])], fill=(58, 68, 80), width=2)


# --- draw the section on its own panel-sized layer (never spills)
sec = Image.new('RGB', (PW, PH), P.PANEL)
draw_shape(sec, L_palm, PALM, PALM_H, 12)
draw_shape(sec, L_pin, PIN, None, 4)

im, d = P.canvas(W, H)
y = P.header(d, W, 'CASE 1 / hard / relay_hackberry_layer2b',
             '只打开手背盖，这根销怎么取出来？',
             '把 Opus 的模型沿 z = −11.0 mm 水平剖开，斜线标出树脂。'
             '导向销长 4.5 mm，两端离掌壁只有 0.05 mm 和 0.30 mm，四周留了 0.75 mm。'
             '按题目要求，只能打开手背盖。直径 2 mm 的镊子伸不进去，没法把销夹出来。')
P.panel(im, (PX, PY, PW, PH))
im.paste(sec, (PX, PY))

d = ImageDraw.Draw(im)
g = lambda p: (PX + to_px(p)[0], PY + to_px(p)[1])

bx, by = PX + 50, PY + PH - 26
d.rectangle([bx - 14, by - 26, bx + 10 * S + 60, by + 14], fill=(246, 247, 249))
d.line([bx, by, bx + 10 * S, by], fill=P.INK, width=3)
for i in (0, 5, 10):
    d.line([bx + i * S, by - 5, bx + i * S, by + 5], fill=P.INK, width=2)
P.text(d, (bx + 10 * S + 10, by - 12), '10 mm', 18, P.INK, 'mono')
P.note(d, (PX + 22, PY + 16), ['z = −11.0 mm 剖切 · 俯视 · 单位 mm'], 18, P.MUT)

# pin: x 24.8..29.3, y -96.8..-95.3
p_end = g((29.3, -96.05))
P.leader(d, [p_end, (p_end[0] + 90, p_end[1] - 96), (p_end[0] + 150, p_end[1] - 128)], p_end, P.RED)
P.note(d, (p_end[0] + 156, p_end[1] - 140), ['销端到掌壁 0.05 mm', '沿 +X 推开 2.35 mm 就是实壁'], 20, P.RED)

p_st = g((24.8, -96.05))
P.leader(d, [p_st, (p_st[0] - 70, p_st[1] + 64), (p_st[0] - 120, p_st[1] + 92)], p_st, P.RED)
P.note(d, (p_st[0] - 300, p_st[1] + 96), ['−X 端 0.30 mm；腔体上下各留 0.75 mm', '2 mm 镊子伸不进，2.5 mm 的腔也夹不住'], 19, P.INK)

# ---- locator render (pasted later)
LM, LE = [], []
for f in sorted(OPUS.glob('*.step')):
    sh = studio.load_step(f)
    LM.append(studio.tessellate(sh, 0.35, 0.55))
    LE.extend(studio.sharp_edges(sh, 26.0, 0.4))
LW, LH = 330, 250
xa, ya, _ = studio.camera((0.62, -0.72, 0.52))
lb = studio.project_bounds(LM, LE, xa, ya)
loc = studio.render(LM, LE, (0.62, -0.72, 0.52), LW, LH, lb,
                    color=(178, 186, 196), ss=1, margin=0.05,
                    bg_top=(246, 247, 249), bg_bot=(246, 247, 249))
ld = ImageDraw.Draw(loc)
# project the 8 corners of the cut box and take the axis-aligned hull on screen
corners = np.array([[x, y, z] for x in (XL, XR) for y in (YB, YT) for z in (Z0,)], float)
sx = (corners @ xa - (lb[0] + lb[1]) / 2) * min((LW - 2 * LW * 0.05) / (lb[1] - lb[0]),
                                               (LH - 2 * LH * 0.05) / (lb[3] - lb[2])) + LW / 2
sy = LH / 2 - (corners @ ya - (lb[2] + lb[3]) / 2) * min((LW - 2 * LW * 0.05) / (lb[1] - lb[0]),
                                                         (LH - 2 * LH * 0.05) / (lb[3] - lb[2]))
rx0, ry0 = max(1, sx.min()), max(1, sy.min())
rx1, ry1 = min(LW - 2, sx.max()), min(LH - 2, sy.max())
ld.rectangle([rx0, ry0, rx1, ry1], outline=P.RED, width=2)

LOX, LOY = PX + 596, PY + 402
im.paste(loc, (LOX, LOY))
d.rectangle([LOX, LOY, LOX + LW - 1, LOY + LH - 1], outline=P.LINE, width=1)
P.note(d, (LOX + 8, LOY + 6), ['剖切位置 · 红框 = 上图范围'], 16, P.MUT)

# ---- right ledger
LX = 1090
P.text(d, (LX, PY + 2), 'Opus 没通过的四项检查', 24, P.INK)
rows = [
    ('C6 压紧力比', '3.27×', '小指被挡住，另外两指弯到 80° 时最不均匀。27 组里有 6 组超过 1.30。'),
    ('C9 堵转强度', '264.5 MPa', '树脂上限是 53.7 MPa。电机卡住时，杠杆应力接近这个数的五倍。'),
    ('C10 可维修', '取不出', '销的两端紧挨着掌壁，镊子伸不进去。'),
    ('C11 断一处', '0.0', '无名指或中指断绳时，机构卡死。剩下两指的有效力矩按零计。'),
]
ry = PY + 50
for k, v, note in rows:
    P.text(d, (LX, ry), k, 20, P.MUT)
    P.text(d, (LX, ry + 26), v, 32, P.RED, 'mono')
    ry = P.wrap(d, (LX, ry + 70), note, 440, 18, P.MUT, 'cjk', 1.35) + 22
    d.line([LX, ry - 8, LX + 440, ry - 8], fill=P.LINE, width=1)
    ry += 8

P.text(d, (LX, ry + 8), '参考解通过 13 项，总分 90.85。', 19, P.GREEN)

P.footer(d, W, H, [
    '剖面来自 Opus 的 STEP 文件，用 build123d 切出掌壁和导向销。图中尺寸以毫米为单位。',
    '逐项检查见 assets/case-dexterous.json。销两侧和四周的间隙按 palm.step 的几何形状计算。',
])

P.save(im, 'hackberry-02-section-pin.png')
