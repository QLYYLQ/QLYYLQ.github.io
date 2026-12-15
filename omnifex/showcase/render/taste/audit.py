"""Reconcile registered reference summaries, keyed by report SHA-256, not by row names.

Usage from showcase: python3 -B render/taste/audit.py PROJECT_ROOT [--write]
Only regenerates assets/taste-audit.json. Does not read any model trial or change
the grading tree. Keep the reviewer's short labels in book-*.json.
"""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone, timedelta
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
import sys

HERE = Path(__file__).resolve().parent
SITE = HERE.parents[1]
OUT = SITE/'assets/taste-audit.json'
LEDGER = 'data/registry/RELEASED.json'
RULES = 'tools/taste/taste_rows.py'


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def audit(project):
    sys.path.insert(0, str(project/'tools/taste'))
    import taste_rows as rules

    ledger = read(project/LEDGER)
    horizontal = {x['id'] for x in read(SITE/'assets/content.json')['taste35']['pool']}
    assert len(horizontal) == 11
    definitions = {}
    for f in sorted(HERE.glob('book-*.json')):
        for code, label, low, high, src in read(f):
            assert code not in definitions and (project/src).is_file(), (code, src)
            definitions[code] = dict(code=code, title=label, low=low, high=high, source=src)

    entries = defaultdict(Counter)
    totals = Counter()
    report_keys = set()
    per_task = []
    evidence = []
    for entry in sorted(ledger['records'], key=lambda e:e['id']):
        task = entry['id']
        assert task not in report_keys
        report_keys.add(task)
        data = (project/entry['reference']['path']).read_bytes()
        digest = sha256(data).hexdigest()
        assert digest == entry['reference']['sha256'], task
        report = json.loads(data)
        taste = report['taste']
        assert taste['version'] == 'taste_rows 2026-12-10.1'
        totals['tasks'] += 1
        # Some adapters keep row details outside checks[], or only store the
        # normalized summary. Cross-check the two representations of Basic.
        basic, special = taste['basic'], taste['special']
        by_role = {}
        for role in ('basic_eng', 'hygiene'):
            section = taste[role]
            ids = set(section['items']) | set(section['shortfall'])
            assert len(ids) == section['points'], (task,role)
            for key in ids:
                assert (key in rules.HYGIENE_ITEMS) == (role == 'hygiene')
                assert key not in by_role
                by_role[key] = role
            totals[role+'_rows'] += len(ids)
        assert set(by_role) == set(basic['items']) | set(basic['shortfall'])
        assert len(by_role) == basic['points']
        assert basic['points'] == sum(basic['counts'][v] for v in rules.COUNTED_SCOPES)
        totals['basic_rows'] += len(by_role)
        totals['basic_shortfall'] += basic['counts']['shortfall']
        totals['basic_error'] += basic['counts']['tool_error']
        # Special names need not be unique within a task. In particular four
        # distinct rows are named "power" for spice_bitaxe_20a_syncbuck.
        n = sum(special['counts'][v] for v in rules.COUNTED_SCOPES)
        assert n == special['points']
        per_task.append(n)
        totals['special_rows'] += n
        totals['special_shortfall'] += special['counts']['shortfall']
        for code in set(basic['items']) | set(basic['shortfall']):
            entries[code]['counted'] += 1
            if code in basic['shortfall']:
                entries[code]['shortfall'] += 1
        for field in ('not_applicable_task','not_applicable_delivery','tool_error'):
            for code in basic[field]:
                entries[code][field] += 1
        evidence.append(dict(task=task, sha256=digest, basic_eng=int(taste['basic_eng']['points']),
                             hygiene=int(taste['hygiene']['points']), special=n))

    assert set(definitions) == set(entries), set(definitions)^set(entries)
    assert rules.HYGIENE_ITEMS <= entries.keys()
    assert horizontal <= entries.keys() and horizontal.isdisjoint(rules.HYGIENE_ITEMS)
    for code, stat in entries.items():
        hygiene = code in rules.HYGIENE_ITEMS
        label = definitions[code]
        label.update(role='hygiene' if hygiene else 'basic_eng', horizontal=code in horizontal,
                     counted=stat['counted'], scopes=dict(sorted(stat.items())))
        if hygiene:
            label['alpha'] = (rules.HYGIENE_ALPHA_CRIT if code in rules.HYGIENE_CRITICAL_ITEMS
                              else rules.HYGIENE_ALPHA_COSMETIC if code in rules.HYGIENE_COSMETIC_ITEMS
                              else rules.HYGIENE_ALPHA_STD)
    totals.update(generic_types=len(entries), basic_eng_types=len(entries)-len(rules.HYGIENE_ITEMS),
                  counted_types=sum(bool(v['counted']) for v in entries.values()),
                  hygiene_types=len(rules.HYGIENE_ITEMS), horizontal_types=len(horizontal))
    totals['scoring_rows'] = totals['basic_rows'] + totals['special_rows']
    assert totals['basic_rows'] == totals['basic_eng_rows'] + totals['hygiene_rows']
    date = datetime.fromisoformat(ledger['updated_at']).astimezone(timezone(timedelta(hours=8)))
    return dict(date=date.date().isoformat(), source=LEDGER, ledger_sha256=sha256((project/LEDGER).read_bytes()).hexdigest(),
                classifier=RULES, classifier_sha256=sha256((project/RULES).read_bytes()).hexdigest(),
                version='Taste 3.5', engine=rules.VERSION,
                note='每题取一份参考解。通用项按编号去重，实际计分行按 scored 和 shortfall 合计。专项逐题逐行计数，保留题内同名的不同检查。',
                totals=dict(totals), special_per_task=dict(min=min(per_task),median=median(per_task),max=max(per_task)),
                families=dict(sorted(Counter(i[:2] for i in entries).items())),
                items=[definitions[k] for k in sorted(definitions)], reports=evidence)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project', type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    data = audit(args.project.resolve())
    print(data['date'], data['totals'], data['families'], data['special_per_task'])
    if args.write:
        OUT.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n', encoding='utf8')
    else:
        assert data == read(OUT), 'The ledger or the checked definitions changed. Review before updating the published snapshot.'
