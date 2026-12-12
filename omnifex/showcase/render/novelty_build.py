#!/usr/bin/env python3
"""Build the comparison matrix and the 25-row table in novelty.html.

Source of truth: assets/content.json#papers (names, years, marks, scale_n) and
#gap.ratios (group means). The curated strings below only shorten labels; every
number is taken from content.json and asserted.

Run from the showcase directory:
    python3 -I render/novelty_build.py
"""

import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
HTML = ROOT / "novelty.html"

content = json.loads((ROOT / "assets" / "content.json").read_text(encoding="utf-8"))
papers = content["papers"]
ratios = content["gap"]["ratios"]

# short name, venue, domain, artifact, verification, scale unit, single-source
META = {
    0:  ("PCB-Bench", "ICLR 2026", "PCB", "文本 / 多选答案", "答案对错（专家标注答案键）", "项（+170 工程）", False),
    1:  ("PCBWorld", "KDD 2026 Workshop", "PCB", "KiCad .kicad_pcb 布线", "KiCad DRC 8 项引擎检查", "块板", False),
    2:  ("HWE-Bench", "arXiv 2026", "PCB", "板级原理图（网表）", "静态 ERC + LTspice 瞬态仿真", "题", True),
    3:  ("PCB-QA", "arXiv 2026", "PCB", "文本答案", "答案对错", "问答对", True),
    4:  ("PCBInnoBench", "NeurIPS 2026", "PCB", "修改后的 KiCad 工程", "专家校准三层验证器", "题", True),
    5:  ("Analog Design Bench", "arXiv 2026", "PCB / 模拟", "晶体管级网表", "隔离验证器按规格电气测试", "题", True),
    6:  ("AnalogPortBench", "arXiv 2026", "PCB / 模拟", "移植后的电路", "参考设计跨 5 工艺角比对", "任务", False),
    7:  ("VerilogEval", "ICCAD 2023", "RTL", "单个 Verilog 模块", "与 golden 解做瞬态仿真比对", "题", False),
    8:  ("VeriGen", "TODAES 2024", "RTL", "单个 Verilog 模块", "自建 testbench 判功能", "题", False),
    9:  ("RTLLM", "ASP-DAC 2024", "RTL", "单个 RTL 模块", "语法 / 功能仿真 / 综合 PPA", "设计", False),
    10: ("CVDP", "arXiv 2025", "RTL", "RTL 模块 / 补丁 / 问答", "开源工具跑分", "题", False),
    11: ("ChipBench", "arXiv 2026", "RTL", "模块 Verilog / 修复 / 参考模型", "各任务自检 pass rate", "题", False),
    12: ("DeepCAD", "ICCV 2021", "CAD", "CAD 操作序列", "几何指标（与真值模型比）", "模型", False),
    13: ("Fusion 360 Gallery", "SIGGRAPH 2021", "CAD", "建模序列 / 装配关节", "几何与序列重建指标", "序列", False),
    14: ("JoinABLe", "CVPR 2022", "CAD", "关节标签", "关节预测准确率 vs 人类", "装配", True),
    15: ("Text2CAD", "NeurIPS 2024", "CAD", "参数化 CAD 序列", "几何 / 参数指标", "模型", False),
    16: ("CAD-Recode", "ICCV 2025", "CAD", "可执行 CadQuery 代码", "执行代码重建后比几何", "序列", False),
    17: ("CADAgentBench", "arXiv 2026", "CAD", "机械零件几何", "规则验证器 + 留出载荷", "题", True),
    18: ("EmbedAgent", "ICSE 2026", "固件", "固件代码 + 原理图", "pass@1 执行", "用例", False),
    19: ("EmbedGym", "arXiv 2026", "固件", "可烧录固件二进制", "MCU 模拟器 + 隐藏定时测试", "任务", True),
    20: ("Future Internet", "FI 18(2) 2026", "固件", "代码文本", "人工 AHP 加权评分（无执行）", "场景", False),
    21: ("JSA closed-loop", "JSA 179 2026", "固件", "固件代码（工作区修改）", "构建 + 运行时，四种反馈强度", "任务", False),
    22: ("SWE-bench", "ICLR 2024", "通用", "仓库补丁", "仓库自带测试", "题", False),
    23: ("SWE-bench Verified", "OpenAI 2024", "通用", "仓库补丁", "仓库自带测试", "题", False),
    24: ("MLE-bench", "ICLR 2025", "通用", "模型 / 提交文件", "Kaggle 隐藏测试集指标", "竞赛", False),
}

MARKS = [
    ("static_answer", "①"),
    ("toy_scale", "②"),
    ("no_native_artifact", "③"),
    ("no_physical", "④"),
    ("no_taste", "⑤"),
]

