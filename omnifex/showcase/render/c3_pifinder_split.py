# -*- coding: utf-8 -*-
"""Case 3 (PiFinder) figure A: reference vs Neon delivery, same camera and scale."""
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import studio
import panel as P

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else '.').resolve()
REF = ROOT / 'data/new_tasks_20261210/joint_pifinder_optics_baffle/reference/cad'
NEON = Path(sys.argv[2] if len(sys.argv) > 2 else '/private/tmp/omnifex_claude_trials/sbx1210_neon_vis_joint_pifinder_optics_baffle/work/cad')

W, H = 1600, 1216
VIEW = (0.60, -0.78, 0.44)
PW, PH = 748, 620
ZW, ZH = 748, 296

SHELL = (198, 200, 204)
BAFFLE = (72, 78, 88)
DOVETAIL = (214, 158, 92)


def load(d):
    M, E, C, V = [], [], [], []
    for f, col in (('main_housing.step', SHELL), ('optical_baffle.step', BAFFLE),
                   ('thermal_dovetail.step', DOVETAIL)):
        sh = studio.load_step(str(d / f))
        M.append(studio.tessellate(sh, 0.12, 0.28))
        E.extend(studio.sharp_edges(sh, 20.0, 0.15))
        C.append(col)
        V.append(studio.volume_mm3(sh))
    return M, E, C, V


t0 = time.time()
rm, re_, rc, rv = load(REF)
nm, ne, nc, nv = load(NEON)
print('loaded %.1fs' % (time.time() - t0), flush=True)
print('ref  volumes', [round(v / 1000, 1) for v in rv], 'total %.1f cm3' % (sum(rv) / 1000))
print('neon volumes', [round(v / 1000, 1) for v in nv], 'total %.1f cm3' % (sum(nv) / 1000))

BG = dict(bg_top=(240, 242, 245), bg_bot=(236, 238, 241))
xa, ya, _ = studio.camera(VIEW)
bounds = studio.project_bounds(rm + nm, re_ + ne, xa, ya)
im_ref = studio.render(rm, re_, VIEW, PW, PH, bounds, color=rc, ss=2, **BG)
im_ne = studio.render(nm, ne, VIEW, PW, PH, bounds, color=nc, ss=2, **BG)

im, d = P.canvas(W, H)
y = P.header(d, W, 'CASE 3 / hard / joint_pifinder_optics_baffle',
             '一只挂在望远镜侧面的找星相机：换 M12 镜头、做遮光罩、做外壳、做铝底座',
             'PiFinder Rev4（brickbots/PiFinder，GPL-3.0，上游 f78d942）。起点只有原版 KiCad 工程，'
             'CAD 目录是空的：光学罩、头部外壳、铝均温燕尾三件都要从零建，并与板子共用由四个 M2.5 孔实时定出的坐标系。'
             '同一相机、同一比例、同一画布；左参考解，右 Neon 交付。')

lx, rx, py = 44, 44 + PW + 28, y + 26
P.label(d, (lx, py), '参考解', 26, P.GREEN, '必过 6/6 · 品味 53.26%')
P.label(d, (rx, py), 'Gemini 4 Neon 交付', 26, P.RED, '必过 4/6 · FAIL')

P.paste(im, im_ref, (lx, py + 40))
P.paste(im, im_ne, (rx, py + 40))

ry = py + 40 + PH + 12
P.text(d, (lx, ry), '三件 129.2 cm³（壳 54.2 / 罩 12.5 / 底座 62.5）', 19, P.MUT)
P.text(d, (rx, ry), '三件 186.0 cm³（壳 40.4 / 罩 28.8 / 底座 116.8），多 44%；挂 C2 壁厚、C3 间隙', 19, P.RED)

P.footer(d, W, H, [
    '3D 渲染（OCP 三角化 + 自写 z-buffer 光栅器，无 GUI、无仿真）；等轴测视角，自 +X/−Y/+Z，单位 mm；只渲交付的三个 STEP，不含 PCB 实体。',
    '体积由 BRepGProp.VolumeProperties_s 直接算；判决与数字：checks/THRESHOLD_SOURCES.json、samples_report.json、data/deck_v6/case_dossiers/joint_pifinder_optics_baffle.md 第 3 页。',
])

P.save(im, 'pifinder-01-ref-vs-neon.png')

thumb = studio.render(nm, ne, VIEW, 800, 500, studio.project_bounds(nm, ne, xa, ya),
                      color=nc, ss=2, margin=.055, bg_top=(249, 248, 244), bg_bot=(229, 232, 226))
P.save(thumb, 'thumb-pifinder-01.png', 800)
