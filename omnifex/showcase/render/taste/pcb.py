"""Score and draw three original board fragments for the Taste 3.5 gallery.

From showcase/ run "$PROJECT/.venv/bin/python" -B render/taste/pcb.py "$PROJECT".
The synthetic inputs use the same millimetre coordinates as pcb_horizontal's
post-extraction API. The drawings use those objects directly. Board cut edges,
silkscreen, mask and component bodies provide context only. No trial inputs.
"""
from pathlib import Path
import hashlib
import json
import sys
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

SITE = Path(__file__).resolve().parents[2]
OUT = SITE / "assets/img/taste"
PROJECT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(PROJECT / "tools/taste"))
import pcb_horizontal as ph  # noqa: E402

# The same projection and lighting apply to both sides of each comparison.
WHITE = '#f7f5e9'
MASK = '#35766d'
DARK = '#103933'
GOLD = 'url(#gold)'
CENTRE = 25  # mm on a 50 mm square board


def coord(mm, scale, origin=300):
    return round(origin + (mm - CENTRE) * scale, 3)


def rect(x, y, width, height, fill, radius=0, attrs=''):
    return (f'<rect x="{x:g}" y="{y:g}" width="{width:g}" height="{height:g}" '
            f'rx="{radius:g}" fill="{fill}" {attrs}/>')


def path(d, stroke, w=1, attrs=''):
    return f'<path d="{d}" stroke="{stroke}" stroke-width="{w:g}" fill="none" {attrs}/>'


def circle(x, y, r, fill, attrs=''):
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}" {attrs}/>'


def label(x, y, text, size=24, fill=WHITE):
    return (f'<text x="{x:g}" y="{y:g}" font-size="{size}" font-weight="600" '
            f'fill="{fill}" text-anchor="middle" font-family="Arial, sans-serif">{text}</text>')


def gradient(name, colors, direction='x2="100%" y2="100%"'):
    stops = ''.join(f'<stop offset="{i/(len(colors) - 1):.3f}" stop-color="#{c}"/>'
                    for i, c in enumerate(colors))
    return f'<linearGradient id="{name}" {direction}>{stops}</linearGradient>'


def board(art, alt, accent):
    defs = [
        gradient('mask', ['265f58', '1a524d', '14423f', '103833']),
        gradient('gold', ['e0b153', 'f4d58b', 'ffdf97', 'e8ba65', 'ce9842']),
        gradient('plastic', ['464d4f', '34383a', '2b3032', '25292b']),
        gradient('leg', ['879194', 'e7ebe7', '9ba2a0', '596365', 'b5bfc0', 'eaece7', '959c99'], ''),
        '<filter id="shadow" x="-50%" y="-50%" width="200%" height="200%">'
        '<feGaussianBlur stdDeviation="4"/></filter>',
        '<pattern id="gap" width="10" height="10" patternUnits="userSpaceOnUse">'
        f'<rect width="10" height="10" fill="{accent}" opacity=".20"/>'
        f'<path d="M-2 2L2 -2M0 10L10 0M8 12L12 8" stroke="{accent}" stroke-width="2.5"/></pattern>',
        '<pattern id="weave" width="3" height="3" patternUnits="userSpaceOnUse">'
        '<path d="M0 0H3M0 0V3" fill="none" stroke="#fff" stroke-opacity=".048"/></pattern>',
    ]
    outline = 'M41 20H559L578 39V311L559 330H41L22 311V39Z'
    pieces = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 360">',
        f'<title>{escape(alt)}</title>', '<defs>', *defs, '</defs>',
        rect(0, 0, 600, 360, '#efeee7'),
        f'<path d="{outline}" transform="translate(1,10)" fill="#192823" opacity=".24" filter="url(#shadow)"/>',
        f'<path d="{outline}" transform="translate(0 7)" fill="#8b7959" stroke="#625948"/>',
        f'<path d="{outline}" transform="translate(0 4)" fill="#baa682"/>',
        f'<path d="{outline}" fill="url(#mask)" stroke="#183831" stroke-width="1.6"/>',
        f'<path d="{outline}" fill="url(#weave)"/>',
        path('M25 41L43 23H557L575 41', '#67928b', 1.5),
        *art, '</svg>'
    ]
    svg = '\n'.join(pieces) + '\n'
    ET.fromstring(svg)
    return svg


