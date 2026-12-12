#!/usr/bin/env python3
"""Verify novelty.html against assets/content.json and the page's own sources.

Checks, in order:
  1. the 25 matrix rows and the 25 table rows carry the marks, year and scale
     of the matching paper in content.json;
  2. group headers (n, mean) equal gap.ratios;
  3. the ratios quoted in prose equal gap.ratios;
  4. ids are unique, every #anchor resolves, footnotes pair up;
  5. images exist and carry width/height/alt;
  6. no stale copy from the previous 31-entry table.

Exit code 0 = all pass. Run from the showcase directory:
    python3 -I render/novelty_check.py
"""

import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
HTML = ROOT / "novelty.html"
html = HTML.read_text(encoding="utf-8")
content = json.loads((ROOT / "assets" / "content.json").read_text(encoding="utf-8"))
papers = content["papers"]
ratios = content["gap"]["ratios"]

NAMES = {
    0: "PCB-Bench", 1: "PCBWorld", 2: "HWE-Bench", 3: "PCB-QA", 4: "PCBInnoBench",
    5: "Analog Design Bench", 6: "AnalogPortBench", 7: "VerilogEval", 8: "VeriGen",
    9: "RTLLM", 10: "CVDP", 11: "ChipBench", 12: "DeepCAD", 13: "Fusion 360 Gallery",
    14: "JoinABLe", 15: "Text2CAD", 16: "CAD-Recode", 17: "CADAgentBench",
    18: "EmbedAgent", 19: "EmbedGym", 20: "Future Internet", 21: "JSA closed-loop",
    22: "SWE-bench", 23: "SWE-bench Verified", 24: "MLE-bench",
}
INDEX = {v: k for k, v in NAMES.items()}
SOFTWARE = {22, 23, 24}

problems = []
def check(ok, msg):
    if not ok:
        problems.append(msg)

def block(start, end):
    m = re.search(re.escape(start) + r".*?-->", html)
    if not m:
        return ""
    s = re.search(re.escape("<!-- " + start), html).start()
    e = html.index("<!-- " + end + " -->", s)
    return html[s:e]

matrix_src = block("BEGIN MATRIX ROWS", "END MATRIX ROWS").splitlines()[1:]
table_src = block("BEGIN TABLE ROWS", "END TABLE ROWS").splitlines()[1:]

matrix_rows, matrix_eras = [], []
for line in matrix_src:
    if 'class="era"' in line:
        matrix_eras.append(re.search(r'<span class="era-year">(.*?)</span><span class="era-meta">(.*?)</span>', line).groups())
    elif 'scope="row"' in line:
        m = re.search(r'<span class="m-row-name">(.*?)</span><span class="m-row-venue">(.*?)</span>', line)
        matrix_rows.append({
            "name": m.group(1), "venue": m.group(2),
            "filled": line.count('aria-label="记 1"'),
            "dots": line.count('class="dot'),
            "cross": '不适用' if '不适用' in line else ('0' if '<span class="sr-only">0</span>' in line else "?"),
            "early": 'data-era="early"' in line,
        })

table_rows, table_eras = [], []
for line in table_src:
    if 'class="era"' in line:
        table_eras.append(re.search(r'<span class="era-year">(.*?)</span><span class="era-meta">(.*?)</span>', line).groups())
    elif 'scope="row"' in line:
        m = re.search(
            r'<th scope="row">(.*?)<small>(.*?)</small>.*?</th><td class="mono">(\d+)</td>'
            r'<td>(.*?)</td><td>(.*?)</td><td>(.*?)</td><td class="num">([\d,]+)<span class="u">(.*?)</span></td>'
            r'<td class="marks">(.*?)</td>', line)
        if not m:
            problems.append("table row does not parse: " + line[:90])
            continue
        table_rows.append({
            "name": re.sub(r"<.*?>", "", m.group(1)).strip(),
            "venue": m.group(2), "year": int(m.group(3)), "scale": m.group(7),
            "filled": m.group(9).count('aria-label="记 1"'),
            "dots": m.group(9).count('class="dot'),
            "early": 'data-era="early"' in line,
        })

check(len(matrix_rows) == 25, f"matrix rows = {len(matrix_rows)}, expected 25")
check(len(table_rows) == 25, f"table rows = {len(table_rows)}, expected 25")
check([r["name"] for r in matrix_rows] == [r["name"] for r in table_rows], "matrix and table row order differ")

for row in matrix_rows + table_rows:
    idx = INDEX.get(row["name"])
    if idx is None:
        problems.append("unknown row name: " + row["name"])
        continue
    p = papers[idx]
    check(row["filled"] == p["pre_swe_score"], f'{row["name"]}: filled {row["filled"]} != {p["pre_swe_score"]}')
    if "dots" in row:
        check(row["dots"] == 5, f'{row["name"]}: {row["dots"]} dot marks, expected 5')
    if "year" in row:
        check(row["year"] == p["year"], f'{row["name"]}: year {row["year"]} != {p["year"]}')
        want = f'{p["scale_n"]:,}'
        check(row["scale"] == want, f'{row["name"]}: scale {row["scale"]} != {want}')

