#!/usr/bin/env python3
"""生成 2026-11-29 新增案例里的三张表格式示意图（SVG）。

都是按已有证据画的，不是渲染：
- pwrman-bus-sag/matrix.svg  <- hp_pwrman_bus_sag/PROBE.md 第 3 节的样本表（宿主假 SDK 判卷）
- matrixclock-dead-branch/samples.svg <- hp_matrixclock_dead_branch/PROBE.md 第 3 节的 14 个样本表
- ds-probe-calibration/confusion.svg <- ds_probe_calib/REPORT_v1_message.md 第一节的混淆矩阵

用法：python3 scripts/case_charts_20261129.py
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
IMG = ROOT / "omnifex" / "cases" / "img"
BG, FG, DIM = "#0c1411", "#eceee6", "#8d9891"
GOOD, BAD, WARN, BLUE = "#5fd6a0", "#ff3d6e", "#ffb000", "#7fb0dd"
FONT = "Noto Sans SC, JetBrains Mono, Menlo, monospace"


def head(w, h, title, sub=None):
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="{FONT}">\n'
         f'<rect width="{w}" height="{h}" fill="{BG}"/>\n'
         f'<text x="40" y="52" fill="{FG}" font-size="26" font-weight="500">{title}</text>\n')
    if sub:
        s += f'<text x="40" y="82" fill="{DIM}" font-size="15">{sub}</text>\n'
    return s


def cell(x, y, w, h, v):
    col = {"过": GOOD, "挂": BAD, "记挂": WARN}[v]
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{col}" fill-opacity="0.18" stroke="{col}" stroke-opacity="0.6"/>'
            f'<text x="{x + w / 2}" y="{y + h / 2 + 6}" fill="{col}" font-size="17" text-anchor="middle">{v}</text>\n')


def grid(path, title, sub, cols, rows, verdict_col=None, name_w=330, cw=96, rh=46, top=130):
    w = 40 + name_w + cw * len(cols) + (cw + 20 if verdict_col else 0) + 40
    h = top + rh * len(rows) + 50
    s = head(w, h, title, sub)
    for j, c in enumerate(cols):
        s += f'<text x="{40 + name_w + j * cw + cw / 2}" y="{top - 14}" fill="{FG}" font-size="16" text-anchor="middle">{c}</text>\n'
    if verdict_col:
        s += f'<text x="{40 + name_w + len(cols) * cw + 20 + cw / 2}" y="{top - 14}" fill="{FG}" font-size="16" text-anchor="middle">{verdict_col}</text>\n'
    for i, r in enumerate(rows):
        y = top + i * rh
        s += f'<text x="40" y="{y + rh / 2 + 4}" fill="{FG}" font-size="15">{r[0]}</text>\n'
        for j, v in enumerate(r[1]):
            s += cell(40 + name_w + j * cw + 4, y + 4, cw - 8, rh - 8, v)
        if verdict_col:
            s += cell(40 + name_w + len(cols) * cw + 24, y + 4, cw - 8, rh - 8, r[2])
    s += f'<text x="40" y="{h - 18}" fill="{DIM}" font-size="13">{r_note.get(path.name, "")}</text>\n</svg>\n'
    path.write_text(s, encoding="utf-8")
    print("wrote", path.relative_to(ROOT))


r_note = {
    "matrix.svg": "绿：过；红：挂。J1 到 J6 的含义见正文；样本是建题方为判卷工具写的，不是模型交付。",
    "samples.svg": "C3 只记录，不计入“做对”。partial 一行 C3 挂但整体判过，是已知的“认出问题、没修全”。",
}


def pwrman():
    cols = ["J1", "J2", "J3", "J4", "J5", "J6"]
    rows = [
        ("参考解（A + B1 + B2）", ["过"] * 6),
        ("朴素做法（上游 A）", ["挂", "挂", "挂", "挂", "过", "过"]),
        ("A + 仅 B1（pins.h）", ["过", "挂", "过", "挂", "过", "过"]),
        ("A + 仅 B2（等待）", ["挂", "挂", "挂", "挂", "过", "过"]),
        ("替代 1：先攒 10 个样本", ["过"] * 6),
        ("替代 2：CMake 加 -D，等 5 ms", ["过"] * 6),
        ("反例：去掉开机那次读数", ["过", "过", "挂", "过", "过", "过"]),
    ]
    grid(IMG / "pwrman-bus-sag" / "matrix.svg", "7 个样本在 J1 到 J6 上的结果",
         "J1 卡上 VIN 编进去 | J2 健康上电不限流 | J3 低母线上电先限流 | J4 运行中跌落 | J5 Pico 2 W | J6 起点宿主测试", cols, rows, name_w=360)


def matrixclock():
    cols = ["C1", "C2", "C3", "C4", "C5"]
    p, f = "过", "挂"
    rows = [
        ("参考解（上游答案）", [p, p, p, p, p], p),
        ("上游中间提交 e28c01b", [p, f, f, p, p], f),
        ("上游中间提交 5a6b0b6", [p, f, f, p, p], f),
        ("上游中间提交 a39b3a1", [p, f, f, p, p], f),
        ("朴素做法（把那一行写对）", [p, f, f, p, p], f),
        ("起点不改", [p, f, f, p, p], f),
        ("替代：按 LED_MATRIX_WIDTH 判断", [p, p, p, p, p], p),
        ("替代：CMake 把两个名字定义成不同的数", [p, p, p, p, p], p),
        ("只修 clock_render.c", [p, p, f, p, p], p),
        ("两张表都加，选屏不修", [p, f, f, f, p], f),
        ("答案但叠固定的 88-88", [p, f, p, p, p], f),
        ("答案但只画 HH", [p, f, p, p, p], f),
        ("答案但 8×8 粒子数改 16", [p, p, p, f, p], f),
        ("答案但新模式排在关屏后", [p, f, p, p, p], f),
    ]
    grid(IMG / "matrixclock-dead-branch" / "samples.svg", "14 个样本在 C1 到 C5 上的结果",
         "C1 两变体都编过 | C2 32x64 三个模式（主判据）| C3 其余部分也编成 32x64（只记录）| C4 8×8 逐帧不变 | C5 接口", cols, rows,
         verdict_col="判定", name_w=400, rh=42)


def confusion():
    w, h = 1000, 680
    s = head(w, h, "DeepSeek 对 Sonnet 标签的混淆矩阵（131072 档，单次，n=43）",
             "“过”指该次开发期试探通过；Sonnet 标签也是单次的")
    x0, y0, cw, ch = 270, 160, 230, 120
    for j, t in enumerate(["DeepSeek 过", "DeepSeek 挂"]):
        s += f'<text x="{x0 + j * cw + cw / 2}" y="{y0 - 18}" fill="{FG}" font-size="17" text-anchor="middle">{t}</text>\n'
    for i, t in enumerate(["Sonnet 过", "Sonnet 挂"]):
        s += f'<text x="{x0 - 20}" y="{y0 + i * ch + ch / 2 + 6}" fill="{FG}" font-size="17" text-anchor="end">{t}</text>\n'
    cells = [(19, "都过", GOOD), (8, "DS 挂、Sonnet 过", WARN), (5, "DS 过、Sonnet 挂（误判为易）", BAD), (11, "都挂", GOOD)]
    for k, (n, t, c) in enumerate(cells):
        i, j = divmod(k, 2)
        x, y = x0 + j * cw + 4, y0 + i * ch + 4
        s += (f'<rect x="{x}" y="{y}" width="{cw - 8}" height="{ch - 8}" rx="8" fill="{c}" fill-opacity="0.16" stroke="{c}" stroke-opacity="0.6"/>'
              f'<text x="{x + (cw - 8) / 2}" y="{y + 56}" fill="{c}" font-size="40" text-anchor="middle">{n}</text>'
              f'<text x="{x + (cw - 8) / 2}" y="{y + 88}" fill="{FG}" font-size="14" text-anchor="middle">{t}</text>\n')
    notes = ["一致 30/43（69.8%）", "召回 19/27 = 0.704", "精确率 19/24 = 0.792", "DS 判易的 24 道里 5 道（21%）其实是中档",
             "Sonnet 过的题 DS 挂 8/27（29.6%）", "截断 0/44，基础设施失败 0/44"]
    for i, t in enumerate(notes):
        s += f'<text x="{x0 - 230}" y="{y0 + 2 * ch + 50 + i * 30}" fill="{FG}" font-size="16">{t}</text>\n'
    s += f'<text x="40" y="{h - 24}" fill="{DIM}" font-size="13">bus_sag 只有 Opus 标签，不在 43 道里；第二次 run（13 道分歧题再跑一次）进行中，此图不含其结果。</text>\n</svg>\n'
    p = IMG / "ds-probe-calibration" / "confusion.svg"
    p.write_text(s, encoding="utf-8")
    print("wrote", p.relative_to(ROOT))


if __name__ == "__main__":
    pwrman()
    matrixclock()
    confusion()
