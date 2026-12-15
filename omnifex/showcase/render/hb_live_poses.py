"""Export the 43-part Opus 5.5 assembly and the two fixed housing meshes.

Use the same isolated directory as hb_grip_data.py. From the research checkout,
run .venv/bin/python -I -B path/to/hb_live_poses.py /path/to/isolated_copy
The only output is assets/hb-live-poses.json. No changes to the task or report.
A pose maps a point in the original STEP file to R(q) @ point + t, in mm.
For in-between drive positions interpolate R(q) @ pivot + t, then recover t.
"""
from pathlib import Path
import hashlib
import inspect
from itertools import product
import json
import os
import sys
import numpy as np
from scipy.spatial.transform import Rotation

ROOT = Path(sys.argv[1]).resolve()
ASSETS = Path(__file__).resolve().parents[1] / 'assets'
SUBMIT = ROOT / 'opus_layer2b_new'
GRIP = ASSETS / 'hb-grip.json'
OUT = ASSETS / 'hb-live-poses.json'
os.environ['OMNIFEX_TASTE_DIR'] = str(ROOT / 'tools/taste')
sys.path.insert(0, str(ROOT / "locked"))
sys.path.insert(0, str(ROOT / 'checks'))
import check
import kin

FINGERS = tuple(kin.FING)
PARTS = {p.stem: p for p in sorted((SUBMIT / 'hand').glob('*.step'))}
PARTS.update({n: ROOT / 'public/fixed' / (n+'.step') for n in check.MOVING})
DRAWN = json.loads((SUBMIT / 'poses.json').read_text())
REFERENCE = json.loads(GRIP.read_text())
NAMED = {v: k for k, v in check.POSES.items()}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def solve():
    """Execute C1 through C6 exactly as in the grip diagram, keeping its solver."""
    paths = dict(report=ROOT/'opus.json', poses=SUBMIT/'poses.json',
                 check=ROOT/'checks/check.py', graph=ROOT/'checks/graph.py',
                 springs=ROOT/'public/materials/springs.csv')
    hashes = {k: sha(p) for k, p in paths.items()}
    hashes['hand'] = {p.name: sha(p) for n, p in PARTS.items() if n not in check.MOVING}
    hashes['fixed'] = {p.name: sha(p) for n, p in PARTS.items() if n in check.MOVING}
    assert len(PARTS) == 43 and hashes == REFERENCE['sha256']
    assert tuple(REFERENCE['fingers']) == FINGERS == check.FING
    code, marker, _ = inspect.getsource(check.judge).partition('# ---- C7:')
    assert marker and "row('C6'" in code
    ns = vars(check).copy()
    exec(code + 'return R[-1], GR, mix, ret_, at\n', ns)
    c6, graph, mixes, spring, at = ns['judge'](SUBMIT)
    report = json.loads(paths['report'].read_text())
    original = next(c for c in report['checks'] if c['id'] == 'C6')
    assert json.loads(json.dumps(c6['detail'])) == original['detail']
    assert c6['measure'] == original['measure']
    assert len(mixes) == 27 and set(graph.B) == set(PARTS)
    return graph, mixes, spring, at


def rounded(a):
    return [round(float(x), 6) or 0 for x in a]


def pack(matrix):
    """Quaternions are xyzw. Non-negative w keeps every recorded arc continuous."""
    q = Rotation.from_matrix(matrix[:3, :3]).as_quat()
    if q[3] < 0:
        q = -q
    return rounded([*q, *matrix[:3, 3]])


def unpack(data):
    m = np.eye(4)
    m[:3, :3] = Rotation.from_quat(data[:4]).as_matrix()
    m[:3, 3] = data[4:]
    return m


def finger_motion():
    tracks = {}
    for i, f in enumerate(FINGERS):
        samples = [kin.pose(np.radians(a), f) for a in range(81)]
        for suffix, body in check.FO.KEY.items():
            n = f + '_' + suffix
            tracks[n] = [pack(s[body]) for s in samples]
            for tag, deg in check.POSES.items():
                assert np.max(abs(samples[deg[i]][body] - DRAWN[tag][n])) < 1e-6
    assert len(tracks) == 15 and set(tracks) <= PARTS.keys()
    return tracks


def drive_setup(graph, tracks):
    names = sorted(PARTS.keys() - tracks.keys())
    # Graph.place maps the assembled 'open' pose to the current pose. The horn
    # and its pin already have a 68.21 degree rotation in the open drawing.
    initial = {n: graph.Tof('open', n) for n in names}
    assert {n for n in names if not np.allclose(initial[n], np.eye(4))} == {'servo_horn', 'pin_horn'}
    assert len(names) == 28 and sum(graph.B[n] != 'ground' for n in names) == 8
    # Pick a material point on each joint so linear blending of the *world*
    # pivot and interpolation of rotation do not drag pins away from the links.
    parent = {'pin_horn':'ground', 'guide_link':'ground', 'pin_rod':'guide_link',
              'lever_l1':'pin_rod', 'rocker_l2':'lever_l1'}
    pivots = {}
    for n in names:
        b = graph.B[n]
        if b == 'ground':
            continue
        pivot = next(q for a, c, q, _ in graph.J if {a, c} == {b, parent[b]})
        pivots[n] = rounded((np.linalg.inv(initial[n]) @ np.r_[pivot, 1.])[:3])
    fixed = {n: pack(t) for n, t in initial.items() if graph.B[n] == 'ground'}
    # The C6 graph covers 43 parts. The checker handles these two separately
    # in check.static(). They appear as meshes in hb-live.glb too.
    fixed.update({n: pack(np.eye(4)) for n in ('body', 'back_cover')})
    return {n:t for n,t in initial.items() if n not in fixed}, pivots, fixed


