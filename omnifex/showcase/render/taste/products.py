"""Render selected model runs using engineering units only. No aggregate scores."""
from __future__ import annotations
from pathlib import Path
from hashlib import sha256
from math import sin, cos, pi
from typing import NamedTuple
from html import escape
import json

root=Path(__file__).resolve().parents[2]
data=json.loads((root/'assets/taste-measurements.json').read_text())
names={'ds':'DeepSeek','neon':'Neon','sonnet':'Sonnet','astra':'Astra','opus':'Opus'}
models={'ds':'DeepSeek V4.1 Flash M17','neon':'Gemini 4 Neon','sonnet':'Sonnet 5.5','astra':'GPT-6.3 Astra','opus':'Opus 5.5'}
copy={
'storage':dict(name='存储机箱',model='5U DAS',title='装同样的 16 块硬盘，支撑板的变形量为何相差约 35 倍？',
 intro='三块铝板厚度相同，都开了 16 个窗口。模拟机箱受到 5 倍重力加速度的冲击，换一种固定方式，看看板会弯多少。',
 badge='三份交卷 · 一份通过',
 takeaway='按交卷时的安装条件，只有 Neon 通过。它在底面布置了 20 个固定孔，其中两列靠近板中央。只固定两侧时，同一块板的最大位移从 0.34 毫米升到 9.21 毫米，超过 8 毫米上限。',
 detail='原判将每个识别出的安装孔周围视为固定支承。三份交卷的底面孔分别为 4、20、6 个，侧面孔为 6、10、6 个。DeepSeek 同时超出位移和应力上限。Sonnet 超出位移上限，另有底盘展开图和三维轮廓不符，最大偏差 12.89 毫米。',
 source='每块支撑板的两次复算使用同一网格，只改变固定孔集合。以全部孔固定为对照，三份复算与原判的最大位移差均不超过 0.0001 毫米。底面孔在实物中能否获得等效支承，还取决于支柱和装配方式。只固定两侧是附加实验，不改变原判。',
 axes=[
 ('deflection','冲击位移','mm',3,'本题上限 8 毫米。哪怕没达到材料的应力上限，变形过大也会让支撑板侵占装配空间。'),
 ('stress','冲击应力','MPa',2,'取支撑板等效应力的第 99.5 百分位，上限 128.67 MPa。Sonnet 的应力合格，最大位移仍超限。'),
 ('holes','安装孔数','个',0,'多开孔只有在对应位置有支承时才有意义。切换上方固定方式，可以看到结果有多依赖这个条件。'),
 ('cutout_mm2','开窗面积','mm²',0,'DeepSeek 的开窗总面积最大。开窗给气流留下通道，也会移走承力的材料。这里没有测风量。'),
 ('web','最窄连接处','mm',1,'窗口之间的铝条把力传到安装点。太窄容易变形，加宽又会挤占通风空间。最终还要看受载时的位移和应力。')]),
'gantry':dict(name='龙门架',model='JXY1-300 · HARD',title='皮带突然绷紧，哪只惰轮座能扛住？',
 intro='3D 打印机的皮带绕过角上的惰轮。把钢板换成 2 毫米铝板后，既要对准轮轴，又要让安装孔周围留够材料。两份设计的轮轴都对准了。',
 badge='同一道 Hard · 一份通过',
 takeaway='Neon 的三件钣金件合计轻了 24.24 克。代价集中在惰轮座，四个安装孔的孔心离边缘都少了 0.25 毫米，疲劳安全系数也低于要求。DeepSeek 保留了更宽的底板，六项都过了。',
 detail='孔径 4.5 毫米。题目要求孔心到自由边的距离至少是孔径的 1.5 倍，即 6.75 毫米。DeepSeek 最小 14 毫米，Neon 为 6.50 毫米。疲劳检查还考虑热应力，不能把疲劳差异单独归因于这 0.25 毫米。',
 source='两次交卷独立完成。图中两组零件各自按相同比例渲染，变形来自 2.5 倍过载工况。切到 Y 滑车可见另一处取舍，Neon 的滑车位移反而更小。',
 axes=[
 ('mass','三件总重','g',2,'包含 X 滑车、Y 滑车和角部惰轮座。整组质量更低，不能抵消某一个零件的疲劳失效风险。'),
 ('edge','孔心边距','mm',2,'孔越大，孔心离板边就要越远。模型的安装孔直径为 4.5 毫米，边距至少 6.75 毫米。参考解用 3.4 毫米孔，留够 5.10 毫米即可。'),
 ('fatigue','疲劳安全系数','',3,'系数越大，承受反复拉力的余量越多。DeepSeek 达到 2.510，Neon 只有 1.345，低于 1.50 的验收线。'),
 ('deflection','轮座位移','mm',4,'同一过载条件下，Neon 惰轮座的最大位移超过 DeepSeek 的两倍。比较的是变形，不能据此直接推断使用寿命。'),
 ('y_deflection','滑车位移','mm',4,'换到 Y 滑车，结果反过来。Neon 的滑车最大位移约为 DeepSeek 的 45%。')]),
'hand':dict(name='灵巧手',model='HACKberry',title='小指先碰到杯子，另外两指还能握紧吗？',
 intro='只用一个电机，Opus 选了拉绳，Astra 选了齿轮。挡住小指，看看另外两根手指怎么动。',
 badge='一个电机 · 两种传动',
 takeaway='小指被挡、另两指弯到 80° 时，Opus 最强一指的力矩是最弱一指的 3.27 倍，Astra 为 1.14 倍。题目要求不超过 1.30 倍。Astra 分力更均匀，代价是传动件重了约 17.6 克，握紧时还会凸出掌面。',
 detail='Opus 在 27 个姿势中有 6 个分力超限，堵转强度、拆装和断绳检查也没过。Astra 通过 12 项，拆装仍未决。程序已找到 35 件的拆出路径，剩下中指的导轨、齿条、扇形齿轮和止挡还没有找到完整顺序。另需人工确认两根回位弹簧的安装。',
 source='两份交卷和参考解用同一套规则复判。滑杆展示关节运动，力矩来自预先计算的 27 个姿势。质量和件数只计传动机构。HACKberry 原作 exiii Inc.，Mission ARM Japan 维护，派生模型沿用 CC BY-NC-SA 4.0。',
 axes=[
 ('mass','传动质量','g',3,'Astra 的传动机构约为 Opus 的 10 倍重。本题检查堵转和力矩，没有规定工作循环或测电功耗，不能据此推断续航。'),
 ('pieces','传动件数','件',0,'按两份原始装配记录计数。齿条和齿轮增加了零件，拉绳方案也有导向件。零件少通常更易装配，但穿绳和调试也要花时间。'),
 ('protrusion','凸出掌面','mm',1,'Astra 握紧时，中指的传动件凸出掌面 8.4 毫米。Opus 的机构没有凸出掌面。'),
 ('imbalance','三指力矩比','倍',3,'三指中最大的净力矩除以最小的，越接近 1，三指分力越均匀。图中取全部 27 个姿势中最差的一次。Astra 最差仍低于上限。'),
 ('load_ratio','应力比','倍',3,'把各部位的应力与其材料限值相比，取最不利的一处。超过 1 倍意味着至少有一处强度不足。Opus 最危险的是树脂杠杆，Astra 是钢叉和推杆。')]),
'wrist':dict(name='机械手腕',model='ORCA Hand V2',title='手腕里的卡扣，拨得动就够了吗？',
 intro='橙色的棘爪卡住轮齿，让拉紧的手指腱绳不回滑。调节松紧时，要把爪尖拨开 0.8 毫米。看看三套手腕的棘爪藏在哪里。',
 badge='三套设计 · 手感与耐用性',
 takeaway='拨开棘爪，Neon 要用 26.05 牛，超过 18 牛上限。Opus 只需 11.60 牛，局部拉伸却达到 1.81%，超过 1.5% 的验收线。参考解同时满足两项，拨力 8.52 牛，最大应变 1.03%。',
 detail='三份设计都通过了散热检查，都未通过全部六项。Astra 的法兰截面为 63 × 69 毫米，程序也没识别出两条拇指腱道。Astra 的棘爪根部间隙为 1.55 毫米，超过 1.50 毫米上限，拨力仅代表单件。Neon 的腕叉有薄壁和刀具难以到达的内角。Opus 的四指干涉取决于扫掠方向，分段腱道计数和腕叉切片位置也影响判定。即便搁置这些争议，棘爪应变仍超限。上方可切换方向复核，保留原判。',
 source='Astra 是完成提交，Opus 取六小时预算耗尽时的文件，Neon 从原生定档试做的写入记录重建。三套 STEP 用同一镜像复判，试做预算和工具不同。腕部接口来自 <a href="https://github.com/orcahand/orca_files">ORCA Hand V2</a>，ORCA Dexterity, Inc.，<a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>。图中三件均为重新设计。',
 axes=[
 ('mass','三件总重','g',2,'按铝制腕叉、打印腕骨桥和棘爪的实体体积与材料密度计算。Astra 最轻，但安装尺寸和腱道也要过关。'),
 ('deflection','轴承孔位移','µm',2,'抓握和腱绳预紧时，轴承孔会偏离原位。三套的位移都在限值内，Neon 的腕叉最稳，也最重。'),
 ('force','拨动力','N',2,'把爪尖拨开 0.8 毫米需要多大力？太松可能锁不住，太紧就难调。题目接受 3 到 18 牛。这里单看棘爪的仿真，装配还需另查。'),
 ('strain','棘爪应变','%',2,'看局部拉伸最严重的位置。Astra 的拨动力在范围内，但应变达 7.59%。三套都超过 1.5%，单看拨动力会漏掉这一项。'),
 ('drift','腕轴热漂移','µm',2,'模拟电机安装座持续发热 3 瓦。腕轴越偏离原位，越容易影响对准。三套的漂移都小于 10 微米。')]),
'motor':dict(name='电机控制',model='moteus',title='电流跟得快，故障时也关得快吗？',
 intro='同一块电机控制板，两份固件都通过了六项检查。给电机一个新的转矩指令，再分别注入过流、过热等故障。看控制电流需要多久稳定，出故障后又需要多久切断驱动。',
 badge='两份均通过 · 各有优势',
 takeaway='Neon 让转矩电流更快稳定，偏离目标的峰值却更大。Sonnet 的超调更小，五种故障中最慢也在 4.2 微秒内关断。频繁改变转矩和优先缩短保护延迟，会让人做出不同选择。',
 detail='两版以 30 kHz 驱动电机。保护要求在两个开关周期内切断输出，约 66.67 微秒。上图把故障触发时刻对齐到零，每条线只表示触发到关断的间隔。关断驱动和转子完全停下是两个时刻。',
 source='两份固件用同一判分器和镜像复判。比较器在双方都通过后逐项核对有效读数，确认双方各有优势。下图精选控制与保护的五项测量，保留单位。控制响应和故障注入分开测试。',
 axes=[
 ('settle','稳定时间','ms',4,'转矩指令突然改变时，Neon 只需约 0.33 毫秒就能把电流稳住，Sonnet 需要约 3.17 毫秒。'),
 ('overshoot','电流超调','%',2,'电流逼近目标时会冲过头。Sonnet 只超过目标约 1.09%，Neon 约 4.97%。两者都低于本题 10% 的上限。'),
 ('current','直轴电流误差','A',4,'控制器希望直轴电流接近零。看这一分量的均方根，Neon 的偏差更小。'),
 ('ripple','转速波动','%',3,'编码器读数从一圈末尾回到起点时，估算转速可能跳动。这里取正反两个方向中更大的一次波动。'),
 ('delay','关断延迟','µs',1,'取五种故障中最慢的一次。切换上方的故障类型可以看到，驱动芯片直接报警时，两版只差 0.2 微秒。')])}

