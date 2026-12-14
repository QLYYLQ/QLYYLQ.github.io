"""Check the original SVG drawings, HTML graphs and the 50× pedal replay.

Run python3 render/watch_pedal_check.py to recalculate the illustrated values
from the two published case JSONs. Optional arguments:
  --reports WATCH_NEON WATCH_REFERENCE PEDAL_NEON PEDAL_SONNET
      Compare the four original report JSON files and SHA-256 digests.
  --pedal-checks DIRECTORY
      Compare knob positions with phase 4 in judge.py and spec.py.
This script only reads files. The SVG files are the editable drawing sources.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
from xml.etree import ElementTree

SITE = Path(__file__).resolve().parents[1]
ASSETS = SITE / 'assets'


def read(path):
    return path.read_text(encoding='utf-8')


def drawing(name):
    text = read(ASSETS / 'img' / 'cases' / f'{name}-thumb.svg')
    root = ElementTree.fromstring(text)
    ids = {node.get('id') for node in root.iter() if node.get('id')}
    for node in root.iter():
        assert node.tag.rsplit('}', 1)[-1] not in {'image', 'foreignObject', 'script'}
        for attr, value in node.attrib.items():
            if attr.rsplit('}', 1)[-1] == 'href':
                assert value.startswith('#') and value[1:] in ids, value
    assert all(ref.startswith('#') and ref[1:] in ids for ref in re.findall(r'url\((.+?)\)', text))
    return text


def verify_report(path, shipped, fields):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == shipped['report_sha256'], path
    raw = json.loads(read(path))
    checks = {row['id'].split('_')[0]: row for row in raw['checks']}
    for key, names in fields.items():
        case = shipped['checks'][key]
        assert checks[key]['passed'] == case['passed']
        for name in names:
            assert checks[key]['metrics'][name] == case.get('metrics', case)[name], (path, name)


def watch(data):
    svg = drawing('watch')
    html = read(SITE / 'case-watch.html')
    cases = [data[key]['checks'] for key in ('Neon', 'reference')]
    limits = data['limits']
    # Only the six-digit step field of the firmware's detail view is depicted.
    digits = re.findall(r'href="#(zero|six)"', svg)
    assert ''.join('0' if x == 'zero' else '6' for x in digits) == f"{cases[0]['C3']['metrics']['step_count_delta']:06d}"
    power = [case['C4']['metrics']['avg_battery_ua'] for case in cases]
    assert all(f'{value:.2f} µA' in svg for value in power)
    assert f'M0 108H{234 * power[1] / power[0]:.2f}"' in svg
    # Both scales start at zero. The plot maxima are 25 ms and 2.5 s.
    wake = [case['C3']['metrics']['drain_ms'] for case in cases]
    active = [case['C4']['metrics']['duty_pct'] / 100 * limits['window_s'] for case in cases]
    plot = [float(x) for x in re.findall(r'--(?:limit|value):([\d.]+)%', html)]
    expected = [100 * v / 25 for v in [limits['C3_mean_wake_ms'], *wake]]
    expected += [100 * v / 2.5 for v in [limits['C4_active_pct'] / 100 * limits['window_s'], *active]]
    assert len(plot) == len(expected) and all(math.isclose(a, b) for a, b in zip(plot, expected))
    for values, unit in [(wake, 'ms'), (active, 's')]:
        assert all(f'{value:.2f} {unit}' in html for value in values)
    print('Watch: C3 steps, wake time, C4 current, duty and limits OK')


def pedal(data, checks_dir):
    svg = drawing('pedal')
    css = read(ASSETS / 'case-pedal.css')
    js = read(ASSETS / 'case-pedal.js')
    knobs = data['C5_input']['POT_1_to_6']
    if checks_dir:
        judge = read(checks_dir / 'judge.py').split('# ---------------- Phase 4:')[1]
        neutral = re.search(r'C4_POT_NEUTRAL\s*=\s*([\d.]+)', read(checks_dir / 'spec.py'))[1]
        setup = re.search(r'emu.set_pots\((\[.*?\])\)', judge)[1]
        assert json.loads(setup.replace('neu', neutral)) == knobs + [data['C5_input']['EXPRESSION_IN']]
    angles = re.findall(r'href="#mark" transform="translate\([^)]+\) rotate\((-?\d+)\)', svg)
    assert [int(a) for a in angles] == [270 * k - 135 for k in knobs]
    neon = data['models']['Gemini 4 Neon']['checks']
    sonnet = data['models']['Claude Sonnet 5.5']['checks']
    c5 = neon['C5']
    assert c5['relay_toggles'] == 1 and sonnet['C5']['relay_toggles'] == 0
    t0 = c5['debounce_ms']
    t1 = t0 + c5['pre_hold_ms']
    t2 = t1 + c5['post_hold_ms']
    events = json.loads(re.search(r'const events = (.*?);', js)[1])
    assert [row[0] for row in events] == [0, t0, round(t1, 2), round(t2, 2)]
    assert 'now - start) / 50' in js and 'ms * 100 / 60' in js
    limits = data['limits']
    for selector, prop, fraction in [
            ('dry', 'width', t0 / 60), ('mute', 'width', (t2 - t0) / 60),
            ('relay-pin', 'left', t1 / 60),
            ('switch-peak', 'width', c5['click_mv'] / limits['C5_CLICK_MAX_MV']),
            ('dial-peak', 'width', neon['C4']['zip_mv'] / limits['C4_ZIP_ZERO_MV'])]:
        value = re.search(r'\.' + selector + r'\s*\{[^}]*?\b' + prop + r':\s*([\d.]+)%', css)[1]
        assert math.isclose(float(value), fraction * 100, abs_tol=0.00005), selector
    print('Pedal: C5 inputs, relay, mute, replay and C4/C5 voltage scales OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reports', type=Path, nargs=4)
    parser.add_argument('--pedal-checks', type=Path)
    args = parser.parse_args()
    w = json.loads(read(ASSETS / 'case-watch.json'))
    p = json.loads(read(ASSETS / 'case-pedal.json'))
    if args.reports:
        for path, key in zip(args.reports[:2], ('Neon', 'reference')):
            verify_report(path, w[key], {'C3': ['drain_ms', 'step_count_delta'], 'C4': ['avg_battery_ua', 'duty_pct']})
        verify_report(args.reports[2], p['models']['Gemini 4 Neon'], {
            'C4': ['zip_mv'], 'C5': ['relay_toggles', 'debounce_ms', 'pre_hold_ms', 'post_hold_ms', 'click_mv']})
        verify_report(args.reports[3], p['models']['Claude Sonnet 5.5'], {'C5': ['relay_toggles']})
        print('All four SHA-256 digests and plotted readings match the original reports')
    watch(w)
    pedal(p, args.pedal_checks)
