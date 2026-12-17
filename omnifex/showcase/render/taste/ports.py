"""Rebuild the BekantX side-clearance plates at a shared orthographic scale.

python -B render/taste/ports.py PROJECT [--works SONNET_WORK NEON_WORK]

Defaults to measured hood sections and the two original reports preserved in
the showcase. With --works, re-probe the boards, recut both submitted STEPs
and repeat the package's C8 alignment check. Use the project's CAD Python.
"""
from argparse import ArgumentParser
from hashlib import sha256
import json
from math import isclose
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

ASSETS = Path(__file__).resolve().parents[2] / "assets"
CASE = ASSETS / "case-enclosure.json"
CHECKS = Path("data/new_tasks_20261210/joint_bekantx_curved_enclosure/checks")
INK = "#212420"
PX = 33.0  # viewBox units per mm in both axes
MODELS = (("sonnet", "Sonnet 5.5", "low", "#c3431c"), ("neon", "Neon", "high", "#147457"))

# Y,Z in board mm at the exact C8 measurement plane (X=130.7). Each entry
# describes the *end* of one line or quarter arc. Loops are clockwise on screen.
# Section geometry only, keyed to the two STEP digests in the source case.
CUTS = {
    "sonnet": [[
        (19.3, 6.2, 0), (20.2, 6.2, 0), (20.2, 2.5, 0), (31.9, 2.5, 0),
        (31.9, 6.2, 0), (32.8, 6.2, 0), (32.8, 1.9, 0), (19.3, 1.9, 0),
    ]],
    "neon": [[
        (16.75, 7.6, 0), (20.25, 11.1, 3.5), (31.85, 11.1, 0), (35.35, 7.6, 3.5),
        (35.35, 1.8, 0), (31.85, -1.7, 3.5), (20.25, -1.7, 0), (16.75, 1.8, 3.5),
    ], [
        (18.95, 6.9, 0), (20.95, 8.9, 2), (31.15, 8.9, 0), (33.15, 6.9, 2),
        (33.15, 2.5, 0), (31.15, .5, 2), (20.95, .5, 0), (18.95, 2.5, 2),
    ]],
}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def section(shape, x, model):
    """Reconstruct the submitted solid's edges and match every line and arc."""
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Section
    from OCP.BRepAdaptor import BRepAdaptor_Curve
    from OCP.GeomAbs import GeomAbs_Circle, GeomAbs_Line
    from OCP.gp import gp_Pln, gp_Pnt, gp_Dir
    from OCP.TopAbs import TopAbs_EDGE
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopoDS import TopoDS

    plane = gp_Pln(gp_Pnt(x, 0, 0), gp_Dir(1, 0, 0))
    edges = TopExp_Explorer(BRepAlgoAPI_Section(shape, plane, True).Shape(), TopAbs_EDGE)
    as_edge = TopoDS.Edge_s if hasattr(TopoDS, "Edge_s") else TopoDS.Edge
    found = {}
    while edges.More():
        curve = BRepAdaptor_Curve(as_edge(edges.Current()))
        t0, t1 = curve.FirstParameter(), curve.LastParameter()
        ends = [tuple(round(n, 6) for n in curve.Value(t).Coord()[1:]) for t in (t0, t1)]
        assert curve.GetType() in (GeomAbs_Circle, GeomAbs_Line)
        radius = 0
        if curve.GetType() == GeomAbs_Circle:
            radius = round(curve.Circle().Radius(), 6)
            assert isclose(t1 - t0, 1.5707963268, abs_tol=1e-6)
        key = frozenset(ends)
        assert key not in found
        found[key] = radius
        edges.Next()
    contours = []
    for loop in CUTS[model]:
        points = []
        for i, (y, z, r) in enumerate(loop):
            key = frozenset((loop[i - 1][:2], (y, z)))
            radius = found.pop(key)
            assert radius == r
            points.append((y, z, radius))
        contours.append(points)
    assert not found
    return contours


