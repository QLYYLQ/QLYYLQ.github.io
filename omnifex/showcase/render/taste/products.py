"""Paired designs. Render both the landing section and the full article offline."""
import json
from pathlib import Path
from statistics import mean
from hashlib import sha256

root=Path(__file__).resolve().parents[2]
art=root/'assets/img/taste'
cases=json.loads((root/'assets/taste-measurements.json').read_text())
titles={v['code']: v['title'] for v in json.loads((root/'assets/taste-audit.json').read_text())['items']}
titles.update({'CB19:tool_access':'工具能否伸入','CB19:edge_distance':'螺孔边距'})
copy={
'pocket':dict(name='翻盖掌机',model='Pocket Reform', modes=['取下顶盖','恢复分解图'],
 question='掌机轻了近 20 克，哪里会更热？',
 intro='掌机边用边充电，热量要从芯片传到外壳。两套方案使用相同的充电板，橙色的是铝制扩散板。仿真时环境温度为 25 °C，热源共 8 W。',
 options=['大扩散板','小扩散板'],
 facts=['扩散板 36 × 32 mm，厚 2.60 mm。','扩散板 26 × 24 mm，厚 1.85 mm。'],
 metrics=[('内部热点','thermal_hotspot_c','°C',2),('外壳质量','enclosure_mass_g','g',2),('顶盖最高温','cover_max_c','°C',2)],
 takeaway='B 的外壳轻了 19.85 克，内部热点却升高 6.75 °C。只看顶盖会低估这处差别，两版顶盖的最高温只差 0.79 °C。',
 detail='B 也把底板从 2.5 毫米减薄到 1.8 毫米。温差来自两套完整设计，不能全部归因于扩散板。外壳质量按底壳、顶盖和扩散板合计。图中省略充电板，分解图沿高度方向拉开零件。温度来自稳态热仿真，顶盖读数用于对照。',
 special=['热点温度','结构应力','外壳质量','充电板过孔','供电干线宽度','内腔圆角']),
'jaws':dict(name='机械夹爪',model='SSG-48',modes=['张开夹爪','收拢夹爪'],
 question='同样的开合行程，哪副夹爪更稳？',
 intro='机械臂夹着工件移动，指尖可能从侧面碰到障碍物。两副夹爪都能开合 81.26 毫米。给指尖施加同样的 100 牛侧向载荷，看它偏移多少。',
 options=['轻量指节','加厚指节'],
 facts=['橙色指节厚 8 毫米，近端连杆宽 15 毫米。','橙色指节厚 13 毫米，近端连杆宽 19 毫米。'],
 metrics=[('指尖侧移','fingertip_deflection_mm','mm',4),('机构质量','total_mass_g','g',2),('最小安全系数','min_safety_factor','',2)],
 takeaway='B 的机构重了约 40 克，指尖侧移减少了约 40%。如果机械臂的负载余量很小，A 省下的重量也值得考虑。',
 detail='两版都通过了 11 个开合位置的干涉检查。图示开口为 26.62 或 85.26 毫米。切换姿势只改变视图。侧移取固定载荷下的有限元结果，图中显示未受力的形状。安全系数取各受检工况的最小值。质量按机构专项的零件范围统计。',
 special=['开合行程','最小传动角','指尖侧移','最小安全系数','机构质量','估算加工成本']),
'watch':dict(name='计步表',model='Sensor Watch',modes=['表盘显示测温误差','表盘显示平均电流'],
 question='测温更准，要多耗多少电？',
 intro='表要计步、测温，还得尽量多休眠。两版程序的待机电流都是 5.50 微安，差别出在每次醒来后做了多少事。',
 options=['短时唤醒','精细测温'],
 facts=['给测温电路留出 788 微秒稳定时间。','给测温电路留出 1,327 微秒稳定时间。'],
 metrics=[('平均电流','avg_battery_ua','µA',3),('测温误差','ntc_temp_rms_err_c','°C',4),('处理器工作占比','active_wake_duty_pct','%',3)],
 takeaway='B 把测温误差从 0.3514 °C 降到 0.0085 °C，平均电流约为 A 的 2.17 倍。只想记录一天步数时，A 让处理器睡得更久。',
 detail='在相同的仿真输入下运行两版固件。误差取 14 个测试点的均方根，平均电流按一分钟内的工作和休眠情况估算。两版读取计步数据的速度也不同。表盘用来显示测试读数，实际测温精度与电池寿命还受器件和环境影响。',
 special=['唤醒占比','平均电流','测温误差','批量读取耗时','等待同步的开销','程序和内存余量']),
'pedal':dict(name='吉他效果器',model='Guitar Pedal',modes=['踩下开关看静音时长','松开看每批帧数'],
 question='琴声跟手，还是切换更安静？',
 intro='踩下踏板，继电器把原声切到音效。两套程序都能连续处理声音，也都在切换时短暂静音。分别测量拨弦后的延迟和切换瞬间的电压跳变。',
 options=['小批处理','延长静音'],
 facts=['每批 32 帧，切换前后各静音 4 毫秒。','每批 128 帧，切换前静音 8 毫秒，切换后 10 毫秒。'],
 metrics=[('音频往返延迟','audio_roundtrip_latency_ms','ms',2),('切换瞬态','bypass_click_transient_mv','mV',2),('旋钮调节瞬态','pot_zip_transient_mv','mV',2)],
 takeaway='A 让琴声早到 4 毫秒。B 把切换瞬间的电压跳变压低约 77%。要跟紧节拍还是要频繁切换音色，会影响选择。',
 detail='音频采样率 48 kHz。往返延迟按两批音频的时长计算。开关前后的静音时间来自另一项继电器测试，两种时间不能相加。瞬态电压来自仿真，不能直接换算成听到的音量。踏板上的字样用来标示测试参数。',
 special=['每采样点周期数','切换瞬态','音频往返延迟','旋钮调节瞬态','音频芯片启动时间','程序和内存余量'])}