for row in matrix_rows:
    idx = INDEX.get(row["name"])
    if idx is None:
        continue
    if idx in SOFTWARE:
        check(row["cross"] == "不适用", f'{row["name"]}: software cross cell should be n/a')
    else:
        check(row["cross"] == "0", f'{row["name"]}: hardware cross cell should be 0')
    check(row["early"] == (papers[idx]["year"] <= 2024 and idx not in SOFTWARE),
          f'{row["name"]}: data-era flag wrong')

# Group headers: count and mean must come from gap.ratios.
ERA_KEYS = [("2021–2024", "hw_2021_2024"), ("2025", "hw_2025"), ("2026", "hw_2026")]
for (era, meta), (want_era, key) in zip(matrix_eras, ERA_KEYS):
    r = ratios[key]
    check(era == want_era, f"era order: {era} != {want_era}")
    check(f"硬件 {r['n']} 条" in meta, f"{era}: count not from ratios ({meta})")
    check(f"{r['mean_score']:.2f}" in meta, f"{era}: mean not from ratios ({meta})")
check(len(matrix_eras) == 4 and matrix_eras[3][0] == "软件对照", "software era header missing")
check(len(table_eras) == 4 and table_eras[3][0] == "软件对照", "software era header missing in table")

# Prose ratios.
for expr, want, label in [
    (ratios["hw_2021_2024"]["mean_score"], "3.29", "2021–24 mean"),
    (ratios["hw_2026"]["mean_score"], "1.69", "2026 mean"),
]:
    check(f"{expr:.2f}" == want, f"{label}: ratios changed, page text hard-codes {want}")
check("3.29" in html and "1.69" in html, "group means missing from page")
for key in ("static_answer", "no_physical", "no_taste"):
    pct = f"{ratios['hw_2026'][key] * 100:.1f}"
    check(pct in html, f"2026 {key} = {pct}% missing from page")
check(ratios["hw_2021_2024"]["static_answer"] == 1.0 and ratios["hw_2021_2024"]["no_taste"] == 1.0,
      "2021–24 ①/⑤ are not 100%, page says they are")
check(ratios["all"]["no_taste"] == 0.6, "all.no_taste changed, page says 15 条（60%）")
check("15 条（60%）" in html and "15 / 25" in html, "taste gap figures missing")
check(abs(ratios["hardware_only"]["no_taste"] * 100 - 68.2) < 0.05, "hardware_only.no_taste changed")
check("68.2" in html, "68.2 missing")
check("11 / 22" in html and "11/22" in (ROOT / "PAPERS.md").read_text(encoding="utf-8"), "11/22 not sourced")
zeros = [i for i in range(25) if i not in SOFTWARE and papers[i]["pre_swe_score"] == 0]
check(len(zeros) == 5, f"hardware rows with all five marks 0 = {len(zeros)}, page says 5")
check(len([i for i in range(25) if i not in SOFTWARE]) == 22, "hardware rows != 22")
check("0 / 22" in html and "0/22" in (ROOT / "PAPERS_NOTES.md").read_text(encoding="utf-8"), "0/22 not sourced")

# Ids, anchors, footnotes.
ids = re.findall(r'\sid="([^"]+)"', html)
dupes = sorted({i for i in ids if ids.count(i) > 1})
check(not dupes, "duplicate ids: " + ", ".join(dupes))
for href in re.findall(r'href="#([^"]+)"', html):
    check(href in ids, f"dangling anchor #{href}")
fns = sorted(int(re.fullmatch(r"fn(\d+)", i).group(1)) for i in ids if re.fullmatch(r"fn\d+", i))
refs = sorted(int(re.fullmatch(r"fnref(\d+)", i).group(1)) for i in ids if re.fullmatch(r"fnref\d+", i))
check(fns == list(range(1, len(fns) + 1)), f"footnote ids not contiguous: {fns}")
check(refs == fns, f"footnote refs {refs} != footnotes {fns}")
for n in fns:
    check(f'href="#fn{n}"' in html, f"footnote {n} has no reference")
    check(f'href="#fnref{n}"' in html, f"footnote {n} has no back-link")

# Images.
for tag in re.findall(r"<img[^>]+>", html):
    src = re.search(r'src="([^"]+)"', tag).group(1)
    check((ROOT / src).exists(), f"missing image {src}")
    check(re.search(r'width="\d+"', tag) and re.search(r'height="\d+"', tag) and 'alt="' in tag,
          f"image missing width/height/alt: {src}")

# Stale copy from the old 31-entry table.
for stale in ("31 条", "30 条没有年份", "30 条论文", "前史", "前 SWE 时代", "没有年份与会议", "PCB-Bench 一条有 venue"):
    check(stale not in html, f"stale copy still present: {stale}")

if problems:
    print("FAIL")
    for p in problems:
        print(" -", p)
    sys.exit(1)

print("OK")
print(f"matrix rows: {len(matrix_rows)}  table rows: {len(table_rows)}")
print(f"footnotes: {len(fns)}  ids: {len(ids)}")
