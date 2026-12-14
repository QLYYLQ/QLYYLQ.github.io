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
    registry = {r['id'] for r in read('data/registry/RELEASED.json')['records']}
    exports = read('data/harbor_export_20261205/build/tasks_meta.json')
    base = {r['id']: r for r in read('data/deck_v6/research/taxonomy.json')['per_task']}
    assert registry == set(exports) == set(base)
    assert all(exports[k]['tier'] == row['tier'] for k, row in base.items())
    source = Path('data/new_tasks_20261210')
    v3 = {p.parent.name for p in (PROJECT / source).glob('*/status.json')}
    waves = {}
    for p in sorted((PROJECT / source / 'blueprints').glob('wave*_track_*.json')):
        items = read(p)
        if isinstance(items, dict):
            items = items.get('tasks') or items['blueprints']
        for row in items:
            assert row['task_id'] not in waves
            waves[row['task_id']] = p.stem
    assert v3 == set(waves) and v3.isdisjoint(registry)
    cache_path = 'docs/neon_verdict_cache.json'
    cache = read(cache_path)
    date = datetime.fromtimestamp((PROJECT / cache_path).stat().st_mtime, timezone(timedelta(hours=8)))
    previous = set(read('data/deck_20261211/research/status.json')['neon_hard']['ids'])
    hard = previous | {k for k, r in cache.items() if r['state'] == 'NEON_HARD'}
    assert all(cache.get(k, {}).get('state') != 'NEON_PASS' for k in hard)
    second, records = {}, {}
    for batch in ('20261209', '20261213'):
        folder = PROJECT / f'data/continuation_{batch}/tiering_kit'
        for row in read(folder / 'tiers.json')['tasks']:
            key = row['id']
            assert key not in second
            second[key] = row['tier']
            records[key] = read(folder / 'results' / f'{key}.json')
        # Confirmed per-task decisions may precede a refresh of tiers.json.
        if batch == '20261213':
            for trial in read(folder / 'tasks.json')['tasks']:
                key = trial['id']
                result = folder / 'results' / f'{key}.json'
                if not result.exists() or key in second:
                    continue
                r = read(result)
                grade = r.get('proposed_tier')
                if not (r['audit'] == 'clean' and r['submitted'] and cache[key]['state'] == 'NEON_PASS'):
                    continue
                if (grade == 'mid' and r['verdict'] == 'FAIL' and r['forensic']['genuine'] is True or
                        grade == 'easy' and r['verdict'] == 'PASS'):
                    second[key] = grade
                    records[key] = r
        confirmed = [(folder / 'results' / f'{key}.json') for key, tier in second.items() if tier]
        latest = max(p.stat().st_mtime for p in confirmed if p.exists())
        date = max(date, datetime.fromtimestamp(latest, date.tzinfo))
    # The drivetrain was rechecked after its Sonnet trial. A confirmed Neon
    # failure takes precedence. An inconclusive trial never creates a tier.
    titles = dict(line.split(' ', 1) for line in (ROOT/'render/task_titles.txt').read_text().splitlines())
    assert set(titles) == registry | v3 | set(second) | hard
    rows = []
    for key, title in sorted(titles.items()):
        tier = 'hard' if key in hard else second.get(key)
        if not tier:
            tier = exports.get(key, {}).get('tier')
        if tier not in ('hard', 'mid', 'easy'):
            tier = 'pending'
        kind = base[key]['l2'] if key in base else category(key)
        rows.append(dict(id=key, title=title, type=kind, verdict=tier))
    data = dict(as_of=date.strftime('%Y-%m-%d %H:%M CST'), rows=rows)
    publication = ROOT / 'assets' / 'rollouts.json'
    rollouts = json.loads(publication.read_text())
    categories = json.loads((ROOT/'assets/content.json').read_text())['taxonomy']['domains']
    domains = {s['key']: d['name'] for d in categories for s in d['subs']}
    sample = []
    for row in rows:
        key = row['id']
        if not second.get(key) or key in hard:
            continue
        r = records[key]
        passed, total = map(int, r['must_pass'].split('/'))
        assert (passed == total) == (row['verdict'] == 'easy')
        sample.append(dict(id=key, domain=domains[row['type']], tier=row['verdict'], passed=passed,
                           total=total, minutes=r['elapsed_min'], calls=r['tool_calls']))
    rollouts.update(as_of=data['as_of'], sample=sample,
                    excluded=dict(hard=sorted(hard.intersection(second)),
                                  pending=sorted(key for key, tier in second.items() if not tier)))
    print('Paired results:', len(sample), Counter(r['tier'] for r in sample))
    publication.write_text(json.dumps(rollouts, ensure_ascii=False, indent=2)+'\n')
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(data['as_of'], len(rows), Counter(x['verdict'] for x in rows))

if __name__ == '__main__':
    main()
