"""Matched STEP renders for the PiFinder case. Run from the research checkout:
.venv/bin/python -I -B path/to/pifinder_models.py . path/to/neon/work
No GUI, screenshots, lettering or baked-in layout. Original files stay read only.
"""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio

OUT = Path(__file__).resolve().parents[1]/'assets/img/cases'
PARTS = ('main_housing', 'optical_baffle', 'thermal_dovetail')
COLORS = [(190,202,211), (65,79,92), (211,155,91)]
BG = (247,245,239)
VIEW = (.60,-.78,.44)

def model(folder):
    pieces=[]
    for name in PARTS:
        step=studio.load_step(folder/f'{name}.step')
        vol=studio.volume_mm3(step)
        print(folder.name, name, round(vol/1000, 2), 'cm3',flush=True)
        pieces.append((studio.tessellate(step,.095,.21),studio.sharp_edges(step,20.,.10)))
    return pieces

def pose(parts,gap):
    shapes,edges=[],[]
    for (m,e),height in zip(parts,(0,gap,-gap)):
        shift=np.array([0,0,height])
        shapes.append(m+shift)
        edges.extend(line+shift for line in e)
    return shapes,edges

def main(root,neon):
    package=root/'data/new_tasks_20261210/joint_pifinder_optics_baffle'
    models=[model(path/'cad') for path in [package/'reference',neon]]
    for key,view,gap in [('assembly',VIEW,0),('exploded',(.55,-.77,.33),23),('base',(.55,-.77,-.64),0)]:
        scenes=[pose(m,gap) for m in models]
        xa,ya,_=studio.camera(view)
        bounds=studio.project_bounds(scenes[0][0]+scenes[1][0],scenes[0][1]+scenes[1][1],xa,ya)
        for label,(m,e) in zip(['reference','neon'],scenes):
            im=studio.render(m,e,view,1100,990,bounds,color=COLORS,ss=2,margin=.045,
                             bg_top=BG,bg_bot=BG,ao_strength=.76,spec_k=.23)
            target=OUT/f'pifinder-{label}-{key}.webp'
            im.save(target, quality=93,method=6)
            print(target.name,target.stat().st_size,flush=True)

if __name__=='__main__':
    main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
