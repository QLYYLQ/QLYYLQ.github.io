"""Render six original illustrations and run three Taste 3.5 scoring rows.

From showcase/ run python -B render/taste/analog.py /path/to/omnifex
The numeric examples are inputs to the checker, not lab measurements.
"""
import hashlib
import json
import math
from pathlib import Path
import sys
from xml.etree import ElementTree

SITE = Path(__file__).resolve().parents[2]
INK = '#212420'
MUTED = '#535c59'
BG = '#efeee7'
LOW = '#c3431c'
HIGH = '#147457'


def gradient(name, colors, vertical=False):
    end = 'x2="0" y2="1"' if vertical else 'x2="1" y2="0"'
    stops = ''.join(f'<stop offset="{offset}%" stop-color="#{color}"/>' for offset, color in colors)
    return f'<linearGradient id="{name}" {end}>{stops}</linearGradient>'


def text(x, y, label, size=26, color=INK, align='middle', weight=600):
    return (f'<text x="{x}" y="{y}" fill="{color}" text-anchor="{align}" '
            f'font-weight="{weight}" font-size="{size}">{label}</text>')


def image(title, defs, drawing):
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 360" width="600" height="360" role="img">
<title>{title}</title>
<defs>{defs}</defs>
<rect width="600" height="360" fill="{BG}"/>
<g font-family="Arial, Helvetica, sans-serif" stroke-linecap="round" stroke-linejoin="round">
{drawing}
</g>
</svg>
'''
    ElementTree.fromstring(svg)
    return svg


def capacitor(title, color, inputs):
    """A cylindrical capacitor beside an absolute voltage scale, 10 drawing units per volt."""
    part = inputs['items'][0]
    rating, stress = part['rating'], part['stress']
    assert 0 < stress < rating <= 25
    top, mark = 305 - 10 * rating, 305 - 10 * stress
    defs = gradient('sleeve', [(0, '0c191f'), (6, '293a40'), (24, '51656a'),
                              (50, '2c4048'), (73, '19292f'), (92, '0a181e'), (100, '36474c')])
    defs += gradient('steel', [(0, '848b8b'), (22, 'f9f9f5'), (52, 'c1c9c8'), (86, '919a9b'), (100, 'e5e5df')])
    defs += gradient('rim', [(0, '6f797a'), (45, 'a6b0b1'), (91, 'f7f7f5'), (100, '999e9a')], True)
    defs += f'''<pattern id="hatch" width="8" height="8" patternUnits="userSpaceOnUse">
<path d="M-2 2L2 -2M0 8L8 0M6 10L10 6" stroke="{color}" stroke-width="2"/></pattern>
<radialGradient id="shadow"><stop stop-color="#18201c" stop-opacity=".22"/>
<stop offset="1" stop-color="#18201c" stop-opacity="0"/></radialGradient>'''
    stripe = ''.join(f'<rect x="210" y="{y}" width="12" height="4" rx="2" fill="#263638"/>'
                     for y in range(105, 224, 36))
    rule = ''.join(f'M392 {y}h{18 if i % 5 == 0 else 8}' for i, y in enumerate(range(55, 306, 10)))
    drawing = f'''
<ellipse cx="159" cy="318" rx="137" ry="17" fill="url(#shadow)"/>
<rect x="120" y="215" width="10" height="100" rx="3" fill="url(#steel)" stroke="#8f9490"/>
<rect x="184" y="215" width="10" height="90" rx="3" fill="url(#steel)" stroke="#8f9490"/>
<path d="M70 65V233C70 241 75 246 75 249S70 255 70 260C70 296 244 296 244 260C244 255 239 252 239 249S244 241 244 233V65Z"
 fill="url(#sleeve)" stroke="#17252b" stroke-width="1.5"/>
