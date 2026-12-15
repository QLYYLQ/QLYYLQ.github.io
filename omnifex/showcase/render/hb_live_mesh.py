"""Export the articulated Opus submission as compact independent STEP solids.

Usage: "$PROJECT/.venv/bin/python" -B render/hb_live_mesh.py "$PROJECT"
Original local STEP coordinates are in mm. A glTF reader shows the open pose
in metres, Z up is converted to Y up on the root. Our renderer uses mm and
the original axes, applying its own pose exactly once from hb-live-poses.json.
"""
from pathlib import Path
import hashlib
import json
import struct
import sys
import numpy as np
from OCP.BRepLib import BRepLib_ToolTriangulatedShape
from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED
import studio as s

ROOT = Path(sys.argv[1]).resolve()/'data/hard_tasks_20261204/relay_hackberry/layer2b'
SRC = ROOT/'grader_only/samples/opus_layer2b_new'
OUT = Path(__file__).resolve().parents[1]/'assets/img/cases/hb-live.glb'
POSES = json.loads((SRC/'poses.json').read_text())
GRIP = json.loads((OUT.parents[2]/'hb-grip.json').read_text())
CREDIT = ('HACKberry left hand by exiii Inc., maintained by Mission ARM Japan. '
          'https://github.com/mission-arm/HACKberry/tree/de1e6d2e | CC BY-NC-SA 4.0 '
          'https://creativecommons.org/licenses/by-nc-sa/4.0/ | Omnifex: split assembly, '
          'small fasteners omitted, simplified plugs, revised Opus mechanism, coloured moving meshes.')
COLORS = dict(little='e88139',ring='259d78',middle='407cc9',palm='e7e4d8',body='dddcd2',
              back_cover='f0ebdc',lever_l1='ef4317',pin_guide='ffab27',pin_rod='ffc255',
              rocker_l2='32536b',servo_horn='445c6b',guide_link='7f9ca6',push_rod='708f9e')


def shape(f):
    body = s.load_step(f)
    detailed = f.stem not in ['body','back_cover','palm']
    s.BRepMesh_IncrementalMesh(body, .055 if detailed else .17, False, .25 if detailed else .45, True)
    faces = s.TopExp_Explorer(body, TopAbs_FACE)
    pts, normals, indices = [], [], []
    while faces.More():
        face = s.TopoDS.Face(faces.Current())
        faces.Next()
        location = s.TopLoc_Location()
        tri = s.BRep_Tool.Triangulation_s(face,location)
        if tri is None:
            continue
        BRepLib_ToolTriangulatedShape.ComputeNormals_s(face,tri)
        rev = face.Orientation() == TopAbs_REVERSED
        transform = location.Transformation()
        base = len(pts)-1
        for i in range(1,tri.NbNodes()+1):
            pts.append(tri.Node(i).Transformed(transform).Coord())
            normal = tri.Normal(i).Transformed(transform)
            normals.append((normal.Reversed() if rev else normal).Coord())
        for i in range(1,tri.NbTriangles()+1):
            a,b,c = tri.Triangle(i).Get()
            indices.extend((a+base,c+base,b+base) if rev else (a+base,b+base,c+base))
    p = np.asarray(pts)
    n = np.asarray(normals)
    assert np.isfinite(p).all() and np.isfinite(n).all() and max(indices)<len(p)
    return p,n,np.asarray(indices)


def export():
    raw = bytearray()
    docs = dict(asset=dict(version='2.0',generator='Omnifex · hb_live_mesh.py',copyright=CREDIT),
                extensionsUsed=['KHR_mesh_quantization'],extensionsRequired=['KHR_mesh_quantization'],
                scenes=[dict(nodes=[0])],scene=0,materials=[],meshes=[],accessors=[],bufferViews=[],
                nodes=[dict(name='HACKberry',children=[],rotation=[-2**-.5,0,0,2**-.5],scale=[.001]*3)])
    def entry(key,data):
        docs[key].append(data)
        return len(docs[key])-1
    def buffer(arr,kind,ct,stride,**extra):
        size = len(arr)
        args = dict(buffer=0,byteOffset=len(raw),byteLength=arr.nbytes,target=34962 if stride else 34963)
        if stride:
            args['byteStride'] = stride
        raw.extend(arr.tobytes())
        raw.extend(bytes(-len(raw)%4))
        return entry('accessors',dict(bufferView=entry('bufferViews',args),componentType=ct,
                                     count=size,type=kind,**extra))
    files = sorted((SRC/'hand').glob('*.step')) + sorted((ROOT/'public/fixed').glob('*.step'))
    for f in files:
        name = f.stem
        digest = hashlib.sha256(f.read_bytes()).hexdigest()
        if f.parent.name=='hand':
            assert digest == GRIP['sha256']['hand'][f.name]
        p,n,idx = shape(f)
        center = (p.max(0)+p.min(0))/2
        scale = float((p.max(0)-p.min(0)).max()/2)
        pos = np.zeros((len(p),4),dtype='<i2')
        pos[:,:3] = np.rint((p-center)/scale*32767)
        norm = np.zeros((len(p),4),dtype='i1')
        norm[:,:3] = np.rint(n*127)
        err = np.max(abs(pos[:,:3]/32767.*scale+center-p))
        assert err < .002
        pa = buffer(pos,'VEC3',5122,8,normalized=True,min=pos.min(0)[:3].tolist(),max=pos.max(0)[:3].tolist())
        na = buffer(norm,'VEC3',5120,4,normalized=True)
        ia = buffer(idx.astype('<u2' if len(p)<=65535 else '<u4'),'SCALAR',5123 if len(p)<=65535 else 5125,0)
        finger = name.split('_')[0]
        metal = name in POSES['steel']
        color = COLORS.get(name, COLORS.get(finger,'607c8c' if metal else 'a7bcc1'))
        mat = dict(baseColorFactor=[(x/255)**2.2 for x in bytes.fromhex(color)]+[1],
                   metallicFactor=.44 if metal else .04,roughnessFactor=.46 if metal else .64)
        mi = entry('materials',dict(name=name,pbrMetallicRoughness=mat))
        mesh = entry('meshes',dict(name=name,primitives=[dict(attributes=dict(POSITION=pa,NORMAL=na),
                                                             indices=ia,material=mi)]))
        loc = np.eye(4)
        loc[:3,:3] *= scale
        loc[:3,3] = center
        matrix = np.asarray(POSES['open'].get(name,np.eye(4)))@loc
        meta = dict(center=center.tolist(),scale=scale,color=color,steel=metal,source_sha256=digest)
        ni = entry('nodes',dict(name=name,mesh=mesh,matrix=matrix.T.flatten().tolist(),extras=meta))
        docs['nodes'][0]['children'].append(ni)
        print(name,len(p),len(idx)//3,p.min(0).round(1),p.max(0).round(1),flush=True)
    docs['buffers'] = [dict(byteLength=len(raw))]
    hdr = json.dumps(docs,separators=(',',':')).encode()
    hdr += b' '*(-len(hdr)%4)
    total = 28+len(raw)+len(hdr)
    OUT.write_bytes(struct.pack('<4sIII4s',b'glTF',2,total,len(hdr),b'JSON')+hdr+
                    struct.pack('<I4s',len(raw),b'BIN\0')+raw)
    print(len(files),'parts',total,'bytes')


if __name__ == '__main__':
    export()
