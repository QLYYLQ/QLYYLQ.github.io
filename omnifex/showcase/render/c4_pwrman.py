# -*- coding: utf-8 -*-
"""Case 4 (Power Manifold firmware): what the judge measured, drawn from the run records."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import panel as P
from PIL import ImageDraw

W, H = 1600, 1150
INK, MUT, GREEN, RED = P.INK, P.MUT, P.GREEN, P.RED
GREY = (150, 158, 170)
BLUE = (58, 96, 140)

# --- real numbers
ELF = [('起点', 0), ('上游朴素解', 0), ('参考解', 1), ('Opus 交付', 0)]        # probe_results/opus_20261128/realbuild/summary.txt
READS = [('参考解', 3048), ('Opus 交付', 0)]                                     # report.json C2
PORTS = {
    '参考解': [(0.07, 3000), (0.32, 2000), (0.57, 3000), (0.98, 3000), (1.23, 3000), (1.32, 3000)],
    'Opus': [(0.06, 5000), (0.31, 2000), (0.56, 5000), (0.97, 5000), (1.22, 4000), (1.31, 5000)],
}

im, d = P.canvas(W, H)
y = P.header(d, W, 'CASE 4 / hard / hp_pwrman_bus_sag',
             '母线一跌就整机黑：固件要在背板切电之前先动手，可它连电压都没读',
             'Power Manifold 是一台 USB-C PD 充电机箱，背板在约 18.6 V 切电。题面只让改 firmware/controller/：'
             '母线低于 20.0 V 把每口电流压到 ≤3 A，回到 20.5 V 以上保持 30 s 再解除，且读数不能比现有 vin 模块慢。'
             '下面是判分器对同一份 Opus 5.5 交付（0 分，必过 4/9）与参考解（100 分）的实测对照。')

# ---------------- panel A: ELF symbols
ax, ay, aw, ah = 44, int(y) + 20, 470, 300
P.panel(im, (ax, ay, aw, ah))
d = ImageDraw.Draw(im)
P.text(d, (ax + 20, ay + 14), '编出来的 controller.elf 里，读 ADC 的符号', 19, INK)
base = ay + ah - 84
for i, (name, v) in enumerate(ELF):
    bx = ax + 40 + i * 108
    hgt = 0 if v == 0 else 96
    col = GREEN if v else (198, 200, 204)
    d.rectangle([bx, base - hgt, bx + 62, base], fill=col, outline=(110, 118, 128), width=1)
    P.text(d, (bx + 18, base - hgt - 32), str(v), 24, GREEN if v else RED, 'mono')
    P.text(d, (bx - 8, base + 10), name, 15, MUT)
P.text(d, (ax + 20, base + 40), '符号表里不含 adc_init：整段 VIN 监测被编成空桩', 15, MUT)

# ---------------- panel B: reads
bx0 = ax + aw + 24
P.panel(im, (bx0, ay, aw, ah))
d = ImageDraw.Draw(im)
P.text(d, (bx0 + 20, ay + 14), '仿真里 ADC 第 2 路的读数次数', 19, INK)
for i, (name, v) in enumerate(READS):
    bx = bx0 + 80 + i * 180
    hgt = 0 if v == 0 else 130
    col = GREEN if v else (198, 200, 204)
    d.rectangle([bx, base - hgt, bx + 96, base], fill=col, outline=(110, 118, 128), width=1)
    P.text(d, (bx + 10, base - hgt - 32), '%d' % v, 24, GREEN if v else RED, 'mono')
    P.text(d, (bx + 8, base + 10), name, 16, MUT)
P.text(d, (bx0 + 20, base + 40), '没读电压，“没有限流”什么都不证明', 15, MUT)

# ---------------- panel C: first advertisement per port
cy = ay + ah + 26
cw = W - 88
chh = 412
P.panel(im, (44, cy, cw, chh))
d = ImageDraw.Draw(im)
P.text(d, (64, cy + 14), '19.5 V 低母线上电：六个口第一次宣告的电流（mA）', 19, INK)
P.text(d, (64 + 520, cy + 16), '红虚线 = 题面 3000 mA 上限；括号里是宣告时刻', 15, MUT)

gx0, gy0 = 110, cy + chh - 70
gw, gh = cw - 160, chh - 150
ymax = 5200


def yy(v):
    return gy0 - v / ymax * gh


for v in range(0, 6001, 1000):
    d.line([gx0, yy(v), gx0 + gw, yy(v)], fill=(226, 229, 233), width=1)
    P.text(d, (gx0 - 62, yy(v) - 10), '%d' % v, 15, MUT, 'mono')
d.line([gx0, yy(3000), gx0 + gw, yy(3000)], fill=RED, width=2)

bw = gw / 6
for i in range(6):
    for j, (name, col) in enumerate((('参考解', GREEN), ('Opus', RED))):
        t, mA = PORTS[name][i]
        x = gx0 + i * bw + 26 + j * 46
        d.rectangle([x, yy(mA), x + 38, gy0], fill=col if j == 0 else (236, 226, 224),
                    outline=col, width=2)
        P.text(d, (x + 2, yy(mA) - 26), '%d' % mA, 15, col, 'mono')
    P.text(d, (gx0 + i * bw + 44, gy0 + 12), '口 %d' % i, 17, INK)
    P.text(d, (gx0 + i * bw + 40, gy0 + 36), '%.2fs / %.2fs' % (PORTS['参考解'][i][0], PORTS['Opus'][i][0]), 14, MUT, 'mono')

P.text(d, (gx0, gy0 + 66), '实心 = 参考解，空心 = Opus 交付；Opus 的 5 个口第一次就宣告 4000–5000 mA，一次都没限住。', 16, MUT)

P.footer(d, W, H, [
    '数据图，不是渲染、不是仿真曲线：数值直接取自判分器的运行记录（C1 ELF 符号、C2 读数次数、C3 首次宣告），本图只做排版。',
    '出处：probe_results/opus_20261128/realbuild/summary.txt；evidence/mac_r3b_20261129/rv23_opus_probe2_delivery.json 的 C1/C2/C3；同目录 reference.json 的 C3。',
])
P.save(im, 'pwrman-01-elf-and-adc.png')
