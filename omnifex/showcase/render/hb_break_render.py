"""Render the two-stage differential from submitted STEP parts and cord centrelines.

Usage: python hb_break_render.py <sample with poses.json and hand/> [--out directory]
The same orthographic projection, crop and colours are used for every pose. No
simulation of the break. Each removed flex cord is absent in the original pose.
"""
from argparse import ArgumentParser
import json
from pathlib import Path

import numpy as np
import studio

OUT = Path(__file__).resolve().parents[1] / 'assets/img/cases'
POSES = ('closed', 'little_broken', 'ring_broken', 'middle_broken')
PARTS = {'lever_l1': (239, 75, 25), 'rocker_l2': (99, 148, 166),
         'pin_q': (114, 127, 140), 'pin_rod': (114, 127, 140),
         'push_rod': (205, 211, 211), 'guide_link': (153, 165, 171),
         'pin_guide': (114, 127, 140),
         'little_half_a': (221, 222, 215), 'little_half_b': (221, 222, 215)}
for finger in ('little', 'ring', 'middle'):
    PARTS['rear_pulley_' + finger] = (197, 208, 212)
    PARTS['pin_rear_' + finger] = (123, 132, 148)
FLEX = {'ring': (37, 170, 117), 'middle': (65, 128, 226), 'little': (234, 128, 42)}
OPEN = (111, 121, 134)


def unit(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def cord(path, diameter, steps=16):
    """Circular swept mesh with a parallel-transport frame at each path vertex."""
    points = np.array(path)
    points = points[np.r_[True, np.linalg.norm(np.diff(points, axis=0), axis=1) > 1e-6]]
    directions = unit(np.diff(points, axis=0))
    tangent = unit(np.vstack((directions[0], directions[:-1] + directions[1:], directions[-1])))
    side = np.eye(3)[np.argmin(abs(tangent[0]))]
    frame = []
    a = np.arange(steps)[:, None] * 2 * np.pi / steps
    for p, t in zip(points, tangent):
        side = unit(side - (side @ t) * t)
        frame.append(p + diameter / 2 * (np.cos(a) * side + np.sin(a) * np.cross(t, side)))
    v = np.array(frame)
    w = np.roll(v, 1, axis=1)
    return np.concatenate([np.stack((v[:-1], w[:-1], v[1:]), axis=2),
                           np.stack((w[1:], v[1:], w[:-1]), axis=2)]).reshape(-1, 3, 3)


def load(sample):
    data = json.loads((sample / 'poses.json').read_text())
    parts = {}
    for name in PARTS:
        shape = studio.load_step(sample / 'hand' / (name + '.step'))
        parts[name] = studio.tessellate(shape, .04, .16), studio.sharp_edges(shape, 30, .03)
    return data, parts


def scene(data, parts, pose):
    meshes, edges, colors = [], [], []
    for name, color in PARTS.items():
        transform = np.array(data[pose].get(name, np.eye(4)))
        def move(p):
            return p @ transform[:3, :3].T + transform[:3, 3]
        mesh, lines = parts[name]
        meshes.append(move(mesh))
        edges.extend(move(p) for p in lines)
        colors.append(color)
    for name, record in data['cords'].items():
        path = record['paths'].get(pose)
        finger, kind = name.split('_')
        if path is None or pose == finger + '_broken':
            # Opening cord of the failed finger has >= 12 mm of slack and does
            # not appear in the C11 force matrix. Hide it to isolate the load path.
            continue
        meshes.append(cord(path, record['d']))
        colors.append(FLEX[finger] if kind == 'flex' else OPEN)
    return meshes, edges, colors


def draw(data, parts, pose, view=(-1, .73, .39), center=(19, -88, 2),
         width=39., pixels=1280, ss=2):
    meshes, edges, colors = scene(data, parts, pose)
    xa, ya, _ = studio.camera(view)
    x, y = xa @ center, ya @ center
    h = width * .625
    bounds = x - width/2, x + width/2, y - h/2, y + h/2
    result = studio.render(meshes, edges, view, pixels, round(pixels*.625), bounds,
                           color=colors, margin=0., ss=ss, bg_top=(249, 249, 246),
                           bg_bot=(230, 232, 230), edge_bias=.055, ao_strength=.62)
    return result


if __name__ == '__main__':
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('sample', type=Path)
    cli.add_argument('--out', type=Path, default=OUT)
    args = cli.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    data, parts = load(args.sample)
    for pose in POSES:
        path = args.out / ('hb-break-' + pose.split('_')[0] + '.webp')
        draw(data, parts, pose).save(path, quality=93, method=6)
        print(path.name)
