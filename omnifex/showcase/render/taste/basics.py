"""Five isolated Taste examples drawn from generated geometry.

Run from showcase with the research Python and KiCad 10.0.7:
    "$PROJECT/.venv/bin/python" -B render/taste/basics.py "$PROJECT"

Set KICAD_PYTHON to the interpreter with pcbnew on other systems. All PCBs are
built in temporary directories. The two panel openings use idealised outlines.
These fixtures do not belong to a submission or to a benchmark task.
"""
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

import numpy as np

SITE = Path(__file__).resolve().parents[2]
ASSETS = SITE / 'assets'
SCORES = Path(sys.argv[1]).resolve() / 'tools/taste'
sys.path[:0] = [str(SCORES), str(SCORES/'extra')]
import jb_rules as joint
import jb_case as profile
import pcb_basic as pcb
import taste_rows as taste

KICAD = os.getenv('KICAD_PYTHON', '/Applications/KiCad/KiCad.app/Contents/Frameworks/'
                  'Python.framework/Versions/Current/bin/python3')


def digest(blob):
    return sha256(blob.encode('utf-8')).hexdigest()


def measure(script, *boards):
    with tempfile.TemporaryDirectory() as tmp:
        paths = []
        for idx, board in enumerate(boards):
            path = Path(tmp)/f'board-{idx}.kicad_pcb'
            path.write_text(board, encoding='utf-8')
            paths.append(path)
        out = Path(tmp)/'geometry.json'
        p = subprocess.run([KICAD, '-I', '-B', SCORES/script, *paths, out],
                           capture_output=True, text=True, timeout=60)
        if p.returncode or not out.exists():
            raise RuntimeError(p.stderr)
        report = json.loads(out.read_text())
        assert 'error' not in report, report.get('error')
        return report


def board(width, height, geometry, thickness=1.6):
    return f"""(kicad_pcb (version 20240108) (generator "pcbnew")
(general (thickness {thickness}))
(layers (0 "F.Cu" signal) (31 "B.Cu" signal)
 (34 "B.Paste" user "B.Paste") (35 "F.Paste" user "F.Paste")
 (37 "F.SilkS" user "F.Silkscreen") (38 "B.Mask" user "B.Mask")
 (39 "F.Mask" user "F.Mask") (44 "Edge.Cuts" user "Edge.Cuts")
 (49 "F.Fab" user "F.Fab"))
(net 0 "") (net 1 "SIG")
(gr_rect (start 0 0) (end {width} {height}) (stroke (width 0.05) (type default))
 (fill none) (layer "Edge.Cuts"))
{geometry}
)
"""


def contact(index, x, y, width, height, shape='circle', side='F'):
    return f"""(footprint "Demo:Contact" (layer "{side}.Cu") (at {x} {y})
(fp_text reference "TP{index}" (at 0 0) (layer "F.SilkS") hide
 (effects (font (size 1 1) (thickness .15))))
(pad "1" smd {shape} (at 0 0) (size {width} {height})
 (layers "{side}.Cu" "{side}.Paste" "{side}.Mask") (net 1 "SIG")))
"""


def tracks(points, width, layer='F.Cu'):
    return ''.join(f'(segment (start {x} {y}) (end {x2} {y2}) (width {width}) '
                   f'(layer "{layer}") (net 1))\n'
                   for (x, y), (x2, y2) in zip(points, points[1:]))


def pcb_score(code, start, final):
    raw = measure('pcb_measure.py', start, final)
    c, _ = pcb.credits(raw, {}, {})[code]
    rows = pcb.basic_rows(raw, {}, {'applicable': {code: True}})
    row, = [r for r in rows if r['taste_item'] == code]
    assert c is not None and math.isclose(row['credit'], c, abs_tol=0.00005)
    return c, raw


def joint_score(code, result):
    row, = joint.rows({code: result})
    assert row['taste_item'] == code and result['credit'] == row['credit']
    return row['credit']


