#!/usr/bin/env python3
"""Rebuild statistics on rollouts.html from assets/rollouts.json only."""
from collections import Counter
from pathlib import Path
from statistics import median
import json, re, sys

SITE = Path(__file__).resolve().parents[1]
NAMES = {'PCB':'PCB', 'CAD':'CAD', 'Joint':'联合', 'Firmware':'固件', 'SPICE-RF':'SPICE/RF'}
NAMES.update({label:label for label in list(NAMES.values())})

def render(s, data):
    rows = data['sample']
    n = len(rows)
    ids = {r['id'] for r in rows}
    assert n == len(ids) and n, 'missing or duplicate records'
    groups = Counter()
    passed = Counter()
    deficits = Counter()
    times = [0]*4
    wins = [0]*4
    for r in rows:
        ok = r['tier'] == 'easy'
        assert r['tier'] in ('easy', 'mid') and 0 <= r['passed'] <= r['total'] and ok == (r['passed']==r['total']),r
        d = NAMES[r['domain']]
        groups[d] += 1
        passed[d] += int(ok)
        if not ok: deficits[r['total']-r['passed']] += 1
        slot = sum(r['minutes'] >= threshold for threshold in (5,10,20))
        times[slot] += 1
        wins[slot] += int(ok)
    good = sum(wins)
    bad = n-good
    assert sum(deficits.values()) == bad
    def swap(pattern, text):
        nonlocal s
        assert len(re.findall(pattern,s,re.S))==1,pattern
        s = re.sub(pattern,lambda m:text,s,flags=re.S)
    def table(section, lines):
        m = re.search(r'<section [^>]*id="'+section+r'".*?<tbody>(.*?)</tbody>',s,re.S)
        assert m,section
        i,j=m.span(1)
        return s[:i]+'\n            '+'\n            '.join(lines)+'\n          '+s[j:]
    def bar(*widths):
        return '<td><div class="roll-bar" aria-hidden="true">'+''.join(f'<i style="--size:{x:.5%}"></i>' for x in widths)+'</div></td>'
    def tr(title, chart, *cells):
        return f'<tr><th scope="row">{title}</th>'+chart+''.join(f'<td>{x}</td>' for x in cells)+'</tr>'
    swap(r'有明确结果的 \d+ 道题中，Sonnet 通过 \d+ 道',f'有明确结果的 {n} 道题中，Sonnet 通过 {good} 道')
    swap(r'<h1>.*?</h1>',f'<h1>{n} 道同题实测，<br>Sonnet 5.5 通过 {good} 道</h1>')
    swap(r'通过率为 [\d.]+%。这个比例只适用于这 \d+ 道题。',f'通过率为 {good/n:.1%}。这个比例只适用于这 {n} 道题。')
    dots = '<i class="passed"></i>' * good + '<i></i>' * bad
    swap(r'<div class="roll-dots".*?</div>','<div class="roll-dots" aria-hidden="true">'+dots+'</div>')
    swap(r'Easy \d+ 道</span><span>Mid \d+ 道',f'Easy {good} 道</span><span>Mid {bad} 道')
    for section,count in [('domains',n),('failures',bad),('behavior',n)]:
        pat = r'(<section [^>]*id="'+section+r'"[^>]*>.*?<div class="section-meta">Sonnet 5.5 · )\d+ 道'
        swap(pat, re.search(pat,s,re.S)[1]+str(count)+' 道')
    # Largest first. Use a fixed tie break for repeatable output.
    ranked=sorted(groups,key=lambda k:(-groups[k],k))
    high,low=ranked[0],ranked[-1]
    leaders=sorted(groups,key=lambda k:(-passed[k],k))
    first,second=leaders[:2]
    title=(f'{first}题和{second}题各通过 {passed[first]} 道' if passed[first]==passed[second]
           else f'{first}题通过 {passed[first]} 道，{second}题通过 {passed[second]} 道')
    swap(r'<h2>[^<]+</h2>(?=\s*<button [^>]*data-anchor="domains")',f'<h2>{title}</h2>')
    swap(r'样本最多的是 [^<]+(?=<sup)',f'样本最多的是 {high}，{groups[high]} 道里有 {passed[high]} 道通过。{low} 有 {groups[low]} 道，通过 {passed[low]} 道。各领域题量相差很大，不能据此给领域排难度。')
    max_n=groups[high]
    s=table('domains',[tr(k,bar(passed[k]/max_n,(groups[k]-passed[k])/max_n),f'{passed[k]} / {groups[k]}',f'{passed[k]/groups[k]:.1%}') for k in ranked])
    swap(r'\d+ 道未通过的题里，有 \d+ 道只差一项',f'{bad} 道未通过的题里，有 {deficits[1]} 道只差一项')
    s=table('failures',[tr(f'差 {count} 项',bar(deficits[count]/max(deficits.values())),f'{deficits[count]} 道') for count in sorted(deficits)])
    labels=['不足 5 分钟','5 至不足 10 分钟','10 至不足 20 分钟','20 分钟以上']
    minutes=median(r['minutes'] for r in rows)
    calls=median(r['calls'] for r in rows)
    swap(r'\d+ 道题用时不到 5 分钟，其中 \d+ 道通过',f'{times[0]} 道题用时不到 5 分钟，其中 {wins[0]} 道通过')
    swap(r'每题用时的中位数是 [\d.]+ 分钟，调用工具的中位数是 [\d.]+ 次',f'每题用时的中位数是 {minutes:g} 分钟，调用工具的中位数是 {calls:g} 次')
    swap(r'用时至少 20 分钟的 \d+ 道题里，只?通过了 \d+ 道',f'用时至少 20 分钟的 {times[-1]} 道题里，通过了 {wins[-1]} 道')
    s=table('behavior',[tr(label,bar(t/max(times)),f'{t} 道',f'{w} 道') for label,t,w in zip(labels,times,wins)])
    swap(r'分母为 \d+ 道，分子为其中 Sonnet 通过的 \d+ 道。',f'分母为 {n} 道，分子为其中 Sonnet 通过的 {good} 道。')
    # Do not infer a total for excluded tasks from the two original manifests.
    swap(r'<li id="fn2">.*?</li>','<li id="fn2"><p>这组历史样本不包含统计当时仍在复核的题和 Hard 题。比如有一道电机传动题，Neon 的设计在受力后只剩 0.299 毫米间隙，低于 0.300 毫米的下限，定为 Hard。</p></li>')
    swap(r'数据表列出 \d+ 道题的定档',f'数据表列出 {n} 道题的定档')
    return s

if __name__=='__main__':
    path=SITE/'rollouts.html'
    data=json.loads((SITE/'assets/rollouts.json').read_text())
    original=path.read_text()
    out=render(original,data)
    assert render(out,data)==out,'not idempotent'
    if '--check' in sys.argv:
        assert original==out,'stale rollouts.html'
    elif original!=out:
        path.write_text(out)
    print('rollouts.html',len(data['sample']),Counter(r['tier'] for r in data['sample']),'idempotent')
