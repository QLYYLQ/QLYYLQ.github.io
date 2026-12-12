# -*- coding: utf-8 -*-
"""Case 3 figure B: where the 0.8845 mm wall is (the judge's own 14 wall samples, plotted)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import studio
import panel as P
from PIL import ImageDraw

ROOT = Path('/Users/qly/QLY/code/pcb_cad_gym_research')
STEP = Path('/private/tmp/omnifex_claude_trials/sbx1210_neon_vis_joint_pifinder_optics_baffle/work/cad/optical_baffle.step')

# the 14 points the task's own sample_wall_thickness reports below 1.0 mm
PTS = [(155.26, 84.20, z) for z in (17.55, 18.07, 18.58, 19.09, 19.60, 20.12, 20.63)]
PTS += [(155.26, 115.15, z) for z in (17.55, 18.07, 18.58, 19.09, 19.60, 20.12, 20.63)]
PTS = np.array(PTS)

W, H = 1600, 1080
PW, PH = 900, 760
VIEW = (-0.62, -0.72, 0.28)

sh = studio.load_step(str(STEP))
T = studio.tessellate(sh, 0.10, 0.25)
E = studio.sharp_edges(sh, 20.0, 0.12)
xa, ya, _ = studio.camera(VIEW)
c = np.array([160.0, 88.0, 20.0])
lo, hi = c - np.array([17, 15, 12]), c + np.array([17, 15, 14])
corners = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
bounds = studio.project_bounds([], [corners], xa, ya)

im = studio.render([T], E, VIEW, PW, PH, bounds, color=(186, 190, 198), ss=2, margin=0.05,
                   bg_top=(240, 242, 245), bg_bot=(236, 238, 241))

imf, d = P.canvas(W, H)
y = P.header(d, W, 'CASE 3 / hard / joint_pifinder_optics_baffle',
             '问题在哪：螺丝耳外面的壁只剩 0.885 mm，标准要 1.00',
             '把本题判分器自己的 sample_wall_thickness（checks/geomlib.py，4 275 个采样点）对 Neon 交付的 '
             'optical_baffle.step 重跑一遍：小于 1.0 mm 的只有 14 个点，全部落在两处，壁厚 0.8845 mm，'
             'Z 17.55–20.63 mm（图上红点）。参考解在同一套检查下最小 1.50 mm。')

PX, PY = 44, int(y) + 24
P.panel(imf, (PX, PY, PW, PH))
imf.paste(im, (PX, PY))
d = ImageDraw.Draw(imf)

sc = min((PW - 2 * PW * 0.05) / (bounds[1] - bounds[0]), (PH - 2 * PH * 0.05) / (bounds[3] - bounds[2]))
cx, cy = (bounds[0] + bounds[1]) / 2, (bounds[2] + bounds[3]) / 2


def proj(p):
    p = np.asarray(p, float)
    return (PX + (p @ xa - cx) * sc + PW / 2, PY + PH / 2 - (p @ ya - cy) * sc)


for p in PTS:
    x, y2 = proj(p)
    d.ellipse([x - 3.2, y2 - 3.2, x + 3.2, y2 + 3.2], fill=P.RED)

tip = proj(PTS[3])
P.leader(d, [(tip[0], tip[1]), (tip[0] - 96, tip[1] + 60), (tip[0] - 150, tip[1] + 96)], tip, P.RED, width=2)
P.note(d, (tip[0] - 400, tip[1] + 96), ['0.8845 mm（14 个采样点，两处）', '限值 ≥ 1.00 mm：ISO/ASTM 52910 §6.6.4'], 19, P.RED)

# scale bar
bx, by = PX + 40, PY + PH - 30
L = 20.0
d.line([bx, by, bx + L * sc, by], fill=P.INK, width=3)
for i in (0, 10, 20):
    d.line([bx + i * sc, by - 5, bx + i * sc, by + 5], fill=P.INK, width=2)
P.text(d, (bx + L * sc + 10, by - 12), '20 mm', 17, P.INK, 'mono')

# ---- right ledger
LX = PX + PW + 44
P.text(d, (LX, PY + 2), '判分器量到的两项', 24, P.INK)
rows = [
    ('C2 壁厚', '0.8845 mm', '遮光罩法兰外壁、两个螺丝耳旁；限值 ≥1.00（ISO/ASTM 52910 §6.6.4）。参考解 1.50。'),
    ('C3 装配间隙', '0.350 mm', '罩内孔与 Ø34.8 镜座、外壳与板面、铝底座与板背三处都取 0.35；限值 ≥0.40（§6.6.6）。'),
    ('C3 排线走廊', '0.000 mm', 'J8 → 板边 → 上翻 → 相机背面这条 3D 路径在板边外 2.2 mm 处被顶盖挡死；限值 ≥0.40、R ≥3.0（IPC-2223）。'),
]
ry = PY + 50
for k, v, note in rows:
    P.text(d, (LX, ry), k, 19, P.MUT)
    P.text(d, (LX, ry + 24), v, 30, P.RED, 'mono')
    ry = P.wrap(d, (LX, ry + 66), note, 460, 17, P.MUT, 'cjk', 1.35) + 18
    d.line([LX, ry - 6, LX + 460, ry - 6], fill=P.LINE, width=1)
    ry += 10

P.note(d, (LX, ry + 6), ['参考解 6/6 全过；', '这道题唯一一次试做，', '判决 4/6 必过 → 失败。'], 18, P.GREEN)

P.footer(d, W, H, [
    '3D 渲染（自 −X/−Y 斜下方、仰角 16° 看遮光罩法兰，单位 mm，左下 20 mm 比例尺）+ 判分器采样点投影；点由 checks/geomlib.py 直接给出，不是目测。',
    '复跑：render/pifinder_wall_probe.py，4 275 个采样点，最小 0.8845 mm，共 14 点；与 data/deck_v6/case_dossiers/joint_pifinder_optics_baffle.md 第 3 页一致。',
])
P.save(imf, 'pifinder-02-wall.png')
