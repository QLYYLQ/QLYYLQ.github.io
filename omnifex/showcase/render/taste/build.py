"""Generate the server-rendered comparisons and lookup from checked example data."""
from pathlib import Path
from html import escape as e
from hashlib import sha256
import json
import sys
import products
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
descriptive = {'pb30','cb20'}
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
    marker = '方案 A' if key=='low' else '方案 B'
    model = ' · '+e(v['model']) if v.get('model') else ''
    src = e(v['image'])
    return f'''<figure class="td-{key}">
  <div class="td-score"><span>{marker}{model}</span></div>
  <a href="{src}" class="td-art" aria-label="放大查看{marker}样例"><img loading="lazy" width="1200" height="720" src="{src}" alt="{e(v['alt'])}"></a>
  <figcaption><div>{e(p['metric'])} <b>{e(v['value'])}</b></div>{e(v['caption'])}</figcaption>
</figure>'''

measurements={
 'cb19':'在板厚中间沿 12 个方向测量，取最短孔心边距。除以孔径后得到无量纲的边距比。两种设计都给工具留足了空间。',
 'cb21':'从三维几何提取修圆的内角长度。能承受多大的力还要做载荷分析。',
 'pb31':'沿同一层的两条铜线采样，测量间隙和线宽。实际干扰电压还取决于信号和回流路径。',
 'pb32':'量相邻零件焊盘边缘之间最窄的间隙。图中都是三脚器件。',
 'fb07':'提示来自两段程序的实际输出。检查程序是否处理了写入操作返回的错误。',
 'fb13':'统计源码中没有名字的数字，排除常用常量。',
 'fb14':'根据源码估计栈空间，两种做法除图像数据外各有 40 字节开销。',
 'jb03':'开口居中时左边留 0.50 毫米。向左挪 0.45 毫米后，左侧间隙只剩 0.05 毫米。',
 'pb01':'两块板都只连两个点，中间没有障碍，也没有等长绕线需求。',
 'ab01':'用工作电压除以额定电压，比较同工况下的电压余量。',
 'ab02':'用纹波峰峰值除以 5 V。两组分别为 4% 和 0.2%，图中用正弦波示意。',
 'ab03':'用反射波与入射波的电压振幅之比比较反射大小。',
 'clock':'两份历史交卷对照每分钟的工作占比和估算电流，未测试实物电池寿命。',
 'window':'副本只改了窗口位置。左移 1.90 毫米后不再遮挡屏幕，原交卷的结果保持不变。',
 'ports':'图中灰框是插座的装配边界。按三维剖面测量最小净空。',
 'light':'在同一位置改变射线方向。每束光是否到达芯片由原几何决定。'}
def slide(k):
    p=byid[k]
    c=p['code']
    kind='本题专项' if 'href' in p else ('疏漏检查' if rules[c]['role']=='hygiene' else '基础工程')
    kind+=' · 教学样件' if 'href' not in p else (' · 原件与实验副本' if k=='window' else ' · 题目实测')
    ref=f'<a href="{p["href"]}">查看完整案例 ↗</a>' if p.get('href') else ''
    note=''
    if c in rules and not rules[c]['counted']:
        note='这条规则在本批参考解中没有计分，这里用教学样件演示。'
    if k=='cb19':
        data=json.dumps({a:p[a] for a in ('series','dimensions','holeDiameter','holeY','cornerRadius','slot')},separators=(',',':'))
        extra=f'<details class="td-hole"><summary>自己挪一下螺孔</summary><script id="hole-data" type="application/json">{data}</script><div id="hole-lab"></div></details>'
    else:extra=''
    if k in ('pb30','pb07'):
        other='pb07' if k=='pb30' else 'pb30'
        ref=f'<a href="#pair-{other}">对比{byid[other]["short"]} →</a>'
    extra+=f'''<details><summary>测量说明与数据</summary><p>{e(measurements.get(k,p['detail']))}{note}</p>
        <p class="td-source">{e(p['source'])}　<a href="assets/taste-{origins[k]}.json">单项数据 ↗</a>　<a href="render/taste/{origins[k]}.py">生成脚本 ↗</a></p></details>'''
    return f'''<article class="td-slide" id="pair-{k}" aria-labelledby="q-{k}">
   <div class="td-info"><span>{e(c)}　{kind}</span>{ref}</div>
   <h3 id="q-{k}">{e(p['title'])}</h3>
   <p class="td-context">{e(p['context'])}</p>
   <div class="td-pair">{picture(p,'low')}{picture(p,'high')}</div>
   <p class="td-why">{e(p['why'] if k not in ('light','ports') else ('两台车都能看清赛道。再从侧面照进 36 束斜光，看有多少束被挡住。' if k=='light' else '两只护罩都能直插。插座一旦装偏，净空更小的一侧会先碰到壳体。'))}</p>{extra}
   </article>'''

def demo():
    nav=''
    options=''
    ids=[]
    items=groups
    for i,(group,keys) in enumerate(items.items()):
        domain=keys.split()
        ids+=domain
        nav+=f'<button type="button" data-group="{i}">{group}</button>'
        for k in domain:
            options+=f'<a href="#pair-{k}" data-topic="{i}">{e(byid[k]["short"])}</a>'
    intro='''<p class="td-note">前五类是教学样件，最后一类来自案例记录。每次只看一个细节和它带来的后果。</p>'''
    slides='\n'.join(slide(k) for k in ids)
    return f'''<div id="demo" class="td-demo">
      {intro}<div class="td-nav" aria-label="选择示例类别" role="group">{nav}</div>
      <div class="td-toolbar"><div class="td-topics">{options}</div>
        <div class="td-paging"><button type="button" data-step="-1" aria-label="上一组">←</button><output aria-live="polite"></output><button type="button" data-step="1" aria-label="下一组">→</button></div>
      </div>
      {slides}
      </div>'''

