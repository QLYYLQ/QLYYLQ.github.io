# -*- coding: utf-8 -*-
"""Four homepage-card thumbnails in one house style, plus a 2x2 contact sheet."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import panel as P
from PIL import Image, ImageDraw

CASES = Path(__file__).resolve().parents[1] / 'assets/img/cases'

W, TH = 800, 500
CARDS = [
    ('hackberry-01-ref-vs-opus.png', (44, 300, 792, 820), 'CASE 1 · hard · 机构 / 多件装配',
     'HACKberry 义手：三指各自停住', '压紧力比 3.27×（红线 1.3）', P.RED),
    ('epaper-01-v1-vs-v2.png', (820, 270, 1568, 700), 'CASE 2 · mid · 板壳联动',
     '墨水屏记录仪换屏换电池', '窗口切进有效区 1.475 mm', P.RED),
    ('pifinder-01-ref-vs-neon.png', (820, 270, 1568, 890), 'CASE 3 · hard · 光学 / 热 / 装配',
     'PiFinder 找星相机光学罩', '外壁 0.885 mm（要 1.00）', P.RED),
    ('pwrman-01-elf-and-adc.png', (44, 620, 1556, 1030), 'CASE 4 · hard · 固件 / 电源',
     'Power Manifold 母线跌落限流', 'ADC 读数 0 次（参考解 3048）', P.RED),
]


def crop_fill(path, box, size):
    im = Image.open(path).convert('RGB').crop(box)
    tw, th = size
    sc = max(tw / im.width, th / im.height)
    im = im.resize((int(im.width * sc + 0.5), int(im.height * sc + 0.5)), Image.LANCZOS)
    x = (im.width - tw) // 2
    y = (im.height - th) // 2
    return im.crop((x, y, x + tw, y + th))


thumbs = []
for name, box, kicker, title, stat, col in CARDS:
    im, d = P.canvas(W, TH)
    pic = crop_fill(str(CASES / name), box, (W, 300))
    im.paste(pic, (0, 0))
    d.rectangle([0, 0, W - 1, 299], outline=(220, 224, 229), width=1)
    P.text(d, (28, 316), kicker, 15, P.MUT)
    P.text(d, (28, 342), title, 30, P.INK)
    P.text(d, (28, 400), stat, 21, col)
    d.line([28, 452, W - 28, 452], fill=(214, 218, 223), width=1)
    P.text(d, (28, 462), 'omnifex · 参考解 vs 模型交付', 15, P.MUT)
    out = CASES / ('thumb-' + name.split('-')[0] + '-' + name.split('-')[1] + '.png')
    im.save(out, 'PNG', optimize=True)
    thumbs.append(im)
    print('wrote', out, im.size, '%.0f KB' % (out.stat().st_size / 1024))

# 2x2 contact sheet 1600x1000
sheet = Image.new('RGB', (1600, 1012), P.BG)
for i, im in enumerate(thumbs):
    sheet.paste(im, (0 if i % 2 == 0 else 800, 0 if i < 2 else 506))
P.save(sheet, 'thumb-sheet.png')
