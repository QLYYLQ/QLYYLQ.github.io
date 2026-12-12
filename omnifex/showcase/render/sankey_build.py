#!/usr/bin/env python3
"""Build the static taxonomy Sankey SVG for showcase/index.html.

Reads ../assets/content.json (the single fact source), writes sankey.svg next
to this script. Geometry only; no data is invented.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
with open(os.path.join(ROOT, "assets", "content.json"), encoding="utf-8") as fh:
    DATA = json.load(fh)

SANKEY = DATA["taxonomy"]["sankey"]
NODES = {n["id"]: n for n in SANKEY["nodes"]}
LINKS = SANKEY["links"]

L1_IDS = ["L1:PCB", "L1:CAD", "L1:Joint", "L1:Firmware", "L1:SPICE-RF"]
TIER_IDS = ["T:hard", "T:mid", "T:easy", "T:unrated"]

COLOR = {
    "L1:PCB": "var(--s1)",
    "L1:CAD": "var(--s2)",
    "L1:Joint": "var(--s3)",
    "L1:Firmware": "var(--chart-deemph)",
    "L1:SPICE-RF": "var(--chart-deemph)",
}


def short(label):
    """Drop the machine key parenthesis; keep the human name."""
    return label.split(" (")[0]


# ---- graph ----------------------------------------------------------------
out = {src: [] for src in L1_IDS}          # L1 -> [L2 ids]
val = {}                                    # (src, dst) -> count
for link in LINKS:
    val[(link["source"], link["target"])] = link["value"]
    if link["source"] in out:
        out[link["source"]].append(link["target"])

for src in L1_IDS:
    out[src].sort(key=lambda d: (-val[(src, d)], SANKEY["nodes"].index(NODES[d])))

l2_order = [l2 for src in L1_IDS for l2 in out[src]]

l1_total = {src: sum(val[(src, d)] for d in out[src]) for src in L1_IDS}
tier_total = {t: sum(val[(l2, t)] for l2 in l2_order if (l2, t) in val) for t in TIER_IDS}

TOTAL = sum(l1_total.values())
assert TOTAL == 130, TOTAL
l2_total = {l2: sum(val[(l2, t)] for t in TIER_IDS if (l2, t) in val) for l2 in l2_order}
assert sum(l2_total.values()) == TOTAL

# ---- geometry -------------------------------------------------------------
H = 772
PAD_T, PAD_B = 14, 14
GROUP_GAP = 11
SCALE = (H - PAD_T - PAD_B - GROUP_GAP * (len(L1_IDS) - 1)) / TOTAL

X_L1, W = 12, 10
X_L2 = 466
X_T = 872
NAME_DX = 12
LABEL_GAP_L2 = 15.5

# L1 vertical bands
l1_band = {}
y = PAD_T
for src in L1_IDS:
    h = l1_total[src] * SCALE
    l1_band[src] = (y, h)
    y += h + GROUP_GAP

# L2 vertical positions, contiguous inside each band
l2_band = {}
for src in L1_IDS:
    y = l1_band[src][0]
    for l2 in out[src]:
        h = l2_total[l2] * SCALE
        l2_band[l2] = (y, h)
        y += h

# tier column, contiguous
t_band = {}
y = PAD_T
for t in TIER_IDS:
    h = tier_total[t] * SCALE
    t_band[t] = (y, h)
    y += h


def esc(text):
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


parts = []
add = parts.append

# ---- link ribbons ---------------------------------------------------------
# L1 -> L2
for src in L1_IDS:
    cur = l1_band[src][0]
    for l2 in out[src]:
        v = val[(src, l2)]
        h = v * SCALE
        y0, y1 = cur, l2_band[l2][0]
        mid = (X_L2 - (X_L1 + W)) * 0.5 + X_L1 + W
        add(
            f'<path d="M{X_L1 + W},{y0:.1f} C{mid:.0f},{y0:.1f} {mid:.0f},{y1:.1f} '
            f'{X_L2},{y1:.1f}" fill="none" stroke="{COLOR[src]}" stroke-opacity=".18" '
            f'stroke-width="{h:.1f}"><title>{esc(short(NODES[src]["label"]))} → '
            f'{esc(short(NODES[l2]["label"]))}：{v} 道</title></path>'
        )
        cur += h

# L2 -> tier
t_cursor = {t: t_band[t][0] for t in TIER_IDS}
for l2 in l2_order:
    src_color = COLOR[[s for s in L1_IDS if l2 in out[s]][0]]
    cur = l2_band[l2][0]
    mid = (X_T - (X_L2 + W)) * 0.5 + X_L2 + W
    for t in TIER_IDS:
        if (l2, t) not in val:
            continue
        v = val[(l2, t)]
        h = v * SCALE
        y0 = cur
        y1 = t_cursor[t]
        add(
            f'<path d="M{X_L2 + W},{y0:.1f} C{mid:.0f},{y0:.1f} {mid:.0f},{y1:.1f} '
            f'{X_T},{y1:.1f}" fill="none" stroke="{src_color}" stroke-opacity=".18" '
            f'stroke-width="{h:.1f}"><title>{esc(short(NODES[l2]["label"]))} → '
            f'{esc(NODES[t]["label"])}：{v} 道</title></path>'
        )
        cur += h
        t_cursor[t] += h

# ---- nodes ----------------------------------------------------------------
for src in L1_IDS:
    yy, hh = l1_band[src]
    add(f'<rect x="{X_L1}" y="{yy:.1f}" width="{W}" height="{hh:.1f}" fill="{COLOR[src]}"/>')
for l2 in l2_order:
    yy, hh = l2_band[l2]
    src_color = COLOR[[s for s in L1_IDS if l2 in out[s]][0]]
    add(f'<rect x="{X_L2}" y="{yy:.1f}" width="{W}" height="{hh:.1f}" fill="{src_color}"/>')
for t in TIER_IDS:
    yy, hh = t_band[t]
    add(f'<rect x="{X_T}" y="{yy:.1f}" width="{W}" height="{hh:.1f}" fill="var(--ink)"/>')

# ---- labels ---------------------------------------------------------------
FONT = "Instrument Sans, PingFang SC, Noto Sans SC, sans-serif"
MONO = "IBM Plex Mono, monospace"
STROKE = "var(--paper)"


def text(x, y, body, size=12.5, weight="500", fill="var(--ink)", anchor="start", mono=False):
    fam = MONO if mono else FONT
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" font-family="{fam}" font-size="{size}" '
        f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" stroke="{STROKE}" '
        f'stroke-width="3.5" paint-order="stroke" stroke-linejoin="round">{body}</text>'
    )


# L1: two lines, name above count
for src in L1_IDS:
    yy, hh = l1_band[src]
    cy = yy + hh / 2
    add(text(X_L1 + W + NAME_DX, cy - 1, esc(short(NODES[src]["label"])), size=14, weight="600"))
    add(text(X_L1 + W + NAME_DX, cy + 14, f'{l1_total[src]} 道', size=11, weight="400",
             fill="var(--ink-3)", mono=True))

# L2: single line name + count, pushed apart to avoid collisions
labels = []
cur = 20.0
for l2 in l2_order:
    yy, hh = l2_band[l2]
    cy = yy + hh / 2 + 4.2
    ly = max(cy, cur)
    labels.append((l2, cy, ly))
    cur = ly + LABEL_GAP_L2

# if the last label runs past the frame, push the whole stack up
overflow = labels[-1][2] - (H - 6)
if overflow > 0:
    labels = [(l2, cy, ly - overflow) for l2, cy, ly in labels]
    for i in range(len(labels) - 2, -1, -1):
        l2, cy, ly = labels[i]
        nxt = labels[i + 1][2]
        if ly > nxt - LABEL_GAP_L2:
            labels[i] = (l2, cy, nxt - LABEL_GAP_L2)

for l2, cy, ly in labels:
    if abs(ly - 4.2 - cy) > 1.2:
        add(
            f'<line x1="{X_L2 + W}" y1="{cy - 4.2:.1f}" x2="{X_L2 + W + 6:.1f}" '
            f'y2="{ly - 4.2:.1f}" stroke="{STROKE}" stroke-width="1"/>'
        )
    add(
        text(
            X_L2 + W + NAME_DX,
            ly,
            f'{esc(short(NODES[l2]["label"]))}<tspan fill="var(--ink-3)" '
            f'font-family="{MONO}" font-size="11" dx="7">{l2_total[l2]}</tspan>',
            size=12.5,
        )
    )

# tiers: name + count
for t in TIER_IDS:
    yy, hh = t_band[t]
    cy = yy + hh / 2 + 4.2
    add(
        text(
            X_T + W + NAME_DX,
            cy,
            f'{esc(NODES[t]["label"])}<tspan fill="var(--ink-3)" font-family="{MONO}" '
            f'font-size="11" dx="7">{tier_total[t]}</tspan>',
            size=12.5,
        )
    )

# column headers
add(text(X_L1, 10, "领域", size=10.5, weight="500", fill="var(--ink-3)", mono=True))
add(text(X_L2, 10, "题型 / 二级类型", size=10.5, weight="500", fill="var(--ink-3)", mono=True))
add(text(X_T, 10, "难度", size=10.5, weight="500", fill="var(--ink-3)", mono=True))

SVG = (
    f'<svg class="sankey" viewBox="0 0 1000 {H}" role="img" aria-label="桑基图：130 道题从'
    "五个领域经十八类题型流向四档难度；PCB 40、CAD 34、联合 31、固件 17、SPICE 与 RF 8；"
    'hard 22、mid 79、easy 28、未定 1">'
    + "".join(parts)
    + "</svg>"
)

with open(os.path.join(HERE, "sankey.svg"), "w", encoding="utf-8") as fh:
    fh.write(SVG)

print(f"total={TOTAL} scale={SCALE:.4f} size={len(SVG)} bytes")
print("labels:")
for l2, cy, ly in labels:
    print(f"  {short(NODES[l2]['label']):<22} center={cy:7.1f} label={ly:7.1f} drift={ly-cy:6.1f}")