SOFTWARE = {22, 23, 24}

# Reading order: by year, hardware first, the three software controls last.
GROUPS = [
    ("early", "2021–2024", "hw_2021_2024", [12, 13, 14, 7, 8, 9, 15]),
    ("", "2025", "hw_2025", [10, 16]),
    ("", "2026", "hw_2026", [0, 1, 2, 3, 4, 5, 6, 11, 17, 18, 19, 20, 21]),
    ("", "软件对照", None, [22, 23, 24]),
]

assert sorted(i for _, _, _, rows in GROUPS for i in rows) == list(range(25))
for _, _, key, rows in GROUPS:
    if key:
        assert ratios[key]["n"] == len(rows), (key, ratios[key]["n"], len(rows))


def fmt(n):
    return f"{n:,}"


def dot_spans(marks):
    out = []
    for key, _ in MARKS:
        on = marks[key] == 1
        out.append(
            '<span class="dot%s" role="img" aria-label="记 %d"></span>'
            % (" is-on" if on else "", 1 if on else 0)
        )
    return "".join(out)


def mark_cells(marks):
    out = []
    for key, _ in MARKS:
        on = marks[key] == 1
        out.append(
            '<td class="mark"><span class="dot%s" role="img" aria-label="记 %d"></span></td>'
            % (" is-on" if on else "", 1 if on else 0)
        )
    return "".join(out)


def era_label(era, key, rows):
    if key:
        r = ratios[key]
        meta = f"硬件 {r['n']} 条 · 五标记均分 {r['mean_score']:.2f}"
    else:
        meta = f"{len(rows)} 条 · 方法论坐标，不计入硬件比例"
    return (
        f'<span class="era-year">{era}</span>'
        f'<span class="era-meta">{meta}</span>'
    )


matrix_rows = []
table_rows = []
for era_key, era, ratio_key, idxs in GROUPS:
    matrix_rows.append(
        '<tr class="era"><th scope="colgroup" colspan="6">%s</th>'
        '<td class="cross"></td></tr>' % era_label(era, ratio_key, idxs)
    )
    table_rows.append(
        '<tr class="era"><th scope="colgroup" colspan="7">%s</th></tr>'
        % era_label(era, ratio_key, idxs)
    )
    for i in idxs:
        p = papers[i]
        short, venue, domain, artifact, verification, unit, single = META[i]
        assert sum(p["marks"][k] for k, _ in MARKS) == p["pre_swe_score"], short

        if i in SOFTWARE:
            cross = (
                '<td class="cross"><span class="sr-only">不适用</span>'
                '<span class="cross-na" aria-hidden="true">–</span></td>'
            )
        else:
            cross = '<td class="cross"><span class="sr-only">0</span></td>'

        data_era = ' data-era="early"' if era_key == "early" else ""
        matrix_rows.append(
            f'<tr{data_era}><th scope="row"><span class="m-cell">'
            f'<span class="m-row-name">{short}</span>'
            f'<span class="m-row-venue">{venue}</span></span></th>'
            f'{mark_cells(p["marks"])}'
            f"{cross}</tr>"
        )

        chip = (
            '<span class="chip chip--quiet src-chip">单源</span>' if single else ""
        )
        table_rows.append(
            f'<tr{data_era}><th scope="row">{short}<small>{venue}</small>{chip}</th>'
            f'<td class="mono">{p["year"]}</td>'
            f"<td>{domain}</td>"
            f"<td>{artifact}</td>"
            f"<td>{verification}</td>"
            f'<td class="num">{fmt(p["scale_n"])}<span class="u">{unit}</span></td>'
            f'<td class="marks">{dot_spans(p["marks"])}</td></tr>'
        )

html = HTML.read_text(encoding="utf-8")
for start, end, block in (
    ("<!-- BEGIN MATRIX ROWS", "<!-- END MATRIX ROWS -->", matrix_rows),
    ("<!-- BEGIN TABLE ROWS", "<!-- END TABLE ROWS -->", table_rows),
):
    pattern = re.compile(
        r"(" + re.escape(start) + r"[^\n]*\n)(.*?)([ \t]*" + re.escape(end) + r")",
        re.S,
    )
    body = "\n".join(block) + "\n"
    html, n = pattern.subn(lambda m: m.group(1) + body + m.group(3), html)
    assert n == 1, (start, n)

HTML.write_text(html, encoding="utf-8")
print(f"matrix rows: {len(matrix_rows)} (incl. 4 era rows)")
print(f"table rows: {len(table_rows)} (incl. 4 era rows)")