def gradient(name, *cols, axis='x'):
    xy = {'x': 'x2="1" y2="0"', 'y': 'x2="0" y2="1"', 'xy': 'x2="1" y2="1"'}[axis]
    stops = ''.join(f'<stop offset="{i/(len(cols)-1):.3f}" stop-color="#{v}"/>' for i,v in enumerate(cols))
    return f'<linearGradient id="{name}" {xy}>{stops}</linearGradient>'


def drawing(items, defs=''):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 360">
<defs>
{defs}
</defs>
<rect width="600" height="360" fill="#efeee7"/>
{items}
</svg>
"""


def sample(code, good, value, caption, alt, credit, svg, **facts):
    filename = f'assets/img/taste/{code.lower()}-{"high" if good else "low"}.svg'
    file = SITE/filename
    file.parent.mkdir(exist_ok=True, parents=True)
    ET.fromstring(svg)
    file.write_text(svg, encoding='utf-8')
    return dict(value=value, caption=caption, alt=alt, credit=credit, image=filename, inputs=facts)


def pair(code, title, short, context, why, detail, source, metric, make_side):
    low, high = make_side(False), make_side(True)
    assert 0 <= low['credit'] < high['credit'] <= 1
    assert taste.is_hygiene_item(code) == (code in {'JB02', 'PB07'})
    return dict(id=code.lower(), code=code, title=title, short=short, context=context, why=why,
                detail=detail, source=source, metric=metric, low=low, high=high)


def ink(good):
    return '#147457' if good else '#c3431c'


def board_defs():
    return '\n'.join([
        gradient('pcb', '34655a', '214b43', '1e423b', axis='xy'),
        gradient('gold', 'ba8a39', 'f3d68c', 'ffecae', 'd6a956', axis='xy'),
        gradient('steel', '80878a', 'eff2ed', 'b0b7b5', 'e7e9e3', '7f8a86', axis='xy')
    ])


def blank_board():
    # 26 × 14 mm panel. Uniform scale of 20 SVG units/mm.
    return """<rect x="45" y="48" width="520" height="280" fill="#182823" opacity=".13"/>
<rect x="40" y="44" width="520" height="280" fill="#766844"/>
<rect x="40" y="40" width="520" height="280" fill="url(#pcb)"/>
<path d="M41 319V41H559" fill="none" stroke="#6d8a7b" stroke-width="2"/>"""


# JB02. The marked switch and its pads are extracted by KiCad in each position.
def switch_board(x, label):
    pads = ''.join(f'(pad "{idx}" smd rect (at {px} {py}) (size 1.8 1.5) '
                   '(layers "F.Cu" "F.Paste" "F.Mask"))\n'
                   for idx, (px, py) in enumerate([(-3.6,-2),(-3.6,2),(3.6,-2),(3.6,2)],1))
    return board(26, 14, f"""(footprint "Demo:Switch" (layer "F.Cu") (at {x} 5.6)
(fp_text reference "SW1" (at 0 0) (layer "F.SilkS") hide
 (effects (font (size 1 1) (thickness .15))))
(fp_rect (start -3 -3) (end 3 3) (stroke (width .05) (type default))
 (fill none) (layer "F.Fab"))
{pads})
(gr_text "RESET" (at {label} 11.4) (layer "F.SilkS")
 (effects (font (size 1.65 1.65) (thickness .27))))""")


def reset_art(raw, good):
    part, = raw['parts']
    x = 40+20*part['x']
    y = 40+20*part['y']
    label, = raw['silk']
    x0,y0,x1,y1 = label['bb']
    tx,ty = 40+10*(x0+x1), 40+10*(y0+y1)
    length = (x1-x0)*20
    pads = ''.join(f'<g transform="translate({40+20*p["x"]} {40+20*p["y"]})">'
                   '<rect x="-18" y="-15" width="36" height="30" rx="2" fill="url(#gold)"/>'
                   '<rect x="-16" y="-9" width="32" height="18" rx="3" fill="url(#steel)"/></g>'
                   for p in part['pads'])
    pins = ''.join(f'<circle cx="{ix}" cy="{iy}" r="7" fill="#343a3b" stroke="#f4f2e8" stroke-width="1.4"/>'
                   for ix in (-43,43) for iy in (-43,43))
    defs = board_defs()+gradient('switch', '515456','232526','0f1315',axis='xy')
    return drawing(f"""{blank_board()}
