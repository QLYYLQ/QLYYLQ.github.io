#!/usr/bin/env python3
"""Rebuild the responsive mix charts and headline totals from the public snapshot."""
from collections import Counter
from html import escape
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
DATA = json.loads((ASSETS / 'mix.json').read_text())
CONTENT = json.loads((ASSETS / 'content.json').read_text())
DOMAINS = {'PCB': 'PCB', 'CAD': 'CAD', 'Joint': '联合', 'Firmware': '固件', 'SPICE-RF': 'SPICE/RF'}
NAMES = {'elf_behavior': '固件行为', 'dfm_manufacturing': '制造与下单', 'fem_stiffness': '结构强度与刚度',
         'board_enclosure': '电路板与外壳', 'high_speed_rf': '高速与射频', 'board_firmware': '电路板与固件'}
LABELS = {'hard': 'Hard', 'mid': 'Mid', 'easy': 'Easy'}
COLORS = {'hard': '#b7410e', 'mid': '#206ba5', 'easy': '#09764e'}
CASES = {'natb_hx_glider_hdmirx': 'glider', 'relay_hackberry_layer2b': 'dexterous',
         'epaper_logger_213_18650': 'mid', 'joint_pifinder_optics_baffle': 'pifinder',
         'hp_pwrman_bus_sag': 'pwrman', 'mech_ssg48_adaptive_gripper': 'gripper',
         'joint_bekantx_curved_enclosure': 'enclosure', 'joint_mrf2_tof_rangefinder': 'rangefinder',
         'joint_lgal_peristaltic_doser': 'doser', 'fw_guitarpedal_stm32h7_sai_dsp': 'pedal',
         'fw_sensorwatch_saml22_slcd_rtc': 'watch', 'racer_tcs3472_optical_shroud': 'racer'}
ROWS = DATA['rows']
TOTALS = Counter(r['verdict'] for r in ROWS)
assert set(TOTALS) == set(LABELS), 'Expected three confirmed tiers'
LEVELS = list(LABELS)
assert len({r['id'] for r in ROWS}) == len(ROWS)
assert set(CASES).issubset(r['id'] for r in ROWS)

def groups():
    result = []
    for domain in CONTENT['taxonomy']['domains']:
        parts = []
        for sub in domain['subs']:
            key = sub['key']
            counts = Counter(r['verdict'] for r in ROWS if r['type'] == key)
            sub['name'] = NAMES.get(key, sub['name'].replace('/', '与'))
            sub.update(count=sum(counts.values()), tier_split={k:counts[k] for k in LEVELS})
            sub.pop('hard', None)
            if counts:
                parts.append((sub['name'], counts))
        counts = sum((c for _,c in parts), Counter())
        domain.update(count=sum(counts.values()), tier_split={k:counts[k] for k in LEVELS})
        if parts:
            result.append((DOMAINS[domain['name']], parts))
    assert sum(sum(c.values()) for _, parts in result for _, c in parts) == len(ROWS)
    return result

