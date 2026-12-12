# -*- coding: utf-8 -*-
"""Case 1 figure A: HACKberry hand, reference vs Opus delivery, same camera and scale,
plus a matched zoom into the drive bay of each."""
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import studio
import panel as P

ROOT = Path('/Users/qly/QLY/code/pcb_cad_gym_research')
PKG = ROOT / 'data/hard_tasks_20261204/relay_hackberry/layer2b'
REF = PKG / 'grader_only/reference/hand'
OPUS = PKG / 'grader_only/samples/opus_layer2b_new/hand'

W, H = 1600, 1300
VIEW = (0.62, -0.72, 0.52)
PW, PH = 748, 508
ZW, ZH = 748, 296

GREY = (203, 207, 213)
ORANGE = (216, 146, 62)
STEEL = (152, 160, 172)

NEW = {'drum', 'guide_pin', 'guide_pin_2', 'little_sleeve', 'middle_sleeve',
       'ring_sleeve', 'open_plate', 'share_plate'}
REF_ZOOM = {'drum', 'guide_pin_2', 'open_plate', 'share_plate', 'little_sleeve',
            'middle_sleeve', 'ring_sleeve', 'guide_pin'}
OP_ZOOM = {'lever_l1', 'guide_link', 'rocker_l2', 'pin_q', 'rear_pulley_ring',
           'rear_pulley_little', 'rear_pulley_middle', 'idler_ring_e'}


def load(d, pick):
    M, E, C, names = [], [], [], []
    for f in sorted(d.glob('*.step')):
        sh = studio.load_step(f)
        M.append(studio.tessellate(sh, 0.15, 0.30))
        E.extend(studio.sharp_edges(sh, 22.0, 0.20))
        C.append(pick(f.stem))
        names.append(f.stem)
    return M, E, C, names


t0 = time.time()
rm, re_, rc, rn = load(REF, lambda s: ORANGE if s in NEW else GREY)
om, oe, oc, on = load(OPUS, lambda s: STEEL)
print('loaded %.1fs' % (time.time() - t0), flush=True)

BG = dict(bg_top=(238, 240, 243), bg_bot=(236, 238, 241))
xa, ya, _ = studio.camera(VIEW)
bounds = studio.project_bounds(rm + om, re_ + oe, xa, ya)


def zoom_world(lo, hi):
    """projected bounds of one world-space box -> both panels zoom the same physical region."""
    c = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])], float)
    b = studio.project_bounds([], [c], xa, ya)
    return b


# drive bay of both designs: x 10..34, y -108..-70, z -14..14 (mm)
zb_r = zoom_world((10, -108, -14), (34, -70, 14))
zb_o = zb_r
print('zoom ref', np.round(zb_r, 1), 'opus', np.round(zb_o, 1))

im_ref = studio.render(rm, re_, VIEW, PW, PH, bounds, color=rc, ss=2, **BG)
im_op = studio.render(om, oe, VIEW, PW, PH, bounds, color=oc, ss=2, **BG)
z_ref = studio.render(rm, re_, VIEW, ZW, ZH, zb_r, color=rc, ss=2, margin=0.03, **BG)
z_op = studio.render(om, oe, VIEW, ZW, ZH, zb_o, color=oc, ss=2, margin=0.03, **BG)

im, d = P.canvas(W, H)
y = P.header(d, W, 'CASE 1 / hard / relay_hackberry_layer2b',
             '三根手指被一根推杆绑在一起：改完要各自停住，还得压得匀',
             'HACKberry 开源义手（mission-arm/HACKberry de1e6d2e，CC BY-NC-SA 4.0）的某一版完整装配。'
             '只改 hand/ 里的 16 个零件，fixed/ 的 12 件不动；小指、无名指、中指共用一只 ES08MD II 舵机'
             '（6 V 堵转 196 N·mm）。同一相机、同一比例、同一画布；下面是各自传动舱的等比例放大。')

lx, rx, py = 44, 44 + PW + 28, y + 26
P.label(d, (lx, py), '参考解', 26, P.GREEN, '必过 13/13 · 95.49 分 · 15 件，橙标 8 件新增')
P.label(d, (rx, py), 'Opus 5.5 交付', 26, P.RED, '必过 9/13 · 0 分 · 33 件')
P.text(d, (rx + 470, py + 3), '传动舱塞满惰轮、摇摆杆、绳鼓', 19, P.MUT)

P.paste(im, im_ref, (lx, py + 40))
P.paste(im, im_op, (rx, py + 40))

ry = py + 40 + PH + 12
P.text(d, (lx, ry), '传动舱放大（同一放大倍数）：绳 + 两块三孔钢片分力', 19, P.MUT)
P.text(d, (rx, ry), '传动舱放大（同一放大倍数）：杠杆 1:2 + 摆动双槽鼓', 19, P.MUT)
P.paste(im, z_ref, (lx, ry + 26))
P.paste(im, z_op, (rx, ry + 26))

P.footer(d, W, H, [
    '3D 渲染（OCP 读 STEP 三角化 + 自写 z-buffer 光栅器的着色与轮廓；没有仿真，判定另由判分器给出）；等轴测视角，自 +X/−Y/+Z，单位 mm。',
    '数字出处：checks/results_20261206a/ok_reference.json（13/13、95.4923、285.3 s）；evidence/hb2b_opus_20261206_new_v7/delivery/report.json（C6 3.265、C9 264.8 MPa、C10、C11）。',
])

P.save(im, 'hackberry-01-ref-vs-opus.png')
