"""Build the Astra viewer from the delivered STEP parts and six archived poses.

Usage: python -B render/hb_astra_live.py EXTRACTED_WORKSPACE TASK_DIR
No model-supplied scripts run. Intervening motion is a kinematic illustration.
"""
from pathlib import Path
import sys
import json
import hashlib
import numpy as np
from scipy.spatial.transform import Rotation
import build123d as bd
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.gp import gp_Pnt
from hb_live_mesh import ASSETS, CREDIT, COLORS, export
from hb_astra import section

ws, task = (Path(x).resolve() for x in sys.argv[1:3])
sys.path.insert(0, str(task/'checks'))
import kin
proof = json.loads((ASSETS/'hb-astra.json').read_text())
poses = json.loads((ws/'poses.json').read_text())
hashes = proof['workspace_sha256']
for filename, digest in hashes.items():
    assert hashlib.sha256((ws/filename).read_bytes()).hexdigest() == digest
for f in (ws/'fixed').glob('*.step'):
    assert f.read_bytes() == (task/'public/fixed'/f.name).read_bytes()
assert len(poses['open']) == 56 and not poses['cords']
assert all(np.allclose(m, np.eye(4)) for m in poses['open'].values())
colors = dict(COLORS)
for name in poses['open']:
    if name.startswith(('cap','stud','pin_horn','servo_horn')):
        colors[name]='f5a32a'
    elif name.startswith(('push_rod','fork','key')):
        colors[name]='356eaa'
    elif name.startswith(('rack','sector')):
        colors[name]='279673' if 'rack' in name else '62bf90'
    elif name.startswith(('link','pin')):
        colors[name]='547f97'
colors.update(guide_pin_0='dc4028',slot_pin='ffad30',slot_fork='356eaa')

def step(name):
    return bd.import_step(str(ws/'hand'/(name+'.step')))

def shaft(name):
    c=max(step(name).faces().filter_by(bd.GeomType.CYLINDER),key=lambda f:f.area)
    return np.array(tuple(c.axis_of_rotation.position))

# Tooth rack travel and slot geometry in original millimetres.
advance = np.array([0,-2,1])/np.sqrt(5)
axis = np.array([0,1,2])/np.sqrt(5)
pin = shaft('pin_horn')
pin[0]=28.4
# Recover the precise hinge from the delivered transform. kin.SC rounds it.
closed = np.array(poses['closed']['servo_horn'])
servo = np.r_[28.4,np.linalg.solve(np.eye(2)-closed[1:3,1:3],closed[1:3,3])]
radius = np.linalg.norm(pin-servo)
start = (pin-servo)@advance
pitch_radius = np.dot(np.array(poses['closed']['rack_little'])[:3,3],advance)/np.radians(80)
assert abs(pitch_radius-3.75)<1e-6
rod, small, bridge, ring = map(shaft,('pin_rod','pin_little','pin_ring_b','pin_ring_a'))

def rigid(r,c,t):
    m=np.eye(4)
    m[:3,:3]=r
    m[:3,3]=t-r@c
    return m

def beam(c,p,t,distance):
    # Follow the rotation about the supporting pin while the other pin
    # slides sideways. Only the latter's displacement along the rack is set.
    x=(p-c)[0]
    y=(p-c)@advance
    angle=np.arctan2(y,x)-np.arcsin((y+distance-(t-c)@advance)/np.hypot(x,y))
    return rigid(Rotation.from_rotvec(axis*angle).as_matrix(),c,t)

def packed(m):
    a=np.r_[Rotation.from_matrix(m[:3,:3]).as_quat(),m[:3,3]]
    return [float(v) or 0 for v in a.round(8)]

def moved(m,p):
    return m[:3,:3]@p+m[:3,3]

groups=dict(servo=['cap','servo_horn','pin_horn','stud_0','stud_1','stud_2'],
            bar=['fork','push_rod','key_0','key_1'],
            first=['link_little_ring','pin_little','pin_rod','pin_ring_b'],
            second=['link_ring_middle','pin_middle','pin_ring_a'])