copy={k:copy[k] for k in ('hand','wrist','storage','gantry','motor')}

def num(v,n):
    return '未算出' if v is None else f'{v:,.{n}f}'

def identity(k):
    return f'<span class="tc-key tc-{k}">{names[k]}</span>'

baselines=json.loads((root/'assets/taste-controls.json').read_text())
names.update(ref='参考解',alt='替代解',adv='对抗样本')
controls={
'hand':[
 ('钢片分力，拉绳带动手指','两片钢板把拉力分给三根手指，传动机构共 5 件、3.033 克。最大力矩比为 1.232，低于 1.30 的验收线。'),
 ('用刚性连杆分力','小指连杆的销耳厚 1 毫米，堵转时局部应力为 14.0 MPa。力矩比降到 1.175，但传动件增至 14 件，机构也更重了。'),
 ('力分得很匀，销耳却太薄','把小指连杆上的两片销耳削到 0.10 毫米，力矩比仍为 1.175。堵转时小指连杆的局部应力为 98.2 MPa，超过题内树脂上限 53.7 MPa。')],
'wrist':[
 ('用多大力，卡扣会弯多少？','爪尖退让 0.8 毫米，拨力为 8.52 牛，最大应变 1.03%。原判六项都过，四指向掌心弯曲时的空间仍需核实。'),
 ('把实心支撑改成桁架','减去 9.85 克，轴承孔位移从 2.86 增至 4.79 微米，仍在限值内。棘爪保持原样，拨动力和应变都没变。'),
 ('把棘爪移离腕骨桥','重量、轴承孔位移和热漂移几乎没变，棘爪根部却离开支撑约 13 毫米。脱离安装面后没有有效的拨力和应变读数，图中留空。')],
'storage':[
 ('用 10 个安装孔固定支撑板','参考解在冲击下最大位移 4.55 毫米。Neon 的位移更小，但需要核查底部的 20 处约束能否在实物中实现。'),
 ('给窗口之间多留一些铝材','最窄连接处由 20 增至 24 毫米，冲击位移降到 3.41 毫米。开窗总面积也变小了，通风效果需要另测。'),
 ('支撑板合格，底盘文件却对不上','图中支撑板和参考解几乎相同。用提交的脚本重建底盘，实体体积与提交的 STEP 不一致。只看支撑板应力会漏掉这个问题。')],
'gantry':[
 ('用连续折边支撑惰轮','参考解安装孔径 3.4 毫米，最小边距要求 5.10 毫米。两份模型交卷用 4.5 毫米孔，对应 6.75 毫米。图表按实际孔心距离比较。'),
 ('让安装孔离边缘更远','替代解把最小边距增至 16 毫米。三件总重增加到 143.47 克，展开下料所需的最大尺寸也增加了。'),
 ('单件没坏，总装却错了位','惰轮座本身与参考解一致，但 Y 滑车的安装面抬高了 50 毫米，已经对不上导轨。只检查单个零件会放过这个装配错误。')],
'motor':[
 ('在速度和超调之间取平衡','参考固件用 0.367 毫秒稳定电流，最慢关断用 34.4 微秒，两项均满足任务要求。'),
 ('改用定点运算','这份替代程序在同一阶跃测试中没有测到超调，编码器跨圈时的转速波动也更小。直轴电流误差略高于参考解。'),
 ('主循环卡住也可能报平安','样本在中断里重置看门狗。即使主循环卡住，监控仍可能误以为程序正常。电流曲线与参考解接近，但两项故障保护检查未过。')]}

