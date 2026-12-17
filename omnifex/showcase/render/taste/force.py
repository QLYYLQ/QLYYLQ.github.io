"""Draw two new load views from the nodal field, independent of any case layout.
No screenshot or prior rendered image is used as input.
"""
from pathlib import Path
import json,sys,struct
import numpy as np
here=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(here))
from hb_stress import project
assets=here.parent/'assets'
src=(assets/'img/cases/hb-stress.glb').read_bytes()
n=struct.unpack_from('<I',src,12)[0]
doc=json.loads(src[20:20+n])
def read(i,kind):
    ac=doc['accessors'][i]
    bv=doc['bufferViews'][ac['bufferView']]
    offset=28+n+bv['byteOffset']
    return np.frombuffer(src[offset:offset+bv['byteLength']],dtype=kind).reshape((ac['count'],-1))
points=read(0,'<f4')
faces=read(2,'<u2').reshape((-1,3))
stress,mask=read(3,'<f4').T
assert points.shape==(11580,3) and len(faces)==23168
for name,camera,centre,scale in [
        ('link',(.96,.61,.36),(18.8,-100.5,1.45),18.5),
        ('bore',(1,.23,.08),(23.27,-100.5,3.5),111)]:
    image,_=project(points,faces,stress,mask,(500,364),camera,centre,scale,(250,182))
    image.save(assets/f'img/taste/load-{name}.webp',quality=95,method=6)
