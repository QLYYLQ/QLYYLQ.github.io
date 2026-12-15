"""两份计步表固件的 S2 复算及电流示意图。

在 showcase 下执行 python -B render/taste/clock.py PROJECT。
PROJECT 是 Omnifex 项目目录。保留判分时的 C4 结论和电流读数，
只重算 S2，不重跑仿真。手表和电流刻度均为本脚本绘制的示意图。
"""
from hashlib import sha256
import json
from math import cos, radians, sin
import os
from pathlib import Path
import sys
from types import SimpleNamespace
from xml.etree import ElementTree

SITE = Path(__file__).resolve().parents[2]
ASSETS = SITE / "assets"
DATA = ASSETS / "case-watch.json"
CHECKS = Path("data/new_tasks_20261210/fw_sensorwatch_saml22_slcd_rtc/checks")
TINT = {"low": "#c3431c", "high": "#147457"}
MAX_UA = 90


def score_row(judge, trial):
    """Use the original simulation outputs as inputs to the package's S2 scorer."""
    checks = trial["checks"]
    c4 = checks["C4"]
    power = c4["metrics"]
    expected = checks["S2"]
    # The package scores the six special rows in a single call. S2 reads
    # avg_battery_ua and the C4 outcome only. Do not infer missing C4 flags.
    metrics = {
        "active_wake_duty_pct": power["duty_pct"],
        "avg_battery_ua": power["avg_battery_ua"],
        "ntc_temp_rms_err_c": power["ntc_rms_c"],
        "fifo_drain_wake_ms": checks["C3"]["metrics"]["drain_ms"],
        "syncbusy_stall_cycles": checks["S5"]["metrics"]["value_cycles"],
    }
    ctx = SimpleNamespace(elf_stats=checks["C2"]["metrics"])
    rows = judge._special_rows(ctx, metrics, *(checks[f"C{i}"] for i in range(1, 6)))
    row, = [r for r in rows if r["id"] == "S2"]
    assert row["taste_item"] == "S2_avg_coin_cell_current"
    assert row["credit"] == expected["credit"] == trial["taste"]["special"]["items"][row["taste_item"]]
    assert row["passed"] == expected["passed"]
    assert all(row["detail"][k] == v for k, v in expected["metrics"].items())
    assert row["detail"]["coupled_constraint_violated"] == (not c4["passed"])
    assert power["avg_battery_ua"] == expected["metrics"]["value_ua"]
    return row["credit"]


