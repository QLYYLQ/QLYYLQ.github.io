"""Render Opus's original HACKberry STEP geometry and six poses.

Usage: python -B hb_grip.py <isolated directory containing public/ and
opus_layer2b_new/> [pose names ...]. Coordinates, scale and camera are common.
The circular inset tracks the pin, showing only the first lever, the driven
drum, their pins, the rod and the three closing cords (no extension cords).
See assets/hb-grip.json for source digests and CC BY-NC-SA 4.0 attribution.
"""
from pathlib import Path
import json
import sys
import hashlib
import numpy as np
from PIL import Image, ImageColor, ImageDraw
import studio

HERE = Path(__file__).resolve().parent
BASE = Path(sys.argv[1]).resolve()
HAND = BASE / 'opus_layer2b_new'
DATA = json.loads((HERE.parent / 'assets/hb-grip.json').read_text())
POSES = json.loads((HAND / 'poses.json').read_text())
FILES = {r['id']: HERE.parent / r['image'] for r in DATA['poses'] if r['image']}
COLORS = {f: ImageColor.getrgb(c) for f, c in zip(DATA['fingers'], DATA['colors'])}
MATERIAL = dict(palm=(205, 211, 214), lever_l1=(186, 165, 132), rocker_l2=(154, 172, 178),
                pin_rod=(75, 82, 90), pin_q=(75, 82, 90))
VIEW = (.46, -.56, -.50)
W, H = 1200, 900
DIAM = 414
INSET = (754, 33)
METAL = (154, 165, 173)
BG = dict(bg_top=(248, 248, 243), bg_bot=(235, 237, 234))
XL, YL, VL = studio.camera(VIEW)
A = np.radians(14)
ROLL = np.column_stack([XL * np.cos(A) + YL * np.sin(A), -XL * np.sin(A) + YL * np.cos(A), VL]) @ np.vstack([XL, YL, VL])


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def geometry():
    assert sha(HAND / 'poses.json') == DATA['sha256']['poses']
    parts = {}
    for key, directory in [('hand', HAND / 'hand'), ('fixed', BASE / 'public/fixed')]:
        for name, digest in DATA['sha256'][key].items():
            path = directory / name
            assert sha(path) == digest
            sh = studio.load_step(path)
            parts[path.stem] = studio.tessellate(sh, .09, .29), studio.sharp_edges(sh, 28, .13)
    return parts


def tube(path, diameter, samples=16):
    """Sweep the delivered cord diameter along its tabulated centre line."""
    p = np.array(path)
    p = p[np.r_[True, np.linalg.norm(np.diff(p, axis=0), axis=1) > 1e-6]]
    def unit(u):
        return u / np.linalg.norm(u)
    rings = []
    d = np.diff(p, axis=0)
    d = d / np.linalg.norm(d, axis=1)[:, None]
    n = np.eye(3)[np.argmin(abs(d[0]))]
    t = np.linspace(0, 2 * np.pi, samples, endpoint=False)[:, None]
    for i, point in enumerate(p):
        v = unit(d[max(0, i - 1)] + d[min(i, len(d) - 1)])
        n = unit(n - v * (n @ v))
        rings.append(point + diameter / 2 * (np.cos(t) * n + np.sin(t) * np.cross(v, n)))
    left, right = np.array(rings[:-1]), np.array(rings[1:])
    left1, right1 = (np.roll(q, 1, axis=1) for q in (left, right))
    return np.concatenate([np.stack([left, right, left1], axis=2),
                           np.stack([right, right1, left1], axis=2)]).reshape(-1, 3, 3)


def pose(name, parts, detail=False):
    objects, lines, colors = [], [], []
    roll = np.eye(3) if detail else ROLL
    for part, (mesh, edges) in parts.items():
        if detail and part not in ('lever_l1', 'pin_rod', 'pin_q', 'push_rod', 'rocker_l2'):
            continue
        m = np.array(POSES[name].get(part, np.eye(4)))
        def move(a):
            return (a @ m[:3, :3].T + m[:3, 3]) @ roll
        objects.append(move(mesh))
        lines.extend(move(e) for e in edges)
        f = part.split('_')[0]
        color = COLORS.get(f, MATERIAL.get(part, METAL))
        if '_cover_' in part:
            color = tuple(int(.77 * c + .23 * 248) for c in color)
        colors.append(color)
    for f in DATA['fingers']:
        c = POSES['cords'][f + '_flex']
        objects.append(tube(c['paths'][name], c['d']) @ roll)
        colors.append(COLORS[f])
    return objects, lines, colors


def pivot(name):
    return (np.array(POSES[name].get('pin_rod', np.eye(4))) @ [23.175, -100.5, 3.5, 1])[:3]


