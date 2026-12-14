"""Quiver PT3 lower deck. Render the three original STEP solids in one frame.

Usage: python -B chassis_quiver.py <task-package> <Neon-trial>
The first directory holds the original 1113 plate and the reference STEP.
The trial directory holds the submitted work, file manifest and locked reports.
No geometry is regenerated from build scripts, repositioned or resized per part.
"""
import hashlib
import json
from pathlib import Path
import argparse

import studio


ASSETS = Path(__file__).resolve().parents[1] / 'assets'
W, H = 1600, 1200
VIEW = (.30, -.90, .71)
MARGIN = .055
COLORS = {'upstream': (155, 167, 176), 'reference': (224, 130, 66), 'neon': (69, 159, 137)}
COMMIT = '7b36f70cf047da7300f0f821584ecedf1129a14e'
DESCRIPTIONS = {
    'upstream': '原装铝板厚 4 mm，四面各有一个大开口。',
    'reference': '中间的快拆座靠横梁连到两侧，四条斜梁通向四个起落架接头。工字梁高 33.5 mm，中间的竖板连成一片。',
    'neon': 'Neon 在横梁和斜梁的侧面挖出一排三角孔，让细斜杆撑住上下两条边。梁高 34 mm。'
}
SOURCES = {
    'upstream': 'Arrow-air/project-quiver · 1113_lower_plate',
    'reference': 'Omnifex · Quiver PT3 参考解',
    'neon': 'Gemini 4 Neon · 单次交卷'
}


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read(p):
    return json.loads(p.read_text())


def sources(pkg, trial):
    original = pkg / 'grader_only/upstream/upstream_1113_lower_plate.step'
    reference = pkg / 'grader_only/reference/part.step'
    delivery = trial / 'work/part.step'
    assert sha(original) == sha(pkg / 'samples/before_upstream_4mm_flat/part.step')
    assert sha(reference) == sha(pkg / 'samples/ok_ref_topo1_ibox/part.step')
    manifests = [read(f)['entries'] for f in trial.glob('evidence/pull_*/container_manifest.json')]
    assert any(all(m.get(name, {}).get('sha256') == sha(trial / 'work' / name)
                   for name in ('part.step', 'build.py')) for m in manifests)
    assert COMMIT in (pkg / 'build_tools/extract_start.py').read_text()
    return {
        'upstream': (original, pkg / 'checks/results_matrix/before_upstream_4mm_flat.json',
                     pkg / 'build_tools/extract_start.py'),
        'reference': (reference, trial / 'locked_judge/reference/report.json', reference.with_name('build.py')),
        'neon': (delivery, trial / 'locked_judge/delivery/report.json', delivery.with_name('build.py'))
    }


def inspect(key, step, report, build, volume):
    raw = read(report)
    assert raw['task_id'] == 'fem_quiver_lower_chassis'
    checks = {r['id']: r['detail'] for r in raw['checks'] if r['required']}
    assert len(checks) == raw['must_pass']['total'] == 12
    assert checks['C0']['valid'] and checks['C0']['solids'] == 1
    assert abs(volume - checks['C6']['volume_mm3']) < .01
    assert round(volume * .00270, 2) == checks['C6']['mass_g']
    return {
        'source': SOURCES[key], 'geometry': DESCRIPTIONS[key],
        'sha256': {'step': sha(step), 'source_script': sha(build), 'report': sha(report),
                   'checker': raw['checker_sha256']},
        'required': raw['must_pass']['summary'], 'failed': raw['must_pass']['failed'],
        'bbox_mm': checks['C0']['bbox'],
        'C6': checks['C6'],
        'C8': {k: checks['C8'][k] for k in ('u_pay_mm', 'limit_u_pay_mm')},
        'C9': {k: checks['C9'][k] for k in ('u_leg_mm', 'limit_u_leg_mm')},
        'C10': {k: checks['C10'][k] for k in ('u_pay_mm', 'limit_u_pay_mm', 'tilt_pay_mrad', 'limit_tilt_mrad')},
        'C11': {k: checks['C11'][k] for k in ('worst_vm_peak_mpa', 'worst_vm_bolt_mpa', 'limit_vm_mpa')}
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('package', type=Path)
    parser.add_argument('trial', type=Path)
    args = parser.parse_args()
    inputs = sources(args.package, args.trial)
    pieces = {}
    evidence = {
        'task': 'fem_quiver_lower_chassis',
        'upstream': 'https://github.com/Arrow-air/project-quiver/tree/' + COMMIT,
        'license': 'CERN-OHL-S-2.0',
        'material': '6061-T6 铝合金，密度 2.70 g/cm³。图中的颜色仅用来区分三种设计。',
        'method': '三幅图按原始 STEP 坐标等比例渲染。原装底盘的读数来自题目对照测试。参考解与 Neon 使用同一套检查程序。重量由实体体积换算，位移、倾角与应力来自有限元仿真。',
        'readings': {
            'C6': '底盘重量，单位为克。',
            'C8': '模拟四脚同时硬着陆时，中央挂载点的位移，单位为毫米。',
            'C9': '模拟单侧先着地时，起落架接头的位移，单位为毫米。',
            'C10': '模拟挂载 8 千克飞行时遇到阵风，记录挂载点位移和倾角，单位分别为毫米和毫弧度。',
            'C11': '三种工况下结构和螺栓孔附近的最大应力，单位为兆帕。'
        },
        'cases': {}
    }
    for key, (step, report, script) in inputs.items():
        solid = studio.load_step(step)
        volume = studio.volume_mm3(solid)
        evidence['cases'][key] = inspect(key, step, report, script, volume)
        pieces[key] = studio.tessellate(solid, .037, .19), studio.sharp_edges(solid, 22, .06)
    rows = evidence['cases']
    assert rows['reference']['sha256']['checker'] == rows['neon']['sha256']['checker']
    x, y, _ = studio.camera(VIEW)
    bounds = studio.project_bounds([t for t, _ in pieces.values()], [], x, y)
    evidence['camera'] = {'projection': 'orthographic', 'direction': VIEW,
                          'projected_bounds_mm': [round(float(n), 7) for n in bounds],
                          'width': W, 'height': H, 'margin': MARGIN}
    for key, (mesh, lines) in pieces.items():
        frame = studio.render([mesh], lines, VIEW, W, H, bounds, color=COLORS[key],
                              ss=2, margin=MARGIN, edge_bias=.18, edge_rgb=(40, 46, 51),
                              ao_strength=.99, spec_k=.32, matte=1.05,
                              bg_top=(251, 250, 245), bg_bot=(238, 238, 233))
        path = ASSETS / 'img/cases' / ('chassis-' + key + '.webp')
        frame.save(path, 'WEBP', quality=94, method=6)
        rows[key]['image'] = path.relative_to(ASSETS.parent).as_posix()
        print(key, rows[key]['C6']['mass_g'], path.stat().st_size, flush=True)
    (ASSETS / 'chassis-quiver.json').write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    main()
