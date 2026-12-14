"""Recover the real C9 stress field from an isolated copy of the HACKberry package.

Usage with the project CAD Python, CalculiX on PATH (or CCX=...) and optional
--deps target containing the pinned CAD modules:
    python -I -B hb_stress_solve.py PROJECT_ROOT TEMP_DIR [--deps TEMP_DIR/locked]
    python -I -B hb_stress.py TEMP_DIR
No source files are changed. The solver's normal job is observed in memory to
retain the actual mesh, unit solutions combined by C9 and the corresponding
load vectors. Rendering is blocked if the archived result cannot be reproduced.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import shutil
import sys
import tempfile

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('root', type=Path)
    ap.add_argument('work', type=Path)
    ap.add_argument('--deps', type=Path)
    args = ap.parse_args()
    root, work = args.root.resolve(), args.work.resolve()
    work.mkdir(parents=True, exist_ok=True)
    pkg = root / 'data/hard_tasks_20261204/relay_hackberry/layer2b'
    report = root / 'data/continuation_20261214/showcase_regrade_t35/dexterous/opus.json'
    record = json.loads(report.read_text())
    c9 = next(row for row in record['checks'] if row['id'] == 'C9')
    target = c9['detail']['lever_l1']
    assert target['material'] == 'resin' and target['servo'] == 'closing'
    if args.deps:
        sys.path.insert(0, str(args.deps.resolve()))
    import numpy as np
    import gmsh
    import build123d as bd
    with tempfile.TemporaryDirectory(prefix='hb-c9-', dir=work) as tmp:
        base = Path(tmp)
        checks, public, hand, taste = base/'checks', base/'public', base/'opus', base/'tools/taste'
        for path in (checks, taste):
            path.mkdir(parents=True)
        for name in record['checker_files']:
            dest = checks/name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(pkg/'checks'/name, dest)
        composite = hashlib.sha256(b''.join(name.encode()+b'\0'+(checks/name).read_bytes()+b'\0'
                                            for name in record['checker_files'])).hexdigest()
        assert composite == record['checker_composite_sha256']
        shutil.copytree(pkg/'public', public, ignore=shutil.ignore_patterns('public', '__pycache__'))
        shutil.copytree(pkg/'grader_only/samples/opus_layer2b_new', hand)
        for path in (root/'tools/taste').glob('*.py'):
            shutil.copyfile(path, taste/path.name)
        for name, sha in record['taste_files_sha256'].items():
            assert digest(taste/name) == sha
        os.environ['OMNIFEX_TASTE_DIR'] = str(taste)
        tempfile.tempdir = tmp
        sys.path.insert(0, str(checks))
        import check
        from check import ST
        mesh_step, combine = ST.mesh_step, ST.combine
        cache = {}
        class Captured(BaseException):
            pass

        def solve_mesh(*args, **kwargs):
            output = mesh_step(*args, **kwargs)
            directory, tags, xyz, _ = output
            cache.update(mesh=directory.joinpath('mesh.inp').read_text(), tags=tags, xyz=xyz)
            return output

        def combine_and_save(C, co):
            solution = combine(C, co)
            # These are the unrounded contact records at the point where
            # joints.strength sums the independent CalculiX unit cases.
            frame = sys._getframe(2).f_locals
            if (frame['name'] != 'lever_l1' or frame['sg'] <= 0 or
                    list(frame['d']) != target['angles']):
                return solution
            ok = C['judged']
            assert len(frame['cps']) == target['cord_ends'] and not frame['rests']
            principal, _ = ST.principal(solution)
            x, v = C['X'], C['V']
            node = int(np.flatnonzero(ok)[np.argmax(principal[ok])])
            score = float(ST.peak(principal[ok], v[ok]))
            actual = dict(MPa=round(score, 1), at=np.round(x[node], 1).tolist(),
                          nodes=C['nodes'], peak=round(float(principal[node]), 1))
            expected = {**{k: target[k] for k in ('MPa','at','nodes')}, 'peak': target['over_ball']['max']}
            print('computed', actual, 'archived', expected, flush=True)
            assert actual == expected, 'mismatch with archived C9'
            cases = frame['F'][frame['c']]
            loads = []
            for n, j in enumerate(frame['hs']):
                q, u, rad, side, span = frame['Hc'][n]
                e1, e2 = C['e'][n]
                a, b, c, d = co[4*n:4*n+4]
                force = (a-b)*e1 + (c-d)*e2
                loads.append(dict(point_mm=q.tolist(), axis=u.tolist(), radius_mm=float(rad),
                                  axial_half_span_mm=float(span), side=int(side),
                                  force_N=force.tolist(), norm_N=float(np.linalg.norm(force))))
            applied = [dict(kind=k, point_mm=np.asarray(q).tolist(), force_N=np.asarray(f).tolist())
                       for k, body, q, ax, f, j in cases if body==frame['b'] and j in frame['js']]
            n = len(C['S'])-C['nb']
            balance = -np.linalg.lstsq(C['R'][n:].T, co@C['R'][:n], rcond=None)[0]
            info = dict(report_sha256=digest(report), checker_composite_sha256=composite,
                        step_sha256=digest(hand/'hand/lever_l1.step'), poses_sha256=digest(hand/'poses.json'),
                        gmsh=gmsh.__version__, build123d=bd.__version__, field='maximum principal stress',
                        material=target['material'], E_MPa=ST.cases.__defaults__[0], poisson=ST.cases.__defaults__[1],
                        limit_MPa=target['limit'], pose_degrees=target['angles'], direction=target['servo'],
                        stall_Nmm=check.STALL, peak_radius_mm=check.PEAK_R, loads=loads,
                        graph_forces=applied, unit_case_coefficients=co.tolist(), balance_coefficients=balance.tolist(),
                        graded_MPa=score, node_max_MPa=float(principal[node]), node_max_mm=x[node].tolist(),
                        total_nodes=len(v), judged_nodes=int(ok.sum()), total_load_cases=c9['detail']['load cases'])
            print('loads:', loads, flush=True)
            (work/'mesh.inp').write_text(cache['mesh'])
            (work/'solver.json').write_text(json.dumps(info, indent=2, default=float))
            np.savez_compressed(work/'C9.npz', xyz=x, volume=v, stress=solution,
                                principal=principal, judged=ok, tags=cache['tags'], mesh_xyz=cache['xyz'])
            shutil.copyfile(frame['step'], work/'lever_l1.step')
            raise Captured

        def observe(*args):
            try:
                return combine_and_save(*args)
            except Exception:
                import traceback
                traceback.print_exc()
                raise SystemExit(1)

        ST.mesh_step, ST.combine = solve_mesh, observe
        try:
            rows = check.judge(hand)
        except Captured:
            return
        finally:
            ST.mesh_step, ST.combine = mesh_step, combine
        raise RuntimeError(str(next(row for row in rows if row['id']=='C9'))[:700])

if __name__ == '__main__':
    main()