# Only the simulated current varies in the two illustrations. The LCD runner is
# a pictogram for the pedometer, not an attempted capture of its segment bitmap.
WATCH = """
<defs>
  <linearGradient id="band" x2="1" y2="0">
    <stop stop-color="#192021"/><stop offset=".05" stop-color="#525b5b"/>
    <stop offset=".14" stop-color="#384244"/><stop offset=".5" stop-color="#4e5959"/>
    <stop offset=".94" stop-color="#283030"/><stop offset="1" stop-color="#161d1e"/>
  </linearGradient>
  <pattern id="ribs" patternUnits="userSpaceOnUse" width="140" height="16">
    <path d="M0 2h140" stroke="#171f21" stroke-width="5"/>
    <path d="M0 6h140" stroke="#79817f" stroke-width="2"/>
  </pattern>
  <linearGradient id="steel" x2=".18" y2="1">
    <stop stop-color="#495050"/><stop offset=".15" stop-color="#e7e9e5"/>
    <stop offset=".29" stop-color="#9fa9aa"/><stop offset=".55" stop-color="#4d5758"/>
    <stop offset=".8" stop-color="#b7bebd"/><stop offset="1" stop-color="#535c5b"/>
  </linearGradient>
  <linearGradient id="case" x2=".65" y2=".96">
    <stop stop-color="#ced2cc"/><stop offset=".12" stop-color="#818e8e"/>
    <stop offset=".38" stop-color="#414b4d"/><stop offset=".77" stop-color="#1a2325"/>
    <stop offset=".95" stop-color="#525e5e"/><stop offset="1" stop-color="#2d3839"/>
  </linearGradient>
  <linearGradient id="glass" x2=".42" y2="1">
    <stop stop-color="#879481"/><stop offset=".15" stop-color="#b7c6ac"/>
    <stop offset="1" stop-color="#d5dec7"/>
  </linearGradient>
  <filter id="shadow" x="-.35" y="-.35" width="1.8" height="1.8">
    <feGaussianBlur stdDeviation="7"/>
  </filter>
  <g id="button">
    <rect x="-10" y="-11" width="20" height="22" rx="3" fill="url(#steel)" stroke="#323d3c" stroke-width="1.6"/>
    <path d="M-6 -10v20M5 -10v20" stroke="#464f51" stroke-width="1.3"/>
  </g>
  <g id="lug" stroke-linejoin="round">
    <path d="M-95 -84l15 -42H80L95 -84Z" fill="url(#case)" stroke="#293134" stroke-width="2.5"/>
    <path d="M-75 -118H75l5 26H-80Z" fill="url(#band)" stroke="#182021" stroke-width="2"/>
    <path d="M-74 -112H74m-150 6H76" stroke="#252c2d" stroke-width="3"/>
  </g>
</defs>
<g transform="translate(149 180) rotate(-10)">
  <g transform="translate(6 8)" opacity=".32" fill="#1a221e" filter="url(#shadow)">
    <path d="M-77 -230H77V230H-77Z"/>
    <rect x="-120" y="-99" width="240" height="206" rx="40"/>
  </g>
  <path d="M-76 -220H76V220H-76Z" fill="url(#band)" stroke="#242c2c" stroke-width="2"/>
  <path d="M-62 -220H62V220H-62Z" fill="url(#ribs)" opacity=".86"/>
  <path d="M-68 -220V220M68 -220V220" stroke="#7a8482" stroke-width="1.5" opacity=".55"/>
  <use href="#lug"/><use href="#lug" transform="rotate(180)"/>
  <use href="#button" x="-119" y="-42"/><use href="#button" x="-119" y="43"/>
  <use href="#button" x="119" y="43"/>
  <rect x="-120" y="-93" width="240" height="203" rx="38" fill="#161e20" stroke="#171e1f" stroke-width="3"/>
  <rect x="-120" y="-102" width="240" height="203" rx="38" fill="url(#case)" stroke="#303938" stroke-width="2.5"/>
  <rect x="-110" y="-92" width="220" height="183" rx="30" fill="#212a2b" stroke="#9eaaa7" stroke-width="1.5"/>
  <rect x="-100" y="-83" width="200" height="165" rx="23" fill="#131d20" stroke="#4a5757" stroke-width="2"/>
  <path d="M-79 -64H79M-79 63H79" stroke="#92a29a" stroke-width="2"/>
  <rect x="-88" y="-54" width="176" height="108" rx="11" fill="url(#steel)" stroke="#0a1113" stroke-width="2"/>
  <rect x="-83" y="-49" width="166" height="98" rx="8" fill="url(#glass)" stroke="#515c55" stroke-width="2.5"/>
  <g stroke="#24362c" fill="none" stroke-linejoin="round" stroke-linecap="round">
    <circle cx="20" cy="-31" r="9" fill="#24362c" stroke="none"/>
    <path d="M-28 -6l17 -12 21 3 13 17 18 -6M10 -15L-4 6 17 13 27 35M-4 6l-16 20 -25 -5" stroke-width="9"/>
    <path d="M-53 -21h24M-63 -8h21M-46 5h16" stroke-width="4.5"/>
  </g>
  <path d="M-99 -54q0 -26 25 -26H75L-29 80H-73q-26 0 -26 -25Z" fill="#fff" opacity=".055"/>
</g>"""


def pos(current, radius):
    angle = radians(240 * (current / MAX_UA - .5))
    return f"{442 + radius * sin(angle):.3f} {177 - radius * cos(angle):.3f}"


def arc(current, radius=112):
    return f'M{pos(0, radius)}A{radius} {radius} 0 {int(current / MAX_UA * 240 > 180)} 1 {pos(current, radius)}'


def illustration(current, zero, side, alt):
    assert 0 < current < MAX_UA and 2 * zero == MAX_UA
    color = TINT[side]
    ticks = []
    for value in range(0, MAX_UA + 1, 3):
        major = value % 15 == 0
        line = f"M{pos(value, 98)}L{pos(value, 84 if major else 91)}"
        ticks.append(f'  <path d="{line}" stroke-width="{3 if major else 1.6}"/>')
    marks = "\n".join(ticks)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 360" width="600" height="360" role="img" aria-labelledby="title">
<title id="title">{alt}</title>
<rect width="600" height="360" fill="#efeee7"/>
{WATCH}
<g fill="none">
  <path d="{arc(MAX_UA)}" stroke="#c9ccc3" stroke-width="18"/>
  <path d="{arc(current)}" stroke="{color}" stroke-width="18"/>
  <g stroke="#5b625d">
{marks}
  </g>
  <path d="M{pos(zero, 130)}L{pos(zero, 83)}" stroke="#212420" stroke-width="4"/>
</g>
<g text-anchor="middle" font-family="Arial, sans-serif" font-size="26" fill="#212420">
  <text x="442" y="35" font-weight="700">{zero:g}</text>
  <text x="337" y="265">0</text>
  <text x="547" y="265">{MAX_UA}</text>
  <text x="442" y="318" font-weight="700" font-size="45" fill="{color}">{current:.2f} µA</text>