# Reading aids only. These never change raw values, chart bounds or verdicts.
# For a limit use the task's own unit, not the display range of the radar.
class Guide(NamedTuple):
    direction: str
    context: str
    upper: float | None = None
    lower: float | None = None

    def note(self, reading):
        if reading is None:
            return ''
        if self.upper is not None and reading > self.upper:
            return '超上限'
        if self.lower is not None and reading < self.lower:
            return '低于下限'
        return ''

guides={
 'hand':{
   'mass':Guide('越轻越好','强度达标后'),
   'pieces':Guide('越少越好','维护难度相同时'),
   'protrusion':Guide('越小越好','理想为 0 mm'),
   'imbalance':Guide('越接近 1 越好','上限 1.30',upper=1.30),
   'load_ratio':Guide('越小越好','上限 1',upper=1)},
 'wrist':{
   'mass':Guide('越轻越好','上限 165 g',upper=165),
   'deflection':Guide('越小越好','上限 150 µm',upper=150),
   'force':Guide('在范围内','3 至 18 N',lower=3,upper=18),
   'strain':Guide('越小越好','上限 1.5%',upper=1.5),
   'drift':Guide('越小越好','上限 40 µm',upper=40)},
 'storage':{
   'deflection':Guide('越小越好','上限 8 mm',upper=8),
   'stress':Guide('越低越好','上限 128.67 MPa',upper=128.67),
   'holes':Guide('看支撑位置','要有对应支柱'),
   'cutout_mm2':Guide('兼顾通风和承重','至少 25,000 mm²',lower=25000),
   'web':Guide('够宽即可','至少 2.032 mm',lower=2.032)},
 'gantry':{
   'mass':Guide('越轻越好','强度达标后'),
   'edge':Guide('留足即可','≥ 1.5 倍孔径',lower=1.5),
   'fatigue':Guide('越大越好','最低 1.50',lower=1.50),
   'deflection':Guide('越小越好','上限 2 mm',upper=2),
   'y_deflection':Guide('越小越好','上限 2 mm',upper=2)},
 'motor':{
   'settle':Guide('越短越好','上限 10 ms',upper=10),
   'overshoot':Guide('越小越好','上限 10%',upper=10),
   'current':Guide('越小越好','上限 0.80 A',upper=0.8),
   'ripple':Guide('越小越好','上限 8%',upper=8),
   'delay':Guide('越短越好','上限 67 µs',upper=67)}}