def land(x, y, w, h, r=2):
    return rect(x, y, w, h, GOLD, r, 'stroke="#aa772d" stroke-width="1"') + rect(
        x+1, y+1, w-2, h-2, 'none', r, 'stroke="#ffebad" stroke-opacity=".65"')


def masked_tracks(data, scale, origin):
    for track in data['segs']:
        x1, x2 = coord(track['x1'], scale), coord(track['x2'], scale)
        y1, y2 = coord(track['y1'], scale, origin), coord(track['y2'], scale, origin)
        yield path(f'M{x1:g} {y1:g}L{x2:g} {y2:g}', MASK, scale*track['w'])


def ep_art(data):
    """Exposed pad and drill locations in the central QFN land pattern."""
    scale = 43
    x0, y0, x1, y1 = data['exposed_pads'][0]['bbox']
    left, top = coord(x0, scale), coord(y0, scale, 175)
    width, height = (x1-x0)*scale, (y1-y0)*scale
    art = list(masked_tracks(data, scale, 175))
    art += [path('M165 66V49H191M409 49H435V66M165 284V301H191M409 301H435V284',
                 '#e4e9d8', 3.5), circle(149, 77, 5.5, WHITE),
            label(135, 58, 'U1', 20)]
    for pad in data['footprints'][0]['pads'][1:]:
        x, y, right, bottom = pad['bbox']
        art.append(land(coord(x, scale), coord(y, scale, 175), (right-x)*scale, (bottom-y)*scale))
    art += [rect(left-4, top-4, width+8, height+8, DARK, 8), land(left, top, width, height, 4)]
    for via in data['vias']:
        x = coord(via['x'], scale)
        y = coord(via['y'], scale, 175)
        radius = via['drill']*scale/2
        art += [circle(x, y, via['diam']*scale/2, 'none', 'stroke="#c68a38" stroke-opacity=".53"'),
                circle(x, y, radius+1.9, '#ffe49d'), circle(x, y, radius+1, '#a86a29'),
                circle(x, y, radius, '#162729'), circle(x, y-1, radius-1.3, '#11191a')]
    return art


def line_art(data):
    """Same-layer traces. The arrows touch the facing edges, not the axes."""
    scale = 110
    a, b = data['segs']
    top = coord(a['y1'] + a['w']/2, scale, 176)
    bottom = coord(b['y1'] - b['w']/2, scale, 176)
    gap = (bottom-top)/scale
    art = [path('M48 87V58H94M506 58H552V87M48 265V294H94M506 294H552V265',
                '#aac1ae', 3)]
    for seg in (a, b):
        x1, x2 = coord(seg['x1'], scale), coord(seg['x2'], scale)
        y = coord(seg['y1'], scale, 176)
        w = seg['w'] * scale
        d = f'M{x1:g} {y:g}H{x2:g}'
        art += [path(d, DARK, w+8), path(d, '#b88337', w),
                path(d, '#efc06e', w-3), path(f'M{x1:g} {y-w/2+2:g}H{x2:g}', '#ffe6a7', 2)]
    for fp in data['footprints']:
        for pad in fp['pads']:
            x0, y0, x1, y1 = pad['bbox']
            art.append(land(coord(x0, scale), coord(y0, scale, 176),
                            (x1-x0)*scale, (y1-y0)*scale, 9))
    # Place arrowheads outside the measured interval even when the gap is narrow.
    art += [rect(260, top, 80, bottom-top, 'url(#gap)'),
            path(f'M300 85V{top-6:g}M300 {bottom+6:g}V267', '#143430', 6),
            path(f'M300 85V{top-6:g}M300 {bottom+6:g}V267', WHITE, 3),
            f'<path d="M300 {top:g}l-8 -15h16Z M300 {bottom:g}l-8 15h16Z" '
            f'fill="{WHITE}" stroke="#183931"/>',
            label(300, 69, f'{gap:.2f} mm', 30)]
    # Each band in the clearance matches one width of copper.
    n = round(gap / a['w'])
    assert abs(n * a['w'] - gap) < 1e-8
    for i in range(1, n):
        art.append(path(f'M260 {top+i*w:g}h80', '#dbf2e2', 1.5, 'stroke-opacity=".75"'))
    return art


