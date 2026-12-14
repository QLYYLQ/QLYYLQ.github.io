"""Power Manifold C1–C3. Plot only the measured currents and sensor counts."""
import json
import panel as P

report = json.loads((P.ROOT / 'assets/case-pwrman.json').read_text())['regrade']['results']
R, O = (report[k]['readings'] for k in ('reference', 'opus_2'))
colors = P.GREEN, P.RED
labels = '参考解', 'Opus 5.5 第二次'
sets = R, O
W, H = 1600, 1150
im, d = P.canvas(W, H)
P.text(d, (53, 39), 'CASE 04   /   POWER MANIFOLD     ·     C1 – C3', 22, P.MUT, 'lat')
P.text(d, (51, 84), '一上电，六个口里有五个报高了', 48)
P.text(d, (52, 164), '六个充电口共用一路电源。电压降到 20 V 以下时，每个口最多只能向设备承诺 3 A。', 28, P.MUT)

for x, label, data, col in zip((50, 816), labels, sets, colors):
    P.panel(im, (x, 238, 734, 190))
    d.rectangle((x, 238, x+8, 428), fill=col)
    P.text(d, (x+33, 268), label, 29, col)
    P.text(d, (x+33, 329), '40 秒内读取电压', 28)
    P.text(d, (x+660, 325), f"{data['adc_reads_40_s']:,}", 58, col, 'mono', 'ra')
    P.text(d, (x+670, 343), '次', 28, col)
    P.text(d, (x+33, 379), '固件含采样代码' if data['elf_has_adc_init'] else '固件缺少采样代码', 22, P.MUT)

P.panel(im, (50, 459, 1500, 637))
P.text(d, (83, 493), '19.5 V 启动时，充电口第一次报出的电流', 30)
for x, label, col in zip((990, 1195), labels, colors):
    d.rectangle((x, 498, x+24, 522), fill=col)
    P.text(d, (x+38, 495), label, 25, col)


def plot(draw, left, right, base, step, bar, size):
    upper = base - 5*step
    for a in range(6):
        y = base - step*a
        draw.line((left, y, right, y), fill=P.LINE, width=2)
        P.text(draw, (left-18, y), f'{a} A', size, P.MUT, 'mono', 'rm')
    for n in range(6):
        mid = round(left + (n+0.5)*(right-left)/6)
        P.text(draw, (mid, base+size), f'口 {n}', size+1, P.INK, 'cjk', 'ma')
        for x, data, col in zip((mid-bar-3, mid+3), sets, colors):
            value = data['first_ma'][n] / 1000
            y = int(base - step*value)
            draw.rectangle((x, y, x+bar, base), fill=col)
            P.text(draw, (x+bar/2, y+size*0.55), f'{value:g}', size+3, P.WHITE, 'mono', 'ma')
    for x in range(left, right, 17):
        y = base - step*3
        draw.line((x, y, x+9, y), fill=P.INK, width=3)


plot(d, 164, 1496, 957, 73, 63, 26)
P.text(d, (83, 1038), '虚线标出 3 A 上限。口 1 原来就设在 2 A，两个程序都保留了这个设置。', 25, P.MUT)
P.save(im, 'pwrman-01-elf-and-adc.png')

thumb, d = P.canvas(800, 500)
P.text(d, (35, 27), '19.5 V 上电时，各口承诺的电流', 31)
for x, label, col in zip((38, 243), labels, colors):
    d.rectangle((x, 90, x+19, 109), fill=col)
    P.text(d, (x+32, 87), label, 22, col)
P.text(d, (763, 86), '上限 3 A', 24, P.INK, 'cjk', 'ra')
plot(d, 94, 763, 414, 51, 36, 20)
P.save(thumb, 'thumb-pwrman-01.png', 800)