# One product decision per case. The initial explanation follows that decision.
choices={
 'hand':('imbalance','先看三指能否均匀出力，再比重量。','Astra 的分力和强度都达标，中指还有 4 件没找到拆出顺序。需要轻量、可拆装的方案时，先看参考解。想进一步均衡三指的力矩，可以对照刚性连杆。'),
 'wrist':('strain','先看棘爪能否反复弯曲，再选手感。','拨力在 3 到 18 牛之间，还要让最大应变不超过 1.5%。对照参考解和替代解，能看到如何保留同一枚合格棘爪，再从腕叉减重。'),
 'storage':('deflection','先确认支撑板能固定在哪里。','底面能装齐支柱时，Neon 的变形最小。如果只能固定两侧，三份交卷的位移都超过了 8 毫米。'),
 'gantry':('fatigue','先看能否承受反复拉力，再比重量。','这两份交卷中，建议选 DeepSeek。Neon 虽轻了 24.24 克，孔边距和疲劳安全系数却都没达到要求。'),
 'motor':('settle','响应要快，还是故障时要更快关断？','频繁改变转矩时，Neon 的电流稳定得更快。更在意故障保护时，Sonnet 关断更快，电流超调也更小。')}

def radar(key):
    chart=copy[key]['axes']
    guide=guides[key]
    assert set(guide)=={a[0] for a in chart}
    preferred=choices[key][0]
    rows={**data[key],**baselines[key]}
    def point(i,radius):
        a=2*pi*i/len(chart)
        return (202+radius*sin(a),160-radius*cos(a))
    def points(coords):return ' '.join(f'{x:.2f},{y:.2f}' for x,y in coords)
    parts=[]
    for r in (26,52,78,104):
        parts.append(f'<polygon class="tc-grid" points="{points(point(i,r) for i in range(len(chart)))}"/>')
    # Keep the names and hints outside the largest possible polygon.
    positions=[(202,21),(351,104),(294,276),(110,276),(53,104)]
    for i,(field,label,*_) in enumerate(chart):
        x,y=point(i,104)
        u,v=positions[i]
        hint=guide[field].direction
        parts.append(f"""<path class="tc-grid" d="M202 160L{x:.2f} {y:.2f}"/>
          <g data-ray="{i}" transform="translate({u} {v})">
            <rect x="-50" y="-17" width="100" height="42" fill="transparent"/>
            <text class="tc-axis">{label}</text><text class="tc-hint" y="18">{hint}</text>
          </g>""")
    def attrs(tag):
        hidden=' hidden' if tag in ('alt','adv') else ''
        return f'data-line="{tag}"{hidden}'
    keys=[];samples=[]
    shapes=['<circle r="4"/>','<rect x="-4" y="-4" width="8" height="8"/>','<path d="M0 -5L5 4H-5Z"/>']
    for j,(tag,row) in enumerate(rows.items()):
        xy=[]
        for i,(field,*_) in enumerate(chart):
            v=row[field]
            largest=max(r[field] for r in rows.values() if r[field] is not None)
            xy.append(point(i,104*v/largest) if v is not None else None)
        parts.append(f'<g class="tc-{tag}" {attrs(tag)}>')
        if None not in xy:
            parts.append(f'<polygon class="tc-line" points="{points(xy)}"/>')
        else:
            for idx,a in enumerate(xy):
                b=xy[(idx+1)%len(xy)]
                if a and b:parts.append(f'<polyline class="tc-line" points="{points([a,b])}"/>')
        shape={'ref':'<path d="M0 -5L5 0L0 5L-5 0Z"/>','alt':'<circle r="5" class="tc-ring"/>','adv':'<path d="M-4 -4L4 4M-4 4L4 -4" class="tc-cross"/>'}.get(tag,shapes[j%3])
        for pt in xy:
            if pt:
                x,y=pt
                parts.append(f'<g class="tc-dot" transform="translate({x:.2f} {y:.2f})">{shape}</g>')
        parts.append('</g>')
        on='false' if tag in ('alt','adv') else 'true'
        keys.append(f'<button type="button" data-series="{tag}" aria-pressed="{on}">{identity(tag)}</button>')
        if tag in baselines[key]:
            title,detail=controls[key][['ref','alt','adv'].index(tag)]
            img='' if key=='motor' else f'<img loading="lazy" width="840" height="540" src="assets/img/taste/{key}-{tag}.webp" alt="{names[tag]} · {title}">'
            if key=='hand' and tag!='ref':
                label='1.00 mm' if tag=='alt' else '0.10 mm'
                img=f'''<div class="tc-macro"><button type="button" class="tc-part-switch" aria-label="切换{names[tag]}的销耳与机构全貌">
                  <img width="910" height="630" src="assets/img/taste/eye-{tag}.webp" alt="小指连杆两侧的销耳厚度为 {label}"><span>销耳厚 {label} · 看机构全貌</span></button>
                  <div hidden>{img}<span>看销耳特写</span></div></div>'''
            state='验收通过' if not row['failed'] else '未通过 · '+'、'.join(row['failed'])
            samples.append(f'''<div class="tc-example" {attrs(tag)}>{img}
              <div><div class="tc-status">{identity(tag)}<span>{state}</span></div>
              <h4>{title}</h4><p>{detail}</p></div></div>''')
    header=''.join(f'<th scope="col" {attrs(k)}>{identity(k)}</th>' for k in rows)
    table=[]
    for i,(field,label,unit,n,discuss) in enumerate(chart):
        g=guide[field]
        cells=''
        for tag,row in rows.items():
            reading=row[field]
            # C2 compares the ratio for each hole size. Keep millimetres on the plot.
            test_value=reading
            if key=='gantry' and field=='edge' and reading is not None:
                test_value=reading/row['diameter']
            note=g.note(test_value)
            flag=f'<span class="tc-flag">{note}</span>' if note else ''
            cells+=f'<td {attrs(tag)}>{num(reading,n)}{flag}</td>'
        initial=' data-initial' if field==preferred else ''
        table.append(f"""<tr><th scope="row"><button type="button" data-metric="{i}"{initial}>
          <span class="tc-field">{label}</span> <small>{unit}</small><span class="tc-context">{g.context}</span>
        </button></th>{cells}</tr>""")
    notes=''.join(f'<p data-explain="{i}"><b>{label} · {guide[field].direction}</b>　{discuss}</p>'
                  for i,(field,label,unit,n,discuss) in enumerate(chart))
    summary='。'.join(label+'，'+guide[field].direction for field,label,*_ in chart)
    return f'''<div class="tc-legend" role="group" aria-label="选择对照方案">{''.join(keys)}</div>
    <div class="tc-evidence">
    <div class="tc-plot">
      <svg viewBox="0 0 404 305" role="img" aria-label="越靠外数值越大。{summary}。原始读数见表格。">{''.join(parts)}</svg>
    </div>
    <div class="tc-values">
      <div class="tc-scroll"><table><thead><tr><th scope="col">读数</th>{header}</tr></thead><tbody>{''.join(table)}</tbody></table></div>
      <div class="tc-explain" aria-live="polite">{notes}</div>
    </div></div>
    <div class="tc-examples">{''.join(samples)}</div>'''

