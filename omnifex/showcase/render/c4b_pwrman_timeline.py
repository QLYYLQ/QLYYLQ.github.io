"""C4 event timeline. Reconstruct interval limits from adjudicated events."""
import json
import panel as P

report = json.loads((P.ROOT / 'assets/case-pwrman.json').read_text())['regrade']
timeline = report['scenario']
ref, opus = (report['results'][k]['readings']['c4'] for k in ('reference', 'opus_2'))
dip, recovery = timeline['dip_s'], timeline['recovery_s']
cap, lift = ref['all_capped_s'], ref['all_back_s']
assert opus['first_capped_s'] is None
W, H = 1600, 1050
im, d = P.canvas(W, H)
P.text(d, (53, 39), 'CASE 04   /   POWER MANIFOLD     ·     C4', 22, P.MUT, 'lat')
P.text(d, (51, 84), f"电压跌下去 {ref['reaction_s']} 秒后，参考解开始限流", 48)
P.text(d, (52, 164), '电压回升后，还得再等 30 秒才可以解除限制。Opus 第二次交卷的程序全程没有限流。', 28, P.MUT)
P.panel(im, (50, 242, 1500, 742))
x0, x1 = 297, 1485


def tx(t):
    return round(x0 + (x1-x0)*t/timeline['end_s'])


def mark(x, y, color):
    d.ellipse((x-9, y-9, x+9, y+9), fill=color)


d.rectangle((tx(dip), 276, tx(recovery), 875), fill=(245, 228, 216))
for time in (0, 5, 15, 25, 35, 45, 52):
    x = tx(time)
    d.line((x, 276, x, 879), fill=P.LINE, width=2)
    P.text(d, (x, 902), f'{time} s', 24, P.MUT, 'mono', 'ma')

P.text(d, (84, 345), '电源电压', 29)
P.text(d, (84, 393), '仿真设定', 23, P.MUT)
d.line([(x0, 345), (tx(dip), 345), (tx(dip), 436), (tx(recovery), 436), (tx(recovery), 418), (x1, 418)], fill=P.INK, width=5)
for x, y, label in ((x0-3, 297, '23.9 V'), (tx(dip)+24, 387, '19.8 V'), (tx(recovery)+24, 369, '20.6 V')):
    P.text(d, (x, y), label, 26, P.INK, 'mono')

for y, label, col in ((557, '参考解', P.GREEN), (803, 'Opus 5.5', P.RED)):
    P.text(d, (84, y-24), label, 30, col)
    P.text(d, (84, y+23), '口 0 的上限', 23, P.MUT)
    P.text(d, (x0+12, y-45), '5 A', 28, col, 'mono')
d.line([(x0, 557), (tx(cap), 557), (tx(cap), 655), (tx(lift), 655), (tx(lift), 557), (x1, 557)], fill=P.GREEN, width=7)
mark(tx(cap), 655, P.GREEN)
mark(tx(lift), 557, P.GREEN)
P.text(d, (tx(cap)+16, 597), f'{cap:.2f} s   降到 3 A', 28, P.GREEN)
P.text(d, (tx(lift)-16, 549), f'{lift:.2f} s   恢复 5 A', 28, P.GREEN, 'cjk', 'ra')
P.text(d, (tx(recovery)+20, 686), f"电压回升后继续限流 {ref['lift_after_recovery_s']:.2f} 秒", 26, P.MUT)
d.line((x0, 803, x1, 803), fill=P.RED, width=7)
P.text(d, (x1-15, 755), '全程没有下调上限', 27, P.RED, 'cjk', 'ra')
P.text(d, (52, 1000), '按仿真记录的事件时刻绘制。电流一栏表示端口承诺的上限，设备实际取电可能更少。', 23, P.MUT)
P.save(im, 'pwrman-02-timeline.png')
