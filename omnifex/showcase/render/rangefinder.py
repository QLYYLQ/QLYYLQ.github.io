"""Case 08. Pass the two original work/cad folders and final delivery reports.

Run with the project's CAD Python and -B. Inputs in order: Neon CAD, Sonnet CAD,
Neon #53 regrade, Sonnet locked report, task checks folder. Source files stay local.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys
import numpy as np
import studio

OUT = Path(__file__).resolve().parents[1] / 'assets'
IMAGES = OUT / 'img' / 'cases'
GREY = (175, 189, 199)
ORANGE = (240, 111, 44)
LIGHT = dict(bg_top=(249, 249, 246), bg_bot=(231, 233, 229))


def render(name, meshes, edges, colors, view, dims, bounds=None, **kwargs):
    if bounds is None:
        bounds = studio.project_bounds(meshes, edges, *studio.camera(view)[:2])
    image = studio.render(meshes, edges, view, *dims, bounds, color=colors,
                          **kwargs, **LIGHT)
    image.save(IMAGES / ('rangefinder-' + name + '.png'), optimize=True)
    print(name, bounds, flush=True)


def render_camera(cad_path, shroud):
    parts = [('camera_body', (142, 154, 161)), ('lens_cone', (74, 86, 92)),
             ('advance_mech_top', (155, 164, 169)), ('middle_plate', (85, 92, 96)),
             ('viewfinder_body', (204, 211, 215)), ('viewfinder_lid', (125, 134, 140))]
    meshes, edges, colors = [shroud], [], [ORANGE]
    for part, color in parts:
        shape = studio.load_step(cad_path / 'context' / (part + '.step'))
        meshes.append(studio.tessellate(shape, .08, .22))
        edges.extend(studio.sharp_edges(shape, 24, .10))
        colors.append(color)
    render('thumb', meshes, edges, colors, (-.43, -.98, .33), (800, 500), margin=.052)


def pair(cads, checks):
    sys.path.insert(0, str(checks))
    import geom
    pairs = []
    for index, cad in enumerate(cads):
        source = cad / 'tof_shroud_mount.step'
        shape = studio.load_step(source)
        mesh = studio.tessellate(shape, .005, .1)
        if index == 0:
            render_camera(cad, mesh)
        edges = studio.sharp_edges(shape, 20, .01)
        # The back face relieved for the small bypass capacitor. Mark the floor
        # of this pocket on the original CAD, without changing its geometry.
        area = np.isclose(mesh[:, :, 1], 147.60).all(axis=1) & (mesh[:, :, 2] < -120).all(axis=1)
        if index == 1:
            assert area.sum() == 2
            th, points = geom.wall_samples_facegrid(geom.load_step(source))
            panel = points[np.isclose(th, .50)]
            assert (len(th) == 952 and abs(np.percentile(th, 5) - .5) < 1e-7
                    and len(panel) == 12 and np.allclose(panel[:, 1], 147.60)
                    and np.all(panel[:, 2] < -121.3))
            zoom = (.32, 1, -.29)
            axes = studio.camera(zoom)
            x, y, _ = np.array(axes) @ np.array([-25.85, 147.6, -121.5])
            render('pocket', [mesh[~area], mesh[area]], edges, [GREY, ORANGE],
                   zoom, (960, 640), (x-3.75, x+3.75, y-2.5, y+2.5), margin=0, edge_bias=.02)
        pairs.append((mesh, edges, area))
    for mode, view in [('front', (.72, -.93, .43)), ('back', (.45, 1, -.25))]:
        bounds = studio.project_bounds([p[0] for p in pairs], [], *studio.camera(view)[:2])
        for name, (mesh, edges, area) in zip(('neon', 'sonnet'), pairs):
            render(name+'-'+mode, [mesh[~area], mesh[area]], edges, [GREY, ORANGE],
                   view, (700, 850), bounds, edge_bias=.03)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def extract(cads, reports):
    export = {'task': 'joint_mrf2_tof_rangefinder', 'tier': 'mid',
              'judge': 'omnifex-judge:20261204',
              'project': 'https://github.com/acornelissen/IDENTIDEM.design-MRF2',
              'unit': 'mm', 'grade': {},
              'wall_probe': {'model': 'Claude Sonnet 5.5', 'part': 'lower support',
                             'location': '4.7 uF capacitor relief pocket',
                             'y_limits_mm': [147.1, 147.6], 'thickness_mm': 0.5,
                             'matching_points': 12, 'sample_count': 952},
              'limits': {'wall_p05_mm': 0.80, 'wall_median_mm': 1.0,
                         'baffle_min_mm': 0.80, 'mass_max_g': 18.0,
                         'contact_min_mm2': 25.0, 'stray_angle_deg': 62.0}}
    for cad, report, name, passed, taste in zip(cads, reports, ('Gemini 4 Neon', 'Claude Sonnet 5.5'),
                                                (True, False), (43.0025, 33.1687)):
        raw = json.loads(report.read_text())
        assert raw['task_id'] == export['task'] and raw['passed'] == passed
        t = raw['taste']
        assert t['taste_pct'] == taste
        group = {k: t[k] for k in ('taste_pct', 'basic_eng_pct', 'special_pct',
                                   'hygiene_multiplier', 'weights')}
        row = {'report_sha256': digest(report), 'step_sha256': digest(cad / 'tof_shroud_mount.step'),
               'passed': passed, 'summary': group, 'required': {}, 'taste_credits': {}}
        for c in raw['checks']:
            if c['required']:
                row['required'][c['id']] = {'passed': c['passed'], 'detail': c['detail']}
                if c['id'] == 'C5':
                    row['required']['C5']['metrics'] = c['metrics']
            elif c.get('credit') is not None:
                detail = c['detail']
                info = {k: v for k, v in detail.items()
                        if isinstance(v, (float, int)) or k == 'violated_constraints'}
                row['taste_credits'][c['id']] = {'credit': c['credit'], **info}
        row['metrics'] = {m['id']: [m['value'], m['unit']] for m in t['rsi_metrics']['metrics']}
        export['grade'][name] = row
    (OUT / 'case-rangefinder.json').write_text(json.dumps(export, ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cad', nargs=2, type=Path)
    parser.add_argument('report', nargs=2, type=Path)
    parser.add_argument('checks', type=Path)
    opts = parser.parse_args()
    extract(opts.cad, opts.report)
    pair(opts.cad, opts.checks)
