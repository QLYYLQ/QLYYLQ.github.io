"""Pack the SSG-48 display meshes and exact C1/C2 constraints for WebGL.

Usage: python -B gripper_live.py <task package> <Neon trial directory>
Run in the same CAD environment as gripper.py. The browser solves the circle
intersection for the four-bar linkage at each requested crank angle. Only the
11 original angles have C3 collision checks. No trial code is run.
"""
from pathlib import Path
from hashlib import sha256
import json
import math
import struct
import sys

import numpy as np
import studio

pkg, trial = (Path(x).resolve() for x in sys.argv[1:3])
sys.path.insert(0, str(pkg / 'checks'))
import check
import cadlib as C

assets = Path(__file__).resolve().parents[1] / 'assets'
records = json.loads((assets / 'case-gripper.json').read_text())
payload = bytearray()
names = ('palm_housing', 'drive_crank', 'proximal_finger', 'distal_finger')
roles = ('base', 'crank', 'prox', 'dist')
camera = (.26, -.99, .25)
upright = np.array([[1., 0., 0.], [0., 0., 1.], [0., -1., 0.]])


def pack(tris):
    # Quantise display coordinates to 5 microns. The joint inputs and aperture
    # calculations below are always taken from the unquantised STEP data.
    points = np.rint(tris * 200)
    assert np.abs(points).max() <= 32767
    edges = np.roll(tris, -1, axis=1) - tris
    normal = np.cross(edges[:, 0], edges[:, 1])
    valid = np.linalg.norm(normal, axis=1) > 1e-9
    points, normal, edges = points[valid], normal[valid], edges[valid]
    normal /= np.linalg.norm(normal, axis=1, keepdims=True)
    # Angle-weighted vertex normals, with separate groups at sharp corners.
    e = edges / np.maximum(1e-12, np.linalg.norm(edges, axis=2, keepdims=True))
    angles = np.arccos(np.clip((-e * np.roll(e, 1, axis=1)).sum(axis=2), -1, 1))
    bins, coords, smooth, indices = {}, [], [], []
    for p, n, a in zip(points, normal.tolist(), angles.tolist()):
        for xyz, w in zip(p.tolist(), a):
            group = bins.setdefault(tuple(xyz), [])
            for k, m in group:
                if n[0]*m[0] + n[1]*m[1] + n[2]*m[2] > .91:
                    break
            else:
                k = len(coords)
                group.append((k, n))
                coords.append(xyz)
                smooth.append([0., 0., 0.])
            for j in range(3):
                smooth[k][j] += n[j] * w
            indices.append(k)
    assert len(coords) < 65536
    unit = np.asarray(smooth)
    unit /= np.linalg.norm(unit, axis=1, keepdims=True)
    start = len(payload)
    payload.extend(np.asarray(coords, '<i2').tobytes())
    payload.extend(np.rint(unit * 127).astype('i1').tobytes())
    payload.extend(b'\0' * (len(payload) % 2))
    idx = len(payload)
    payload.extend(np.asarray(indices, '<u2').tobytes())
    return [start, len(coords), idx, len(indices)]


def export(key, cad):
    paths = [cad / (name + '.step') for name in names]
    for path in paths:
        assert sha256(path.read_bytes()).hexdigest() == records[key]['step_sha256'][path.name]
    parts = {p.stem: studio.load_step(p) for p in paths}
    frame, err = C.build_canonical_frame(parts, C.detect_bores(parts['palm_housing']))
    assert not err
    cp = {k: C.apply_trsf(v, frame['trsf']) for k, v in parts.items()}
    m = check.check_c1(cp, frame)['metrics']
    _, poses = check.check_c2(cp, m)
    assert len(poses) == 11
    assert [round(p['aperture'], 3) for p in poses] == records[key]['gap_mm']
    pad = check._find_jaw_pad(cp['distal_finger'], m['O4'][0])
    params = dict(pivot=m['O2'], hinge=m['O4'], B=m['B_ref'], C=m['C_ref'],
                  a=m['crank_a'], b=m['coupler_b'], c=m['rocker_c'],
                  tip=list(pad['centroid']), theta=[p['theta'] for p in poses])

    # The same branch of the circle intersection holds for the whole stroke.
    signs = set()
    o, h = np.array(m['O2']), np.array(m['O4'])
    for theta in np.linspace(poses[0]['theta'], poses[-1]['theta'], 1001):
        joint = o + params['a'] * np.array([math.cos(theta), math.sin(theta)])
        c, _ = check._solve_fourbar(theta, params['a'], params['b'], params['c'], o, h, m['C_ref'])
        assert c is not None
        d, r = joint - h, c - h
        signs.add(int(np.sign(d[0] * r[1] - d[1] * r[0])))
    assert len(signs) == 1 and 0 not in signs
    params['branch'] = signs.pop()

    meshes = {k: studio.tessellate(cp[k], .065, .27) for k in names}
    params['meshes'] = [pack(meshes[k]) for k in names]
    # Match the fixed camera and crop of gripper.py, including the mirrored half.
    xa, ya, _ = studio.camera(camera)
    base = {k: np.vstack((np.zeros(3), np.eye(3))) for k in names[1:]}
    frames = [meshes[names[0]] @ upright]
    for p in poses:
        _, axes = check._pose_shapes_and_samples(cp, base, p, m)
        for k, role in zip(names[1:], roles[1:]):
            for side in ('R', 'L'):
                xy = axes[role + side]
                frames.append((meshes[k] @ (xy[1:] - xy[0]) + xy[0]) @ upright)
    l, r, b, t = studio.project_bounds(frames, [], xa, ya)
    params['view'] = [(l+r)/2, (b+t)/2, max((r-l)*.9, t-b) / .89]
    print(key, params['meshes'], params['view'], flush=True)
    return params


models = {k: export(k, src) for k, src in [('neon', trial/'work/cad'), ('ref', pkg/'reference/cad')]}
header = json.dumps(models, separators=(',', ':')).encode()
header += b' ' * (-len(header) % 4)
raw = b'SSG1' + struct.pack('<I', len(header)) + header + payload
(assets / 'gripper-live.bin').write_bytes(raw)
print(len(raw), 'bytes')
