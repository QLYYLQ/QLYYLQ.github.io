# -*- coding: utf-8 -*-
"""Case 2 figure B. Compare the two windows in common display coordinates."""
import json
from pathlib import Path

import panel as P

source = Path(__file__).resolve().parents[1] / 'assets/case-mid.json'
runs = json.loads(source.read_text())['submissions']
W, H = 1600, 1200
im, d = P.canvas(W, H)
P.header(d, W, 'CASE 2 / MID / WEATHERGOTCHI',
         '两扇窗口一样宽，为什么右图少了一条？',
         '两张图都以显示区左边为准。深色是能显示文字的部分，彩色细线是窗口边缘。红色斜线标出边框挡住的地方。')

def panel(name, x, color):
    run = runs[name]
    m09 = run['checks']['M09']['detail']
    left, right, top, bottom = run['checks']['TS01']['detail']['aa_margins_mm']
    aa = m09['aa_xy']
    aa_w, aa_h = aa[1] - aa[0], aa[3] - aa[2]
    window = m09['window_xy']
    assert abs(window[1] - window[0] - 49.35) < .01
    assert abs(window[3] - window[2] - 24.50) < .01
    label = run['label']
    width = 740
    P.text(d, (x, 203), label, 31, P.INK, 'lat')
    P.text(d, (x+width, 211), '必过 ' + run['must_pass']['summary']
           + '    ·    Taste 3.5  %.2f' % run['taste']['taste_pct'], 23, color, 'cjk', 'ra')

    P.panel(im, (x, 260, width, 370))
    scale, ax, ay = 11.7, x + 55, 306
    bx, by = ax + scale * aa_w, ay + scale * aa_h
    d.rectangle([ax-2.7*scale, ay-2.75*scale, ax+(59.20-2.7)*scale, ay+(29.20-2.75)*scale],
                outline=(187, 195, 201), width=2)
    d.rectangle([ax, ay, bx, by], fill=P.INK)
    wx = ax - scale * left
    if left < 0:
        P.hatch(d, (ax, ay, wx, by), step=6, color=(255, 149, 119), width=3)
    d.rectangle([wx, ay-scale*top, bx+scale*right, by+scale*bottom], outline=color, width=3)
    P.text(d, ((ax+bx)/2, (ay+by)/2), '显示区   48.55 × 23.71 mm', 23, P.WHITE, 'cjk', 'mm')
    P.text(d, (x, 657), '左边留出 0.325 mm' if left > 0 else '左边挡住 1.475 mm', 29, color)
    P.text(d, (x+width, 662), '左边缘放大', 20, P.MUT, 'cjk', 'ra')

    # Same horizontal scale for the two insets. Show side walls, away from the corners.
    P.panel(im, (x, 716, width, 215))
    edge, scale = x+226, 198
    window_edge = edge - scale*left
    d.rectangle([edge, 730, x+width-14, 917], fill=P.INK)
    if left < 0:
        P.hatch(d, (edge, 730, window_edge, 917), step=11, color=(225, 128, 109), width=4)
    d.line([edge, 730, edge, 917], fill=P.MUT, width=2)
    d.line([window_edge, 730, window_edge, 917], fill=color, width=6)
    P.text(d, (window_edge - 12 if left > 0 else window_edge + 12, 744),
           '窗口边', 19, color if left > 0 else P.WHITE, 'cjk', 'ra' if left > 0 else 'la')
    P.text(d, (edge + 12 if left > 0 else edge - 12, 876),
           '显示区起点', 19, P.WHITE if left > 0 else P.MUT, 'cjk', 'la' if left > 0 else 'ra')
    P.dim(d, (edge, 824), (window_edge, 824), 0, '%.3f' % abs(left), color, 16)
    P.text(d, (x, 964), '右侧余量 %.3f mm     ·     遮挡体积 %g mm³' % (right, m09['active_area_clip_mm3']), 22, P.INK)
    P.text(d, (x, 1018), 'M09 通过，屏幕全部露出。' if left > 0 else 'M09 未通过，窗口中心向右偏了 1.875 mm。', 22, color)

panel('neon', 44, P.GREEN)
panel('sonnet', 816, P.RED)
d.line([44, 1098, W-44, 1098], fill=P.LINE, width=2)
P.footer(d, W, H, [
    '手册标出的视窗宽 49.35 mm、高 24.50 mm。显示区比窗口窄 0.80 mm，左右各留 0.40 mm 就能对齐。',
    '尺寸取自两份原交卷的 M09 和 TS01 复评记录。上图按同一比例绘制，下图只放大左边缘。尺寸单位为毫米。'
], size=19)
P.save(im, 'epaper-02-window.png')
