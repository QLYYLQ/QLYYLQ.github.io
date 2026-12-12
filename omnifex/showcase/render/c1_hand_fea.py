# -*- coding: utf-8 -*-
"""Case 1 figure C: von Mises contour of lever_l1 from the CalculiX run in fea_hand.py."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import studio
import panel as P
from PIL import Image, ImageDraw
from scipy.spatial import cKDTree

ROOT = Path('/Users/qly/QLY/code/pcb_cad_gym_research')
STEP = ROOT / 'data/hard_tasks_20261204/relay_hackberry/layer2b/grader_only/samples/opus_layer2b_new/hand/lever_l1.step'
WORK = Path(__file__).resolve().parent / '_fea_hand'
vm = np.load(WORK / 'vm.npy')
NODES = np.load(WORK / 'X.npy')
TREE = cKDTree(NODES)

W, H = 1600, 1150
VW, VH = 800, 720
VIEW = (0.62, -0.72, 0.42)

RAMP = [(35, 62, 110), (38, 88, 142), (44, 118, 162), (54, 148, 164), (80, 174, 152),
        (120, 192, 130), (168, 202, 104), (210, 200, 80), (234, 180, 58),
        (240, 148, 44), (230, 104, 38), (208, 62, 32)]
NB = len(RAMP)

shape = studio.load_step(str(STEP))
T = studio.tessellate(shape, 0.075, 0.24)
E = studio.sharp_edges(shape, 22.0, 0.07)
cen = T.mean(1)
d, _ = TREE.query(cen)
v = vm[_]
peak = float(vm.max())
GAMMA = 0.5                       # sqrt colour scale: the field spans 0.1..240 MPa
lv = np.clip((np.power(np.clip(v / peak, 0, 1), GAMMA) * NB).astype(int), 0, NB - 1)

meshes = [T[lv == b] for b in range(NB)]
xa, ya, _ = studio.camera(VIEW)
bounds = studio.project_bounds([T], E, xa, ya)
im = studio.render(meshes, E, VIEW, VW, VH, bounds,
                   color=[RAMP[b] for b in range(NB)], ss=2, margin=0.10,
                   edge_bias=0.2, bg_top=(240, 242, 245), bg_bot=(236, 238, 241))

imf, dr = P.canvas(W, H)
y = P.header(dr, W, 'CASE 1 / hard / relay_hackberry_layer2b',
             '真做一次线弹性静力分析：50 N 演示载荷，杠杆孔边到 240 MPa',
             '对 Opus 交付的 hand/lever_l1.step 直接做 FEA：gmsh 四面体网格（C3D4，0.42 mm，3 042 节点、9 683 单元）'
             '→ CalculiX 2.23 线弹性静力，E = 3160 MPa、ν = 0.38（与判分器 checks/strength.py 同一组树脂参数）。'
             '这是演示工况，不是原题的判据；原题判据是舵机堵转下按 0.3 mm 球量得的 264.8 MPa。')

PX, PY = 44, int(y) + 24
P.panel(imf, (PX, PY, VW, VH))
imf.paste(im, (PX, PY))
d = ImageDraw.Draw(imf)
P.text(d, (PX + 18, PY + 14), 'von Mises 应力 / MPa，未变形显示', 19, P.MUT)

# --- colour bar (own column, right of the model)
cbx, cby, cbw, cbh = PX + VW + 180, PY + 60, 26, 420
for b in range(NB):
    y0 = cby + cbh - (b + 1) * cbh / NB
    d.rectangle([cbx, y0, cbx + cbw, y0 + cbh / NB + 1], fill=RAMP[b])
for k in (0, 50, 100, 150, 200, 240):
    yy = cby + cbh - (k / peak) ** GAMMA * cbh
    d.line([cbx + cbw, yy, cbx + cbw + 7, yy], fill=P.INK, width=1)
    P.text(d, (cbx + cbw + 12, yy - 10), '%d' % k, 16, P.INK, 'mono')
d.rectangle([cbx, cby, cbx + cbw, cby + cbh], outline=P.INK, width=1)
P.text(d, (cbx - 4, cby - 28), 'MPa', 17, P.MUT, 'mono')
P.text(d, (cbx - 4, cby + cbh + 14), '色标按 √ 展开', 16, P.MUT)

# --- annotations on the model
def proj(p):
    p = np.asarray(p, float)
    sc = min((VW - 2 * VW * 0.10) / (bounds[1] - bounds[0]), (VH - 2 * VH * 0.10) / (bounds[3] - bounds[2]))
    cx, cy = (bounds[0] + bounds[1]) / 2, (bounds[2] + bounds[3]) / 2
    return (PX + (p @ xa - cx) * sc + VW / 2, PY + VH / 2 - (p @ ya - cy) * sc)


piv = proj((14.6, -100.5, 8.0))
d.ellipse([piv[0] - 23, piv[1] - 23, piv[0] + 23, piv[1] + 23], outline=P.INK, width=2)
P.note(d, (piv[0] + 30, piv[1] - 12), ['固定：枢轴孔壁 3 向全约束'], 17, P.INK)

ld = proj((20.0, -100.5, 3.5))
P.arrow(d, (ld[0] - 150, ld[1] + 6), (ld[0] - 46, ld[1] + 6), P.INK, 3)
P.note(d, (ld[0] - 296, ld[1] + 20), ['载荷：50 N 沿 +Y，', '余弦分布在中间销孔壁上'], 17, P.INK)

km = int(np.argmax(vm))
pk = proj(NODES[km])
d.ellipse([pk[0] - 8, pk[1] - 8, pk[0] + 8, pk[1] + 8], outline=P.RED, width=3)
P.leader(d, [(pk[0] + 10, pk[1] - 8), (pk[0] + 92, pk[1] - 120), (pk[0] + 116, pk[1] - 196)], (pk[0], pk[1]), P.RED)
P.note(d, (pk[0] + 122, pk[1] - 226), ['峰值 %.1f MPa' % peak,
                                       '孔边 (%.1f, %.1f, %.1f) mm' % tuple(NODES[km])], 18, P.RED)

# --- ledger strip
ly = PY + VH + 26
items = [('峰值 von Mises', '%.1f MPa' % peak), ('最大位移', '1.37 mm'),
         ('单元 / 节点', '9 683 / 3 042'), ('求解', '0.1 s，ccx rc=0'),
         ('树脂抗拉', '53.7 MPa'), ('比值', '%.1f×' % (peak / 53.7))]
for i, (k, val) in enumerate(items):
    x = PX + i * 258
    P.text(d, (x, ly), k, 17, P.MUT)
    P.text(d, (x, ly + 26), val, 26, P.INK, 'mono')

P.footer(d, W, H, [
    '有限元：本机 gmsh 4.15.2 + CalculiX 2.23（conda 环境 omnifex-ccx），单位 N·mm·MPa；云图取自 .frd 的节点应力，按最近节点给表面三角形着色。',
    '工况：枢轴孔壁全约束；中间销孔壁余弦分布 50 N 沿 +Y，载荷点距枢轴 4.5 mm。脚本 render/fea_hand.py，网格与 .frd 留在 render/_fea_hand/。',
])
P.save(imf, 'hackberry-03-fea.png')
