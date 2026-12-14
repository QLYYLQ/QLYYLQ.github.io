"""Probe the two pins in the HACKberry case without editing any workspace or score.

python -B hb_astra_probe.py WORKSPACE TASK_DIR RELEASE_REPORT
Use a private copy of TASK_DIR containing the original checks/ and public/ directories.
Dependencies are those of the task checker. Set OMNIFEX_TASTE_DIR to its Taste package.
Checks the checker digest first. Reproduces the relevant C5/C6 and C10 subroutines
only, with all other drive parts removed for the isolated C10 grip test.
"""
import argparse
import hashlib
import json
import itertools
from pathlib import Path
import sys

import build123d as bd
import numpy as np
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
import studio

OUT = Path(__file__).resolve().parents[1] / 'assets/hb-astra.json'


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def cylinders(solid):
    return sorted(solid.faces().filter_by(bd.GeomType.CYLINDER),
                  key=lambda f: -f.area)


def contact_probe(ck, W, T, parts):
    poses = list(ck.POSES)
    names = sorted(W['open'])
    hub = ck.hub_(T, names)
    owner = {n:f for f in ck.FING for n in names
             if n.startswith(f+'_') or
             all(abs(T(p,n)-T(p,f+'_half_a')).max()<1e-3 for p in poses)
             and abs(T('closed',n)-np.eye(4)).max()>1e-3}
    # This submission has no cords. Graph.reach() only uses J, E and C, not
    # the reactions of stationary slide walls. Skip their separate search.
    graph = ck.GP.Graph(W,T,poses,names,owner,hub,{}, {},ck.pose,lambda p,n:W[p].get(n),
                        rest_search=False)
    assert graph.free==['cap'] and graph.reach()==set()
    hold = [n for n in names if not n.endswith(('_tip','_cover_a','_cover_b'))]
    raw_pins = ck.DR.pins(W,graph.B,T,poses,hold)
    raw_eyes = ck.YK.eyes(W,graph.B,T,poses,hold)
    assert not raw_eyes
    paths = {}
    for f in ck.FING:
        path = ['servo_horn','cap','push_rod','link_little_ring']
        if f!='little':
            path.append('link_ring_middle')
        path.extend(['rack_'+f,f+'_half_a',f+'_tip'])
        # A C5 witness path, not a claim that each nearby part transmits load.
        assert all(any(abs(T('open',n)-T(p,n)).max()>1e-4 for p in poses) for n in path)
        assert all(ck.near(W[p][a],W[p][b],.5) for p in poses for a,b in zip(path,path[1:]))
        paths[f] = path

    pin = parts['pin_horn']
    shaft, flange = cylinders(pin)
    anchor = np.array(tuple(shaft.axis_of_rotation.position))
    anchor[0] = 28.4
    relative = [np.linalg.inv(T(p,'fork'))@T(p,'pin_horn') for p in poses]
    travel = [np.linalg.norm(g[:3,:3]@anchor+g[:3,3]-anchor) for g in relative]
    gaps = [W[p]['fork'].min_gap(W[p]['pin_horn'],.5) for p in poses]
    assert ck.ST.hinge(relative) is None and ck.YK.pin_line(W['open']['pin_horn']) is None
    assert round(travel[1],2)==.70
    return dict(
        c5_max_neighbour_gap_mm=.5, c5_example_neighbour_paths=paths,
        horn_pin_diameters_mm=dict(shaft=2*shaft.radius,head=2*flange.radius),
        horn_pin_to_fork_gap_mm=dict(zip(poses,np.round(gaps,6))),
        horn_pin_center_travel_relative_to_open_fork_mm=dict(zip(poses,np.round(travel,6))),
        fixed_axis_hinge_detected=False, straight_round_pin_detected=False,
        servo_group_parts=hub, preliminary_hinges=[j[:2] for j in raw_pins],
        preliminary_sliding_eyes=len(raw_eyes), reachable_moving_groups=graph.free,
        retained_joints=[j[:2] for j in graph.J], reachable_finger_roots=sorted(graph.reach()))


