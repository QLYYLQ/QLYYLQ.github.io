"""Opus and reference hand, with the supplied poses and cord centrelines.
Usage: python -B render/hb_explorer.py /path/to/omnifex
HACKberry by exiii Inc., maintained by Mission ARM Japan, CC BY-NC-SA 4.0.
"""
import json
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import studio

ROOT = Path(sys.argv[1]).resolve() / 'data/hard_tasks_20261204/relay_hackberry/layer2b'
OUT = Path(__file__).resolve().parents[1] / 'assets/img/cases'
OPUS = ROOT / 'grader_only/samples/opus_layer2b_new'
REF = ROOT / 'grader_only/reference'
FIXED = ROOT / 'public/fixed'
IVORY, GREY, STEEL = (226, 224, 215), (153, 169, 177), (84, 111, 126)
ORANGE, GREEN, BLUE = (222, 121, 55), (49, 150, 116), (71, 125, 196)
FINGERS = dict(little=ORANGE, ring=GREEN, middle=BLUE)
PAINT = dict(lever_l1=(239, 75, 25), pin_guide=(252, 163, 31), share_plate=GREEN,
             open_plate=BLUE, push_rod=(132, 154, 158), rocker_l2=(77, 101, 120),
             guide_link=GREY, servo_horn=STEEL, drum=STEEL)


def tube(line, radius):
    """Parallel transport a round section along the model polyline (in mm)."""
    line = np.asarray(line)
    line = line[np.r_[True, np.linalg.norm(np.diff(line, axis=0), axis=1) > 1e-5]]
    angles = np.linspace(0, 2*np.pi, 13)
    normal = None
    rings = []
    for pt, t in zip(line, np.gradient(line, axis=0)):
        t /= np.linalg.norm(t)
        if normal is None:
            normal = np.eye(3)[np.argmin(abs(t))]
        normal = normal - np.dot(normal, t)*t
        normal /= np.linalg.norm(normal)
        rings.append(pt + radius*(np.outer(np.cos(angles), normal) + np.outer(np.sin(angles), np.cross(t, normal))))
    r = np.array(rings)
    a, b, c, d = r[:-1,:-1], r[:-1,1:], r[1:,:-1], r[1:,1:]
    return np.array([[a,b,d], [d,c,a]]).transpose(0,2,3,1,4).reshape(-1,3,3)


@lru_cache(maxsize=None)
def geometry(file):
    sh = studio.load_step(file)
    return studio.tessellate(sh, .08, .24), studio.sharp_edges(sh, 26, .15)


def parts(source, mode, pose_name='open'):
    poses = json.loads((source/'poses.json').read_text())
    pose = poses[pose_name]
    for f in sorted((source/'hand').glob('*.step')) + sorted(FIXED.glob('*.step')):
        name = f.stem
        finger = FINGERS.get(name.split('_')[0])
        if mode == 'cover' and name == 'back_cover':
            continue
        if mode not in ('full', 'cover') and name in ('palm','back_cover','body'):
            continue
        if mode == 'inside' and '_cover_' in name:
            continue
        if mode == 'drive' and finger and 'sleeve' not in name:
            continue
        if mode == 'pin' and name not in ('pin_guide','guide_link','lever_l1','pin_q','pin_rod','push_rod'):
            continue
        if mode == 'cover' and name == 'body':
            m, edges = studio.tessellate(studio.load_step(f), .15, .28), []
        else:
            m, edges = geometry(f)
        p = np.array(pose.get(name, np.eye(4)))
        def transform(t):
            return t @ p[:3,:3].T + p[:3,3]
        color = PAINT.get(name, STEEL if name in poses['steel'] else GREY)
        if name in ('palm','back_cover','body'):
            color = IVORY
        if finger:
            color = finger if mode in ('cover', 'full') or name.endswith('tip') else IVORY
        yield transform(m), [transform(e) for e in edges], color
    if mode not in ('pin', 'full'):
        for name, cord in poses.get('cords',{}).items():
            color = next((c for k,c in FINGERS.items() if k in name), STEEL)
            yield tube(cord['paths'][pose_name], cord['d']/2), [], color


def photo(tag, source, mode, view, box=None, preview=False):
    M, lines, colors = zip(*parts(source, mode))
    E = sum(lines, [])
    x, y, _ = studio.camera(view)
    if box:
        import itertools
        bounds = studio.project_bounds([], [np.array(list(itertools.product(*box)))], x, y)
    else:
        bounds = studio.project_bounds(M, E, x, y)
    w, h = (660, 480) if preview else (1452, 1056)
    img = studio.render(M, E, view, w, h, bounds, margin=.06, color=colors,
                        bg_top=(249,248,244), bg_bot=(231,232,226), ss=1 if preview else 2,
                        edge_bias=.12, edge_rgb=(49,53,60), ao_strength=.92)
    key = (27.05, -96.05, -11) if mode=='pin' else (23.4,-99.4,3.4)
    s = .88*min(w/(bounds[1]-bounds[0]), h/(bounds[3]-bounds[2]))
    print(tag, 'focus %', round(50+100*(x@key-np.mean(bounds[:2]))*s/w,2), round(50-100*(y@key-np.mean(bounds[2:]))*s/h,2), flush=True)
    img.save(OUT/f'hb-view-{tag}.webp',quality=92,method=6)


def cover(view=(1., -.41, .36), preview=None):
    meshes, groups, colors = zip(*parts(OPUS, 'cover', 'little_stopped'))
    edges = [e for group in groups for e in group]
    x, y, _ = studio.camera(view)
    size = (592, 400) if preview else (1628, 1100)
    img = studio.render(meshes, edges, view, *size, studio.project_bounds(meshes, edges, x, y),
                        color=colors, margin=.055, ss=1 if preview else 2, edge_bias=.12,
                        edge_rgb=(46,52,57), bg_top=(248,247,242), bg_bot=(230,231,225))
    img.save(preview or OUT/'hb-cover.webp', quality=94, method=6)


if __name__ == '__main__':
    if '--cover' in sys.argv:
        cover()
        raise SystemExit
    preview = '--preview' in sys.argv
    view = (.75,-.77,.75)
    bay = [(6, 30), (-113,-75), (-10,10)]
    photo('inside', OPUS, 'inside', view, preview=preview)
    photo('drive', OPUS, 'drive', (.92, -.46, .59), bay, preview)
    photo('pin', OPUS, 'pin', (.85,-.6,.36), [(18,32),(-102,-92),(-14,6)], preview)
    photo('reference', REF, 'drive', (.92, -.46, .59), bay, preview)
    photo('full', OPUS, 'full', (.88,-.50,.91), preview=preview)