<g fill="none" stroke="#d1dad0" stroke-width="2" opacity=".5" stroke-dasharray="7 8">
 <rect x="120" y="92" width="120" height="120" rx="6"/>
</g>
<path d="M164 152H311m-14 -13 14 13 -14 13" fill="none" stroke="#ccd8ca" stroke-linecap="round" stroke-linejoin="round" stroke-width="4"/>
{pads}
<g transform="translate({x} {y})">
 <rect x="-56" y="-53" width="120" height="120" rx="8" fill="#101c19" opacity=".56"/>
 <rect x="-60" y="-60" width="120" height="120" rx="8" fill="url(#steel)" stroke="#202624" stroke-width="3"/>
 <path d="M-56 45V-52H54" fill="none" stroke="#fcfffa" opacity=".7" stroke-width="2"/>
 {pins}
 <circle r="41" fill="#14181a" stroke="#f0f3ed" stroke-width="2"/>
 <circle cy="4" cx="1" r="35" fill="#0c1111"/>
 <circle r="34" fill="url(#switch)" stroke="#090e10" stroke-width="2"/>
 <path d="M-29 -7A30 30 0 0 1 16 -25" fill="none" stroke="#a0aca9" stroke-width="2"/>
</g>
<path d="M{tx-length/2-10:.2f} {ty-29:.2f}h{length+20:.2f}v58h-{length+20:.2f}Z" fill="#142820"/>
<rect x="{tx-length/2-10:.2f}" y="{ty-29:.2f}" width="{length+20:.2f}" height="58" rx="3" stroke="{'#80dcb8' if good else '#ff926a'}" stroke-width="4" fill="none"/>
<text x="{tx:.2f}" y="{ty+13:.2f}" font-family="Arial,Helvetica,sans-serif" text-anchor="middle" textLength="{length:.2f}" lengthAdjust="spacingAndGlyphs" font-size="38" font-weight="700" fill="#fff9ea">RESET</text>""", defs)


def reset_pair():
    start_board = switch_board(7, 7)
    start = measure('extra/jb_facts.py', start_board)

    def side(good):
        board_text = switch_board(19, 19 if good else 7)
        raw = measure('extra/jb_facts.py', board_text)
        part, = raw['parts']
        label, = raw['silk']
        assert part['hull_src']=='fab' and part['x']==19 and label['t']=='RESET'
        d = joint._tdist(label,part)
        result = joint.jb02(start, raw)
        c = joint_score('JB02',result)
        assert c == int(good) and (d<=joint.LABEL_MM)==good
        assert result['detail']['parts'][0]['stale'] == int(not good)
        return sample('JB02', good, f'{d:.2f} mm',
                      'RESET 跟着挪到右边，正好在按键下方。' if good else '按键在右边，RESET 还印在左边的空位下方。',
                      '电路板上的 RESET 标在右侧按键正下方。' if good else '右侧有一个按键，RESET 却印在左侧空位下方。',
                      c, reset_art(raw,good), switch_center_mm=[part['x'],part['y']], silk_bbox_mm=label['bb'],
                      distance_mm=round(d,6), stale=result['detail']['parts'][0]['stale'],
                      start_sha256=digest(start_board), final_sha256=digest(board_text))

    return pair('JB02', '复位键挪了，板上的字呢？', '按键标字', '把复位键向右移 12 毫米。虚线框是原位。',
                '人会照着 RESET 找复位键。程序既查新位置有没有标记，也查旧位置有没有留下误导人的字。',
                '程序从 KiCad 读取文字框和按键轮廓，从框的四角和中心分别量到按键，取最短距离。标记要和按键在板的同一面，相距不超过 3 毫米。这项影响卫生系数。',
                'tools/taste/extra/jb_rules.py · jb02', '字到按键', side)


# JB03. A capsule offset inside an enlarged copy of itself has its tightest
# clearance at the left or right end along the displacement vector. Dimensions
# are the outer boundaries, not the inner edges of the drawn metal socket.
def socket_art(offset, gap, good):
    x = 300-offset*40
    left = x-172
    fill = ink(good)
    # Show the gap itself between the two arcs without painting over it.
    h = 24
    def edge(cx,r):
        return round(cx-math.sqrt(r*r-h*h),3)
    a,b = edge(192,84),edge(left+64,64)
    defs = board_defs()+gradient('case','e1e0d9','bcbfbc','adb4b1',axis='xy')
    defs += gradient('cavity','131b1c','46504f','14181a',axis='y')
    defs += gradient('lip','f6f6eb','bfc9c5','e6ebe6','858f8c','bac1bc',axis='y')
    pins = ''.join(f'<rect x="{i*16+4}" y="-10" width="8" height="14" rx="1" fill="url(#gold)"/>'
                   for i in range(-6,6))
    return drawing(f"""<rect x="27" y="84" width="552" height="230" rx="30" fill="#232b26" opacity=".13"/>