def record(graph, initial, deg, state, net, ratio):
    assert state is not None and not state['spread'] and state['err'] <= check.OFF_BALANCE
    frames = graph.place(state['x'], graph.G(np.radians(deg)))
    world = {n: frames[graph.B[n]] @ m for n, m in initial.items()}
    parts = {n: pack(m) for n, m in world.items()}
    # Check assembled pin positions after quaternion/translation quantisation.
    recovered = {'ground': np.eye(4)}
    for n, packed in parts.items():
        b = graph.B[n]
        recovered[b] = unpack(packed) @ np.linalg.inv(initial[n])
        assert np.max(abs(recovered[b] - frames[b])) < .0001
        if deg in NAMED:
            assert np.max(abs(world[n]-graph.Tof(NAMED[deg], n))) < .01
    for a, b, q, _ in graph.J:
        assert np.linalg.norm((recovered[a] - recovered[b]) @ np.r_[q, 1.]) < .001
    return dict(deg=deg, parts=parts, net=rounded(net), ratio=round(float(ratio), 6))


def closing_cords(graph):
    """Static routing plus the moving knot or tangent on each drum (graph._drum).

    The three closed paths all have X-axis drums in this submission, including
    the two channels on rocker_l2. Convert each knot angle to the common YZ basis.
    """
    paths = []
    for c in graph.C:
        if c['side'] != 'close':
            continue
        assert all(owner is None or owner == 'lever_l1' for owner, _ in c['nodes'])
        moved = [i for i, (owner, _) in enumerate(c['nodes']) if owner]
        assert moved == ([0] if c['finger'] == 'little' else [])
        drums = []
        for drum in sorted(c['drums'], key=lambda dm: dm['end']):
            assert np.allclose(drum['u'], [1., 0., 0.])
            assert np.allclose(graph.Tof('open', drum['body']), np.eye(4))
            center = drum['O'] + drum['aK'] * drum['u']
            phase = np.arctan2(drum['b1'][2], drum['b1'][1])
            drums.append(dict(body=drum['body'], center=rounded(center),
                              radius=round(float(drum['r']), 6),
                              knot=round(float(drum['phiK']+phase), 6),
                              side=int(drum['w'])))
        assert len(drums) == (1 if moved else 2)
        paths.append(dict(finger=c['finger'], diameter=DRAWN['cords'][c['name']]['d'],
                          nodes=[rounded(pt) for _, pt in c['nodes']],
                          carrier=c['nodes'][0][0], drums=drums,
                          length=round(float(graph.L0()[id(c)]), 6)))
    assert [p['finger'] for p in paths] == list(FINGERS)
    return paths


def extract():
    graph, mixes, spring, at = solve()
    motion = finger_motion()
    initial, pivots, fixed = drive_setup(graph, motion)
    reference = {tuple(v['deg']): v for v in REFERENCE['poses']}
    assert mixes.keys() == reference.keys()
    poses = []
    for deg, (state, lo, hi, ratio) in mixes.items():
        assert np.allclose(lo, hi)
        assert rounded(lo) == reference[deg]['net']
        assert round(ratio, 8) == reference[deg]['ratio']
        poses.append(record(graph, initial, deg, state, lo, ratio))
    print('27 C6 poses and net torques match hb-grip.json', flush=True)
    # The return springs are all torsional, with twist = 5 deg + finger angle.
    # Check the affine torque law on all original samples before evaluating it
    # between them. Supplemental positions are for playback only.
    low, high = spring((0,0,0)), spring((80,80,80))
    def returning(deg):
        return low + (high-low) * np.asarray(deg) / 80
    assert all(np.allclose(spring(d), returning(d)) for d in mixes)
    assert all(graph._fd(c, 0) for c in graph.C)
    extra = []
    for deg in product(range(0, 81, 10), repeat=3):
        if deg in mixes:
            continue
        state = at(deg, 1.)
        assert state is not None, deg
        net = np.array([state['torque'][f] for f in FINGERS]) - returning(deg)
        assert net.min() > .5
        extra.append(record(graph, initial, deg, state, net, net.max()/net.min()))
        if len(extra) % 100 == 0:
            print('Additional states solved:', len(extra), flush=True)
    assert len(extra) == 702
    return dict(fingers=FINGERS, motion=motion, poses=poses, pivots=pivots, fixed=fixed, extra=extra,
                cords=closing_cords(graph),
                source=dict(model='Opus 5.5', report='opus.json#C6', grip='hb-grip.json',
                    units=dict(rotation='quaternion xyzw', translation='mm', net='N·mm', deg='°'),
                    note='原判检查 27 种角度组合。另外每隔 10° 复算一次，补齐 702 种组合，仅供演示。手指每度的位置由连杆几何计算。所有坐标都以交卷的原始 STEP 文件为准。',
                    sha256=dict(grip=sha(GRIP), report=sha(ROOT/'opus.json'),
                                poses=sha(SUBMIT/'poses.json'),
                                **{n: sha(ROOT/'checks'/f'{n}.py')
                                   for n in ('check','kin','graph','forces','drive')}),
                    credit=REFERENCE['credit']))


if __name__ == '__main__':
    data = extract()
    OUT.write_text(json.dumps(data, ensure_ascii=False, separators=(',',':'), allow_nan=False) + '\n')
    print('Wrote', OUT.name, OUT.stat().st_size, 'bytes')
