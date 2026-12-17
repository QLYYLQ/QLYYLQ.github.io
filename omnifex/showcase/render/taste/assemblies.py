"""Render both accepted options in a single camera frame per product.
Run with the CAD environment and paths to the SSG-48 and Pocket Reform tasks.
"""
from pathlib import Path
from hashlib import sha256
import json
import sys
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import studio
from gripper import pose_sequence, palette_bg

grip, pocket = (Path(x).resolve() for x in sys.argv[1:3])
out = Path(__file__).resolve().parents[2]/'assets/img/taste'

evidence = json.loads((out.parents[1]/'taste-measurements.json').read_text())
for product, task in [('jaws',grip), ('pocket',pocket)]:
    for n, side in enumerate('AB', 1):
        folder = task/f'samples/alt{n}/cad'
        assert evidence[product][side]['step_sha256'] == {
            f.name:sha256(f.read_bytes()).hexdigest() for f in folder.glob('*.step')}
        report = task/f'checks/results_matrix/alt{n}.json'
        assert evidence[product][side]['report_sha256'] == sha256(report.read_bytes()).hexdigest()

def paired(product, frames, camera):
    x, y, _ = studio.camera(camera)
    bounds = studio.project_bounds([m for f in frames for m, _, _ in f], [], x, y)
    for tag, frame in zip('ab', frames):
        meshes, lines, colors = zip(*frame)
        image = studio.render(meshes, [l for group in lines for l in group], camera,
                              1120, 760, bounds, color=colors, **palette_bg, ss=2)
        image.save(out / f'{product}-{tag}.webp', quality=93, method=5)

def housing(n, opened=False):
    frame = []
    for part, color, dz in [('bottom_chassis',(112,135,147),0),
                            ('thermal_spreader',(230,118,52),17),
                            ('top_cover',(183,193,195),38)]:
        if opened and part == "top_cover":
            continue
        if opened:
            dz = 0
        shape = studio.load_step(pocket/f'samples/alt{n}/cad/{part}.step')
        move = np.array([0,0,dz])
        frame.append((studio.tessellate(shape)+move,
                      [e+move for e in studio.sharp_edges(shape)], color))
    return frame

paired('pocket', [housing(1),housing(2)], (0.92,-0.43,0.57))
paired('pocket-open', [housing(1,True),housing(2,True)], (.5,-.23,1.3))
jaws = []
open_jaws = []
for n in (1,2):
    d = json.loads((grip/f'checks/results_matrix/alt{n}.json').read_text())
    wall = d['checks'][2]['metrics']['wall']['palm_housing']['min']
    frames, gaps = pose_sequence(grip/f'samples/alt{n}/cad',wall)
    print('pose apertures', gaps)
    jaws.append(frames[3])
    open_jaws.append(frames[10])
paired('jaws', jaws, (.55,-1,.34))
paired('jaws-open', open_jaws, (.55,-1,.34))
