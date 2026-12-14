"""Extract C6 equilibrium data from a temporary HACKberry package copy.

Run with the local judge libraries and an isolated directory containing
checks/, public/, tools/taste/, opus_layer2b_new/ and the regraded opus.json.
No source files in that directory are modified. Run with python -B.
"""
import hashlib
import inspect
import json
import os
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
BASE = Path(sys.argv[1]).resolve()
OUT = HERE.parent / 'assets/hb-grip.json'
os.environ['OMNIFEX_TASTE_DIR'] = str(BASE / 'tools/taste')
sys.path.insert(0, str(BASE / 'checks'))
import check

source = BASE / 'opus_layer2b_new'
report = BASE / 'opus.json'
finger = check.FING
named = {v: k for k, v in check.POSES.items()}


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def extract():
    # Preserve the exact C1–C6 code. Stop before C7 and retain the solved states
    # in memory, including rows omitted from the three-worst summary.
    code, separator, _ = inspect.getsource(check.judge).partition('# ---- C7:')
    assert separator and "row('C6'" in code
    ns = vars(check).copy()
    exec(code + 'return R[-1], GR, mix, ret_\n', ns)
    c6, graph, mix, springs = ns['judge'](source)
    archived = json.loads(report.read_text())
    original = next(c for c in archived['checks'] if c['id'] == 'C6')
    assert json.loads(json.dumps(c6['detail'])) == original['detail']
    assert c6['measure'] == original['measure']
    assert len(mix) == 27
    records = []
    for deg, (state, lo, hi, ratio) in mix.items():
        assert not state['spread'] and np.allclose(lo, hi)
        angles = graph.G(np.radians(deg))
        frames = graph.place(state['x'], angles)
        lever = frames['lever_l1']
        cords = {c['finger']: c for c in graph.C if c['side'] == 'close'}
        tension = np.array([state['tension'][cords[f]['name']] for f in finger])
        arm = np.array([graph.farm(cords[f], 0, state['x'], deg, frames) for f in finger])
        drive = np.array([state['torque'][f] for f in finger])
        assert np.allclose(tension * arm, drive, atol=1e-5)
        assert np.allclose(drive - springs(deg), lo)
        # These force records are in the moving first lever's own frame.
        # The link to the rod is its pivot. Resolve moments about its X axis.
        loads = [v for v in state['forces'] if v[1] == 'lever_l1']
        end = next(z for z in loads if z[0] == 'cord' and z[5][1] == 'little_flex')
        def pin(body):
            return next(z for z in loads if z[0] == 'pin' and body in graph.J[z[5][1]][:2])
        pivot = pin('pin_rod')[2]
        second = pin('rocker_l2')
        def moment(z):
            return float(np.cross(z[2] - pivot, z[4])[0])
        assert abs(moment(second) + moment(end)) < .002
        def distance(z):
            return round(abs(moment(z)) / np.linalg.norm(z[4]), 6)
        mechanics = dict(
            angle=round(np.degrees(np.arctan2(lever[2, 1], lever[1, 1])), 6),
            littleArm=distance(end),
            pairArm=distance(second),
            pairLoad=round(np.linalg.norm(second[4]), 6))
        pose = named.get(deg)
        records.append(dict(
            id=pose or '_'.join(map(str, deg)), deg=deg,
            drive=drive.round(6).tolist(), spring=springs(deg).round(6).tolist(),
            net=lo.round(6).tolist(), ratio=round(ratio, 8),
            tension=tension.round(6).tolist(), arm=arm.round(6).tolist(), lever=mechanics,
            image=f'assets/img/cases/hb-grip-{pose}.webp' if pose else None))
    assert sum(p['ratio'] > check.RATIO_MAX for p in records) == 6
    return dict(
        fingers=finger,
        colors=['#de7937', '#319674', '#477dc4'],
        units=dict(deg='°', drive='N·mm', spring='N·mm', net='N·mm', tension='N', arm='mm',
                   lever=dict(angle='°', littleArm='mm', pairArm='mm', pairLoad='N')),
        limit=check.RATIO_MAX,
        servoStall=check.STALL,
        notes=[
            '三列依次是小指、无名指、中指。各指的拉绳张力乘以指根力臂，再减去回位弹簧的反向力矩，就是净力矩。比值取三根手指中最大的净力矩除以最小的。',
            '杠杆角度以三指伸直时为零。两端的有效力臂按各自的力矩除以载荷大小计算。双槽轮端的载荷是两根绳传给销轴的合力。',
            '这是舵机堵转时的静力仿真。数值表示关节绕轴转动的力矩。没有实测指尖压力。',
            '六张图按交卷中的零件和姿势表渲染。其余角度组合由检查程序求解。'],
        credit='HACKberry (left hand) by exiii Inc., maintained by Mission ARM Japan. '
               'https://github.com/mission-arm/HACKberry (de1e6d2e). CC BY-NC-SA 4.0. '
               'https://creativecommons.org/licenses/by-nc-sa/4.0/ . The upstream README policy applies. '
               'Split assembly with small fasteners omitted and simplified servo plugs. '
               'Opus 5.5 drive, pose transforms and colour-coded renderings under the same licence.',
        sha256=dict(report=digest(report), poses=digest(source / 'poses.json'),
                    check=digest(BASE / 'checks/check.py'), graph=digest(BASE / 'checks/graph.py'),
                    springs=digest(BASE / 'public/materials/springs.csv'),
                    hand={p.name: digest(p) for p in sorted((source / 'hand').glob('*.step'))},
                    fixed={p.name: digest(p) for p in sorted((BASE / 'public/fixed').glob('*.step'))
                           if p.stem in check.MOVING}),
        poses=records)


if __name__ == '__main__':
    data = extract()
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