def buttons(options):
    return '<div class="tc-views" hidden>'+''.join(f'<button type="button" aria-pressed="{str(i==0).lower()}">{s}</button>' for i,s in enumerate(options))+'</div>'

def drawings(key):
    rows=data[key]
    choices={'wrist':['转动手腕','看棘爪','原判 · 向手背','复核 · 向掌心'],'storage':['全部孔固定','只固定侧边','看底面孔位'],'gantry':['惰轮座','俯视孔位','Y 滑车'],'hand':['看整手','挡住小指','拆开看传动'],'motor':['过流','过压','欠压','过热','驱动器报警']}[key]
    imgs=[];end=''
    for tag,r in rows.items():
        if key=='storage':
            frames=[f'flex-{tag}-all',f'flex-{tag}-side',f'tray-{tag}']
            marks=[f"位移 {r['probe'][m]:.2f} mm" for m in ['all','side']]+[f"共 {r['holes']} 孔"]
            captions=[f"底面 {r['holes']-r['side_holes']} 孔，侧边 {r['side_holes']} 孔。",f"只约束侧边 {r['side_holes']} 孔。",f"橙圈标出底面 {r['holes']-r['side_holes']} 个安装孔。"]
            end='''<div class="tc-scale"><span>补充仿真 · 位移放大 6 倍</span><span>0 mm <i></i> ≥ 10 mm</span></div>'''
        elif key=='wrist':
            frames=[f'wrist-{tag}',f'pawl-{tag}',f'sweep-{tag}-original',f'sweep-{tag}-palmar']
            sweep=[max(r['finger_sweep_mm3'][mode]) for mode in ('original','palmar')]
            marks=[f"{r['mass']:.2f} g",f"应变 {r['strain']:.2f}%"]+[f"{v:,.2f} mm³" for v in sweep]
            captions=[dict(astra='最轻，法兰宽了 6 毫米。',opus='拇指有两条通道。取超时留卷。',neon='原生试做，轴承孔位移最小。')[tag],
                      f"拨力 {r['force']:.2f} 牛，"+('拨力和应变都超限。' if r['force']>18 else '拨力合格，应变超限。')]
            captions+=['红色是指根与腕骨桥重叠的部分。' if v else '四根手指都避开了腕骨桥。' for v in sweep]
            end="""<div class="tc-motion tc-wrist-controls" hidden>
              <label for="tc-fe">屈伸</label><input type="range" min="-45" max="45" value="0" id="tc-fe"><output for="tc-fe">0°</output>
              <label for="tc-ru">侧偏</label><input type="range" min="-20" max="20" value="0" id="tc-ru"><output for="tc-ru">0°</output>
              <button type="button">复位</button></div>
              <p class="tc-note" data-view="0">拖动画面换视角。蓝灰色腕叉固定，绿色腕骨桥带着橙色棘爪转动。姿态演示不改变仿真读数。</p>
              <p class="tc-note" data-view="1" hidden>三枚棘爪按相同比例显示。拨力反映手感，应变反映材料局部被拉伸了多少。</p>
              <p class="tc-note" data-view="2" hidden>线框是弯到 90° 时一个指根需要的空间。原判让四指向手背弯，Opus 出现重叠。切换方向，看同一块腕骨桥的结果。</p>
              <p class="tc-note" data-view="3" hidden>四指向掌心弯到 90°，Opus 的重叠消失，Astra 和参考解却出现重叠。展开下方判据可看参考解复核图。此实验不改原判。</p>"""
        elif key=='gantry':
            frames=['idler-'+tag,'mount-'+tag,'carriage-'+tag]
            marks=[f"孔心边距 {r['edge']:.2f} mm"]*2+[f"位移 {r['y_deflection']:.3f} mm"]
            captions=['侧壁一直延伸到底板两端。' if tag=='ds' else '两端切出窄脚，安装孔挤在端部。','橙圈标出四个安装孔，最小边距要求 6.75 毫米。','两侧翻边较高，留有一对轴孔。' if tag=='ds' else '两侧翻边较低，底板向外延伸。']
        elif key=='hand':
            frames=['hb-view-inside','hb-view-inside','hb-view-drive'] if tag=='opus' else ['hb-astra-drive']*3
            marks=[]
            captions=['杠杆拉动三根绳，带动三指。' if tag=='opus' else '推杆带动齿条，齿条驱动齿轮。']*3
            end='''<div class="tc-motion" hidden><label for="tc-grip">同步弯曲</label><input type="range" min="0" max="80" value="40" id="tc-grip" aria-label="两只手同步弯曲角度"><output for="tc-grip">40°</output><button type="button">复位</button><p>拖手指试握，拖背景旋转。角度依次为小指、无名指、中指，力矩取最近的 0°、40° 或 80° 计算点。</p></div>'''
        else:
            frames=[]
            marks=[f"{r['events'][i]:.1f} µs" for i in ['ocp','ovp','uvp','otp','nfault']]
            captions=['从触发到切断驱动的时间。']*5
            end='<p class="tc-note">从左向右是故障发生后的两个开关周期。竖线标出关断时刻，空白段表示驱动已经关闭。</p>'
        imgdir='cases' if key=='hand' else 'taste'
        arts=''.join(f'<img {"hidden" if i else ""} loading="lazy" src="assets/img/{imgdir}/{frame}.webp" alt="{models[tag]} · {captions[i]}">' for i,frame in enumerate(frames))
        if key in ('hand','wrist'): arts+='<canvas hidden aria-label="交卷零件的联动视图"></canvas>'
        if key=='motor':
            arts=''.join(f'<div class="tc-time" {"" if not i else "hidden"}><div><i style="width:{r["events"][event]*1.5:.3f}%"></i></div><span>0</span><span>33.33</span><span>66.67 µs</span></div>' for i,event in enumerate(['ocp','ovp','uvp','otp','nfault']))
        readings=''.join(f'<strong data-view="{i}" {"" if not i else "hidden"}>{v}</strong>' for i,v in enumerate(marks))
        desc=''.join(f'<span data-view="{i}" {"" if not i else "hidden"}>{cap}</span>' for i,cap in enumerate(captions))
        if key=='hand':
            label='拉绳' if tag=='opus' else '齿轮'
            readings=f'<strong>{label} · {r["mass"]:.3f} g</strong>'
            desc=f'<span class="tc-readout">{captions[0]}</span>'
        imgs.append(f'''<figure class="tc-{tag}"><h4>{identity(tag)}{readings}</h4>
          <div class="tc-art">{arts}</div><figcaption>{desc}</figcaption></figure>''')
    return f'''{buttons(choices)}<div class="tc-figs tc-n{len(rows)}">{''.join(imgs)}</div>{end}'''

