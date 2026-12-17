"""Export a small, public snapshot from Omnifex. Run with the project directory as argument."""
from collections import Counter
from datetime import datetime, timezone, timedelta
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets' / 'mix.json'
PROJECT = Path(sys.argv[1]).resolve()

def read(path):
    return json.loads((PROJECT / path).read_text(encoding="utf-8"))

# Existing taxonomy for the released set. New task families use the same five domains.
def category(key):
    family = key.split('_')[0]
    if family == 'joint':
        optics = ('ligra', 'pifinder', 'mid360', 'vorontap', 'oresat', 'mrf2', 'os1', 'pef1', 'beepy', 'pocketreform')
        return 'optics_thermal' if key.split('_')[1] in optics else 'board_enclosure'
    if family == 'fw':
        timing = ('shibaki', 'openemg', 'sfmotion', 'twonkie', 'echoguard8', 'moonlyte', 'openlinear')
        return 'driver_timing' if key.split('_')[1] in timing else 'elf_behavior'
    if family == 'cad':
        return 'part_design' if 'knobs' in key else 'mechanism_drive'
    if family == 'pcb':
        return 'circuit_schematic' if 'usbcpsu' in key or 'daq' in key else 'high_speed_rf'
    return {'mech': 'mechanism_drive', 'sheetmetal': 'sheetmetal_enclosure',
            'spice': 'power_analog', 'rf': 'rf', 'fem': 'fem_stiffness'}[family]

def main():
    # Membership and difficulty come from the same release. The earlier deck
    # only supplies subtypes for the original tasks. It is not a tier source.
    records = read('data/registry/RELEASED.json')['records']
    registry = {r['id'] for r in records}
    metadata = PROJECT / 'data/harbor_export_20261205/build/tasks_meta.json'
    exports = read(metadata)
    if not registry or len(records) != len(registry) or registry != exports.keys():
        raise ValueError("Duplicate task IDs or mismatched registry and Harbor export")
    titles = dict(line.split(' ', 1) for line in (ROOT/'render/task_titles.txt').read_text().splitlines())
    if missing := registry - titles.keys():
        raise ValueError(f"Missing public titles for {sorted(missing)}")
    base = {r['id']: r['l2'] for r in read('data/deck_v6/research/taxonomy.json')['per_task']}
    rows = []
    for key, meta in sorted(exports.items()):
        tier = meta['tier']
        if tier not in ('hard', 'mid', 'easy'):
            raise ValueError(f"Unconfirmed difficulty for {key}: {tier}")
        kind = base[key] if key in base else category(key)
        rows.append(dict(id=key, title=titles[key], type=kind, verdict=tier))

    # The earlier paired trials are an independent dated observation.
    date = datetime.fromtimestamp(metadata.stat().st_mtime, timezone(timedelta(hours=8)))
    data = dict(as_of=date.strftime('%Y-%m-%d %H:%M CST'), rows=rows)
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(data['as_of'], len(rows), Counter(x['verdict'] for x in rows))

if __name__ == '__main__':
    main()