def probe(work, model, trial, judge, iface):
    """Only the graded hood and bezel are needed to repeat C8."""
    shapes = {}
    for name in ("usb_hood.step", "bezel.step"):
        path = work / "cad" / name
        assert digest(path) == trial["sha256"][name]
        shapes[name] = judge.stepio.load_shape(path)
    with TemporaryDirectory() as scratch:
        pcb = judge.probe_pcb(work / "pcb" / "BekantX.kicad_pcb", Path(scratch))
    assert pcb["usb"] == iface["usb"]
    passed, readings = judge.check_alignment(pcb, shapes, iface)
    c8 = trial["required"]["C8"]
    assert passed == c8["passed"] and readings == c8["readings"]
    return section(shapes["usb_hood.step"], pcb["usb"]["cx"], model)


def read_gap(loops, usb, z):
    """Intersect the mid-height ray with each upright edge of the cut."""
    walls = []
    for loop in loops:
        for i, (y, hi, r) in enumerate(loop):
            y0, lo, _ = loop[i - 1]
            if min(lo, hi) < z < max(lo, hi):
                assert r == 0 and y == y0
                walls.append(y)
    _, left, right, _ = sorted(walls)
    assert isclose(usb["y0"] - left, right - usb["y1"])
    return round(min(usb["y0"] - left, right - usb["y1"]), 3)


def score(judge, trial, gap):
    """Recompute the S5 row using the two original C7/C8 gates and their C8 input."""
    p = judge.P
    c8 = trial["required"]["C8"]["readings"]
    assert gap == c8["usb_clearance_mm"] == trial["taste"]["readings"]["S5"]["usb_clearance_mm"]
    assert c8["usb_mouth_blocked"] == 0 and trial["taste"]["basic"]["JB05"] == 1.0
    violations = [c for c in ("C7", "C8") if not trial["required"][c]["passed"]]
    raw = judge.RM.asymptotic_gated_pareto(
        gap, p["usb_clear_ideal_mm"], p["usb_clear_zero_mm"], p["usb_clear_half_mm"],
        power=p["ramp_power"],
    )
    row = judge.TR.gated_special_row(
        "S5_usb_shroud_fit", "S5", "USB-C protective hood side-clearance precision",
        raw, {"usb_clearance_mm": gap}, violations, "M",
    )
    assert not violations and row["credit"] == trial["taste"]["special"]["S5"]
    return row["credit"]


DEFS = """
<defs>
 <clipPath id="plate"><rect width="600" height="360"/></clipPath>
 <linearGradient id="steel" x2=".2" y2="1">
  <stop stop-color="#f6f6f3"/><stop offset=".2" stop-color="#a9b1b1"/>
  <stop offset=".39" stop-color="#747e7f"/><stop offset=".57" stop-color="#dee2e0"/>
  <stop offset=".7" stop-color="#f2f1ec"/><stop offset="1" stop-color="#737e80"/>
 </linearGradient>
 <linearGradient id="liner" x2="0" y2="1">
  <stop stop-color="#111817"/><stop offset=".45" stop-color="#394342"/>
  <stop offset="1" stop-color="#19201f"/>
 </linearGradient>
 <linearGradient id="cut" x2=".4" y2="1">
  <stop stop-color="#aab2b1"/><stop offset=".55" stop-color="#c8cdca"/>
  <stop offset="1" stop-color="#a3adac"/>
 </linearGradient>
 <pattern id="hatch" patternUnits="userSpaceOnUse" width="13" height="13">
  <path d="M-1 1L1 -1M-1 14L14 -1M12 14L14 12" stroke="#6d7777" stroke-width="1.25"/>
 </pattern>
 <linearGradient id="contacts" x2="0" y2="1">
  <stop stop-color="#a07532"/><stop offset=".25" stop-color="#f3ce84"/>
  <stop offset=".45" stop-color="#fbebbe"/><stop offset="1" stop-color="#a27536"/>
 </linearGradient>
</defs>
"""