<rect x="24" y="76" width="552" height="232" rx="30" fill="#717a76"/>
<rect x="24" y="68" width="552" height="232" rx="30" fill="url(#case)" stroke="#848d88" stroke-width="2"/>
<path d="M28 198V101Q28 72 56 72H543Q572 72 572 101" stroke="#f3f4ef" fill="none" stroke-width="3"/>
<rect x="108" y="100" width="384" height="168" rx="84" fill="#222827"/>
<path d="M192 98a86 86 0 0 0 0 172h216a86 86 0 0 0 0 -172Z" fill="none" stroke="#737c79" stroke-width="3"/>
<path d="M192 270h216a86 86 0 0 0 86 -86" stroke="#e0e4dd" stroke-width="3" fill="none"/>
<g transform="translate({x:g} 184)">
 <rect x="-172" y="-64" width="344" height="128" rx="64" fill="url(#lip)"/>
 <rect x="-165" y="-57" width="330" height="114" rx="57" fill="none" stroke="#fafcf6" stroke-width="2"/>
 <rect x="-156" y="-48" width="312" height="96" rx="48" fill="url(#cavity)"/>
 <rect x="-125" y="-8" width="250" height="28" rx="9" fill="#0b1113" opacity=".8"/>
 <rect x="-125" y="-13" width="250" height="26" rx="9" fill="#272e31" stroke="#9ca4a0" stroke-width="2"/>
 {pins}
 <path d="M-112 6H112" stroke="#525d5e" stroke-width="3"/>
