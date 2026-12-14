# -*- coding: utf-8 -*-
"""Case 2 figure A: Weathergotchi V1 start vs V2 reference, same camera and scale."""
import sys, subprocess, shutil, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import studio
import panel as P

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else '.').resolve()
PKG = ROOT / 'data/diversity_hard_20261207/tasks/epaper_logger_213_18650'
V1 = PKG / 'public/CAD'
V2 = PKG / 'grader_only/reference/CAD'
CACHE = tempfile.TemporaryDirectory(prefix='omnifex-epaper-')
BUILD = Path(CACHE.name)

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
        r = subprocess.run(['openscad', '--backend=Manifold', '-o', str(stl_path), str(scad)],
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
             '墨水屏大了一圈，电池也换成了圆柱形',
             '温湿度记录仪的屏幕从 1.54 寸换成 2.13 寸，前壳的窗口也得加宽。'
             '新后壳里多了几道弧形支架，用来托住一节 18650 电池。')

lx, rx, py = 44, 44 + PW + 28, y + 54
P.label(d, (lx, py), 'V1 起点', 26, P.MUT, '1.54 寸屏 + 软包电芯')
P.label(d, (rx, py), 'V2 参考解', 26, P.GREEN, '必过 16/16 · Taste 3.5 得 63.04 分')
P.paste(im, im1, (lx, py + 40))
P.paste(im, im2, (rx, py + 40))

ry = py + 40 + PH + 12
P.text(d, (lx, ry), '原来的后壳用来放扁平的软包电池。', 19, P.MUT)
P.text(d, (rx, ry), '新窗口宽 49.35 mm，高 24.50 mm。整机体积 80.63 cm³。', 19, P.GREEN)

P.footer(d, W, H, [
    '两组外壳都按原始 OpenSCAD 文件渲染，视角和比例相同。每组左边是前壳，右边是后壳。',
    '图中只展示原版和参考解。Neon 与 Sonnet 5.5 的窗口位置见图 05。',
])
P.save(im, 'epaper-01-v1-vs-v2.png')

thumb = studio.render(pb, [], VIEW, 800, 500, studio.project_bounds(pb, [], xa, ya),
                      color=cb, ss=2, margin=.055, bg_top=(249, 248, 244), bg_bot=(229, 232, 226))
P.save(thumb, 'thumb-epaper-01.png', 800)