def receptacle(top):
    """Recognisable front symbol only. S5 uses the PCB footprint, never these edges.

    Dimensions of the HRO TYPE-C-31-M-12 mouth and tongue from a same-part
    STEP, sha256 77088cb61a1fb717dfe29943f591b64c29b61472b74104554725db11b5e94078.
    The BekantX PCB names this part, but does not supply its 3D model.
    """
    contacts = "".join(
        f'<rect x="{x:.3f}" y="1.275" width=".25" height=".61" fill="url(#contacts)"/>'
        for x in (1.6, 3.1, 3.6, 4.1, 4.6, 5.1, 5.6, 7.1)
    )
    return f"""
<g transform="translate({300 - 4.475 * PX:g} {top:g}) scale({PX:g})">
 <rect width="8.95" height="3.16" rx="1.3" fill="url(#steel)" stroke="#525d5e" stroke-width=".055"/>
 <rect x=".08" y=".08" width="8.79" height="3" rx="1.22" fill="none" stroke="#fbfbf6" stroke-width=".035"/>
 <rect x=".3" y=".3" width="8.35" height="2.56" rx="1" fill="url(#liner)" stroke="#1e2928" stroke-width=".05"/>
 <path d="M4.175 .02V.29" stroke="#667171" stroke-width=".045"/>
 <rect x="1.46" y="1.35" width="6.03" height=".65" rx=".1" fill="#050807" opacity=".6"/>
 <rect x="1.495" y="1.28" width="5.96" height=".6" rx=".08" fill="#28302f" stroke="#707b7c" stroke-width=".04"/>
 {contacts}
 <path d="M1.6 1.705h5.75" stroke="#1d211f" stroke-width=".164" opacity=".8"/>
</g>"""


def dimension(start, width, y, end_y, color, label, reference=False):
    """Outside-in arrows remain legible even across the 0.505 mm gap."""
    end = start + width * PX
    tick = y + (13 if reference else -13)
    dashes = 'stroke-dasharray="6 5"' if reference else ""
    return f"""
<g fill="{color}">
 <path d="M{start:g} {tick}V{end_y:g}M{end:g} {tick}V{end_y:g}" stroke="#efeee7" stroke-width="5"/>
 <path d="M{start:g} {tick}V{end_y:g}M{end:g} {tick}V{end_y:g}" {dashes} stroke="{color}" stroke-width="2.2"/>
 <path d="M{start-51:g} {y}H{end+30:g}" stroke="#efeee7" stroke-width="6"/>
 <path d="M{start-51:g} {y}H{end+30:g}" stroke="{color}" stroke-width="2.6"/>
 <path d="M{start:g} {y}l-15 -6v12ZM{end:g} {y}l15 -6v12Z"/>
 <text x="{start-61:g}" y="{y+10}" font-family="Arial, sans-serif" font-weight="700"
   font-size="{29 if reference else 34}" text-anchor="end">{label} mm</text>
</g>"""


def plate(usb, height, center_z, contours, gap, ideal, color, alt):
    def project(y, z):
        return f"{300 + PX * (y - usb['cy']):g} {180 - PX * (z - center_z):g}"

    outline = ""
    for loop in contours:
        outline += "M" + project(*loop[-1][:2])
        for y, z, r in loop:
            outline += (f"A{r * PX:g} {r * PX:g} 0 0 1 " if r else "L") + project(y, z)
        outline += "Z"
    w = (usb["y1"] - usb["y0"]) * PX
    h = height * PX
    x, y = 300 - w / 2, 180 - h / 2
    assert isclose(usb["cy"], (usb["y0"] + usb["y1"]) / 2)
    # The coloured bands are horizontal clearance at the centre height. Their
    # vertical span stays within the straight portion of both submitted walls.
    bands = "".join(
        f'<rect x="{start:g}" y="137" width="{gap * PX:g}" height="86" fill="{color}" opacity=".84"/>'
        for start in (x - gap * PX, x + w)
    )
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 360" overflow="hidden">
<title>{alt}</title>
{DEFS}
<rect width="600" height="360" fill="#efeee7"/>
<g fill-rule="evenodd" stroke-linejoin="round" clip-path="url(#plate)">
 <path d="{outline}" transform="translate(0 4)" fill="#28302f" opacity=".14"/>
 <path d="{outline}" fill="url(#cut)" stroke="#475150" stroke-width="2.2"/>
 <path d="{outline}" fill="url(#hatch)" opacity=".72"/>