<path d="M73 244C97 271 217 271 241 244M73 254C97 281 217 281 241 254" fill="none" stroke="#aab6b7" opacity=".35" stroke-width="2"/>
<path d="M75 249C94 275 220 275 239 249" fill="none" stroke="#0b161a" opacity=".78" stroke-width="5"/>
<path d="M204 68V254Q216 251 228 246V68" fill="url(#steel)" opacity=".88"/>
{stripe}
<ellipse cx="157" cy="65" rx="87" ry="29" fill="#1d2d32" stroke="#1d2d32"/>
<ellipse cx="157" cy="65" rx="80" ry="25" fill="url(#rim)"/>
<ellipse cx="157" cy="65" rx="74" ry="21" fill="url(#steel)" stroke="#747f7f"/>
<g fill="none"><path d="M111 54L203 76M111 76L203 54" stroke="#f8f9f6" stroke-width="3"/>
<path d="M111 52L203 74M111 74L203 52" stroke="#626e6d" stroke-width="2"/></g>
{text(145,184,f'{rating} V',36,'#f7f7f0')}
<path d="{rule}" fill="none" stroke="#888e88" stroke-width="1.7"/>
<rect x="336" y="55" width="56" height="250" fill="#dfdfd6"/>
<rect x="336" y="{mark}" width="56" height="{305-mark}" fill="#54645f"/>
<rect x="336" y="{top}" width="56" height="{mark-top}" fill="{color}" opacity=".18"/>
<rect x="336" y="{top}" width="56" height="{mark-top}" fill="url(#hatch)"/>
<path d="M336 55H392V305H336Z" fill="none" stroke="#969c96" stroke-width="1.6"/>
<path d="M326 {mark}H392" stroke="{INK}" stroke-width="3"/>
<path d="M336 {top}H418" stroke="{color}" stroke-width="4"/>
<path d="M418 {top}H435V{mark}H418" stroke="{color}" stroke-width="3" fill="none"/>
{text(314,mark+8,f'{stress} V',25,INK,'end')}
{text(314,64,'25 V',23,MUTED,'end',500)}
{text(314,313,'0 V',23,MUTED,'end',500)}
{text(450,(top+mark)//2+10,f'+{rating-stress} V',32,color,'start')}
'''
    return image(title, defs, drawing)


def wave(x, width, y, amplitude, cycles, reverse=False):
    """Trace four cubic Bezier quarters per period with tangents at both ends."""
    step = width / (cycles * 4)
    if reverse:
        step = -step
    d = f'M{x} {y}'
    for j in range(cycles * 4):
        angle = math.pi * j / 2
        x0 = x + j * step
        y0 = y - math.sin(angle) * amplitude
        y1 = y - math.cos(angle) * amplitude
        dy0 = -math.cos(angle) * amplitude * math.pi / 6
        dy1 = math.sin(angle) * amplitude * math.pi / 6
        d += (f'C{x0+step/3:.2f} {y0+dy0:.2f} {x0+step*2/3:.2f} {y1-dy1:.2f} '
              f'{x0+step:.2f} {y1:.2f}')
    return d


def ripple(title, color, inputs):
    """Both plots use the same reference line and the same grid, 1 unit per mV."""
    pp = inputs['ripple_mv']
    v = inputs['vout_v']
    crest, trough = 180 - pp / 2, 180 + pp / 2
    d = wave(108, 384, 180, pp / 2, 3)
    lines = ''.join(f'M{x} 55V305' for x in range(108, 493, 32))
    lines += ''.join(f'M108 {y}H492' for y in range(55, 306, 25))
    labels = ''.join(text(91, y + 8, f'{v+(180-y)/1000:.2f} V', 23, MUTED, 'end', 500)
                     for y in (80, 180, 280))
    drawing = f'''
<path d="{lines}" fill="none" stroke="#d8d8ce" stroke-width="1.4"/>
<path d="M108 80H492M108 280H492" fill="none" stroke="#b9bdb4" stroke-width="1.5"/>
<path d="M108 180H492M108 55V305" fill="none" stroke="#8f958f" stroke-width="2"/>
{labels}
<path d="{d}Z" fill="{color}" opacity=".11"/>
<path d="M396 {crest}H548M460 {trough}H548" stroke="{color}" stroke-width="2.2" stroke-dasharray="6 6" fill="none"/>
<path d="{d}" stroke="{color}" stroke-width="6" fill="none"/>
<g fill="{BG}" stroke="{color}" stroke-width="4">
<circle cx="396" cy="{crest}" r="6"/><circle cx="460" cy="{trough}" r="6"/></g>
<path d="M535 {crest-24}V{trough+24}" stroke="{color}" stroke-width="2.8"/>
<path d="M535 {crest}l-7 -14h14ZM535 {trough}l-7 14h14Z" fill="{color}"/>
{text(556,crest-38,f'{pp} mV',29,color,'end')}
'''
    return image(title, '', drawing)


def reflection(title, color, inputs):
    """Scale the two voltage amplitudes linearly. A 50% reflection has half the height."""
    s = inputs['vswr']
    ratio = (s - 1) / (s + 1)
    defs = gradient('jacket', [(0, '141f20'), (25, '4a5456'), (55, '2f383a'), (88, '11181a'), (100, '394345')], True)
    defs += gradient('brass', [(0, '937749'), (15, 'd2af68'), (30, 'fff0b7'), (55, 'd9ae62'),
                               (78, '976731'), (94, 'c99652'), (100, '805c2e')], True)
    defs += gradient('pcb', [(0, '3e5551'), (100, '263e3b')], True)
    grooves = ''.join(f'<path d="M{x} 150V210" stroke="#171e1c" stroke-width="5"/>' for x in range(224, 275, 12))
    threads = ''.join(f'<path d="M{x} 140l5 80" stroke="#694824" stroke-width="2"/>' for x in range(372, 398, 7))
    vias = ''.join(f'<circle cx="{x}" cy="{y}" r="5" fill="#192724" stroke="#dac596" stroke-width="3"/>'
                   for y in (109, 251) for x in range(489, 596, 25))
    signal = wave(42, 320, 78, 43, 4)
    returned = wave(394, 320, 271, 43 * ratio, 4, True)
    drawing = f'''
<path d="M429 44H600V322H429Q417 322 417 310V56Q417 44 429 44" fill="#bfbfb6"/>
<path d="M429 34H600V314H429Q417 314 417 302V46Q417 34 429 34" fill="url(#pcb)"/>
<g stroke="#60746a" fill="none" stroke-width="5">
<path d="M461 73H520L542 51H600M466 286H516L544 303H600M480 153H523L548 128H600M480 205H523L548 230H600"/>
</g>
<path d="M473 180H600" stroke="#839c86" stroke-width="15"/>
{vias}
<g fill="#d6b069" stroke="#e5c791" stroke-width="1.5">
<rect x="426" y="87" width="47" height="57" rx="4"/><rect x="426" y="216" width="47" height="57" rx="4"/>
<rect x="431" y="166" width="80" height="28" rx="4"/></g>
<rect x="419" y="95" width="44" height="170" rx="5" fill="url(#brass)" stroke="#88632b" stroke-width="2"/>
<rect x="451" y="174" width="51" height="12" rx="2" fill="url(#brass)"/>
<rect x="357" y="140" width="64" height="80" rx="3" fill="url(#brass)" stroke="#88632b" stroke-width="2"/>
{threads}
<rect x="403" y="134" width="18" height="92" rx="4" fill="url(#brass)" stroke="#88632b"/>
<rect x="-4" y="162" width="243" height="36" fill="url(#jacket)"/>
<path d="M195 162L222 149H288V211H222L195 198Z" fill="url(#jacket)"/>
{grooves}
<rect x="279" y="145" width="26" height="70" rx="4" fill="url(#brass)" stroke="#805b2a"/>
<path d="M302 139L309 131H358L366 139V221L358 229H309L302 221Z" fill="url(#brass)" stroke="#805b2a" stroke-width="2"/>
<path d="M309 132H358V153H309Z" fill="#f5dc9f"/>
<path d="M309 154H358V206H309Z" fill="#cf9f59"/>
<path d="M309 207H358V228H309Z" fill="#8b6233"/>
<path d="M42 78H390M42 271H394" stroke="#b9bfb6" stroke-width="1.5" stroke-dasharray="4 6"/>
<path d="{signal}H381" fill="none" stroke="{INK}" stroke-width="5"/>
<path d="M396 78l-20 -10v20Z" fill="{INK}"/>
<path d="{returned}H54" fill="none" stroke="{color}" stroke-width="5"/>
<path d="M39 271l20 -10v20Z" fill="{color}"/>
{text(218,332,f'{ratio:.0%}',32,color)}
'''
    return image(title, defs, drawing)


def component(rating):
    return {'items': [{'name': 'C1', 'kind': 'V', 'stress': 9, 'rating': rating}]}


def port(reflection_ratio):
    return {'vswr': (1 + reflection_ratio) / (1 - reflection_ratio)}


EXAMPLES = [
    {
        'id': 'ab01', 'short': '电压余量', 'metric': '额定电压',
        'title': '给电容留了多少余量？',
        'context': '两只电容都接在 9 V 电源上，斜线标出剩下的余量。',
        'why': '工作电压越接近额定值，留给电压波动的余地越小。即使没超标，这一项也会扣分。',
        'detail': '把工作电压除以额定电压，比值不超过 25% 得满分，达到 100% 得零分。本例只评电压余量，不比较体积和成本。',
        'draw': capacitor,
        'low': {
            'inputs': component(10), 'value': '10 V',
            'caption': '9 V 已占额定值的 90%，再升 1 V 就到上限。',
            'alt': '标着 10 V 的电容。9 V 上方仅有 1 V 宽的斜线区。'
        },
        'high': {
            'inputs': component(25), 'value': '25 V',
            'caption': '9 V 只占额定值的 36%，还留有 16 V 余量。',
            'alt': '标着 25 V 的电容。斜线区从 9 V 一直延伸到 25 V。'
        }
    },
    {
        'id': 'ab02', 'short': '电源纹波', 'metric': '峰谷差',
        'title': '同样是 5 V，哪路电源更稳？',
        'context': '两路电源的平均电压都是 5 V，两张图用相同的刻度。',
        'why': '输出电压的起伏叫纹波。波峰和波谷的差值占平均电压的比例越大，扣分越多。',
        'detail': '图中用正弦波示意起伏，两组峰谷差分别占 5 V 的 4% 和 0.2%。本例只评纹波，峰谷差为 50 mV（1%）时得一半分。',
        'draw': ripple,
        'low': {
            'inputs': {'vout_v': 5, 'ripple_mv': 200}, 'value': '200 mV',
            'caption': '电压在 4.90 V 和 5.10 V 之间来回波动。',
            'alt': '波峰达到 5.10 V，波谷降到 4.90 V，峰谷差为 200 毫伏。'
        },
        'high': {
            'inputs': {'vout_v': 5, 'ripple_mv': 10}, 'value': '10 mV',
            'caption': '电压在 5 V 上下各浮动 5 毫伏，峰谷只差 10 毫伏。',
            'alt': '上下波动都不超过 5 毫伏，峰谷差为 10 毫伏。'
        }
    },
    {
        'id': 'ab03', 'short': '信号反射', 'metric': '反射振幅比',
        'title': '信号到了接口，会反射回来多少？',
        'context': '上面的波向右传到接口，下面的波沿线缆返回。',
        'why': '线缆和接口的阻抗不匹配时，部分信号会反射回来。反射波越矮，匹配得分越高。',
        'detail': '图中百分比是反射波与入射波的电压振幅比 r。用 (1 + r) / (1 − r) 算出驻波比，两例分别是 3 和约 1.105。本例只评阻抗匹配，驻波比为 1 得满分，达到 2.5 得零分。',
        'draw': reflection,
        'low': {
            'inputs': port(.5), 'value': '50%',
            'caption': '反射波有原来一半高，匹配这一项得零分。',
            'alt': '信号向右传到电路板，向左返回的波形有原来一半高。'
        },
        'high': {
            'inputs': port(.05), 'value': '5%',
            'caption': '反射波很弱，振幅只有原来的二十分之一。',
            'alt': '同样的信号传到电路板，返回波的振幅只有原来的 5%。'
        }
    }
]


def build(project):
    sys.path.insert(0, str(project / 'tools/taste'))
    import analog_rf_horizontal as scorer

    checker_sha256 = {
        name: hashlib.sha256((project / name).read_bytes()).hexdigest()
        for name in scorer.files()
    }
    assert scorer.AB01_RATIO_IDEAL == .25 and scorer.AB01_RATIO_ZERO == 1
    assert scorer.AB02_RIPPLE_HALF_PCT == 1
    assert scorer.AB03_VSWR_IDEAL == 1 and scorer.AB03_VSWR_ZERO == 2.5
    out = []
    for example in EXAMPLES:
        key = example['id']
        code = key.upper()
        pair = {k: v for k, v in example.items() if k != 'draw'}
        pair.update(code=code, source=f'tools/taste/analog_rf_horizontal.py · evaluate_{key}',
                    checker_version=scorer.VERSION, checker_sha256=checker_sha256)
        for side, color in [('low', LOW), ('high', HIGH)]:
            sample = example[side]
            inputs = sample['inputs']
            row = getattr(scorer, f'{key}_row')(**inputs)
            result = getattr(scorer, f'evaluate_{key}')(**inputs)
            assert row['taste_item'] == code and row['taste_part'] == 'basic'
            assert row['taste_scope'] == 'scored' and not result['coupled_constraint_violated']
            assert row['credit'] == result['credit']
            if key == 'ab01':
                assert result['n_components'] == 1
                assert result['max_stress_ratio'] == (.90 if side == 'low' else .36)
            if key == 'ab02':
                assert set(result['sub_scores']) == {'ripple'}
                assert result['voltage_ripple_pct'] == (4.0 if side == 'low' else .2)
            if key == 'ab03':
                assert set(result['axes']) == {'match'}
                assert math.isclose(10**(result['rf_s11_db']/20), .5 if side == 'low' else .05, rel_tol=.0001)
            path = Path('assets/img/taste') / f'{key}-{side}.svg'
            svg = example['draw'](sample['alt'], color, inputs)
            (SITE / path).parent.mkdir(parents=True, exist_ok=True)
            (SITE / path).write_text(svg, encoding='utf-8')
            pair[side] = dict(sample, credit=row['credit'], image=path.as_posix())
        assert 0 <= pair['low']['credit'] < pair['high']['credit'] <= 1
        print(code, pair['low']['credit'], pair['high']['credit'])
        out.append(pair)
    (SITE / 'assets/taste-analog.json').write_text(
        json.dumps(out, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')


if __name__ == '__main__':
    build(Path(sys.argv[1]).resolve())
