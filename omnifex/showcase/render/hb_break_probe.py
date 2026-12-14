"""Recheck the C11 balance and calculate conditional lower bounds on tension.

Use the same pinned environment and OMNIFEX_TASTE_DIR as the original checker.
Run with a temporary copy of the package and the submitted sample. No original
files are changed. No output of the additional LP is used for scoring.

python -B hb_break_probe.py <package> <sample> <regrade report> [--out FILE]
"""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys
from unittest.mock import patch

import numpy as np

OUT = Path(__file__).resolve().parents[1] / 'assets/hb-break.json'


def torque_arms(loc, names):
    # Eliminate the pin reactions by projecting onto the single free rotation.
    # An arbitrary sign convention is fixed by the ring closing cord (-2 mm).
    i = loc['s'].free.index('rocker_l2')
    nl, nc = loc['nl'], loc['nc']
    body_rows = loc['M'][6*i:6*i+6]
    _, singular, vectors = np.linalg.svd(body_rows[:, :nl].T)
    assert singular[4] > 1e-4 and singular[5] < 1e-6
    rot = vectors[-1] / np.linalg.norm(vectors[-1, 3:])
    arms = rot @ body_rows[:, nl:nl+nc]
    orientation = -1 if 'ring_flex' in names else 1
    anchor = 'ring_flex' if 'ring_flex' in names else 'middle_flex'
    arms *= orientation * np.sign(arms[names.index(anchor)])
    return {n: round(float(arm), 3) for n, arm in zip(names, arms)}


def in_plane_angles(loc, names):
    # The first three rows are the resultant force per unit cord tension.
    # Compare paired pulls in the plane perpendicular to the pin. The
    # oblique CAD images are for identification, not for measuring angles.
    axis, = [u for a, b, _, u in loc['J'] if {a, b} == {'rocker_l2', 'lever_l1'}]
    axis = loc['T']['rocker_l2'][:3, :3] @ axis
    axis /= np.linalg.norm(axis)
    start = 6 * loc['s'].free.index('rocker_l2')
    forces = loc['M'][start:start+3, loc['nl']:loc['nl']+loc['nc']].T
    projected = forces - np.outer(forces @ axis, axis)
    angles = {}
    for finger in ('ring', 'middle'):
        if finger+'_flex' in names:
            a, b = [projected[names.index(finger+s)] for s in ('_flex', '_ext')]
            angle = np.arctan2(np.linalg.norm(np.cross(a, b)), a @ b)
            angles[finger] = round(float(np.degrees(angle)), 2)
    return angles


def min_peak(solver, loc, A, b, bounds):
    """Reuse the first C11 LP before a minimum torque share is requested.

    The original final variable is fixed at zero and its column is zero.
    Repurpose that variable for the peak tension in N. Replace ONLY the
    individual cord caps with this common variable and minimise it. Leave
    the force and moment residual tolerances and all support limits intact.
    """
    nl, nc, cs = loc['nl'], loc['nc'], loc['cs']
    assert bounds[-1] == (0., 0.) and not A[:, -1].any()
    assert not loc['rest'] and len(loc['stops']) > 0
    assert np.isclose(loc['best']['wedge'], b[-1])
    objective = np.zeros(A.shape[1])
    objective[-1] = 1.
    lim = list(bounds)
    lim[-1] = (0., None)
    peaks = np.zeros((nc, A.shape[1]))
    for j, k in enumerate(range(nl, nl+nc)):
        assert np.isclose(lim[k][1], cs[k] * loc['best']['cord_cap'])
        lim[k] = (0., None)
        peaks[j, k] = 1 / cs[k]
        peaks[j, -1] = -1.
    aa = np.vstack((A, peaks))
    bb = np.r_[b, np.zeros(nc)]
    optimum = solver(objective, aa, bb, lim)
    assert optimum.success and (aa @ optimum.x - bb).max() < 1e-6
    # Check the lower bound from both sides at fixed tension caps.
    for delta, expected in ((-.1, 2), (.1, 0)):
        lim[-1] = (0., optimum.fun + delta)
        assert solver(objective, aa, bb, lim).status == expected
    return round(float(optimum.fun), 2)


