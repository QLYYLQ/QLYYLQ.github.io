"""Generate the server-rendered comparisons and lookup from checked example data."""
from pathlib import Path
from html import escape as e
from hashlib import sha256
import json
import sys
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT/'assets'
def read(name):
    return json.loads((ASSETS/('taste-'+name+'.json')).read_text())

audit = read('audit')
rules = {r['code']:r for r in audit['items']}
byid = {}
origins = {}
images = {}
groups = {
    '机械零件':'cb19 cb20 cb21',
    '电路板':'pb01 pb07 pb30 pb31 pb32',
    '外壳装配':'jb02 jb03 jb04',
    '固件':'fb07 fb13 fb14',
    '电源与信号':'ab01 ab02 ab03',
    '本题专项':'window ports clock light',
}
home = 'cb19 pb30 fb07 window'.split()
for name in ('cad','basics','analog','fw','pcb','clock','ports','special'):
    for pair in read(name):
        k = pair['id']
        assert k not in byid
        assert 0 <= pair['low']['credit'] < pair['high']['credit'] <= 1, k
        byid[k] = pair
        origins[k] = name
        for side in ('low','high'):
            path = pair[side]['image']
            f = ROOT/path
            assert path.startswith(('assets/img/taste/','assets/img/cases/'))
            if path.endswith('.svg'):
                for node in ElementTree.parse(f).iter():
                    assert node.tag.split('}')[-1] != 'image'
                    for attr,value in node.items():
                        if attr.endswith('href'):
                            assert value.startswith('#')
            images[path] = sha256(f.read_bytes()).hexdigest()
assert sorted(' '.join(groups.values()).split()) == sorted(byid)
assert all(k.lower() in byid for k,r in rules.items() if r['horizontal'])
assert len(rules)==74

def picture(p, key):
    v = p[key]
    score = f"{v['credit']*100:.2f}".rstrip('0').rstrip('.')
    marker = '低分' if key=='low' else '高分'
    model = ' · '+e(v['model']) if v.get('model') else ''
    src = e(v['image'])
    return f'''<figure class="td-{key}">
  <div class="td-score"><span>{marker}{model}</span><strong>{score}<small> / 100</small></strong></div>
  <a href="{src}" class="td-art" aria-label="放大查看{marker}样例"><img loading="lazy" width="1200" height="720" src="{src}" alt="{e(v['alt'])}"></a>
  <figcaption><div>{e(p['metric'])} <b>{e(v['value'])}</b></div>{e(v['caption'])}</figcaption>
</figure>'''

def slide(k, full):
    p=byid[k]
    c=p['code']
    kind='本题专项' if 'href' in p else ('卫生检查' if rules[c]['role']=='hygiene' else '基础工程')
    kind+=' · 教学样件' if 'href' not in p else (' · 原件与实验副本' if k=='window' else ' · 题目实测')
    ref=f'<a href="{p["href"]}">查看完整案例 ↗</a>' if p.get('href') else ''
    note=''
    if c in rules and not rules[c]['counted']:
        note='这条规则在本批参考解中没有计分，这里用教学样件演示。'
    if k=='cb19' and full:
        data=json.dumps({a:p[a] for a in ('series','dimensions','holeDiameter','holeY','cornerRadius','slot')},separators=(',',':'))
        extra=f'<details class="td-hole"><summary>自己挪一下螺孔</summary><script id="hole-data" type="application/json">{data}</script><div id="hole-lab"></div></details>'
    else:extra=''
    if k in ('pb30','pb07') and full:
        other='pb07' if k=='pb30' else 'pb30'
        ref=f'<a href="#pair-{other}">对比{byid[other]["short"]} →</a>'
    if full:
        extra+=f'''<details><summary>评分说明与数据</summary><p>{e(p['detail'])}{note}</p>
        <p class="td-source">{e(p['source'])}　<a href="assets/taste-{origins[k]}.json">单项数据 ↗</a>　<a href="render/taste/{origins[k]}.py">生成脚本 ↗</a></p></details>'''
    else: ref=f'<a href="taste.html#pair-{k}">看这组怎么算 ↗</a>'
    return f'''<article class="td-slide" id="pair-{k}" aria-labelledby="q-{k}">
   <div class="td-info"><span>{e(c)}　{kind}</span>{ref}</div>
   <h3 id="q-{k}">{e(p['title'])}</h3>
   <p class="td-context">{e(p['context'])}</p>
   <div class="td-pair">{picture(p,'low')}{picture(p,'high')}</div>
   <p class="td-why">{e(p['why'])}</p>{extra}
   </article>'''