def basis(key):
    # Refer readers to original publications, never distribute local standards.
    entries={
      'wrist':('为什么要测拨动力，还要看局部拉伸？',[
        ('拨起来费不费力','棘爪要保持 20 牛的腱绳预紧。调节时，仿真让爪尖退开 0.8 毫米，读取反力。预紧力作用在腱绳上，拨动力作用在爪尖上。','3 N ≤ 拨动力 ≤ 18 N'),
        ('弯过之后能否复原','项目用最大主应变筛查反复弯曲的风险。手册第 17 页给出 Bayblend 卡扣的算例。频繁拆装时，只取单次允许应变的六成。','2.5% × 60% = 1.5%'),
        ('适用范围','本题用的是碳纤维增强 PC 打印件，原页算例用的是 PC/ABS。1.5% 是本题采用的验收线。若要预测寿命，还需按实际打印方向做循环试验。','仿真工况 · 爪尖位移 0.80 mm')]),
      'hand':('为什么看三指受力，还要检查销孔？',[
        ('产品要求','握住不同形状的物体时，三根手指要分担负载。项目用三指净力矩的最大值除以最小值，要求不超过 1.30 倍。挡住小指，另两指弯到 80°，拉绳方案为 56.29、17.24、17.24 牛·毫米，齿轮方案为 45.61、40.08、40.09 牛·毫米。','拉绳 3.27 倍　齿轮 1.14 倍'),
        ('材料手册','Opus 杠杆宽 2.20 毫米，销孔直径 2.10 毫米，两侧各剩 0.05 毫米。电机堵转时，仿真得到的局部拉应力为 264.8 MPa，超过题内采用的 53.7 MPa。这里判断的是断裂风险，尚未做实物破坏试验。','(2.20 − 2.10) ÷ 2 = 0.05 mm'),
        ('原页核对','题内材料手册的封面写 9400E，表头写 UTR8360X，材料对应关系仍需核实。ASTM D638M 是表中标注的试验方法，不能单独给出材料强度。','<a href="https://xometry.asia/wp-content/uploads/2023/06/1774335606-9400E-SLA%E6%9D%90%E6%96%99%E6%95%B0%E6%8D%AE.pdf#page=2">Xometry 材料表 · 第 2 页 ↗</a>　<a href="case-dexterous.html#verdict">同版复判记录 ↗</a>')]),
      'storage':('冲击载荷和变形上限从哪里来？',[
        ('使用场景','按 16 块硬盘合计 11 千克计算，冲击取重力加速度的 5 倍。以等效静力加载支撑板，检查位移和应力。','11 × 9.81 × 5 = 539.55 N'),
        ('项目要求','本题按约 440 毫米跨度的 1/55 设定 8 毫米位移上限，用来限制支撑板弯曲。装机时还要确认板下是否真的有相应支柱。','440 ÷ 55 = 8 mm'),
        ('材料手册','CCT Precision《Aluminum Data Sheet》第 1 页的 5052 栏列出屈服强度 193 MPa。项目取安全系数 1.5，得到 128.67 MPa 的应力上限。','<a href="https://www.cctprecision.com/wp-content/uploads/Aluminum-Data-Sheet.pdf#page=1">CCT 铝材数据表 · 第 1 页 ↗</a>')]),
      'gantry':('孔边距只差 0.25 毫米，为什么没过？',[
        ('标准参考','EN 1993-1-8:2005 第 3.5 节表 3.3，印刷第 23 页，列出钢结构普通圆孔的最小端距和边距为孔径的 1.2 倍。这里借用它对孔心距离的定义。','<a href="https://eurocodes.jrc.ec.europa.eu/EN-Eurocodes/eurocode-3-design-steel-structures">欧盟联合研究中心 · 钢结构规范范围 ↗</a>'),
        ('项目要求','这道题用 2 毫米厚的 5052-H32 铝板，项目自行把门槛定为孔径的 1.5 倍。Neon 四个安装孔的孔心距边缘均为 6.50 毫米。钢结构表中的倍数不能直接代替本题验收线。','4.50 × 1.50 − 6.50 = 0.25 mm'),
        ('疲劳校核','另按题内载荷和热应力做 Goodman 疲劳估算。项目要求疲劳安全系数至少 1.50。这是独立的疲劳检查，和孔边距倍数无关。材料参数可查 5052 栏的抗拉强度和疲劳强度。','<a href="https://www.cctprecision.com/wp-content/uploads/Aluminum-Data-Sheet.pdf#page=1">CCT 铝材数据表 · 第 1 页 ↗</a>')]),
      'motor':('多快切断驱动才算及时？',[
        ('产品要求','控制板每秒开关 30,000 次。项目要求故障发生后两个周期内关闭输出，程序按微秒取整，验收上限 67 微秒。即使满足这个时限，转子仍可能继续转动。','2 ÷ 30,000 秒 ≈ 66.67 微秒'),
        ('芯片手册','STM32G474 的数据手册表 7 列出电机控制定时器 TIM1。判分程序观察的是驱动信号何时切断。两个周期是这道题对整套保护逻辑的要求。','ST · DS12288 Rev 6 · 表 7')])
    }
    title,why=entries[key]
    lines=''.join(f'<div><span>{label}</span><p>{body}</p><div>{source}</div></div>' for label,body,source in why)
    labels={
        'wrist':('Snap-Fit Joints for Plastics','第 17 页 · 反复拆装算例','原页用 Bayblend 树脂举例，说明如何由一次装配换算到反复拆装。'),
        'hand':('Xometry · 9400E 材料手册','第 2 页 · 拉伸强度一行','表内 53.7 MPa 来自 UTR8360X 栏。'),
        'storage':('CCT Precision · Aluminum Data Sheet','第 1 页 · 5052 铝材','取屈服强度 193 MPa，再除以项目安全系数 1.5。'),
        'gantry':('EN 1993-1-8:2005 · 表 3.3','印刷第 23 页 · PDF 第 25 页','表中普通圆孔采用 1.2 倍孔径。铝板任务的 1.5 倍由项目另定。'),
        'motor':('ST · STM32G474 数据手册 DS12288 Rev 6','第 35 页 · 表 7','TIM1 属于电机控制定时器。30 kHz 和两个周期的时限来自任务要求。')}
    doc,loc,caption=labels[key]
    original=f'assets/img/taste/doc-{key}.png'
    proof=f'''<figure class="tc-fragment">
      <a href="{original}" target="_blank" rel="noopener"><img loading="lazy" src="{original}" alt="{doc}，{loc}，{caption}"></a>
      <figcaption><span>原页节选　/　{loc}</span><h4>{doc}</h4><p>{caption}</p>
        <a href="{original}" target="_blank" rel="noopener">放大原页局部 ↗</a>　<a href="assets/taste-sources.json">校验值 ↗</a></figcaption></figure>'''
    if key=='hand':
        proof='''<div class="tc-stress">
        <div><a href="assets/img/taste/load-bore.webp"><img src="assets/img/taste/load-link.webp" loading="lazy" width="1000" height="728" alt="Opus 树脂杠杆，点击放大中间销孔受力。"></a><b>Opus · 264.8 / 53.7 MPa　<a href="assets/img/taste/load-bore.webp">放大销孔 ↗</a></b></div>
        <div><img src="assets/img/taste/load-fork.webp" loading="lazy" width="1000" height="728" alt="Astra 钢叉与推杆的等效应力分布"><b>Astra · 184.4 / 241 MPa</b></div>
        <div class="tc-load-info"><span>三指伸直 · 电机堵转</span>
          <h4>同样被卡住，哪处最吃力？</h4>
          <p>树脂看拉应力，钢件看等效应力。颜色表示相对各自限值的倍数，黄色到达限值，灰色为排除的接触区。验收看受力体积，单个节点的峰值可能更高。</p>
          <div class="tc-load-bar"></div><div class="tc-load-ticks"><span>0</span><span>1 倍</span><span>≥ 5 倍</span></div>
        </div></div>'''+proof
    if key=='wrist':
        proof+='''<div class="tc-stress">
        <div><img loading="lazy" src="assets/img/taste/sweep-ref-original.webp" alt="参考解向手背扫掠时没有重叠"><b>参考解 · 向手背　0 mm³</b></div>
        <div><img loading="lazy" src="assets/img/taste/sweep-ref-palmar.webp" alt="改向掌心后参考解出现红色重叠"><b>参考解 · 向掌心　1,447.73 mm³</b></div>
        <div class="tc-load-info"><span>独立复核 · 保留原判</span><h4>手指往哪边弯，结论也会变</h4>
        <p>固定腕骨桥，四指各从 0° 到 90° 取五个角度，记录单指最大的重叠体积，不含拇指。只改方向，Opus 从 93.91 降至 0 mm³，参考解却从 0 升至 1,447.73 mm³。坐标与题意仍需核对，不能据此改判通过。</p></div></div>'''
    return f'<details class="tc-basis" id="basis-{key}"><summary>{title}<span>判据与出处</span></summary><div>{lines}</div>{proof}</details>'