def sankey(grouped, totals, small):
    # The middle labels have their own gutter. All three columns use one unit per
    # task. Closed ribbons, unlike thick strokes, never overrun the node faces.
    w, unit, pad, gap = (350, 1.25, 26, 18) if small else (1032, 2, 31, 16)
    left, middle, split, end, bar = (103, 0, 103, 257, 5) if small else (136, 320, 525, 883, 8)
    y = pad
    domains, rows = [], []
    for name, parts in grouped:
        start = y
        if small:
            parts = [(name, sum((c for _,c in parts), Counter()))]
        for label, counts in parts:
            height = sum(counts.values()) * unit
            slot = max(height, 22 if small else 23)
            rows.append((label, counts, y + (slot-height)/2))
            y += slot + (0 if small else 7)
        if not small:
            y -= 7
        size = sum(sum(c.values()) for _,c in parts)
        domains.append((name, size, (start+y-size*unit)/2, len(parts)))
        y += gap
    bottom = y - gap
    height = bottom + (12 if small else 18)
    tiers = [t for t in LABELS if totals[t]]
    tier_gap = (bottom-pad-sum(totals.values())*unit)/(len(tiers)-1)
    cursor = {}
    start = pad
    for tier in tiers:
        cursor[tier] = start
        start += totals[tier]*unit + tier_gap

    paths, bars, words = [], [], []
    def ribbon(x, y, ex, ey, h, label, tier):
        mid = (x+ex)/2
        shape = (f'M{x},{y:g}C{mid:g},{y:g} {mid:g},{ey:g} {ex},{ey:g}v{h:g}'
                 f'C{mid:g},{ey+h:g} {mid:g},{y+h:g} {x},{y+h:g}Z')
        kind = "branch" if ex == middle else "ribbon"
        attrs = f'class="{kind}" data-grade="{tier}" fill="{COLORS[tier]}"'
        paths.append(f'<path {attrs} d="{shape}"><title>{escape(label)}</title></path>')
    def node(x, y, h, tier):
        attr = f' data-grade="{tier}"' if tier else ''
        if x < split:
            attr += ' class="branch-node"'
        color = COLORS[tier]
        bars.append(f'<rect{attr} x="{x}" y="{y:g}" width="{bar}" height="{h:g}" fill="{color}"/>')
    def text(x, cy, label, kind='', anchor='start', color='#161917', counts=None):
        attr = ''
        if counts is not None:
            numbers = [label] + [counts[t] for t in LEVELS]
            attr = ' data-counts="' + ' '.join(map(str, numbers)) + '"'
        words.append(f'<text{attr} x="{x}" y="{cy:g}" text-anchor="{anchor}" class="{kind}" fill="{color}">{label}</text>')
    text(0, 10, '领域', 'axis')
    if not small:
        text(middle+22, 10, '题型', 'axis')
    text(end+bar+(9 if small else 16), 10, '难度', 'axis')
    text(left-8 if small else left-15, 10, '题数', 'axis', 'end')
    if not small:
        text(split-15, 10, '题数', 'axis', 'end')
    text(w-1, 10, '题数', 'axis', 'end')
    ri = 0
    for name, size, cy, n in domains:
        center = cy + size*unit/2
        text(0, center, name, 'domain')
        text(left-8 if small else left-15, center, size, 'amount', 'end', counts=sum((c for _, c, _ in rows[ri:ri+n]), Counter()))
        if not small:
            for label, counts, ry in rows[ri:ri+n]:
                amount = sum(counts.values())
                h = amount*unit
                offset = 0
                for tier in tiers:
                    if counts[tier]:
                        thick = counts[tier]*unit
                        desc = f'{name} · {label} · {LABELS[tier]} {counts[tier]} 道'
                        ribbon(left+bar, cy+offset, middle, ry+offset, thick, desc, tier)
                        node(left, cy+offset, thick, tier)
                        node(middle, ry+offset, thick, tier)
                        offset += thick
                assert abs(offset - h) < 1e-5
                text(middle+22, ry+h/2, label)
                text(split-15, ry+h/2, amount, 'amount', 'end', counts=counts)
                cy += h
        ri += n
    initial = cursor.copy()
    for label, counts, ry in rows:
        for tier in tiers:
            if counts[tier]:
                n = counts[tier]
                h = n*unit
                ribbon(split+bar, ry, end, cursor[tier], h, f'{label} · {LABELS[tier]} {n} 道', tier)
                node(split, ry, h, tier)
                cursor[tier] += h
                ry += h
    for tier in tiers:
        y = initial[tier]
        h = totals[tier]*unit
        assert abs(cursor[tier]-y-h) < 1e-5
        words.append(f'<g data-grade="{tier}">')
        node(end, y, h, tier)
        text(end+bar+(9 if small else 16), y+h/2, LABELS[tier], 'domain', color=COLORS[tier])
        text(w-1, y+h/2, totals[tier], 'amount', 'end', COLORS[tier])
        words.append('</g>')
    summary = '，'.join(f'{LABELS[t]} {totals[t]} 道' for t in tiers)
    css = 'flow-mobile' if small else 'flow-wide'
    return '\n'.join([f'<svg xmlns="http://www.w3.org/2000/svg" class="mix-flow {css}" viewBox="0 0 {w} {height:g}" role="img" aria-label="{summary}">',
                      '<g dominant-baseline="central">', *paths, *bars, *words, '</g></svg>'])

