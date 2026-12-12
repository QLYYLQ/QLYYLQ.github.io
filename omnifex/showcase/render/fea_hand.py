# -*- coding: utf-8 -*-
"""Case 1 figure C: real linear-elastic FEA of the Opus delivery's lever_l1 (resin).

gmsh C3D10 tets -> CalculiX 2.23 -> node stresses from the .frd -> von Mises contour
painted on the same STEP. Load case is a demonstration (50 N pin pull on the mid
hole, pivot bore fixed), NOT the task's judging criterion.
"""
import os, re, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import gmsh
import studio
import panel as P
from PIL import Image, ImageDraw
import build123d as bd

ROOT = Path('/Users/qly/QLY/code/pcb_cad_gym_research')
STEP = ROOT / 'data/hard_tasks_20261204/relay_hackberry/layer2b/grader_only/samples/opus_layer2b_new/hand/lever_l1.step'
WORK = Path(__file__).resolve().parent / '_fea_hand'
WORK.mkdir(exist_ok=True)
CCX = os.path.expanduser('~/miniconda3/envs/omnifex-ccx/bin/ccx')

E_MOD, NU = 3160.0, 0.38          # resin 9400E, the judge's own constants (strength.py: cases(..., E=3160., nu=.38))
PIVOT = (13.9, -100.5, 8.0, 1.80)  # axis point + radius of the big bore
PULL = (20.0, -100.5, 3.5, 1.05)   # mid hole that the pin pushes
LOAD_N = 50.0

# ---------------------------------------------------------------- mesh
t0 = time.time()
gmsh.initialize()
gmsh.option.setNumber('General.Terminal', 0)
gmsh.model.occ.importShapes(str(STEP))
gmsh.model.occ.synchronize()
gmsh.model.addPhysicalGroup(3, [t for _, t in gmsh.model.getEntities(3)], name='SOLID')
gmsh.option.setNumber('Mesh.CharacteristicLengthMax', 0.42)
gmsh.option.setNumber('Mesh.CharacteristicLengthMin', 0.18)
gmsh.option.setNumber('Mesh.MeshSizeFromCurvature', 20)
gmsh.option.setNumber('Mesh.SecondOrderLinear', 1)
gmsh.option.setNumber('Mesh.HighOrderOptimize', 2)
gmsh.option.setNumber('Mesh.ElementOrder', 1)
gmsh.option.setNumber('Mesh.Algorithm3D', 1)
gmsh.model.mesh.generate(3)
# linear C3D4: gmsh's curved C3D10 slivers give negative jacobians on this part
# (checked: all corner volumes positive), so the demonstration contour runs on C3D4
gmsh.write(str(WORK / 'mesh.inp'))
tg, xyz, _ = gmsh.model.mesh.getNodes()
etypes, etags, enodes = gmsh.model.mesh.getElements(3)
gmsh.finalize()
tags = np.array(tg, int)
X = np.array(xyz).reshape(-1, 3)
pidx = np.array([[p.X, p.Y, p.Z] for p in (bd.Vector(0, 0, 0),)])  # placeholder
print('mesh: %d nodes  %.1fs' % (len(tags), time.time() - t0), flush=True)


def wall(index, radius, pad=0.22):
    """radial band around a bore whose axis is along X"""
    cx, cy, cz, _ = index
    ax = PIVOT if index is PIVOT else PULL
    rad = X - np.array([0.0, ax[1], ax[2]])
    rad[:, 0] = 0.0
    d = np.linalg.norm(rad, axis=1)
    on = (d > radius - 0.06) & (d < radius + pad)
    on &= X[:, 0] > 13.9 - 0.1
    return np.where(on)[0], rad[on] / d[on, None]


kfix, _ = wall(PIVOT, PIVOT[3])
kload, dirs = wall(PULL, PULL[3])
# cosine weighting across the bore: the pin pushes on the +Y half
w = np.clip(dirs[:, 1], 0, None)
w /= w.sum()
print('fixed %d nodes, loaded %d nodes (sum w %.3f)' % (len(kfix), len(kload), w.sum()), flush=True)

# ---------------------------------------------------------------- ccx deck
nid = {t: i + 1 for i, t in enumerate(tags)}
with open(WORK / 'job.inp', 'w') as f:
    f.write('*NODE, NSET=ALL\n')
    for t, p in zip(tags, X):
        f.write('%d, %.6f, %.6f, %.6f\n' % (nid[t], p[0], p[1], p[2]))
    f.write('*ELEMENT, TYPE=C3D4, ELSET=EALL\n')
    for et, eb in zip(etypes, enodes):
        assert et == 4, 'element type %s' % et
        eb = np.array([nid[t] for t in eb], int).reshape(-1, 4)
        for k, row in enumerate(eb, 1):
            f.write('%d, ' % k + ', '.join('%d' % x for x in row) + '\n')
    f.write('*SOLID SECTION, ELSET=EALL, MATERIAL=RESIN\n')
    f.write('*MATERIAL, NAME=RESIN\n*ELASTIC\n%.1f, %.2f\n' % (E_MOD, NU))
    f.write('*STEP\n*STATIC\n')
    f.write('*BOUNDARY\n')
    for k in kfix:
        f.write('%d, 1, 3, 0.0\n' % nid[tags[k]])
    f.write('*CLOAD\n')
    for k, wi in zip(kload, w):
        f.write('%d, 2, %.8f\n' % (nid[tags[k]], LOAD_N * wi))
    f.write('*NODE FILE\nU, RF\n*EL FILE\nS\n*END STEP\n')

t0 = time.time()
r = subprocess.run([CCX, '-i', 'job'], cwd=str(WORK), capture_output=True, text=True)
print('ccx rc=%d  %.1fs' % (r.returncode, time.time() - t0), flush=True)
if r.returncode:
    print(r.stdout[-3000:], r.stderr[-2000:])

# ---------------------------------------------------------------- read .frd
frd = (WORK / 'job.frd').read_text().splitlines()
U, S = {}, {}
i, mode = 0, None
while i < len(frd):
    ln = frd[i]
    if ln.startswith(' -4'):
        name = ln[5:17].strip()
        if name in ('DISP', 'STRESS'):
            j = i + 1
            while j < len(frd) and not frd[j].startswith(' -3'):
                if frd[j].startswith(' -1'):
                    body = frd[j][5:]
                    m = re.match(r'\s*(\d+)', body)
                    n = int(m.group(1))
                    vals = [float(x) for x in re.findall(r'[-+]?\d\.\d+E[-+]\d+', body)]
                    (U if name == 'DISP' else S)[n] = vals
                j += 1
            i = j
    i += 1
print('frd: %d disp, %d stress nodes' % (len(U), len(S)), flush=True)

node_ts = [nid[t] for t in tags]
umag = np.array([np.linalg.norm(U.get(t, [0, 0, 0])[:3]) for t in node_ts])
sv = np.array([S.get(t, [0] * 6)[:6] for t in node_ts])


def mises(s):
    sxx, syy, szz, sxy, syz, szx = s.T
    return np.sqrt(0.5 * ((sxx - syy) ** 2 + (syy - szz) ** 2 + (szz - sxx) ** 2)
                   + 3 * (sxy ** 2 + syz ** 2 + szx ** 2))


vm = mises(sv)
km = int(np.argmax(vm))
print('peak von Mises %.1f MPa at %s ; max |u| %.4f mm' % (vm[km], np.round(X[km], 2), umag.max()))
np.save(WORK / 'vm.npy', vm)
np.save(WORK / 'X.npy', X)
