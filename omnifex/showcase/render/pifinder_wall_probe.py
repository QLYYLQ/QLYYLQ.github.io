# -*- coding: utf-8 -*-
"""Re-run the task's own wall-thickness sampler on the Neon delivery and print the thin points.
Used by c3_pifinder_wall.py as the source of the 14 red dots."""
import sys
import numpy as np
from OCP.STEPControl import STEPControl_Reader

sys.path.insert(0, '/Users/qly/QLY/code/pcb_cad_gym_research/data/new_tasks_20261210/'
                   'joint_pifinder_optics_baffle/checks')
import geomlib as G

STEP = ('/private/tmp/omnifex_claude_trials/sbx1210_neon_vis_joint_pifinder_optics_baffle/'
        'work/cad/optical_baffle.step')

r = STEPControl_Reader()
r.ReadFile(STEP)
r.TransferRoots()
vals = G.sample_wall_thickness(r.OneShape())
print('samples', len(vals))
thin = [v for v in vals if v[0] < 1.0]
for t in thin:
    print('  %.4f mm at (%.2f, %.2f, %.2f)' % t)
print('thin points:', len(thin), ' min %.4f mm  median %.3f mm'
      % (vals[0][0], float(np.median([v[0] for v in vals]))))
