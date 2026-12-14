"""Render only project-provided geometry and installed library models.

python -B render/mid_board.py PROJECT NEON_WORK SONNET_WORK
KiCad CLI 10, Pillow. Uses project copies to keep even generated caches isolated.
"""
from pathlib import Path
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from PIL import Image

SITE = Path(__file__).resolve().parents[1]
OUT = SITE/'assets/img/cases'
MAC = Path('/Applications/KiCad/KiCad.app/Contents')
CLI = os.environ.get('KICAD_CLI') or shutil.which('kicad-cli') or str(MAC/'MacOS/kicad-cli')
ROOT, NEON, SONNET = map(lambda x: Path(x).resolve(), sys.argv[1:])
PKG = ROOT/'data/diversity_hard_20261207/tasks/epaper_logger_213_18650'
results = json.loads((SITE/'assets/case-mid.json').read_text())['submissions']
env = dict(os.environ)
if (MAC/'SharedSupport/3dmodels').is_dir():
    env.setdefault('KICAD9_3DMODEL_DIR',str(MAC/'SharedSupport/3dmodels'))

for key, source in [('v1',PKG/'public'),('reference',PKG/'grader_only/reference'),('sonnet',SONNET),('neon',NEON)]:
    with tempfile.TemporaryDirectory() as tmp:
        sub = Path(tmp)/'templog_mainboard'
        shutil.copytree(source/'PCB/templog_mainboard', sub)
        board = sub/'templog_mainboard.kicad_pcb'
        if key != 'v1':
            assert hashlib.sha256(board.read_bytes()).hexdigest() == results[key]['inputs_sha256'][board.name]
        length = 45 if key=='v1' else results[key]['checks']['M07']['detail']['board_len_mm']
        pic = Path(tmp)/'render.png'
        subprocess.run([CLI,'pcb','render','--width','1440','--height','810','--quality','high',
                        '--side','top','--background','transparent','--zoom',str(round(1.65*length/74.5,5)),
                        '--rotate','-20,0,0','-o',str(pic),str(board)],check=True,env=env,
                        stdout=subprocess.DEVNULL)
        img = Image.open(pic).convert('RGBA')
        l,t,r,b = img.getbbox()
        assert min(l,t,img.width-r,img.height-b)>0
        print(key, length, l,t,r,b, flush=True)
        img.save(OUT/('mid-board-'+key+'.webp'), quality=94, method=6)