def demo(full):
    nav=''
    options=''
    ids=[]
    items=groups if full else {'精选':' '.join(home)}
    for i,(group,keys) in enumerate(items.items()):
        domain=keys.split()
        ids+=domain
        if full:nav+=f'<button type="button" data-group="{i}">{group}</button>'
        for k in domain:
            options+=f'<a href="#pair-{k}" data-topic="{i}">{e(byid[k]["short"])}</a>'
    intro='''<p class="td-note">每组只比一项，满分 100。前五类用教学样件跑评分程序，最后一类用题目的判分记录。</p>''' if full else ''
    end='' if full else '<a class="td-jump" href="taste.html#demo">看全部 21 组对照和 74 种通用规则 →</a>'
    slides='\n'.join(slide(k,full) for k in ids)
    return f'''<div id="demo" class="td-demo{' td-mini' if not full else ''}">
      {intro}<div class="td-nav" aria-label="选择示例类别" role="group">{nav}</div>
      <div class="td-toolbar"><div class="td-topics">{options}</div>
        <div class="td-paging"><button type="button" data-step="-1" aria-label="上一组">←</button><output aria-live="polite"></output><button type="button" data-step="1" aria-label="下一组">→</button></div>
      </div>
      {slides}
      {end}</div>'''

def directory():
    listing=[]
    for family,label in [('PB','电路板'),('CB','机械零件'),('JB','板与外壳'),('FB','固件'),('AB','电源与信号')]:
        rows=[]
        for c,r in rules.items():
            if not c.startswith(family):continue
            k=c.lower()
            link=f'<a href="#pair-{k}">看图 ↗</a>' if k in byid else ''
            role='卫生检查' if r['role']=='hygiene' else '基础工程'
            rows.append(f'''<div class="td-row" data-role="{r['role']}" data-new="{int(r['horizontal'])}">
              <div><b>{c}</b> {e(r['title'])}<small>{role} · {r['counted']} 题计分　{link}</small></div>
              <p><span>低分</span>{e(r['low'])}</p><p><span>高分</span>{e(r['high'])}</p></div>''')
        listing.append(f'<details class="td-family"><summary>{label} <span>{len(rows)} 项</span></summary>{"".join(rows)}</details>')
    return '''<form class="td-find" role="search" hidden>
      <input type="search" aria-label="搜索规则" placeholder="搜编号或关键词，如 PB01、焊盘">
      <select aria-label="筛选规则"><option value="all">全部通用规则</option><option value="basic_eng">基础工程 44 种</option><option value="hygiene">卫生检查 30 种</option><option value="new">3.5 新增 11 种</option></select>
      <button type="reset">重置</button><output aria-live="polite">74 项</output></form>''' + '\n'.join(listing)+'''
      <p class="td-note">同一编号在不同题里可能有不同要求。表中各举一例，题数指这项实际参与了多少份参考解的评分。</p>
      <details class="td-method"><summary>74 种规则，有多少用在了这批题里？</summary>
        <p>227 份参考解里，71 种通用规则至少计过一次分。FB02、FB03 和 JB04 在这批参考解里都不适用。3.5 新增的 11 种已包含在 44 种基础工程规则里。</p>
        <p>逐题累加，共有 2,070 条基础工程记录和 1,569 条卫生检查记录计入评分。另有 1,334 条本题专项，每题 3 到 12 条，中位数为 6 条。同名的专项分开算，例如同一道题里可以有四项不同的功率检查。</p>
        <p>按 2026 年 12 月 15 日的登记清单核对。缺交且按零分处理的项目计入，不适用和工具报错的项目不计入。<a href="assets/taste-audit.json">逐题统计与文件校验值</a> · <a href="render/taste/audit.py">统计脚本</a></p>
      </details>'''

def write(path,content):
    if '--check' in sys.argv:
        assert path.read_text()==content,path
    else:
        path.write_text(content)

for page in ('index.html','taste.html'):
    f=ROOT/page
    s=f.read_text()
    chunks={'demo':demo(page=='taste.html')}
    if page=='taste.html':
        chunks['rules']=directory()
    for key,block in chunks.items():
        a,b=f'<!-- {key}:start -->',f'<!-- {key}:end -->'
        assert s.count(a)==s.count(b)==1
        s=s.split(a)[0]+a+'\n'+block+'\n      '+b+s.split(b)[1]
    write(f,s)
out=dict(pairs=len(byid),sources=origins,sha256=images)
write(ASSETS/'taste-images.json',json.dumps(out,indent=2,ensure_ascii=False)+'\n')
print(len(byid),'pairs',len(rules),'rules',len(images),'images')
