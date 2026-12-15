"""相机固件示例。用项目的 Taste 评分并用 C11 编译器在本机核对示例行为。

在 showcase 目录运行 python3 -B render/taste/fw.py PROJECT
PROJECT 指向 Omnifex 的构建目录。评分只读取 source 中的 C 代码。
相机与存储卡由测试函数模拟，屏幕上的山景来自传输测试的实际输出。
"""
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from xml.etree import ElementTree as ET


ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / 'assets'
ART = ASSETS / 'img/taste'
LOW, HIGH = '#bd411d', '#127151'
INK, PAPER = '#212420', '#efeee7'

# 两份固件都设为 10 秒后拍 10 张。
def timer(named):
    constants = '#define DELAY_S 10\n#define SHOTS 10\n' if named else ''
    args = 'DELAY_S, SHOTS' if named else '10, 10'
    return constants + f"""void burst(unsigned seconds, unsigned count);
void shoot(void) {{
    burst({args});
}}
"""


TIMER_TEST = r"""
#include <stdio.h>
void burst(unsigned seconds, unsigned count) {
    printf("%u %u", seconds, count);
}
int main(void) { shoot(); }
"""


# 每行 128 个黑白像素。唯一的改动是一次传输几行。
def display(rows):
    return f"""#include <stdint.h>
#define ROWS 64
#define BYTES_PER_ROW 16
#define CHUNK_ROWS {rows}
void fetch(unsigned, unsigned, uint8_t *);
void draw(unsigned, unsigned, const uint8_t *);
void show_photo(void) {{
    uint8_t data[BYTES_PER_ROW * CHUNK_ROWS];
    for (unsigned r = 0; r < ROWS; r += CHUNK_ROWS) {{
        fetch(r, CHUNK_ROWS, data);
        draw(r, CHUNK_ROWS, data);
    }}
}}
"""


DISPLAY_TEST = """
#include <assert.h>
#include <stdio.h>
static unsigned fetched, drawn, transfers;
void fetch(unsigned r, unsigned n, uint8_t *buf) {
    assert(r == fetched && n > 0 && r + n <= ROWS);
    assert(fread(buf, BYTES_PER_ROW, n, stdin) == n);
    fetched += n;
}
void draw(unsigned r, unsigned n, const uint8_t *buf) {
    assert(r == drawn && r + n == fetched);
    assert(fwrite(buf, BYTES_PER_ROW, n, stdout) == n);
    drawn += n;
    ++transfers;
}
int main(void) {
    show_photo();
    assert(drawn == ROWS && transfers * CHUNK_ROWS == ROWS);
}
"""


def save(checked):
    action = '''if (storage_save() != 0) {
        message("保存失败");
        return;
    }''' if checked else 'storage_save();'
    return f"""int storage_save(void);
void message(const char *);
void save_photo(void) {{
    {action}
    message("已保存");
}}
"""


SAVE_TEST = """
#include <stdio.h>
static int status;
int storage_save(void) { return status; }
void message(const char *s) { puts(s); }
int main(void) {
    status = -1;
    save_photo();
    status = 0;
    save_photo();
}
"""


def simulate(source, test, data=b''):
    """把每个例子与它的测试函数放在同一个临时编译单元中，避免跨例子干扰。"""
    with tempfile.TemporaryDirectory() as folder:
        executable = Path(folder) / 'demo'
        subprocess.run([os.environ.get('CC', 'cc'), '-std=c11', '-Wall', '-Werror',
                        '-x', 'c', '-', '-o', str(executable)],
                       check=True, input=(source + test).encode())
        return subprocess.run([str(executable)], check=True, input=data, stdout=subprocess.PIPE).stdout