def probe(check, sample, report):
    # Replay the original judge through C6. That gives all 27 intact poses,
    # the original meshes and the transmission graph. Skip unrelated checks.
    code = Path(check.__file__).read_text()
    definition = code[code.index('def judge(ws):'):code.index('    # ---- C7: outside')]
    context = vars(check).copy()
    exec(definition + '    return GR, mix, gone, W\n', context)
    args = context['judge'](sample)
    assert len(args[1]) == 27
    data = {}
    solve_lp = check.GP.lp

    def observe(c, A, b, bounds):
        result = solve_lp(c, A, b, bounds)
        loc = sys._getframe(1).f_locals
        if loc.get('best') and c[-1] == 0.:
            finger, = set(check.FING) - set(loc['best']['fingers'])
            names = [loc['C'][k]['name'] for k in loc['ks']]
            opening, = [cord for cord in loc['C'] if cord['name'] == finger+'_ext']
            loose = loc['L0'][id(opening)] - loc['s'].length(opening, loc['x'], loc['deg'])
            assert loose > check.CORD_MM and opening['name'] not in names
            assert {w[0] for w in loc['stops']} == {'guide_link', 'lever_l1'}
            assert all(w[4] is None for w in loc['stops'])
            assert result.status in {0, 2}
            data[finger] = dict(
                limited_balance_feasible=result.success,
                opening_cord_slack_mm=round(float(loose), 2),
                rocker_signed_arms_mm=torque_arms(loc, names),
                rocker_in_plane_angle_deg=in_plane_angles(loc, names),
                min_peak_for_balance_N=min_peak(solve_lp, loc, A, b, bounds))
        return result

    with patch.object(check.GP, 'lp', observe):
        result, passed = check.broken(*args)
    official, = [item for item in report['checks'] if item['id'] == 'C11']
    assert bool(passed) == official['passed']
    for key, val in result.items():
        # Failure fallback vectors are deliberately excluded. They are not
        # feasible static loads and need not be unique across solver builds.
        ref = official['detail'][key]
        if key not in check.BROKEN:
            assert val == ref
            continue
        for field in ('share', 'broken', 'servo_further_mm'):
            assert val[field] == ref[field]
        item = data[key.split('_')[0]]
        item.update(credited_share=ref['share'], further_mm=ref['servo_further_mm'])
        assert item['limited_balance_feasible'] == ('fault' not in ref)
        if item['limited_balance_feasible']:
            for field in ('left_Nmm', 'tensions'):
                assert val[field] == ref[field]
            item.update(torque_Nmm=ref['left_Nmm'], tension_N=ref['tensions'])
    return dict(check='C11', version=report['checker_version'],
                intact_Nmm=result['all_fingers_Nmm'], min_share=check.KEEP,
                max_cord_N=result['cord_cap_N'], max_support_N=round(float(args[0].F0*check.WEDGE), 1),
                slack_threshold_mm=check.CORD_MM, broken=data)


if __name__ == '__main__':
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('package', type=Path)
    cli.add_argument('sample', type=Path)
    cli.add_argument('report', type=Path)
    cli.add_argument('--out', type=Path, default=OUT)
    arg = cli.parse_args()
    report = json.loads(arg.report.read_text())
    checker = arg.package.resolve() / 'checks'
    assert sha256((checker/'check.py').read_bytes()).hexdigest() == report['checker_sha256']
    composite = sha256()
    for name in report['checker_files']:
        composite.update(name.encode() + b'\0' + (checker / name).read_bytes() + b'\0')
    assert composite.hexdigest() == report['checker_composite_sha256']
    sys.path.insert(0, str(checker))
    import check
    summary = probe(check, arg.sample.resolve(), report)
    arg.out.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n')