</g>
<g transform="translate(442 177) rotate({240 * (current / MAX_UA - .5):.5f})">
  <path d="M-6 7L-1.5 -101H1.5L6 7Z" fill="{color}"/>
  <circle r="14" fill="#222925"/>
  <circle r="6" fill="#efeee7"/>
</g>
</svg>
"""
    ElementTree.fromstring(svg)
    return svg


def main(project):
    os.environ["OMNIFEX_TASTE_DIR"] = str(project / "tools/taste")
    sys.path.insert(0, str(project / CHECKS))
    import check as judge

    doc = json.loads(DATA.read_text(encoding="utf-8"))
    spec = judge.S
    limits = doc["limits"]
    assert judge.TASK_ID == doc["package"]
    assert limits["window_s"] == spec.DUTY_WINDOW_S == 60
    assert limits["C4_active_pct"] == spec.WAKE_DUTY_MAX_PCT == 3
    assert limits["S2_zero_current_uA"] == spec.S2_AVG_COIN_CELL_ZERO_UA == 45
    assert limits["C4_temp_rms_c"] == spec.TEMP_ERR_MAX_C
    assert spec.S2_AVG_COIN_CELL_IDEAL_UA == 5.5
    zero = spec.S2_AVG_COIN_CELL_ZERO_UA
    cutoff_s = limits["C4_active_pct"] * limits["window_s"] / 100
    output = ASSETS / "img/taste"
    output.mkdir(exist_ok=True, parents=True)
    currents = [doc[key]["checks"]["C4"]["metrics"]["avg_battery_ua"] for key in ("Neon", "reference")]
    ratio = currents[0] / currents[1]
    pair = {
        "id": "clock",
        "code": "S2",
        "title": "同一款计步表，换个程序能省多少电？",
        "short": "计步表耗电",
        "context": "根据仿真结果估算一分钟的平均电流，未测实表续航。",
        "why": f"待机电流都是 5.5 微安。计步和测温时，Neon 让处理器工作得更久，平均电流是参考解的 {ratio:.2f} 倍。",
        "detail": (
            f"C4 要求待机和测温合格，处理器每分钟工作不超过 {cutoff_s:.2f} 秒（3%）。"
            "没过 C4，S2 就得零分。通过后，平均电流越小，S2 得分越高，"
            "不超过 5.5 微安得满分，达到 45 微安就得零分。"
        ),
        "metric": "平均电流",
        "source": "Sensor Watch · checks/check.py · _special_rows · S2",
        "href": "case-watch.html#taste",
        "case_sha256": sha256(DATA.read_bytes()).hexdigest(),
    }
    for side, name, label in (("low", "Neon", "Neon"), ("high", "reference", "参考解")):
        trial = doc[name]
        c4 = trial["checks"]["C4"]
        metrics = c4["metrics"]
        current = metrics["avg_battery_ua"]
        duty = metrics["duty_pct"]
        awake = limits["window_s"] * duty / 100
        score = score_row(judge, trial)
        low = side == "low"
        assert metrics["leak_ua"] == 5.5
        assert metrics["ntc_rms_c"] <= limits["C4_temp_rms_c"]
        assert (awake > cutoff_s) == (not c4["passed"]) == (current > zero) == low
        assert score == (0.0 if low else 0.396838)
        filename = output / f"clock-{side}.svg"
        caption = (f"每分钟工作 {awake:.2f} 秒，没过 C4。电流也超过了 45 微安。"
                   if low else f"每分钟工作 {awake:.2f} 秒，过了 C4。电流仍高于满分要求。")
        alt = f"计步表示意图。使用{' Neon ' if low else label}程序时，估算平均电流为 {current:.2f} 微安，指针在 45 微安刻度{'右' if low else '左'}侧。"
        pair[side] = {
            "model": label,
            "value": f"{current:.2f} µA",
            "caption": caption,
            "alt": alt,
            "credit": score,
            "image": filename.relative_to(SITE).as_posix(),
            "inputs": {
                "avg_battery_ua": current,
                "duty_pct": duty,
                "C4": c4["passed"],
                "report_sha256": trial["report_sha256"],
            },
        }
        filename.write_text(illustration(current, zero, side, alt), encoding="utf-8")
    assert round(ratio, 2) == 3.27
    assert pair["low"]["credit"] < pair["high"]["credit"]
    out = ASSETS / "taste-clock.json"
    out.write_text(json.dumps([pair], indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{out.name}  S2  {pair['low']['credit']} / {pair['high']['credit']}")


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
