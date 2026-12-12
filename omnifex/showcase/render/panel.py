# -*- coding: utf-8 -*-
"""Shared layout + annotation helpers for the Omnifex showcase case figures.

Every figure is 1600 px on its long edge, PNG, on one light-grey ground
(#ECEEF1). Text is STHeiti Medium (CJK) / Helvetica Neue (latin) / SF Mono
(numbers). Panels are the studio renders or matplotlib plots, pasted 1:1.

Writes only inside the showcase directory.
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]          # .../omnifex/showcase
OUT = ROOT / 'assets/img/cases'
OUT.mkdir(parents=True, exist_ok=True)

BG = (236, 238, 241)
PANEL = (243, 245, 247)
INK = (23, 33, 43)
MUT = (94, 106, 118)
LINE = (205, 211, 217)
GREEN = (29, 90, 71)
RED = (176, 62, 43)
AMBER = (150, 96, 26)
WHITE = (255, 255, 255)

CJK = '/System/Library/Fonts/STHeiti Medium.ttc'
LAT = '/System/Library/Fonts/HelveticaNeue.ttc'
MONO = '/System/Library/Fonts/SFNSMono.ttf'

_fc = {}


def font(size, kind='cjk'):
    key = (size, kind)
    if key not in _fc:
        path = {'cjk': CJK, 'lat': LAT, 'mono': MONO}[kind]
        _fc[key] = ImageFont.truetype(path, size)
    return _fc[key]


def canvas(w, h, bg=BG):
    im = Image.new('RGB', (w, h), bg)
    return im, ImageDraw.Draw(im)


def text(d, xy, s, size=22, fill=INK, kind='cjk', anchor='la'):
    if kind == 'mono' and any(ord(c) > 127 for c in s):
        kind = 'cjk'                     # SF Mono has no CJK glyphs
    d.text(xy, s, font=font(size, kind), fill=fill, anchor=anchor)


def note(d, xy, lines, size=19, fill=INK, pad=8, bg=(246, 247, 249), width=None, leading=1.35):
    """Text block on an opaque plate, so it stays readable over a hatch."""
    x, y = xy
    w = width or max(d.textlength(s, font=font(size)) for s in lines)
    h = size * leading * len(lines)
    d.rectangle([x - pad, y - pad, x + w + pad, y + h + pad], fill=bg)
    for i, s in enumerate(lines):
        text(d, (x, y + i * size * leading), s, size, fill)
    return y + h


def wrap(d, xy, s, width, size=20, fill=MUT, kind='cjk', leading=1.45):
    """Very small greedy CJK wrapper: break after any char that overflows the width."""
    x, y = xy
    lines, cur = [], ''
    for ch in s:
        probe = cur + ch
        if d.textlength(probe, font=font(size, kind)) > width and cur:
            lines.append(cur)
            cur = ch
        else:
            cur = probe
    if cur:
        lines.append(cur)
    for i, ln in enumerate(lines):
        text(d, (x, y + i * size * leading), ln, size, fill, kind)
    return y + len(lines) * size * leading


def header(d, w, kicker, title, sub, y=34):
    text(d, (44, y), kicker, 18, MUT, 'lat')
    d.line([44, y + 30, 44 + d.textlength(kicker, font=font(18, 'lat')), y + 30], fill=LINE, width=2)
    text(d, (44, y + 40), title, 40, INK)
    yy = y + 40 + 56
    if sub:
        yy = wrap(d, (44, yy), sub, w - 88, 21, MUT, 'cjk', 1.5)
    return yy + 14


def footer(d, w, h, lines, size=17):
    y = h - 26 - size * 1.5 * len(lines)
    for i, ln in enumerate(lines):
        text(d, (44, y + i * size * 1.5), ln, size, MUT)
    return y


def panel(im, xywh, radius=10, border=LINE):
    x, y, w, h = xywh
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([x, y, x + w, y + h], radius=radius, fill=PANEL, outline=border, width=1)
    return d


def paste(im, sub, xy, border=True):
    x, y = xy
    im.paste(sub, (int(x), int(y)))
    if border:
        d = ImageDraw.Draw(im)
        d.rectangle([x, y, x + sub.width - 1, y + sub.height - 1], outline=LINE, width=1)


def fit(im, w, h, background=BG):
    """Scale a render to exactly (w,h) if it is not already."""
    if im.size != (w, h):
        im = im.resize((w, h), Image.LANCZOS)
    return im


def label(d, xy, s, size=22, fill=INK, kicker=None, anchor='la'):
    text(d, xy, s, size, fill, anchor=anchor)
    if kicker:
        wdt = d.textlength(s, font=font(size))
        text(d, (xy[0] + wdt + 12, xy[1] + 3), kicker, size - 5, MUT, 'cjk')


def tag(d, xy, s, fill=RED, fg=WHITE, size=18):
    x, y = xy
    w = d.textlength(s, font=font(size)) + 22
    d.rounded_rectangle([x, y, x + w, y + size + 14], radius=(size + 14) // 2, fill=fill)
    text(d, (x + 11, y + 6), s, size, fg)
    return w


def leader(d, pts, xy_from, color=RED, width=2, dot=4):
    """Polyline leader ending in a filled dot at xy_from (the point on the model)."""
    d.line(pts, fill=color, width=width, joint='curve')
    x, y = xy_from
    d.ellipse([x - dot, y - dot, x + dot, y + dot], fill=color)
    d.ellipse([x - dot * 2.2, y - dot * 2.2, x + dot * 2.2, y + dot * 2.2], outline=color, width=1)


def arrow(d, a, b, color=INK, width=3, head=12):
    d.line([a, b], fill=color, width=width)
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    for s in (-0.42, 0.42):
        d.line([b, (b[0] - head * math.cos(ang - s), b[1] - head * math.sin(ang - s))], fill=color, width=width)


def dim(d, a, b, offset, value, color=INK, size=18, tick=6, side=1):
    """Linear dimension between two points with witness lines; offset in px along the normal."""
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L * offset, dx / L * offset
    a2 = (ax + nx, ay + ny)
    b2 = (bx + nx, by + ny)
    d.line([a, a2], fill=color, width=1)
    d.line([b, b2], fill=color, width=1)
    d.line([a2, b2], fill=color, width=2)
    for p in (a2, b2):
        d.line([(p[0] - tick * side, p[1] + tick), (p[0] + tick * side, p[1] - tick)], fill=color, width=2)
    mx, my = (a2[0] + b2[0]) / 2, (a2[1] + b2[1]) / 2
    tw = d.textlength(value, font=font(size, 'mono'))
    d.rectangle([mx - tw / 2 - 5, my - size * 0.72, mx + tw / 2 + 5, my + size * 0.72], fill=BG)
    text(d, (mx - tw / 2, my - size * 0.62), value, size, color, 'mono')


def hatch(d, box, step=7, color=(190, 120, 105), width=1):
    """45-degree hatch clipped to an axis-aligned box."""
    x0, y0, x1, y1 = min(box[0], box[2]), min(box[1], box[3]), max(box[0], box[2]), max(box[1], box[3])
    c = d._image if hasattr(d, '_image') else None
    # draw with a mask
    from PIL import Image as _I, ImageDraw as _D
    m = _I.new('L', (int(x1 - x0 + 1), int(y1 - y0 + 1)), 0)
    md = _D.Draw(m)
    w, h = m.size
    for k in range(-h, w + h, step):
        md.line([(k, 0), (k + h, h)], fill=255, width=width)
    d._image.paste(Image.new('RGB', m.size, color), (int(x0), int(y0)), m)


def grid_note(d, xy, rows, size=18, gap=26, fill=INK, value_fill=None):
    x, y = xy
    for i, (k, v) in enumerate(rows):
        text(d, (x, y + i * gap), k, size, MUT)
        text(d, (x + 250, y + i * gap), v, size, value_fill or fill, 'mono')
    return y + len(rows) * gap


def save(im, name, long_edge=1600):
    if max(im.size) != long_edge:
        raise SystemExit('%s: long edge %d != %d' % (name, max(im.size), long_edge))
    path = OUT / name
    im.save(path, 'PNG', optimize=True)
    print('wrote', path, im.size, '%.1f KB' % (path.stat().st_size / 1024))
    return path