def inset(name, parts):
    m, e, c = pose(name, parts, True)
    view = (-1, 0, 0)
    x, y, _ = studio.camera(view)
    center = pivot(name)
    px, py = x @ center, y @ center - 1.25
    r = 12.15
    bounds = px-r, px+r, py-r, py+r
    return studio.render(m, e, view, DIAM, DIAM, bounds, color=c, ss=3,
                         bg_top=(239, 242, 242), bg_bot=(234, 238, 240),
                         margin=0, spec_k=.23, edge_bias=.04, matte=1.05)


def effective_arm(name,detail):
    """Side elevation. The effective lever arm is perpendicular to the closing rope."""
    origin = pivot(name)
    origin[2] -= 1.25
    def screen(p):
        return (origin[1:] - p[1:]) * (DIAM/24.3) + DIAM/2
    pin = screen(pivot(name))
    path = POSES['cords']['little_flex']['paths'][name]
    other, knot = [screen(np.array(p)) for p in path[-2:]]
    v = other - knot
    v /= np.linalg.norm(v)
    foot = knot + v * (v @ (pin - knot))
    arm = np.linalg.norm(foot - pin)
    length = next(r['lever']['littleArm'] for r in DATA['poses'] if r['id'] == name)
    assert abs(length - arm*24.3/DIAM) < .002
    u = (pin - foot) / arm
    k = 3
    mask = Image.new('RGBA', (DIAM*k, DIAM*k))
    dr = ImageDraw.Draw(mask)
    paper = (255, 255, 252)
    orange = (214, 100, 30)
    ink = (18, 33, 42)
    def segment(a, b, color=ink, width=4):
        dr.line(tuple(np.r_[a,b]*k),fill=paper,width=(width+3)*k)
        dr.line(tuple(np.r_[a,b]*k),fill=color,width=width*k)
    def dot(p, radius):
        dr.ellipse(tuple(np.r_[p-radius,p+radius]*k),fill=ink,outline=paper,width=2*k)
    # Extend the actual tangent backwards from the rope attachment.
    for i in np.arange(0, max(0, (knot-foot) @ v) + 78, 17):
        segment(knot-v*(i+2), knot-v*(i+12), orange, 4)
    segment(pin,foot)
    segment(foot+u*13, foot+u*13+v*13, ink, 2)
    segment(foot+u*13+v*13, foot+v*13, ink, 2)
    dot(pin,7)
    dot(foot,5)
    layer = mask.resize((DIAM, DIAM), Image.Resampling.LANCZOS)
    detail.paste(layer, mask=layer.getchannel('A'))
    return detail


def frame(p, scene, bounds, parts):
    m, e, colors = scene
    im = studio.render(m, e, VIEW, W, H, bounds, color=colors,
                       margin=0, ss=2, edge_bias=.12, spec_k=.26, matte=1.12, **BG)
    detail = effective_arm(p, inset(p, parts))
    mask = Image.new('L', (DIAM * 3, DIAM * 3), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, DIAM * 3 - 1, DIAM * 3 - 1), fill=255)
    mask = mask.resize((DIAM, DIAM), Image.Resampling.LANCZOS)
    im.paste(detail, INSET, mask)
    x0, x1, y0, y1 = bounds
    k = min(W/(x1-x0), H/(y1-y0))
    P = pivot(p) @ ROLL
    pt = np.array([W/2 + (XL @ P - (x0+x1)/2)*k, H/2 - (YL @ P - (y0+y1)/2)*k])
    center = np.array(INSET) + DIAM/2
    tail = center + (pt-center)/np.linalg.norm(pt-center)*DIAM/2
    overlay = Image.new('RGBA', (W*2, H*2))
    dr = ImageDraw.Draw(overlay)
    ink = (57, 73, 81, 255)
    paper = (255, 255, 252, 255)
    def circle(x, r, **kw):
        dr.ellipse(tuple(np.r_[x-r, x+r]*2), **kw)
    line = tuple(np.r_[pt, tail]*2)
    dr.line(line, fill=paper, width=8)
    dr.line(line, fill=ink, width=3)
    circle(center, DIAM/2 + 1, outline=ink, width=4)
    circle(pt, 10, fill=paper, outline=ink, width=3)
    circle(pt, 5, fill=ink)
    overlay = overlay.resize((W, H), Image.Resampling.LANCZOS)
    im.paste(overlay, mask=overlay.getchannel('A'))
    return im


def render(parts, selected):
    scenes = {name: pose(name, parts) for name in FILES}
    x1, x2, y1, y2 = studio.project_bounds([m for meshes, _, _ in scenes.values() for m in meshes], [], XL, YL)
    k = min(W / (x2-x1), H / (y2-y1)) * .93
    cx = (x1+x2)/2 + .105*W/k
    cy = (y1+y2)/2
    bounds = cx-W/(2*k), cx+W/(2*k), cy-H/(2*k), cy+H/(2*k)
    for name in selected:
        im = frame(name, scenes[name], bounds, parts)
        im.save(FILES[name], 'WEBP', quality=93, method=6)
        print(name, FILES[name].stat().st_size, flush=True)


if __name__ == '__main__':
    render(geometry(), sys.argv[2:] or FILES)
