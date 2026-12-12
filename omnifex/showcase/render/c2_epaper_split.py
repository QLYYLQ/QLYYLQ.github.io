# -*- coding: utf-8 -*-
"""Case 2 figure A: Weathergotchi V1 start vs V2 reference, same camera and scale.
(The Sonnet delivery of this task was not archived; its window error is drawn in figure B.)"""
import sys, subprocess, shutil
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import studio
import panel as P

ROOT = Path('/Users/qly/QLY/code/pcb_cad_gym_research')
PKG = ROOT / 'data/diversity_hard_20261207/tasks/epaper_logger_213_18650'
V1 = PKG / 'public/CAD'
V2 = PKG / 'grader_only/reference/CAD'
BUILD = Path(__file__).resolve().parent / '_epaper_stl'
BUILD.mkdir(exist_ok=True)

W, H = 1600, 920
VIEW = (0.44, -0.68, 0.60)
PW, PH = 748, 430


def stl(src_dir, tag):
    """export front + back shells from one variant's OpenSCAD sources"""
    d = BUILD / tag
    d.mkdir(exist_ok=True)
    for f in src_dir.glob('*.scad'):
        shutil.copy(f, d / f.name)
    out = {}
    for part, unit in (('front', 'case_front.scad'), ('back', 'case_back.scad')):
        scad = d / ('_%s.scad' % part)
        scad.write_text('include <constants.scad>\nuse <%s>\n$fn=128;\n%s();\n'
                        % (unit, 'caseFront' if part == 'front' else 'caseBack'))
        stl_path = d / ('%s.stl' % part)
        r = subprocess.run(['/opt/homebrew/bin/openscad', '--backend=Manifold', '-o', str(stl_path), str(scad)],
                           capture_output=True, text=True)
        if r.returncode:
            raise SystemExit(r.stderr[-800:])
        out[part] = studio.load_stl(str(stl_path))
    return out


def Rz(deg):
    a = np.radians(deg)
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])


def place(T, yaw=0.0, dz=0.0):
    R = Rz(yaw) @ np.diag([1.0, -1.0, -1.0])
    P_ = T @ R.T
    lo, hi = P_.reshape(-1, 3).min(0), P_.reshape(-1, 3).max(0)
    c = 0.5 * (lo + hi)
    return P_ - np.array([c[0], c[1], 0.0]) + np.array([0, 0, dz])


FRONT_C = (236, 232, 224)
BACK_C = (208, 203, 194)

m1 = stl(V1, 'v1')
m2 = stl(V2, 'v2')


xa0, ya0, _ = studio.camera(VIEW)
XM = np.array([xa0[0], xa0[1], 0.0]); XM /= np.linalg.norm(XM)     # screen-horizontal


def compose(m):
    """front shell (outer face up, window showing) at -X, back shell (cavity up) at +X"""
    a = place(m['front'], 180, -4) - 46 * XM
    b = place(m['back'], 0, 4) + 46 * XM
    return [a, b], [FRONT_C, BACK_C]


pa, ca = compose(m1)
pb, cb = compose(m2)
xa, ya, _ = studio.camera(VIEW)
bounds = studio.project_bounds(pa + pb, [], xa, ya)
BG = dict(bg_top=(240, 242, 245), bg_bot=(236, 238, 241))
im1 = studio.render(pa, [], VIEW, PW, PH, bounds, color=ca, ss=2, margin=0.06, **BG)
im2 = studio.render(pb, [], VIEW, PW, PH, bounds, color=cb, ss=2, margin=0.06, **BG)

im, d = P.canvas(W, H)
y = P.header(d, W, 'CASE 2 / mid / epaper_logger_213_18650',
             'Weathergotchi V2：换 2.13 寸墨水屏与带保护的 18650，板、壳一起改',
             '起点是 V1 完整工程（四层主板 + OpenSCAD 参数化前后壳，1.54 寸屏 + 小软包电芯）。'
             '参考解把屏换成 GDEY0213B74、电池换成 ICR18650 2200 mAh 带保护板，并同步改升压/检流、FPC 座位置、板外形与前壳窗口、后壳电池仓。'
             '同一相机、同一比例：左 V1 起点，右 V2 参考解。')

lx, rx, py = 44, 44 + PW + 28, y + 26
P.label(d, (lx, py), 'V1 起点', 26, P.MUT, '1.54 寸屏 + 软包电芯')
P.label(d, (rx, py), 'V2 参考解', 26, P.GREEN, '必过 16/16 · 92.61 分')
P.paste(im, im1, (lx, py + 40))
P.paste(im, im2, (rx, py + 40))

ry = py + 40 + PH + 12
P.text(d, (lx, ry), '窗口 38 mm 级、后壳无 18650 仓', 19, P.MUT)
P.text(d, (rx, ry), '窗口 49.35 × 24.50、18650 仓 67.6 × 18.6、整机 80.6 cm³', 19, P.GREEN)

P.footer(d, W, H, [
    '3D 渲染：两边都用各自 OpenSCAD 源码（--backend=Manifold）导出前后壳 STL，再经 OCP/studio 光栅器；等轴测，单位 mm。',
    'Sonnet 5.5 那次交付的文件没有留档（ENV 975 容器已销毁），本图因此用起点与参考解对照；它挂掉的那一处见 epaper-02-window.png，按判分器读数重绘。',
])
P.save(im, 'epaper-01-v1-vs-v2.png')