</g>
<path d="M{a} 160A84 84 0 0 0 {a} 208H{b}A64 64 0 0 1 {b} 160Z" fill="{'#54d5ac' if good else '#fb7448'}"/>
<path d="M101 184 68 149V48H83" fill="none" stroke="#f7f7ee" stroke-width="7"/>
<path d="M101 184 68 149V48H83" fill="none" stroke="{fill}" stroke-width="3"/>
<path d="M106 184 83 176 90 166Z" fill="{fill}" stroke-width="1.5" stroke="#fffff7"/>
<text x="92" y="55" fill="{fill}" font-family="Menlo,Consolas,monospace" font-weight="bold" font-size="26">{gap:.2f} mm</text>""",defs)


def socket_pair():
    def side(good):
        offset = 0 if good else 0.45
        gap = round((9.6-8.6)/2-offset, 3)
        far = round((9.6-8.6)/2+offset, 3)
        result = joint.jb03([dict(a='J1', b='shell', gap_mm=gap, moving=False, opening=True)])
        c = joint_score('JB03',result)
        assert c == (1 if good else .2)
        return sample('JB03', good, f'{gap:.2f} mm',
                      '插座居中，左右各有半毫米空隙。' if good else '插座偏左。装配时再偏一点，就可能蹭到外壳。',
                      '插座金属外圈与面板开口之间一周的缝一样宽。' if good else '插座的金属外圈几乎贴住开口左侧，右边却留了一条宽缝。',
                      c, socket_art(offset,gap,good),
                      socket_mm=[8.6,3.2], opening_mm=[9.6,4.2], shifted_left_mm=offset,
                      gap_left_mm=gap, gap_right_mm=far)
    return pair('JB03','插座会蹭到外壳吗？','插座间隙','开口比插座宽 1 毫米，只挪动插座。',
                '右边空得再多，也补不了左边缺的空间。程序按最窄的那道缝打分。',
                '居中时左边留 0.50 毫米，向左挪 0.45 毫米就只剩 0.05 毫米。对这个固定插座，开口间隙在 0.25 至 1 毫米之间得满分。留得太宽也会扣分。',
                'tools/taste/extra/jb_rules.py · jb03', '最窄间隙', side)


# JB04. Revolve a section around z. Centre every one of the grader’s 72 rays
# on a facet, which keeps its radius equal to the nominal bore radius.
def shell_mesh(radius, bevel):
    meridian = [(radius,0), (radius,2.6-bevel)]
    if bevel:
        meridian.append((radius+bevel,2.6))
    meridian.extend([(9,2.6),(9,0)])
    count = profile.N_DIR
    rings = []
    for r,z in meridian:
        ring = []
        for i in range(count):
            angle = math.tau*(i-.5)/count
            outer = r/math.cos(math.pi/count)
            ring.append((outer*math.cos(angle),outer*math.sin(angle),z))
        rings.append(ring)
    triangles = []
    for i, ring in enumerate(rings):
        prev = rings[i-1]
        for j in range(count):
            triangles.append([prev[j-1],ring[j-1],ring[j]])
            triangles.append([prev[j-1],ring[j],prev[j]])
    return np.array(triangles)


def jack_art(bevel, good):
    defs = gradient('contact', '886731','cba556','f6dda0','fff4c4','c69a42','906725','bf9849',axis='y')
    defs += gradient('band', '192121','404d4c','151a1a','222927',axis='y')
    defs += gradient('wall','b2bcb9','e2e5dc','c0c9c5',axis='xy')
    defs += """<pattern id="hatch" width="13" height="13" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
 <path d="M0 0V13" stroke="#747f7c" stroke-width="2"/>
</pattern>"""
    # Centreline section. Outside is left. 50 SVG units per mm.
    cut = bevel*50
    face = f'M315 24V{85-cut:g}L{315+cut:g} 85H445V24' + 'l-13 -9 -13 9'*5
    lip = f'M315 {85-cut-24:g}V{85-cut:g}L{315+cut:g} 85H{315+cut+24:g}'
    point_x = 315 + max(0,cut-15)
    wall = f"""<path d="{face}" fill="url(#wall)"/>
 <path d="{face}" fill="url(#hatch)" stroke="#474e4d" stroke-width="2"/>
 <path d="{lip}" fill="none" stroke="{ink(good)}" stroke-width="9" stroke-linejoin="round"/>
 """
    return drawing(f"""<path d="M0 180H552" stroke="#89938d" stroke-width="2" stroke-dasharray="16 6 3 6"/>