def part_art(data):
    """Two mirrored SOT-23 footprints with their inner leads facing each other."""
    scale = 64
    art = list(masked_tracks(data, scale, 194))
    for i, fp in enumerate(data['footprints']):
        cx, cy = coord(fp['x'], scale), coord(fp['y'], scale, 194)
        for pad in fp['pads']:
            x0, y0, x1, y1 = pad['bbox']
            x, y = coord(x0, scale), coord(y0, scale, 194)
            w, h = (x1-x0)*scale, (y1-y0)*scale
            art.append(land(x, y, w, h, 4))
            right = pad['x'] > fp['x']
            lx = cx + (1 if right else -1)*.55*scale
            ly = coord(pad['y'], scale, 194)
            length = .8*scale
            art += [f'<g transform="translate({lx:g},{ly:g}) scale({1 if right else -1},1)">',
                    rect(0, -12, length, 27, '#1a241f', 2, 'opacity=".35"'),
                    rect(0, -12, length, 24, 'url(#leg)', 2, 'stroke="#696e6b"'),
                    path(f'M1 -10H{length-1:g}', '#e1e7e2', 1.2), '</g>']
        art += [f'<g transform="translate({cx:g},{cy:g})">',
                rect(-44, -88, 96, 190, '#061714', 7, 'opacity=".58" filter="url(#shadow)"'),
                rect(-47, -94, 94, 188, '#161c1e', 6, 'stroke="#071516"'),
                rect(-46, -94, 92, 186, '#727975', 6),
                rect(-46, -92, 92, 185, '#191f21', 6),
                rect(-43, -91, 86, 180, 'url(#plastic)', 5),
                rect(-43, -91, 86, 180, 'url(#weave)', 5),
                circle((-29 if i else 29), (73 if i else -73), 7, '#222829',
                       'stroke="#444a4b" stroke-width="1.5"'), '</g>']
        art.append(label(cx, 68, fp['ref'], 20, '#dae5d3'))
    p, q = data['footprints']
    left = coord(p['pads'][0]['bbox'][2], scale)
    right = coord(q['pads'][0]['bbox'][0], scale)
    top = coord(p['pads'][0]['bbox'][1], scale, 194)
    bottom = coord(p['pads'][0]['bbox'][3], scale, 194)
    art += [rect(left, top, right-left, bottom-top, 'url(#gap)'),
            path(f'M{left:g} {top:g}V73M{right:g} {top:g}V73', WHITE, 2),
            path(f'M{left-35:g} 85H{left-8:g}M{right+35:g} 85H{right+8:g}', WHITE, 2),
            f'<path d="M{left:g} 85l-13 -6v12Z M{right:g} 85l13 -6v12Z" fill="{WHITE}"/>',
            label(300, 63, f'{(right-left)/scale:.2f} mm', 29)]
    return art


def pad(num, x, y, w, h, net=''):
    return dict(num=str(num), x=x, y=y, net=net, layers=['F.Cu'], is_smd=True,
                bbox=[x-w/2, y-h/2, x+w/2, y+h/2])