def grip_probe(ck,W,T,movable,parts):
    name = 'guide_pin_0'
    shaft = cylinders(parts[name])[0]
    axis = np.array(tuple(shaft.axis_of_rotation.direction))
    if axis[2]<0:
        axis = -axis
    assert np.allclose(axis,[0.,1/np.sqrt(5),2/np.sqrt(5)])
    checks = {}
    for p in ['open','half','closed']:
        # Exactly the "hard" isolated pull in takeout.stuck: fixed body, fingers,
        # palm, servo horn and the part in question. Back cover is already off.
        stay = [*ck.body(), *(v for n,v in W[p].items() if n not in movable)]
        m = W[p][name]
        room = ck.TK.Room(stay)
        room.add(name,m)
        occ = np.zeros(ck.SV.N_,bool)
        for v in stay:
            ck.SV.raster(v,occ)
        possible = ck.TK.way_out(room,name,m)
        auto = ck.TK.pin_axis(room,name,m)
        assert possible and np.allclose(auto,[0,0,1])
        # Replay the 18 discrete directions used by pin_axis before it checks
        # for an axis that is consistent with every clear 0.75 mm motion.
        undo = ck.TK.carve(room,name)
        cloud = ck.TK.cloud(m)
        try:
            dirs = [np.array(v,dtype=float)/np.linalg.norm(v)
                    for v in itertools.product((-1,0,1),repeat=3)
                    if 0 < sum(map(abs,v)) < 3]
            go = [d.round(6).tolist() for d in dirs if room.free(cloud+.75*d,name)]
        finally:
            undo()
        row = dict(estimated_clear_directions_at_0_75_mm=go)
        for key,a in [('automatic',auto),('STEP_cylinder',axis)]:
            # No threshold, point sampling, pose or part is changed.
            grip = ck.TK.can_grip(room,name,m,a,occ,[])
            undo = ck.TK.carve(room,name)
            cloud = ck.TK.cloud(m)
            try:
                allowed = [s for s in (1,-1)
                           if all(room.free(cloud+a*s*x,name) for x in np.arange(.6,6.1,.6))]
            finally:
                undo()
            row[key] = dict(axis=a.round(8).tolist(),grippable=bool(grip),
                            free_directions_over_6mm=allowed)
        assert not row['automatic']['grippable'] and row['STEP_cylinder']['grippable']
        checks[p] = dict(geometric_route_found=bool(possible),**row)

    overlaps = []
    for amount in [0.,.6,1.2,3.,6.,8.,10.]:
        values = dict(move_mm=amount)
        for key,a in [('vertical',np.array([0.,0.,1.])),('along_pin',axis)]:
            moved = parts[name].moved(bd.Location(tuple(a*amount)))
            overlap = BRepAlgoAPI_Common(parts['palm'].wrapped,moved.wrapped).Shape()
            values[key] = round(studio.volume_mm3(overlap),6)
        overlaps.append(values)
    assert round(overlaps[3]['vertical'],2)==20.66 and overlaps[3]['along_pin']==0
    return dict(part=name,tool_diameter_mm=2*ck.TOOL_R,axis_from_vertical_deg=round(float(
        np.degrees(np.arccos(axis[2]))),6),isolated_grip_checks=checks,
        pin_and_palm_only_overlap_mm3=overlaps,
        scope='Only the indicated pin, with all other removable drive parts absent. No full removal sequence or physical test.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for k in ['workspace','task_dir','release_report']:
        parser.add_argument(k,type=Path)
    args = parser.parse_args()
    ws = args.workspace
    checker = args.task_dir.resolve()/'checks'
    report = json.loads(args.release_report.read_text())
    composite = hashlib.sha256(b''.join(n.encode()+b'\0'+(checker/n).read_bytes()+b'\0'
                                       for n in report['checker_files'])).hexdigest()
    assert composite==report['checker_composite_sha256']
    sys.path.insert(0,str(checker))
    import check as ck
    poses = json.loads((ws/'poses.json').read_text())
    assert not poses['cords']
    def T(p,n):
        return np.array(poses[p].get(n,np.eye(4)))
    files = sorted((ws/'hand').glob('*.step'))
    fixed = [checker.parent/'public'/'fixed'/(n+'.step') for n in ck.MOVING]
    assert all(digest(f)==digest(ws/'fixed'/f.name) for f in fixed)
    solids = {f.stem:ck.load(f)['man'] for f in files+fixed}
    W = {p:{n:ck.move(s,T(p,n)) for n,s in sorted(solids.items())} for p in ck.POSES}
    moving = {n for n in solids if n!='palm' and any(abs(T(p,n)-T('open',n)).max()>1e-4 for p in ck.POSES)}
    removable = [f.stem for f in files if f.stem!='palm' and not f.stem.endswith(('_half_a','_half_b'))
                 and not (f.stem not in moving and ck.on_hinge(W['open'][f.stem]))]
    assert len(removable)==39
    parts = {n:bd.import_step(str(ws/'hand'/(n+'.step'))) for n in ['pin_horn','guide_pin_0','palm']}
    result = dict(
        task=report['task_id'],model='GPT-6.3 Astra',checker_version=report['checker_version'],
        checker_composite_sha256=composite,release_report_sha256=digest(args.release_report),
        workspace_sha256={str(f.relative_to(ws)):digest(f) for f in [*files,ws/'poses.json',ws/'fixed/servo_horn.step']},
        release_status={r['id']:r['status'] for r in report['checks'] if r['required']},
        release_details={r['id']:r['detail'] for r in report['checks']
                         if r['id'] in ['C5','C6','C8','C9','C10','C11','C12']},
        diagnostic_only=True,
        drive=contact_probe(ck,W,T,parts),
        maintenance=grip_probe(ck,W,T,removable,parts))
    OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')


if __name__=='__main__':
    main()