def directory():
    listing=[]
    for family,label in [('PB','电路板'),('CB','机械零件'),('JB','板与外壳'),('FB','固件'),('AB','电源与信号')]:
        rows=[]
        for c,r in rules.items():
            if not c.startswith(family):continue
            k=c.lower()
            link=f'<a href="#pair-{k}">看图 ↗</a>' if k in byid else ''
            role='疏漏检查' if r['role']=='hygiene' else '基础工程'
            low,high=r['low'],r['high']
            left,right='需留意','可改进为'
            if k in descriptive:
                left,right='方案 A','方案 B'
                low,high=byid[k]['low']['caption'],byid[k]['high']['caption']
            rows.append(f'''<div class="td-row" data-role="{r['role']}" data-new="{int(r['horizontal'])}">
              <div><b>{c}</b> {e(r['title'])}<small>{role} · {r['counted']} 题计分　{link}</small></div>
              <p><span>{left}</span>{e(low)}</p><p><span>{right}</span>{e(high)}</p></div>''')
        listing.append(f'<details class="td-family"><summary>{label} <span>{len(rows)} 项</span></summary>{"".join(rows)}</details>')
    return '''<form class="td-find" role="search" hidden>
      <input type="search" aria-label="搜索规则" placeholder="搜编号或关键词，如 PB01、焊盘">
      <select aria-label="筛选规则"><option value="all">全部通用规则</option><option value="basic_eng">基础工程 44 种</option><option value="hygiene">疏漏检查 30 种</option><option value="new">跨题示例 11 种</option></select>
      <button type="reset">重置</button><output aria-live="polite">74 项</output></form>''' + '\n'.join(listing)+'''
      <p class="td-note">同一编号在不同题里可能有不同要求。表中各举一例，题数指这项实际参与了多少份参考解的评分。</p>
      <details class="td-method"><summary>74 种规则，有多少用在了这批题里？</summary>
        <p>227 份参考解里，71 种通用规则至少计过一次分。FB02、FB03 和 JB04 在这批参考解里都不适用。11 种跨题示例已包含在 44 种基础工程规则里。</p>
        <p>逐题累加，共有 2,070 条基础工程记录和 1,569 条疏漏检查记录计入评分。另有 1,334 条本题专项，每题 3 到 12 条，中位数为 6 条。同名的专项分开算，例如同一道题里可以有四项不同的功率检查。</p>
        <p>按 2026 年 12 月 15 日的登记清单核对。缺交且按零分处理的项目计入，不适用和工具报错的项目不计入。<a href="assets/taste-audit.json">逐题统计与文件校验值</a> · <a href="render/taste/audit.py">统计脚本</a></p>
      </details>'''

def write(path,content):
    if '--check' in sys.argv:
        assert path.read_text()==content,path
    else:
        path.write_text(content)

images.update(products.files())
for group,entry in read('sources').items():
    assert images['assets/img/taste/doc-'+group+'.png']==entry['fragment_sha256']
# A detached pawl cannot be loaded. Do not substitute a zero or close the polygon.
unmeasured={(group,tag,a[0]) for group,base in products.baselines.items()
            for tag,row in base.items() for a in products.copy[group]['axes'] if row[a[0]] is None}
assert unmeasured=={('wrist','adv','force'),('wrist','adv','strain')}
assert 'C3' in products.baselines['wrist']['adv']['failed']
# Keep the embedded force readouts and the summary table on the same runs.
hand=json.loads((ASSETS/'hand-review.json').read_text())['reports']
poses=json.loads((ASSETS/'hand-poses-check.json').read_text())
for tag,row in {**products.data['hand'],'ref':products.baselines['hand']['ref']}.items():
    assert all(hand[tag][key]==val for key,val in row.items())
    if tag!='ref':
        assert len(poses[tag])==27 and round(max(poses[tag].values()),3)==row['imbalance']
for group,rows in products.data.items():
    for row in rows.values():
        assert row['required']==row['passed']+len(row['failed'])+len(row['missing'])

for page in ('index.html','taste.html'):
    f=ROOT/page
    s=f.read_text()
    chunks={'products':products.products(page=='taste.html')}
    if page=='taste.html':
        chunks['demo']=demo()
        chunks['rules']=directory()
    for key,block in chunks.items():
        a,b=f'<!-- {key}:start -->',f'<!-- {key}:end -->'
        assert s.count(a)==s.count(b)==1
        s=s.split(a)[0]+a+'\n'+block+'\n      '+b+s.split(b)[1]
    write(f,s)
meshes = [f'assets/img/taste/wrist-{tag}.glb' for tag in products.data['wrist']]
out=dict(products=len(products.copy),pairs=len(byid),sources=origins,sha256=images,
         models={path:sha256((ROOT/path).read_bytes()).hexdigest() for path in meshes})
write(ASSETS/'taste-images.json',json.dumps(out,indent=2,ensure_ascii=False)+'\n')
print(len(byid),'pairs',len(rules),'rules',len(images),'images')