fingers={}
cache={}
for f in kin.FING:
    groups[f+'_rack']=['rack_'+f]
    groups[f+'_phal']=[f+'_half_a',f+'_half_b','sector_'+f]
    groups[f+'_cover']=[f+'_cover_a',f+'_cover_b']
    groups[f+'_tip']=[f+'_tip']
    # Finger roots use the exact STEP hinge, while tip/cover follow kin.py.
    root=np.array(poses['closed'][f+'_half_a'])
    pivot=np.linalg.solve(np.eye(2)-root[1:3,1:3],root[1:3,3])
    for i in range(81):
        cache[f,i]=kin.pose(np.radians(i),f)
        cache[f,i]['phal']=kin.rx(np.radians(i),pivot)
    for part in ['phal','cover','tip']:
        fingers[f+'_'+part]=[packed(cache[f,i][part]) for i in range(81)]

def frame(deg,official):
    travel=np.radians(deg)*pitch_radius
    distance=travel.mean()
    angle=np.arcsin((start+distance)/radius)-np.arcsin(start/radius)
    a=beam(rod,small,rod+advance*distance,travel[0])
    b=beam(bridge,ring,moved(a,bridge),travel[1])
    group=dict(servo=kin.rx(angle,servo[1:]),bar=kin.tr(advance*distance),first=a,second=b)
    shift=moved(group['servo'],pin)-pin-advance*distance
    assert abs(shift@advance)<1e-6
    offset=np.linalg.norm(shift)
    for f,i,d in zip(kin.FING,deg,travel):
        group[f+'_rack']=kin.tr(advance*d)
        if official:
            for part,m in cache[f,i].items():
                group[f+'_'+part]=m
    if official:
        out={name:m for key,m in group.items() for name in groups[key]}
        for name,matrix in poses[official].items():
            difference=np.max(abs(np.array(matrix)-out.get(name,np.eye(4))))
            assert difference<.00005,(name,official,difference)
        known=proof['drive']['horn_pin_center_travel_relative_to_open_fork_mm'][official]
        assert abs(offset-known)<.000002
        print(official,'all 56 matrices verified, pin offset',round(offset,6),flush=True)
    result={k:packed(group[k]) for k in ('servo','bar','first','second')}
    result['slide']=round(float(offset),7)
    return result

paths=[]
for stopped in [None,*kin.FING]:
    key='closed' if not stopped else stopped+'_stopped'
    paths.append([frame([0 if f==stopped else i for f in kin.FING],
                        key if i==80 else 'open' if not i else 'half' if i==40 and not stopped else None)
                  for i in range(81)])
    if stopped is None:
        rack=[packed(kin.tr(advance*pitch_radius*np.radians(i))) for i in range(81)]

# Section in the longitudinal plane of the second pin, exported as actual
# closed outlines including holes. Browser SVG clipping shows the contact.
guide=shaft('guide_pin_0')
def outlines(name):
    return [np.round((edge-guide[1:])*[1,-1],5).tolist()
            for outer,holes in section(ws,name,guide[0]) for edge in [outer,*holes]]
profile=dict(palm=outlines('palm'),pin=outlines('guide_pin_0'),
             overlap=proof['maintenance']['pin_and_palm_only_overlap_mm3'][:4])
result=dict(groups=groups,paths=paths,rack=rack,fingers=fingers,pin=pin.tolist(),
            profile=profile,source=hashes['poses.json'],angles=list(kin.FING))
(ASSETS/'hb-astra-live.json').write_text(json.dumps(result,separators=(',',':'))+'\n')

# Remove the near half of the fork and pin head in the magnified slot view.
def cut(name,x):
    box=BRepPrimAPI_MakeBox(gp_Pnt(-100,-200,-100),gp_Pnt(x,0,100)).Shape()
    return (name,BRepAlgoAPI_Common(step(name).wrapped,box).Shape())
cuts=dict(slot_fork=cut('fork',28.4),slot_pin=cut('pin_horn',28.41))
export(ws,ws/'fixed',ASSETS/'img/cases/hb-astra-live.glb',poses,
       {Path(k).name:v for k,v in hashes.items()},colors,cuts,CREDIT.replace('Opus','GPT-6.3 Astra'))