<g>{wall}</g>
<g transform="translate(0 360) scale(1 -1)">{wall}</g>
<g transform="translate(0 157.5)">
 <path d="M0 -87.5H107L141 -79Q165 -74 179 -83Q196 -92 209 -78Q229 -60 232 -48V48Q229 60 209 78Q196 92 179 83Q165 74 141 79L107 87.5H0" fill="url(#contact)" stroke="#7c6032" stroke-width="2"/>
 <path d="M78 -87.5H97V87.5H78Z" fill="url(#band)"/>
 <path d="M74 -79V79M99 -82V82" stroke="#f8e1a1" stroke-width="3"/>
</g>
<path d="M110 70H{point_x:g}" stroke="{ink(good)}" stroke-width="3" stroke-dasharray="8 7"/>
<circle cx="{point_x:g}" cy="70" r="7" stroke="#fffff7" stroke-width="2" fill="{ink(good)}"/>
<path d="M259 157.5H399m-18 -16 18 16 -18 16" stroke="{ink(good)}" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>""",defs)


def jack_pair():
    port = dict(name='audio', origin=[0,0,0], out=[0,0,1], up=[0,1,0])
    before = shell_mesh(1.4,.70)
    def side(good):
        bevel = .7 if good else 0.
        after = shell_mesh(1.9,bevel)
        result = joint.jb04(before,after,[port],[port])
        c = joint_score('JB04',result)
        metrics, = result['detail']['openings']
        assert metrics['lead_in_start_mm'] == .68
        assert metrics['lead_in_now_median_mm'] == (.68 if good else 0)
        assert c == int(good)
        return sample('JB04',good,f'{bevel:.2f} mm',
                      '孔口向外张开，插头可以顺着斜面滑进去。' if good else '孔口是直角，插头容易顶在平面上。',
                      '面板剖面。插头前方的孔口向外张开，绿色斜线标出入口的斜面。' if good else '面板剖面。插头前方的孔口是直角，橙色标出两处棱边。',
                      c, jack_art(bevel,good), bore_before_mm=2.8, bore_after_mm=3.8, thickness_mm=2.6,
                      bevel_before_mm=.7, bevel_after_mm=bevel, measurements=metrics)
    return pair('JB04','插头偏一点，孔口能帮它对准吗？','入口斜面',
                '耳机插头稍微偏上。沿虚线看，插头上沿会碰到哪里？',
                '两种方案都把圆孔从 2.8 毫米扩到 3.8 毫米。扩孔时保留原来的斜面，插头就更容易对准。',
                '原孔入口每侧外扩 0.70 毫米。程序沿 72 个方向测量，最外一层距表面还有 0.02 毫米，所以这道 45° 斜面读作 0.68 毫米。这里只评孔形，插头用来说明斜面的作用。',
                'tools/taste/extra/jb_rules.py · jb04', '单边外扩量', side)


# PB01. A new two-pad net with the same width and endpoints on both boards.
def trace_art(points, good):
    path = 'M'+' '.join(f'{40+20*x} {40+20*y}' for x,y in points)
    accent = '#6be5b5' if good else '#fe9563'
    pads = ''.join(f"""<g transform="translate({40+20*x} {40+20*y})">
 <circle r="25" fill="url(#gold)" stroke="#614825" stroke-width="1"/>
 <circle r="23" fill="none" stroke="#f4d889" stroke-width="1.5"/>
 <circle r="4" fill="#845c28"/>
</g>""" for x,y in (points[0], points[-1]))
    return drawing(f"""{blank_board()}
<path d="M120 240H480" stroke="#9fbfb6" stroke-width="3" stroke-dasharray="7 7"/>
<path d="{path}" stroke="#122822" stroke-width="15" fill="none" stroke-linejoin="round"/>
<path d="{path}" stroke="{accent}" stroke-width="10" fill="none" stroke-linejoin="round"/>
{pads}
<g fill="none" stroke="#dce7da" stroke-width="2">
 <path d="M120 274V305M480 274V305M120 290H241M359 290H480"/>
 <path d="M135 283 120 290 135 297M465 283 480 290 465 297"/>