def landscape():
    """自绘单色山景，128 × 64 像素，每个字节的最高位对应左边的像素。"""
    image = [0] * 1024

    def mark(x, y, dark=True):
        if 0 <= x < 128 and 0 <= y < 64:
            i = 16*y + x // 8
            bit = 128 >> (x % 8)
            if dark:
                image[i] |= bit
            else:
                image[i] &= ~bit

    for y in range(64):
        for x in range(128):
            if (x-89)**2 + (y-21)**2 <= 9**2:
                mark(x, y)
            # 山脊、雪线与投影。
            for cx, cy, slope in [(16, 19, .62), (69, 26, .95), (118, 23, .6), (44, 10, .91)]:
                dx = x - cx
                d = y - cy - int(abs(dx) * slope)
                if 0 <= d and y <= 42:
                    mark(x, y, d == 0 or d >= (2 if dx > 0 else 8) + (x*9 % 7)//2)
            if y in (42, 43) or (45 < y < 57 and (x*7 + y*37) % 157 < 37 and (y % 3 == 0)):
                mark(x, y)
            if y >= 62 - abs(68-x) * .005 * abs(68-x) + ((x*19) % 7)//3:
                mark(x, y)
    for x, y, h in [(3,47,29), (14,49,12), (23,54,26), (31,56,15), (100,55,16),
                    (109,52,23), (116,48,11), (123,46,35)]:
        for i in range(h):
            w = max(0, round((i/h % .28 + i/h) * h * .18))
            for j in range(-w, w+1):
                mark(x+j, y-h+i, not (j == -w and i % 4 == 0 and w > 1))
            mark(x, y+i)
    return bytes(image)


def photo(data):
    """无内嵌位图。连续深色像素共用一段路径。"""
    assert len(data) == 1024
    runs = []
    for y in range(64):
        start = None
        for x in range(129):
            dark = x < 128 and data[16*y + x//8] & (128 >> (x % 8))
            if dark and start is None:
                start = x
            if not dark and start is not None:
                n = x-start
                runs.append(f'M{start} {y}h{n}v1h-{n}z')
                start = None
    return (f'<rect width="256" height="128" fill="#e2e6d3"/>'
            f'<path transform="scale(2)" fill="#303c38" d="{"".join(runs)}"/>')


# 相同的相机后视图。屏幕局部坐标 0..256 × 0..128。
METAL = """
<defs>
  <linearGradient id="alloy" x2="0" y2="1">
    <stop stop-color="#e1e1d9"/><stop offset=".06" stop-color="#f7f6ed"/>
    <stop offset=".13" stop-color="#d0d1ca"/><stop offset=".85" stop-color="#a4a7a1"/>
    <stop offset="1" stop-color="#6e756e"/>
  </linearGradient>
  <linearGradient id="grip" x2=".5" y2="1">
    <stop stop-color="#49504d"/><stop offset=".45" stop-color="#363a37"/>
    <stop offset="1" stop-color="#232622"/>
  </linearGradient>
  <linearGradient id="knob">
    <stop stop-color="#212624"/><stop offset=".14" stop-color="#737a74"/>
    <stop offset=".38" stop-color="#434a46"/><stop offset=".86" stop-color="#282c29"/>
    <stop offset="1" stop-color="#151715"/>
  </linearGradient>
  <linearGradient id="key" x2="0" y2="1">
    <stop stop-color="#595e59"/><stop offset=".18" stop-color="#404641"/>
    <stop offset="1" stop-color="#262b28"/>
  </linearGradient>
  <pattern id="grain" width="5" height="5" patternUnits="userSpaceOnUse">
    <circle cx="1.3" cy="1.3" r="1" fill="#1b1e1c"/>
    <circle cx="3.8" cy="3.8" r="1" fill="#565955"/>
  </pattern>
  <pattern id="flutes" width="4" height="16" patternUnits="userSpaceOnUse">
    <path stroke="#121713" stroke-width="1.6" d="M1 1v13"/>
  </pattern>
  <radialGradient id="shadow">
    <stop stop-color="#393e37" stop-opacity=".38"/>
    <stop offset="1" stop-color="#393e37" stop-opacity="0"/>
  </radialGradient>
</defs>
"""


def camera(screen, x, y, scale):
    return f"""
<g transform="translate({x} {y}) scale({scale})">
  <ellipse cx="200" cy="229" rx="221" ry="17" fill="url(#shadow)"/>
  <g stroke="#232724" stroke-width="2">
    <rect x="0" y="23" width="400" height="205" rx="18" fill="url(#grip)"/>
    <rect x="0" y="25" width="400" height="202" rx="18" fill="url(#grain)" opacity=".55"/>
    <rect x="0" y="198" width="400" height="30" rx="13" fill="url(#alloy)"/>
    <rect x="0" y="189" width="400" height="29" rx="5" fill="url(#grip)"/>
    <rect x="316" y="11" width="55" height="22" rx="5" fill="url(#knob)"/>
    <rect x="316" y="13" width="55" height="16" fill="url(#flutes)" stroke="none"/>
    <rect x="229" y="4" width="66" height="27" rx="5" fill="url(#knob)"/>
    <rect x="229" y="5" width="66" height="18" fill="url(#flutes)" stroke="none"/>
    <path d="M243 17h9m8 0h4m8 0h9" stroke="#c1c3b9"/>
    <path fill="url(#alloy)" d="M0 66V37Q0 23 14 23H386Q400 23 400 37V66Z"/>
    <rect x="-6" y="38" width="11" height="19" rx="3" fill="url(#alloy)"/>
    <rect x="395" y="38" width="11" height="19" rx="3" fill="url(#alloy)"/>
    <rect x="23" y="18" width="70" height="48" rx="10" fill="url(#key)"/>
    <rect x="31" y="26" width="54" height="32" rx="7" fill="#171d19"/>
    <circle cx="57" cy="42" r="13" fill="#2f4343"/>
    <circle cx="57" cy="42" r="8" fill="#0e1719"/>
    <ellipse cx="52" cy="37" rx="5" ry="3" fill="#85a7ac" opacity=".7"/>
    <circle cx="110" cy="47" r="4" fill="#bb551c"/>
    <rect x="237" y="35" width="47" height="18" rx="8" fill="url(#key)"/>
    <path stroke="#fff" stroke-width="1.8" d="M248 44h8m10 0h8m-4 -4v8"/>
    <rect x="310" y="29" width="70" height="32" rx="10" fill="url(#knob)"/>
    <path d="M320 37l6 16m4-16l6 16m4-16l6 16m4-16l6 16m4-16l6 16" stroke="#1d211f" stroke-width="4"/>
    <rect x="16" y="65" width="284" height="155" rx="9" fill="#20231f" stroke="#5d615b"/>
    <rect x="24" y="72" width="268" height="141" rx="4" fill="#141715"/>
    <circle cx="329" cy="89" r="13" fill="url(#key)"/>
    <circle cx="370" cy="89" r="13" fill="url(#key)"/>
    <circle cx="349" cy="148" r="37" fill="#1f231f"/>
    <circle cx="349" cy="147" r="34" fill="url(#key)" stroke="#62665e"/>
    <circle cx="349" cy="147" r="16" fill="#121614"/>
    <circle cx="349" cy="147" r="12" fill="url(#alloy)"/>
    <rect x="319" y="193" width="60" height="13" rx="6.5" fill="url(#key)"/>
  </g>
  <path d="M326 83l9 6-9 6ZM349 119l5 6h-10ZM377 147l-6 5v-10ZM349 175l-5-6h10ZM321 147l6-5v10Z" fill="#d8d9ce"/>
  <circle cx="370" cy="89" r="5" fill="#cc5d3c"/>
  <path d="M333 197v5m5-5v5m5-5v5m5-5v5m5-5v5m5-5v5m5-5v5" stroke="#757c72" stroke-width="1.4"/>
  <g transform="translate(30 78)">{screen}</g>
</g>
"""


def svg(content):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 360" width="600" height="360"
 font-family="Arial, 'PingFang SC', 'Microsoft YaHei', sans-serif">
<rect width="600" height="360" fill="{PAPER}"/>
{METAL}{content}
</svg>
"""


def timer_plate(actual, code, color):
    seconds, count = actual
    screen = f"""
<rect width="256" height="128" fill="#d9dfca"/>
<g stroke="#323a30" stroke-width="4" stroke-linejoin="round" fill="none">
  <circle cx="63" cy="39" r="18"/>
  <path d="M63 26v13l9 6m-9-24v-6m-7 0h14m6 11 6-6"/>
  <rect x="170" y="27" width="40" height="29" rx="2"/>
  <path d="M176 22h39v29m-33-34h38v28M170 49l13-12 9 8 6-5 12 12"/>
  <path d="M128 15v98" stroke-width="1.6" opacity=".35"/>
</g>
<g fill="#222921" text-anchor="middle" font-size="44" font-weight="700">
  <text x="64" y="106">{seconds}<tspan font-size="30" dx="4" font-weight="500">秒</tspan></text>
  <text x="192" y="106">{count}<tspan font-size="30" dx="4" font-weight="500">张</tspan></text>
</g>"""
    expression = code.split('    burst(')[1].split(');')[0]
    return svg(camera(screen, 86, 10, 1.07) + f"""
<text x="300" y="318" font-family="Menlo, Consolas, monospace" font-size="33"
 text-anchor="middle" fill="{INK}">burst(<tspan fill="{color}" font-weight="700">{expression}</tspan>)</text>""")


def display_plate(data, rows, color):
    # 每条薄片代表一行，薄片上每格代表 1 字节。
    stack = []
    for i in range(rows):
        yy = 229 - 2.25*i
        stack.append(f'<path d="M362 {yy:g}h166l34-24v2.4l-34 24H362Z" fill="{color}" stroke="#efeee7" stroke-width=".36"/>')
    top = 229 - 2.25*(rows-1)
    stack.append(f'<path d="M528 {top:g}l34-24v{rows * 2.25}l-34 24Z" fill="#212420" opacity=".24"/>')
    grid = ''.join(f'M{362+166*j/16:g} 0l34-24' for j in range(1, 16))
    tile = f"""
<g transform="translate(0 {top:g})">
  <path d="M362 0h166l34-24H396Z" fill="{color}"/>
  <path d="{grid}" stroke="#efeee7" stroke-width="1.4" opacity=".9"/>
</g>"""
    outline = """
<path d="M362 229V87.25l34-24h166V205.0M362 87.25h166l34-24M528 87.25V229"
 fill="none" stroke="#858981" stroke-width="2" stroke-dasharray="5 6"/>""" if rows == 1 else ''
    labels = f"""
<g font-size="27" font-weight="600" text-anchor="middle">
  <text x="170" y="303" fill="{INK}">128 × 64 像素</text>
  <text x="461" y="303" fill="{color}">{rows} 行 × 16 B</text>
</g>"""
    return svg(camera(photo(data), 20, 59, .75) + outline + ''.join(stack) + tile + labels)


def save_plate(data, result, color):
    screen = photo(data) + f"""
<rect y="78" width="256" height="50" fill="{color}"/>
<text x="128" y="115" fill="white" font-weight="600" font-size="34" text-anchor="middle">{result}</text>"""
    card = """
<g transform="translate(454 98)">
  <path d="M0 29L28 0H109Q116 0 116 7V153Q116 160 109 160H7Q0 160 0 153V73H6V53H0Z"
        fill="url(#grip)" stroke="#212421" stroke-width="2.5"/>
  <path stroke="#1d211d" stroke-width="15" d="M39 7v32M57 7v32M75 7v32M93 7v32"/>
  <path stroke="#c1ad77" stroke-width="10" d="M39 7v28M57 7v28M75 7v28M93 7v28"/>
  <rect x="13" y="48" width="90" height="97" fill="#e9e7de" rx="6"/>
  <circle cx="58" cy="96" r="29" fill="#ac351c"/>
  <path d="M47 85l22 22M69 85l-22 22" stroke="#fff" stroke-width="7" stroke-linecap="round"/>
</g>"""
    return svg(camera(screen, 23, 59, 1.0) + card)


def side(name, better, source, value, caption, alt, graphic, **measurements):
    import fw_horizontal
    import fw_static
    import taste_rows

    checker = fw_static if name == 'fb07' else fw_horizontal
    result = checker.evaluate_texts({}, {'camera.c': source})[name]
    assert result['scope'] == 'scored' and result['item'] == name.upper()
    assert all(result[key] == expected for key, expected in measurements.items())
    row = getattr(checker, name + '_row')(result)
    summary = taste_rows.finalize([row])
    if name == 'fb07':
        assert name.upper() in summary['hygiene']['items']
        measurements['hygiene_multiplier_alone'] = summary['hygiene_multiplier']
    else:
        assert name.upper() in summary['basic_eng']['items']
    assert result['credit'] == row['credit']
    out = ART / f"{name}-{'high' if better else 'low'}.svg"
    ET.fromstring(graphic)
    out.write_text(graphic, encoding='utf-8')
    return dict(value=value, caption=caption, alt=alt, credit=row['credit'],
                image=out.relative_to(ROOT).as_posix(), source_c=source,
                checker=result['version'], breakdown=measurements)


def make_pairs():
    fb13 = dict(
        id='fb13', code='FB13', title='自拍想少等几秒，该改哪个 10？', short='数字的含义',
        context='两段程序都让相机等 10 秒，再连拍 10 张。',
        why='判分器会数没有名字的数字。把两个 10 分开命名，只调小 DELAY_S，连拍张数就不会变。',
        detail='FB13 按每百条语句中未命名数字的个数打分，0、1、2 等常用数字除外。这里一条语句就写了两个 10。两版都没有指针参数，数字这一项占 53%，代码重复情况占 47%。',
        source='tools/taste/fw_horizontal.py · evaluate_texts', metric='未命名的数字')
    fb14 = dict(
        id='fb14', code='FB14', title='显示照片，要先存下整张图吗？', short='临时内存',
        context='相机旁边的每片代表一行黑白像素，占 16 字节。',
        why='传完一行，同一块内存就能装下一行。按行传估计能少占 1,008 字节，两版传出的图像逐字节相同。',
        detail='判分器从源码估算临时内存（栈）的用量，除了存图的空间，两版还各有 40 字节开销。本例没有提供编译好的固件，FB14 只按栈用量计分。',
        source='tools/taste/fw_horizontal.py · evaluate_texts', metric='估算临时内存')
    fb07 = dict(
        id='fb07', code='FB07', title='照片没存上，屏幕会怎么提示？', short='保存失败',
        context='两段程序都收到写入失败的回复。红叉表示存储卡报错。',
        why='程序得先看写入结果，才能报成功。相机误报「已保存」，就可能让人错过补拍的机会。',
        detail='屏幕提示来自两段程序的实际输出。FB07 只查程序有没有忽略返回值，不评提示文字。这里漏查一次，单项得分乘 0.75。若其余卫生项都满分，加权后的 Taste 分数乘约 0.916。',
        source='tools/taste/fw_static.py · evaluate_texts', metric='漏查保存结果')
    pixels = landscape()
    for better, key, color in [(False, 'low', LOW), (True, 'high', HIGH)]:
        code = timer(better)
        actual = tuple(map(int, simulate(code, TIMER_TEST).split()))
        assert actual == (10, 10)
        if better:
            shorter = code.replace('#define DELAY_S 10', '#define DELAY_S 3')
            assert simulate(shorter, TIMER_TEST) == b'3 10'
        n = 0 if better else 2
        fb13[key] = side(
            'fb13', better, code, f'{n} 个',
            'DELAY_S 是延迟秒数，SHOTS 是连拍张数。' if better else '只看这行代码，看不出哪个 10 指秒数。',
            '相机设为 10 秒后拍 10 张，代码中分别写了 DELAY_S 和 SHOTS。' if better else
            '相机设为 10 秒后拍 10 张，代码中两个参数都写成了 10。',
            timer_plate(actual, code, color), magic_count=n, tot_stmts=1,
            repeated_6grams=0, readonly_ptr_params=0)

        rows = 1 if better else 64
        code = display(rows)
        output = simulate(code, DISPLAY_TEST, pixels)
        assert output == pixels
        size = 16 * rows + 40
        fb14[key] = side(
            'fb14', better, code, f'{size:,} B',
            '每次只存一行，分 64 次送到屏幕。' if better else '先存好 64 行，一次传给屏幕。',
            f'相机显示山景，旁边的彩色薄片代表一次暂存的 {rows} 行像素。',
            display_plate(output, rows, color), max_chain_stack_bytes=size, elf=None)
        fb14[key]['output_sha256'] = sha256(output).hexdigest()

        code = save(better)
        failure, success = simulate(code, SAVE_TEST).decode().splitlines()
        assert success == '已保存'
        assert failure == ('保存失败' if better else '已保存')
        ignored = int(not better)
        fb07[key] = side(
            'fb07', better, code, f'{ignored} 次',
            '程序查出写入错误，提示「保存失败」。' if better else '程序不看写入结果，总显示「已保存」。',
            f'存储卡上标着红叉，相机显示「{failure}」。',
            save_plate(pixels, failure, color), fallible_calls_in_changed_files=1,
            new_ignored_count=ignored)
    assert round(fb07['low']['breakdown']['hygiene_multiplier_alone'], 3) == .916
    assert fb07['high']['breakdown']['hygiene_multiplier_alone'] == 1
    return [fb13, fb14, fb07]


if __name__ == '__main__':
    sys.path.insert(0, str(Path(sys.argv[1]).resolve() / 'tools/taste'))
    ART.mkdir(parents=True, exist_ok=True)
    pairs = make_pairs()
    for pair in pairs:
        assert 0 <= pair['low']['credit'] < pair['high']['credit'] <= 1
        print(pair['code'], pair['low']['credit'], pair['high']['credit'])
    (ASSETS / 'taste-fw.json').write_text(json.dumps(pairs, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