def panel():
    grouped = groups()
    totals = TOTALS
    tiers = [t for t in LABELS if totals[t]]
    wide = sankey(grouped, totals, False)
    style = ('<style>text{font:15px sans-serif}.amount{font-family:monospace}'
             '.axis{font-size:13px;fill:#535b52}.domain{font-weight:600}'
             '.branch{fill:#dae0db}.branch-node{fill:#65736c}.ribbon{fill-opacity:.4}</style>')
    (ROOT/'render/sankey.svg').write_text(wide.replace('</svg>', style + '</svg>')+'\n')
    def cells(counts):
        return ''.join(f'<td class="tier-{t}">{counts[t]}</td>' for t in tiers)+f'<td>{sum(counts.values())}</td>'
    table = []
    for domain, parts in grouped:
        for i,(name, counts) in enumerate(parts):
            header = f'<th scope="rowgroup" rowspan="{len(parts)}">{domain}</th>' if i == 0 else ''
            table.append(f'<tr>{header}<th scope="row">{name}</th>{cells(counts)}</tr>')
    headings = ''.join(f'<th scope="col" class="tier-{t}">{LABELS[t]}</th>' for t in tiers)
    legend = ''.join(f'<button type="button" data-grade="{t}" aria-pressed="false" class="tier-{t}"><i></i>{LABELS[t]} <b>{totals[t]}</b></button>' for t in tiers)
    return f'''<div class="mix-view">
  <div class="mix-caption">
    <h3>题目分布</h3>
    <div class="mix-key" role="group" aria-label="突出显示某档难度">
      <button type="button" data-grade="" aria-pressed="true">全部 <b>{len(ROWS)}</b></button>{legend}
    </div>
  </div>
  <p class="mix-description" aria-live="polite">色带越宽，题目越多。<span hidden id="mix-hint">选一个难度，就能看到它在各领域的题数。</span></p>
  <div class="flow-frame">{wide}
  {sankey(grouped, totals, True)}</div>
  <details class="mix-data"><summary>按题型查看数量</summary>
    <table aria-label="各题型的难度分布">
      <thead><tr><th scope="col">领域</th><th scope="col">题型</th>{headings}<th scope="col">合计</th></tr></thead>
      <tbody>{''.join(table)}</tbody>
      <tfoot><tr><th colspan="2">合计</th>{cells(totals)}</tr></tfoot>
    </table>
  </details>
{directory()}
</div>'''

def directory():
    names = {s['key']: d['name'] for d in CONTENT['taxonomy']['domains'] for s in d['subs']}
    tasks = []
    for row in ROWS:
        key = row['id']
        title = escape(row['title'])
        if key in CASES:
            title = f'<a href="case-{CASES[key]}.html">{title} →</a>'
        domain = DOMAINS[names[row['type']]]
        tier = row['verdict']
        tasks.append(f'<li data-level="{tier}"><span>{domain}</span><div>{title}<code>{key}</code></div><b class="tier-{tier}">{LABELS[tier]}</b></li>')
    listing = '\n'.join(tasks)
    return f'''<details id="task-list" class="mix-data task-directory">
      <summary>查看题目清单 <span id="task-total">· {len(ROWS)} 道</span></summary>
      <div class="task-filters" hidden>
        <input type="search" placeholder="搜题名、题号或领域" aria-label="搜索归档题目">
        <select aria-label="按难度筛选题目">
          <option value="">全部难度</option><option value="hard">Hard</option>
          <option value="mid">Mid</option><option value="easy">Easy</option>
        </select>
        <output aria-live="polite">{len(ROWS)} 道</output>
      </div>
      <ul tabindex="0" aria-label="逐题定档">{listing}</ul>
    </details>'''