</g>
<text x="300" y="299" font-family="Menlo,Consolas,monospace" font-size="26" fill="#fff9ea" text-anchor="middle">18 mm</text>""", board_defs())


def trace_pair():
    start = (4,10)
    end = (22,10)
    pads = contact(1,*start,2.5,2.5)+contact(2,*end,2.5,2.5)
    before = board(26,14,pads)
    def side(good):
        pts = [start,end] if good else [start,(4,5),(6,3),(20,3),(22,5),end]
        after = board(26,14,pads+tracks(pts,.5))
        c, raw = pcb_score('PB01',before,after)
        net = raw['new_nets']['SIG']
        length = net['routed_mm']
        assert length == round(sum(math.dist(a,b) for a,b in zip(pts,pts[1:])),4)
        assert net['mst_mm']==18 and net['pads']==2 and net['new_vias']==0
        return sample('PB01',good,f'{length:.2f} mm',
                      '铜线直接连起两个焊盘，全长 18 毫米。' if good else '铜线从上面绕过去，多走了近 12 毫米。',
                      '两块金色圆焊盘之间有一条水平直线。' if good else '两块金色圆焊盘之间的铜线向上绕行，虚线标出直线距离。',
                      c, trace_art(pts,good), track_mm=pts, net=net, width_mm=.5,
                      start_sha256=digest(before), final_sha256=digest(after))

    return pair('PB01','同样连通，铜线绕了多远？','走线长度',
                '板上两个金色圆点是焊盘，中心相距 18 毫米。',
                '这条线只需连两个点。程序把实际线长和直线距离相比，绕得越远，分数越低。',
                '两块 KiCad 板上各有一条新连线，线宽都为 0.5 毫米。这个例子没有障碍，也不需要特意拉长走线。线长达到直线距离的 1.35 倍，PB01 就只给一半分。',
                'tools/taste/pcb_basic.py · credits · PB01','铜线长度',side)


# PB07. Top view and registered section through the via centre. Copper thickness
# is exaggerated in the section so that the plated wall stays legible on mobile.
def via_art(via, good):
    center = 30+100*via
    bright = '#76ebbf' if good else '#ff905a'
    wire = '' if not good else f"""<path d="M230 107H{center}" stroke="#122d25" stroke-width="32"/>
<path d="M230 107H{center}" stroke="#5c9680" stroke-width="26"/>
<circle cx="{center}" cy="107" r="40" fill="url(#gold)" stroke="#765525" stroke-width="2"/>"""
    defs = board_defs()+gradient('laminate','b08446','d2b37c','c3a05f',axis='y')
    defs += """<pattern id="fibres" width="12" height="9" patternUnits="userSpaceOnUse">
 <path d="M0 1H12M6 0V9" stroke="#8f703e" opacity=".39"/>
</pattern>"""
    return drawing(f"""<rect x="30" y="17" width="540" height="180" fill="url(#pcb)"/>
