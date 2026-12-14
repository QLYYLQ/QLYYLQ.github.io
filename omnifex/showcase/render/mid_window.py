"""Reproduce the one-line window experiment in a disposable copy.
Use python -B render/mid_window.py PROJECT SONNET_WORK NEW_OUTPUT_DIRECTORY.
Use the same OpenSCAD / KiCad / CAD Python environment as the archived grade.
"""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

SITE = Path(__file__).resolve().parents[1]
ARCHIVE = json.loads((SITE/'assets/case-mid.json').read_text())
OLD = 'winX0 = notchX - viewFpcMargin - viewL;'
NEW = 'winX0 = glassX0 + 2.30;'


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def abbreviate(records):
    return {Path(k).name: v for k,v in records.items()}


def summarize(directory, original):
    report = json.loads((directory/'recheck.json').read_text())
    assert report['checker_version'] == ARCHIVE['checker_version']
    assert abbreviate(report['checker_files']) == ARCHIVE['checker_files_sha256']
    before = ARCHIVE['submissions']['sonnet']['inputs_sha256']
    assert {Path(k).name: digest(original/k) for k in report['inputs_sha256']} == before
    after = abbreviate(report['inputs_sha256'])
    assert [k for k,v in after.items() if before[k] != v] == ['case_front.scad']
    assert digest(directory/'test/CAD/case_front.scad') == after['case_front.scad']
    assert (original/'CAD/case_front.scad').read_text().replace(OLD, NEW) == (directory/'test/CAD/case_front.scad').read_text()
    checks = {c['id'].split('_')[0]:c for c in report['checks']}
    assert checks['M09']['detail']['active_area_clip_mm3'] == 0
    assert checks['M09']['detail']['glass_origin_xy'] == ARCHIVE['submissions']['sonnet']['checks']['M09']['detail']['glass_origin_xy']
    assert report['must_pass']['passed'] == 16
    data = dict(task_id=ARCHIVE['task_id'], diagnostic_only=True, original='case-mid.json#submissions.sonnet',
                change=dict(file='CAD/case_front.scad', before=OLD, after=NEW, shift_left_mm=1.90),
                checker_version=report['checker_version'],checker_sha256=report['checker_sha256'],
                report_sha256=digest(directory/'recheck.json'), inputs_sha256=after,
                must_pass=report['must_pass'], M09=checks['M09']['detail'],
                TS01=dict(credit=checks['TS01']['credit'],**checks['TS01']['detail']),
                taste={k:report['taste'][k] for k in ('taste_pct','basic_eng_pct','special_pct','hygiene_multiplier')})
    (SITE/'assets/mid-window.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')


if __name__=='__main__':
    project, original, out = [Path(a).resolve() for a in sys.argv[1:]]
    out.mkdir(exist_ok=False)
    src = project/'data/diversity_hard_20261207/tasks/epaper_logger_213_18650/checks'
    shutil.copytree(src, out/'checks')
    shutil.copytree(original,out/'test')
    front = out/'test/CAD/case_front.scad'
    assert front.read_text().count(OLD)==1
    front.write_text(front.read_text().replace(OLD,NEW))
    env = dict(os.environ,OMNIFEX_PROJECT_ROOT=str(project),OMNIFEX_VENV_PYTHON=str(project/'.venv/bin/python'))
    subprocess.run([sys.executable,'-B',str(out/'checks/check.py'),str(out/'test'),
                    '--out',str(out/'recheck.json'),'--keep',str(out/'new')],env=env,check=True)
    summarize(out,original)