def render():
    output = panel() + '''
    <p class="mix-foot">每道题按题号统计一次。选择难度可同步筛选题目清单。<a href="assets/mix.json" download>下载题目清单（JSON）</a>　<a href="render/sankey.svg" download>构成图（SVG）</a>　<a href="assets/img/cases/taxonomy.png" download>分布条形图（PNG）</a></p>'''
    values = dict(total=len(ROWS), graded=len(ROWS),
                  when=DATA['as_of'].replace(' CST', ''), **TOTALS)
    trials = json.loads((ASSETS/'rollouts.json').read_text())
    sample = trials['sample']
    values['paired-date'] = trials['as_of'].split()[0]
    count = len(sample)
    passed = sum(r['tier']=='easy' for r in sample)
    short = sum(r['total'] - r['passed'] == 1 for r in sample)
    values.update(pairs=count, passed=passed, failed=count-passed, short=short,
                  passpct=f'{100*passed/count:.1f}%', failpct=f'{100*(count-passed)/count:.1f}%')
    CONTENT['rollouts'].update(as_of=trials['as_of'], n=count, passed=passed, one_short=short)
    for item in CONTENT['taxonomy']['domains']:
        values[item['name'].lower()] = item['count']
    for page in ('index.html', 'novelty.html'):
        target = ROOT/page
        html = target.read_text()
        if page == 'index.html':
            start, end = '<!-- mix:begin -->', '<!-- mix:end -->'
            a, tail = html.split(start)
            _, b = tail.split(end)
            bars = []
            names = ['电路板', '机械设计', '联合设计', '固件', '电路仿真']
            for name, domain in zip(names, CONTENT['taxonomy']['domains']):
                n = domain['count']
                bars.append(f'<div><span>{name}</span><meter aria-label="{name}" min="0" max="{len(ROWS)}" value="{n}"></meter><b>{n}</b></div>')
            a = re.sub(r'<!-- domain-bars -->.*?</figure>', '<!-- domain-bars -->\n          '+'\n          '.join(bars)+'\n        </figure>', a, flags=re.S)
            for kind in ('passed','failed'):
                b = re.sub(f'(<div aria-hidden="true" data-ratio="{kind}" style="--share:)[.0-9]+%',
                           lambda m: m[1] + f'{100*values[kind]/count:.2f}%', b)
            html = a + start + '\n' + output + '\n' + end + b
        html = re.sub(r'(<(?:span|b|time) data-mix="([a-z0-9-]+)">)[^<]*',lambda x:x[1]+str(values[x[2]]),html)
        target.write_text(html)
    CONTENT['taxonomy'] = dict(total=len(ROWS), tiers=[dict(name=k, count=TOTALS[k]) for k in LABELS],
                               domains=CONTENT['taxonomy']['domains'], source='assets/mix.json')
    CONTENT['scale'] = dict(as_of=DATA['as_of'], total=len(ROWS), graded=values['graded'], pending=0)
    CONTENT['hero']['numbers'] = [dict(label=name, value=n, unit=unit) for name,n,unit in
                                  [('归档题目',len(ROWS),'道'), ('已定档',values['graded'],'道'), ('案例',len(CASES),'个')]]
    for c in CONTENT['cases']['list']:
        assert CASES[c['task_id']] == c['id']
        assert any(r['id']==c['task_id'] and r['verdict']==c['tier'] for r in ROWS)
    assert len(CONTENT['cases']['list']) == len(CASES)
    print(values)
    (ASSETS/'content.json').write_text(json.dumps(CONTENT,ensure_ascii=False,indent=1)+'\n')
    (ASSETS/'content.js').write_text('window.OMNIFEX = '+json.dumps(CONTENT,ensure_ascii=False)+';')

if __name__ == '__main__':
    render()
