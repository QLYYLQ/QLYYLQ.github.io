"""Rebuild the BekantX plates from two unmodified directories of submitted STEPs.

Run with the Omnifex CAD Python. Supply Neon then Sonnet's cad/ as arguments.
"""
import argparse
from pathlib import Path

import json
from hashlib import sha256
import studio

OUT = Path(__file__).resolve().parents[1] / "assets/img/cases"
PARTS = ["curved_shell", "cradle", "bezel", "usb_hood"]
COLORS = [(53, 74, 92), (96, 135, 140), (209, 211, 209), (222, 114, 50)]
ASSEMBLY = (.68, -.94, .68)
HOOD = (1, -.61, .45)
EXPLODE = [(0, 0, -34), (0, 0, 0), (0, 0, 40), (25, 0, 0)]


def load(directory):
    parts = []
    for stem in PARTS:
        shape = studio.load_step(directory / f"{stem}.step")
        mesh = studio.tessellate(shape, .04, .18)
        print(directory.name, stem, "volume", round(studio.volume_mm3(shape), 2))
        parts.append((mesh, studio.sharp_edges(shape, 22, .035)))
    return parts


def plate(parts, offset, view, width, height, span, colors):
    meshes, edges = [], []
    for (mesh, polylines), shift in zip(parts, offset):
        meshes.append(mesh + shift)
        edges.extend(p + shift for p in polylines)
    xa, ya, _ = studio.camera(view)
    x0, x1, y0, y1 = studio.project_bounds(meshes, edges, xa, ya)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    # Fix scale for both submissions, center their projected bounding boxes.
    sy = span * height / width
    bounds = (cx - span / 2, cx + span / 2, cy - sy / 2, cy + sy / 2)
    assert x1 - x0 < span and y1 - y0 < sy, (x1 - x0, y1 - y0, span, sy)
    return studio.render(
        meshes, edges, view, width, height, bounds, color=colors,
        bg_top=(244, 246, 247), bg_bot=(232, 235, 237), edge_bias=.04,
        margin=0, ao_strength=.8, ss=2,
    )


def scores(cad, report):
    """Keep measured quantities and earned credits. Exclude run paths and logs."""
    raw = report.read_bytes()
    d = json.loads(raw)
    assert d["task_id"] == "joint_bekantx_curved_enclosure" and d["gradeable"]
    t = d["taste"]
    supports = next(c["detail"]["parts"] for c in d["checks"] if c.get("taste_item") == "CB14")
    return {
        "sha256": {"report": sha256(raw).hexdigest(), **{
            p.name: sha256(p.read_bytes()).hexdigest() for p in sorted(cad.glob("*.step"))
        }},
        "required": {c["id"]: {
            "title": c["title"], "passed": c["passed"],
            "readings": c["detail"] if c["id"] in ("C1", "C4", "C8", "C9") else c["metrics"]
        } for c in d["checks"] if c["required"]},
        "taste": {
            "CB14_support_volume_mm3": {part: row["v_sup_mm3"] for part, row in supports.items()},
            "hygiene": t["hygiene"]["items"],
            "basic": t["basic_eng"]["items"],
            "basic_by_domain": t["basic_eng"]["domains"],
            "special": t["special"]["items"],
            **{k: t[k] for k in ("basic_eng_pct", "special_pct", "hygiene_multiplier", "taste_pct")},
            "readings": {c["taste_item"]: {
                k: v for k, v in c["detail"].items()
                if k not in ("parts", "rsi_metrics", "seconds", "script", "version", "scope", "item")
            } for c in d["checks"] if c.get("taste_scope") == "scored"},
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("neon", type=Path)
    parser.add_argument("sonnet", type=Path)
    parser.add_argument("--reports", type=Path, nargs=2, metavar=("NEON", "SONNET"))
    args = parser.parse_args()
    inputs = {"neon": args.neon, "sonnet": args.sonnet}
    if args.reports:
        data = {
            "task": "joint_bekantx_curved_enclosure",
            "upstream": "https://github.com/MootSeeker/BekantX/tree/e98201bde3532992a54015720cef8fe415de1382",
            "tier": "mid", "image": "omnifex-judge:20261204",
            "review": {
                "neon": "判分修订 #50，沿用同一份交卷。",
                "sonnet": "保留 C1 原判。复核发现起点缺少工程规则文件，C4 和 C9 仍未通过。",
            },
            "limits": {
                "C4_part_volume_min_mm3": 200, "C9_wall_p01_min_mm": 1.2,
                "C8_usb_clearance_mm": [0.30, 2.50], "C10_fea_load_n": 20,
                "C10_stress_max_mpa": 18, "C11_ambient_c": 25,
                "C11_heat_mw": 300, "C11_temp_max_c": 68,
            },
            "preferred": {
                "S1_mass_g": 25, "S2_displacement_mm": 0.25, "S2_stress_mpa": 2,
                "S3_rise_c": 10, "S4_button_clearance_mm": 2.5, "S5_usb_clearance_mm": 1.0,
                "S6_window_margin_mm": 1.6, "CB20_fill_ratio": 0.12, "JB03_gap_mm": 1.0,
            },
            **{k: scores(v, r) for (k, v), r in zip(inputs.items(), args.reports)},
        }
        dest = OUT.parents[1] / "case-enclosure.json"
        dest.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for model, directory in inputs.items():
        parts = load(directory)
        for name, image in [
            ("hood", plate(parts[3:], [(0, 0, 0)], HOOD, 1000, 680, 35, COLORS[3:])),
            ("assembly", plate(parts, [(0, 0, 0)] * 4, ASSEMBLY, 1000, 680, 192, COLORS)),
            ("parts", plate(parts, EXPLODE, ASSEMBLY, 1000, 680, 255, COLORS)),
        ]:
            image.save(OUT / f"enclosure-{model}-{name}.png", optimize=True)
        if model == "neon":
            plate(parts, [(0, 0, 0)] * 4, ASSEMBLY, 800, 500, 180, COLORS).save(
                OUT / "enclosure-thumb.png", optimize=True)


if __name__ == "__main__":
    main()