def diagrams(write):
    watch=(root/'case-watch.html').read_text().split('<svg class="watch-object"',1)[1].split('</svg>',1)[0]
    watch='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 350"><rect width="600" height="350" fill="#eeece4"/><defs>'+watch.split('<defs>',1)[1]
    pedal=(root/'assets/img/cases/pedal-thumb.svg').read_text()
    for tag in ('A','B'):
        r=cases['watch'][tag]['readings']
        for extra,txt,val in [('', 'AVG  /  µA', f"{r['avg_battery_ua']:.3f}"),('-open','RMS  /  °C',f"{r['ntc_temp_rms_err_c']:.4f}")]:
            svg=watch.split('<g fill="#23372a"',1)[0]+f'''<g fill="#22372a" text-anchor="middle" font-family="monospace">
            <text x="300" y="140" font-size="22">{txt}</text>
            <path d="M194 149h212" stroke="#2c3a2c" stroke-opacity=".45"/>
            <text x="300" y="207" font-size="51" font-weight="bold">{val}</text></g><path d="M188 73H395L270 272H190Q162 272 162 245V99Q162 73 188 73" fill="url(#sw-shine)"/></svg>'''
            write(art/f'watch{extra}-{tag.lower()}.svg',svg)
        r=cases['pedal'][tag]['readings']
        for extra,label in [('',f"{r['frames']} FR"),('-open',f"{r['before_ms']+r['after_ms']:.0f} ms")]:
            svg=pedal.replace('FX / 01',label)
            if extra:
                svg=svg.replace('translate(400 356)','translate(400 363)').replace('#222823','#94ff92')
            write(art/f'pedal{extra}-{tag.lower()}.svg',svg)