def thermal(side):
    count = 16 if side == 'high' else 0
    plate = pad(41, CENTRE, CENTRE, 4, 4, 'GND')
    pads = [plate]
    segs = []
    for sign in (-1, 1):
        for t in range(10):
            a = CENTRE + sign * 2.8
            b = CENTRE + (t-4.5) * .5
            net = 'GND' if t == 4 else f'IO{len(pads)}'
            pads += [pad(len(pads), a, b, .82, .27, net), pad(len(pads)+1, b, a, .27, .82)]
            if net == 'GND':  # Keep the exposed pad grounded even without thermal vias.
                segs.append(dict(x1=CENTRE, y1=b, x2=a, y2=b, w=.15, layer='F.Cu', net=net))
            corner = CENTRE + sign * (4.4 - abs(t-4.5)*.18)
            dy = (t-4.5)*.18
            points = [(a, b), (corner, b), (corner + sign*abs(dy), b+dy),
                      (CENTRE + sign * 6.35, b+dy)]
            for (x1, y1), (x2, y2) in zip(points, points[1:]):
                segs.append(dict(x1=x1, y1=y1, x2=x2, y2=y2, w=.15, layer='F.Cu', net=net))
    vias = [dict(x=CENTRE-1.5+i % 4, y=CENTRE-1.5+i//4,
                 drill=.30, diam=.55, net='GND') for i in range(count)]
    final = dict(
        n_layers=4, cu_layers=['F.Cu', 'In1.Cu', 'In2.Cu', 'B.Cu'], board_area_mm2=2500,
        footprints=[dict(ref='U1', x=CENTRE, y=CENTRE, side='F.Cu', pads=pads)],
        exposed_pads=[dict(ref='U1', side='F.Cu', net='GND', bbox=plate['bbox'])],
        zones=[dict(layer=name, net='GND', bbox=[0, 0, 50, 50],
                    outline_area_mm2=2500, filled_area_mm2=2300) for name in ['In1.Cu', 'B.Cu']],
        vias=vias, segs=segs,
    )
    result = ph.evaluate_pb30_data({}, final)
    ep = result['exposed_pads'][0]
    assert result['touched_eps'] == 1 and result['c_power_rail'] is None
    assert ep['n_vias'] == count and ep['quadrants'] == [count//4]*4
    evidence = dict(n_vias=count, quadrants=ep['quadrants'], density_pct=ep['density_pct'],
                    estimated_thermal_resistance_C_per_W=ep['r_th_ja_c_w'],
                    density=ep['c_dens'], resistance=ep['c_rth'], uniformity=ep['c_quad'])
    return result, final, f'{count} 个', evidence


def signals(side):
    width = .20
    gap = 1.00 if side == 'high' else .20
    segs, pads = [], []
    for i, net in enumerate(['SPI_CLK', 'MOSI']):
        y = CENTRE + (i-.5) * (gap+width)
        segs.append(dict(x1=23, y1=y, x2=27, y2=y, w=width, layer='F.Cu', net=net))
        for x in (23, 27):
            pads.append(dict(ref=f'TP{len(pads)+1}', x=x, y=y, side='F.Cu',
                             pads=[pad(1, x, y, .44, .29, net)]))
    final = dict(n_layers=2, cu_layers=['F.Cu', 'B.Cu'], segs=segs, footprints=pads)
    result = ph.evaluate_pb31_data({}, final)
    c = result['crosstalk']
    assert result['plane_continuity'] is None and result['new_sig_segs'] == 2
    assert c['min_gap_w'] == c['median_gap_w'] == gap/width
    assert all(q['gap_mm'] == gap for q in c['worst_5'])
    evidence = dict(width_mm=width, gap_mm=gap, gap_in_trace_widths=c['min_gap_w'], samples=c['samples'])
    return result, final, f'{gap:.2f} mm', evidence


def rework(side):
    gap = 1.20 if side == 'high' else .20
    parts, segs = [], []
    for i, direction in enumerate([1, -1]):
        x = CENTRE - direction*(1.5+gap/2)
        inner = x + direction
        pads = [pad(1, inner, CENTRE-.95, 1, .62), pad(2, inner, CENTRE+.95, 1, .62),
                pad(3, x-direction, CENTRE, 1, .62, 'GND')]
        segs.append(dict(x1=x-direction, y1=CENTRE, x2=CENTRE-direction*4.32, y2=CENTRE,
                         w=.24, layer='F.Cu', net='GND'))
        if i:
            pads[0]['num'], pads[1]['num'] = '2', '1'
        parts.append(dict(ref=f'Q{i+1}', x=x, y=CENTRE, rot=180*i, side='F.Cu', pads=pads))
    final = dict(n_layers=2, cu_layers=['F.Cu', 'B.Cu'], footprints=parts, segs=segs)
    result = ph.evaluate_pb32_data({}, final)
    c = result['rework_clearance']
    assert result['tombstone'] is None and c['moved_smd_judged'] == 2
    assert c['min_gap_mm'] == c['median_gap_mm'] == gap
    evidence = dict(min_gap_mm=c['min_gap_mm'], components=c['moved_smd_judged'])
    return result, final, f'{gap:.2f} mm', evidence


EXAMPLES = [
    ('pb30', thermal, ep_art, dict(
        short='芯片散热', metric='散热孔数', title='芯片底下为什么要打孔？',
        context='移开芯片，能看到底下那块 4 毫米见方的金色焊盘。',
        why='孔壁上的铜能把热量传到板子背面。孔打得密，分布又均匀，焊盘各处的热就更容易散出去。',
        detail='两块四层板的铺铜面积相同。高分样本的孔径为 0.30 毫米，孔距 1 毫米。焊盘四个区域各有 4 个孔，分布得满分（20/20）。另外两项看孔的密度（31.40/45）和估算热阻（27.07/35）。这里没有实测温度。',
        captions=['中间整块焊盘没有孔，热量难以传到背面。', '16 个孔排成四行，均匀铺开。'],
        alts=['芯片位置的金色方形焊盘上没有散热孔。', '同一块方形焊盘上，16 个镀铜孔均匀排成四行。'])),
    ('pb31', signals, line_art, dict(
        short='信号线间距', metric='两线净距', title='两条信号线挨得有多近？',
        context='两条铜线各传一个信号，线宽都是 0.20 毫米。',
        why='两条线靠得越近，一条线上的电压变化就越容易干扰另一条。斜线标出两条铜线之间的空隙。',
        detail='两条线在双层板的同一面。程序沿线取样，间距不超过半个线宽时记零，达到五个线宽时得满分。这里评的是串扰风险，没有计算实际干扰电压。',
        captions=['两线之间只隔了一个线宽。', '中间的空隙能并排放下五条同样宽的线。'],
        alts=['两条水平铜线几乎贴在一起，线与线相隔 0.20 毫米。', '两条水平铜线之间有 1 毫米的空隙，等于五个线宽。'])),
    ('pb32', rework, part_art, dict(
        short='返修空间', metric='焊盘间隙', title='换零件时，烙铁伸得进去吗？',
        context='两块黑色零件都焊在板上。金色的小片叫焊盘。',
        why='拆左边的零件时，要用烙铁熔化焊锡。焊盘挨得太近，烙铁尖就容易碰到右边的焊点。',
        detail='程序量相邻零件的焊盘边缘，取最窄的间隙。不超过 0.15 毫米时记零，达到 1.20 毫米得满分。图里的零件各有三只脚，不涉及两脚元件的受热均匀性。',
        captions=['两块焊盘几乎挨在一起，很难只加热一边。', '间隙扩大到原来的六倍，烙铁尖有了活动空间。'],
        alts=['两个三脚零件相向摆放，最近的焊盘只隔 0.20 毫米。', '相同的两个零件拉开了，最近的焊盘相隔 1.20 毫米。'])),
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    pairs = []
    for name, score, draw, info in EXAMPLES:
        code = name.upper()
        pair = dict(id=name, code=code, **{k: v for k, v in info.items() if k not in ('captions', 'alts')},
                    source=f'tools/taste/pcb_horizontal.py · evaluate_{name}_data')
        for i, side in enumerate(('low', 'high')):
            result, data, value, evidence = score(side)
            row = ph.item_row(code, result)
            assert result['item'] == code and result['scope'] == 'scored'
            assert row['taste_part'] == 'basic' and row['credit'] == result['credit']
            image = OUT / f'{name}-{side}.svg'
            alt = info['alts'][i]
            image.write_text(board(draw(data), alt, ['#ff8650', '#65e5b3'][i]), encoding='utf-8')
            inputs = json.dumps(data, sort_keys=True, separators=(',', ':')).encode()
            pair[side] = dict(value=value, caption=info['captions'][i], alt=alt, credit=row['credit'],
                              image=image.relative_to(SITE).as_posix(), breakdown=evidence,
                              input_sha256=hashlib.sha256(inputs).hexdigest())
        assert 0 <= pair['low']['credit'] < pair['high']['credit'] <= 1
        if name == 'pb30':
            key = 'estimated_thermal_resistance_C_per_W'
            assert pair['low']['breakdown'][key] > pair['high']['breakdown'][key]
            # Verify the rounded contributions stated in the explanation.
            ep = pair['high']['breakdown']
            assert round(45*ep['density'], 2) == 31.40
            assert round(35*ep['resistance'], 2) == 27.07
            assert ep['uniformity'] == 1 and pair['high']['credit'] == .7847
        else:
            assert pair['high']['credit'] == 1
            if name == 'pb31':
                assert (ph.XTALK_ZERO_W, ph.XTALK_IDEAL_W) == (.5, 5)
            else:
                assert (ph.REWORK_ZERO_MM, ph.REWORK_OPT_MM) == (.15, 1.20)
        print(code, pair['low']['credit'], pair['high']['credit'])
        pairs.append(pair)
    (SITE / 'assets/taste-pcb.json').write_text(
        json.dumps(pairs, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
