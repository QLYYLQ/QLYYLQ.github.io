"""Build the two task-specific comparisons from verified Taste 3.5 reports."""
import hashlib
import json
from pathlib import Path
import sys

site = Path(__file__).resolve().parents[2]
reports = Path(sys.argv[1]) / 'data/continuation_20261214/showcase_regrade_t35'


def asset(name):
    return json.loads((site / 'assets' / name).read_text(encoding='utf-8'))


def verify(path, digest, code, credit):
    raw = (reports / (path + '.json')).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == digest
    d = json.loads(raw)
    assert d['taste']['special']['items'][code] == credit
    return d


original = asset('case-mid.json')['submissions']['sonnet']
copy = asset('mid-window.json')
assert copy['diagnostic_only'] and copy['change']['shift_left_mm'] == 1.90
window = dict(
    id='window', code='TS01', short='温湿度计', href='case-mid.html#trial',
    title='屏幕上的「2」怎么少了一笔？',
    context='屏幕留在原位，只把副本的窗口向左挪 1.90 毫米。',
    metric='左侧余量',
    why='窗口偏右，左边框就会挡住数字。这一项还看窗口四边的空隙离 0.40 毫米差多少。',
    source='assets/case-mid.json · assets/mid-window.json',
)
totals = []
for side, data, scoring, path, stem, model, caption in [
    ('low', original, original['checks']['TS01'], 'mid/sonnet', 'sonnet', 'Sonnet 5.5 原件',
     '边框挡住了左侧 1.475 毫米，「2」的左下角被盖住了。'),
    ('high', copy, copy['TS01'], 'epaper/diagnostic-window/left-1.90mm', 'shifted', '窗口左移的实验副本',
     '左边还剩 0.425 毫米空隙，整个「2」都能看见。')
]:
    report = verify(path, data['report_sha256'], 'TS01', scoring['credit'])
    totals.append(report['taste']['taste_pct'])
    margins = scoring.get('detail', scoring)['aa_margins_mm']
    row = next(r for r in report['checks'] if r.get('taste_item') == 'TS01')
    assert row['detail']['aa_margins_mm'] == margins
    assert margins[0] == (-1.475 if side == 'low' else 0.425)
    window[side] = dict(model=model, value=f'{margins[0]:+.3f} mm'.replace('-', '−'),
                        caption=caption, alt='温湿度计窗口特写。' + caption,
                        image=f'assets/img/cases/epaper-{stem}-detail.webp',
                        credit=scoring['credit'], report_sha256=data['report_sha256'])
a, b = totals
window['detail'] = (
    f'原件没通过窗口检查 M09。副本通过后，四边余量和目标最多还差 0.055 毫米。'
    f'Taste 总分从 {a:.2f} 到 {b:.2f}，按未舍入的分数相减，增加 {b-a:.2f} 分。'
    '副本只用于查明原因，原卷成绩不变。'
)
cars = asset('case-racer.json')['submissions']
light = dict(
    id='light', code='S1', short='赛车遮光', href='case-racer.html#light',
    title='看得见赛道，能挡住旁边的光吗？',
    context='把车底正下方当作 0°，从四周 36 个方向各投一束 65° 斜光。',
    metric='挡住的光线',
    why='两台车都能看清 35° 以内的赛道。只要有一束 65° 斜光照到芯片，遮光检查 K07 就不通过，S1 也归零。',
    detail='S1 同时看视野和遮光。Neon 在各个方向都要到 52° 才挡住斜光，离满分目标 40° 还差 12°。图中各画出一个方向的光路。',
    source='assets/case-racer.json · K07 / S1',
)
for side, stem, count, caption in [
    ('low', 'astra', 0, '开口太大，36 束斜光全照到了芯片。'),
    ('high', 'neon', 36, '罩壁截住了全部 36 束斜光。')
]:
    data = cars[stem]
    credit = data['credits']['special']['S1']
    report = verify('racer/' + stem, data['local_report_sha256'], 'S1', credit)
    rays = data['diagnostics']['K07']
    assert rays == next(r['detail'] for r in report['checks'] if r['id'].startswith('K07_'))
    assert (rays['stray_angle_deg'], rays['rays_blocked'], rays['rays_total']) == (65, count, 36)
    assert data['diagnostics']['K05']['fov_clash_mm3'] == 0
    light[side] = dict(model=data['model'], value=f'{count} / 36', caption=caption,
                       alt='赛车底部剖面。' + ('斜光穿过开口照到芯片。' if not count else '斜光被罩壁挡住。'),
                       image=f'assets/img/cases/racer-{stem}-ray.svg',
                       credit=credit, report_sha256=data['local_report_sha256'])
pairs = [window, light]
for pair in pairs:
    assert pair['low']['credit'] < pair['high']['credit']
    for side in ('low', 'high'):
        assert (site / pair[side]['image']).is_file()
(site / 'assets/taste-special.json').write_text(json.dumps(pairs, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