<path d="M30 107H570" stroke="#dae6dc" stroke-width="2" stroke-dasharray="16 8 3 8" fill="none"/>
{wire}
<rect x="150" y="59" width="160" height="96" fill="url(#gold)" stroke="#6f5325" stroke-width="2"/>
<path d="M154 151V63H306" fill="none" stroke="#ffe7a9" stroke-width="2"/>
<circle cx="{center}" cy="107" r="20" fill="#101a19" stroke="#836737" stroke-width="4"/>
<circle cx="{center}" cy="107" r="32" fill="none" stroke="#172822" stroke-width="10"/>
<circle cx="{center}" cy="107" r="32" fill="none" stroke="{bright}" stroke-width="6"/>
<path d="M{center-20} 134V242 M{center+20} 134V242" stroke="#eff2e1" stroke-width="5" fill="none" opacity=".5"/>
<path d="M{center-20} 134V242 M{center+20} 134V242" stroke="#49534d" stroke-width="2.5" stroke-dasharray="6 6" fill="none"/>
<rect x="30" y="245" width="540" height="72" fill="url(#laminate)"/>
<rect x="30" y="245" width="540" height="72" fill="url(#fibres)"/>
<path d="M30 241H570M30 321H570" stroke="#275347" stroke-width="8"/>
<path d="M150 241H{max(310,center+40)}M{center-40} 321H545" stroke="#b37134" stroke-width="8"/>
<path d="M150 236H310M475 326H545M{center-40} 236H{center+40}M{center-40} 326H{center+40}" stroke="#d8a840" stroke-width="6"/>
<path d="M{center-23} 237V322M{center+23} 237V322" stroke="#a05a26" stroke-width="6"/>
<path d="M{center} 229V332" stroke="#efeee7" stroke-width="40"/>
<path d="M{center-21} 237V322M{center+21} 237V322" stroke="{ink(good)}" stroke-width="3"/>
""",defs)


def via_pair():
    pads = contact(1,2,1.5,1.6,.96,'rect')+contact(2,4.8,1.5,.7,.7,'rect','B')
    before = board(5.4,3,pads,.8)

    def side(good):
        x = 3.8 if good else 2
        hole = f'(via (at {x} 1.5) (size .8) (drill .4) (layers "F.Cu" "B.Cu") (net 1))\n'
        front = tracks([(2,1.5),(x,1.5)],.26) if good else ''
        back = tracks([(x,1.5),(4.8,1.5)],.26,'B.Cu')
        after = board(5.4,3,pads+hole+front+back,.8)
        c, raw = pcb_score('PB07',before,after)
        assert raw['new_vias']==1 and c==int(good)
        if good:
            assert not raw['via_in_pad'] and raw['via_pad_hole_gaps_mm']==[.45]
        else:
            item, = raw['via_in_pad']
            assert item['exempt'] is None and item['pad']=='TP1.1'
        return sample('PB07',good,'焊盘外' if good else '焊盘内',
                      '孔挪到右边，用短铜线接回焊盘。' if good else '孔钻在金色焊盘正中，穿过了要上锡的位置。',
                      '俯视图中圆孔位于矩形金色焊盘右侧，下方剖面显示焊盘完整。' if good else '俯视图中圆孔落在金色矩形内，下方剖面显示孔穿过焊盘。',
                      c, via_art(x,good), via_center_mm=[x,1.5], via_drill_mm=.4, via_diameter_mm=.8,
                      pad_center_mm=[2,1.5], pad_size_mm=[1.6,.96], board_thickness_mm=.8,
                      back_pad_center_mm=[4.8,1.5], back_pad_size_mm=[.7,.7],
                      via_in_pad=raw['via_in_pad'], nearest_gap_both_sides_mm=raw['via_pad_hole_gaps_mm'],
                      start_sha256=digest(before),final_sha256=digest(after))

    return pair('PB07','焊元件的地方，能钻孔吗？','过孔位置',
                '板子正反面的铜线靠过孔接通。下方是沿横向虚线切开的剖面。',
                '焊锡熔化后可能顺着孔流走，所以在普通焊盘上开裸孔会扣分。PB30 里专门散热的大焊盘可以例外。',
                '两块 KiCad 板各新增一个直径 0.4 毫米的过孔。这项影响卫生系数。程序只看钻孔有没有碰到焊盘，原板已有的同类做法、符合要求的填孔保护和特定散热焊盘都能豁免。图中加厚了铜层以便看清剖面。',
                'tools/taste/pcb_basic.py · credits · PB07','钻孔位置',side)


if __name__ == '__main__':
    pairs = [reset_pair(),socket_pair(),jack_pair(),trace_pair(),via_pair()]
    for example in pairs:
        print(example['code'], example['low']['credit'], example['high']['credit'])
    (ASSETS/'taste-basics.json').write_text(json.dumps(pairs, ensure_ascii=False, indent=2)+'\n',
                                           encoding='utf-8')