def panel(k,full):
    c=copy[k];rows=data[k]
    outcomes=[]
    for tag,r in rows.items():
        result='、'.join(r['failed'])+' 未过' if r['failed'] else '全部通过'
        if r['missing']:
            result=f"{r['passed']} 项通过，"+'、'.join(r['missing'])+' 未决'
        outcomes.append(f'<li>{identity(tag)}<span>{result}</span></li>')
    extra=''
    if k=='hand':extra='<p><a href="assets/hand-review.json">同版复判明细</a>　<a href="case-dexterous.html#grip">看挡住一根手指时的力矩</a>　<a href="case-dexterous.html#trial">看齿条和滑销的运动 ↗</a></p>'
    if full:
        tail=f'''<details class="tc-data"><summary>逐项验收与试做来源</summary>
        <ul>{''.join(outcomes)}</ul><p>{c['detail']}</p><p>{c['source']}</p>{extra}
        <p><a href="assets/taste-measurements.json">交卷读数 ↗</a>　<a href="assets/taste-controls.json">参考解与测试样本 ↗</a></p></details>'''
        if k=='motor':tail=tail.replace('逐项验收与试做来源','两份固件如何验收？')
    else:tail=f'<a class="td-jump" href="taste.html#design-{k}">查看这道题的判据与复核说明 →</a>'
    return f'''<article id="design-{k}" class="tc-panel" aria-labelledby="tc-{k}">
      <div class="tc-head"><span>{c['model']}　/　{c['badge']}</span><a href="#compare-{k}">对照参考解 ↓</a></div>
      <h3 id="tc-{k}">{c['title']}</h3>
      <p class="td-context">{c['intro']}</p>
      {drawings(k)}
      <p class="td-why">{c['takeaway']}</p>
      {basis(k)}
      <div class="tc-compare" id="compare-{k}">
        <span class="tc-pick">取舍建议</span>
        <h4>{choices[k][1]}</h4>
        <p>{choices[k][2]}</p>
      </div>
      <p class="tc-note tc-read-guide">越靠外，读数越大。轴名下标出取舍方向，缺测处断开。点方案名切换实线，点指标看原因。</p>
      {radar(k)}{tail}</article>'''

def products(full):
    links=''.join(f'<a href="#design-{k}">{c["name"]}</a>' for k,c in copy.items())
    return f'''<div class="tc-lab"><nav aria-label="选择产品">{links}</nav>
    {''.join(panel(k,full) for k in copy)}</div>'''

def files():
    import re
    return {p:sha256((root/p).read_bytes()).hexdigest()
            for p in sorted(set(re.findall(r'<img [^>]*src="([^"]+)"',products(True))))}