</g>
<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="#d6dcda" stroke="#475150" stroke-width="2.2"/>
{receptacle(y)}
{bands}
{dimension(x+w, gap, 71, 137, color, f'{gap:.3f}')}
{dimension(x+w, ideal, 294, 223, INK, f'{ideal:g}', True)}
</svg>
"""
    ElementTree.fromstring(svg)
    return svg


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--works", nargs=2, type=Path, metavar=("SONNET_WORK", "NEON_WORK"))
    args = parser.parse_args()
    checks = args.project.resolve() / CHECKS
    sys.path.insert(0, str(checks))
    import check as judge

    p = judge.P
    case = json.loads(CASE.read_text(encoding="utf-8"))
    iface = json.loads((checks / "data/official_interface.json").read_text(encoding="utf-8"))
    usb = iface["usb"]
    height = p["usb_body_height_mm"]
    z_mid = p["pcb_z0_mm"] - height / 2
    ideal = p["usb_clear_ideal_mm"]
    assert case["task"] == judge.TASK_ID and usb["cx"] == 130.7 and usb["flipped"]
    assert (p["usb_clear_min_mm"], ideal, p["usb_clear_max_mm"]) == (.3, 1, 2.5)
    assert case["preferred"]["S5_usb_clearance_mm"] == ideal
    pair = {
        "id": "ports", "code": "S5",
        "title": "USB-C 插头能插进去，就够了吗？",
        "short": "插座余量",
        "context": "两张 BekantX 护罩剖面图比例相同，彩色部分是插座两侧的空隙。",
        "why": "两只护罩都通过了直插检查。装配时插座稍微偏一点，一边的缝就窄了。S5 要求两边各留够 1 毫米才给满分。",
        "detail": "护罩按两份交卷的三维模型剖开，灰框是判分用的插座边界，里面的接口仅作示意。程序在插座中心高度，从灰框两侧量到护罩内壁，按较窄的一边计分。间隙须在 0.30 至 2.50 毫米之间，零件干涉检查（C7）或开孔对齐检查（C8）没过，S5 就得零分。",
        "metric": "单侧间隙",
        "source": "BekantX · checks/check.py · check_alignment · S5_usb_shroud_fit",
        "href": "case-enclosure.html#taste",
        "case_sha256": digest(CASE),
    }
    out = ASSETS / "img/taste"
    out.mkdir(exist_ok=True, parents=True)
    for index, (key, name, side, color) in enumerate(MODELS):
        trial = case[key]
        contours = probe(args.works[index], key, trial, judge, iface) if args.works else CUTS[key]
        gap = read_gap(contours, usb, z_mid)
        credit = score(judge, trial, gap)
        assert gap == (0.505, 1.755)[index] and credit == (0.204203, 1.0)[index]
        label = f"{gap:.3f} mm"
        caption, shape = (
            ("U 形槽两边各留了半毫米多一点，离一毫米还差 0.495 毫米。", " U 形护罩"),
            ("圆角护罩每边都留够了 1 毫米，多出的部分不再加分。", "圆角护罩"),
        )[index]
        alt = f"{name} 的{shape}剖面。插座外框两侧各留 {gap:.3f} 毫米，下方标出 1 毫米作对照。"
        dest = out / f"ports-{side}.svg"
        dest.write_text(plate(usb, height, z_mid, contours, gap, ideal, color, alt), encoding="utf-8")
        pair[side] = {
            "model": name, "value": label, "caption": caption, "alt": alt, "credit": credit,
            "image": dest.relative_to(ASSETS.parent).as_posix(),
            "inputs": {
                "usb_clearance_mm": gap, "usb_clear_ideal_mm": ideal,
                "usb_mouth_blocked": trial["required"]["C8"]["readings"]["usb_mouth_blocked"],
                "C7": trial["required"]["C7"]["passed"], "C8": trial["required"]["C8"]["passed"],
                "JB05": trial["taste"]["basic"]["JB05"],
                "hood_sha256": trial["sha256"]["usb_hood.step"], "report_sha256": trial["sha256"]["report"],
            },
        }
        print(name, label, "S5", credit)
    (ASSETS / "taste-ports.json").write_text(
        json.dumps([pair], indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