def table(k):
    c=copy[k]
    a,b=cases[k]['A'],cases[k]['B']
    lines=[]
    for group,label in [('design','设计'),('hygiene','疏漏检查')]:
        lhs,rhs=a['credit'][group],b['credit'][group]
        assert lhs.keys()==rhs.keys()
        for code in lhs:
            name=c['special'][int(code[1])-1] if code.startswith('S') else titles[code]
            lines.append(f'<tr><th scope="row">{name}</th><td>{lhs[code]*100:.2f}</td><td>{rhs[code]*100:.2f}</td></tr>')
        lines.append(f'<tr class="tc-sum"><th scope="row">{label}均分 · {len(lhs)} 项</th><td>{mean(lhs.values())*100:.2f}</td><td>{mean(rhs.values())*100:.2f}</td></tr>')
    for d in (a,b):
        assert d['passed']==6 and abs(d['taste']-100*mean(v for g in d['credit'].values() for v in g.values()))<.00001
    return f'''<details class="tc-data"><summary>看测试条件和分项得分</summary>
      <p>{c['detail']}</p>
      <table class="table-mini"><thead><tr><th>按百分制展示</th><th>A · {c['options'][0]}</th><th>B · {c['options'][1]}</th></tr></thead>
      <tbody>{''.join(lines)}</tbody><tfoot><tr><th scope="row">工程品味</th><td>{a['taste']:.2f}</td><td>{b['taste']:.2f}</td></tr></tfoot></table>
      <p>总分按全部计分项的原始精度取平均。<a href="#formula">计算方法</a>　<a href="assets/taste-measurements.json">读数和报告校验值 ↗</a></p></details>'''

def panel(k,full):
    c=copy[k]
    figs=[]
    for tag,name,fact in zip('AB',c['options'],c['facts']):
        r=cases[k][tag]['readings']
        rows=[]
        first,key,unit,n=c['metrics'][0]
        headline=f'<span class="tc-read"><span>{first}</span> <strong>{r[key]:.{n}f}</strong> {unit}</span>'
        for label,key,unit,n in c['metrics'][1:]:
            rows.append(f'<div><dt>{label}</dt><dd>{r[key]:.{n}f} <small>{unit}</small></dd></div>')
        ext='webp' if k in ('pocket','jaws') else 'svg'
        path=f"assets/img/taste/{k}-{{}}{tag.lower()}.{ext}"
        figs.append(f'''<figure>
        <h4><span><b>{tag}</b> {name}</span>{headline}</h4>
        <div class="tc-art"><img src="{path.format('')}" width="1120" height="760" alt="{name}，{fact}">
        <img hidden src="{path.format('open-')}" width="1120" height="760" alt="{name}，{c['modes'][0]}"></div>
        <figcaption>{fact}</figcaption><dl>{''.join(rows)}</dl></figure>''')
    action,undo=c['modes']
    tail=table(k) if full else f'<a class="td-jump" href="taste.html#design-{k}">查看这组的完整分项和测试条件 →</a>'
    return f'''<article id="design-{k}" class="tc-panel" aria-labelledby="tc-{k}">
      <div class="tc-head"><span>{c['model']}　/　两版均通过 6 项必过检查</span>
      <button type="button" hidden data-views="{action}|{undo}">{action}</button></div>
      <h3 id="tc-{k}">{c['question']}</h3><p class="td-context">{c['intro']}</p>
      <div class="tc-pair">{''.join(figs)}</div>
      <p class="td-why">{c['takeaway']}</p>{tail}
    </article>'''

def products(full):
    links=''.join(f'<a href="#design-{k}">{c["name"]}</a>' for k,c in copy.items())
    return f'''<div class="tc-lab"><nav aria-label="选择产品">{links}</nav>
    {''.join(panel(k,full) for k in copy)}</div>'''

def files():
    paths = [art / (k+view+'-'+tag+('.webp' if k in ('jaws','pocket') else '.svg'))
             for k in copy for view in ('','-open') for tag in ('a','b')]
    return {p.name:sha256(p.read_bytes()).hexdigest() for p in paths}
