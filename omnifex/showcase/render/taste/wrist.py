"""Read the verified STEPs as solids. No delivery code imports."""

import sys, hashlib, json, tempfile, shutil
from pathlib import Path
import numpy as np
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Cut
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.gp import gp_Pnt, gp_Trsf, gp_Ax1, gp_Dir

here = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(here))
import studio as s
from hb_live_mesh import export

out = here.parent / "assets/img/taste"
inputs = Path(sys.argv[1])
colors = {
    "wrist_yoke_cnc": "819cac",
    "ratchet_pawl_arm": "ee751e",
    "carpal_tendon_bridge": "199278",
}
roots = {tag: inputs / tag for tag in ("astra", "opus", "neon", "ref", "alt", "adv")}
views = {}
for tag, folder in roots.items():
    print(tag, flush=True)
    frame = []
    for part, col in colors.items():
        sh = s.load_step(folder / (part + ".step"))
        frame.append(
            (
                s.tessellate(sh, 0.05, 0.2),
                s.sharp_edges(sh, 25, 0.06),
                tuple(bytes.fromhex(col)),
            )
        )
    views[tag] = frame
    if tag in ("astra", "opus", "neon"):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            (path / "hand").mkdir()
            for part in colors:
                shutil.copy(folder / (part + ".step"), path / "hand")
            hashes = {
                f.name: hashlib.sha256(f.read_bytes()).hexdigest()
                for f in (path / "hand").glob("*.step")
            }
            export(
                path,
                path / "empty",
                out / f"wrist-{tag}.glb",
                {"open": {}, "steel": [], "aluminum": ["wrist_yoke_cnc"]},
                hashes,
                colors,
                assembly="ORCA Hand V2 wrist",
                credit="ORCA Hand V2, ORCA Dexterity, Inc. CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ | Omnifex, three-part wrist submission, display mesh in mm.",
            )


def pictures(prefix, items, cam, center):
    x, y, v = s.camera(cam)
    allframes = {}
    for tag, fr in views.items():
        pts = [fr[i][0] for i in items]
        pos = np.concatenate(pts).reshape(-1, 3)
        mid = (pos.max(0) + pos.min(0)) / 2 if center else np.array([0.0, 0.0, 34.0])
        allframes[tag] = [
            (m - mid, [l - mid for l in edges], c)
            for i, (m, edges, c) in enumerate(fr)
            if i in items
        ]
    bounds = s.project_bounds(
        [m for fr in allframes.values() for m, _, _ in fr], [], x, y
    )
    for tag, fr in allframes.items():
        if prefix != "wrist" and tag in ["ref", "adv", "alt"]:
            continue
        meshes, lines, palette = zip(*fr)
        image = s.render(
            meshes,
            [l for z in lines for l in z],
            cam,
            880,
            720,
            bounds,
            color=palette,
            margin=0.07,
            ss=2,
            edge_bias=0.10,
            edge_rgb=(46, 52, 57),
            bg_top=(247, 246, 242),
            bg_bot=(230, 230, 224),
        )
        image.save(out / f"{prefix}-{tag}.webp", quality=93, method=5)


pictures("wrist", [0, 1, 2], (0.91, -0.77, 0.54), False)
pictures("pawl", [1], (0.36, -0.56, 1), True)


# Recompute the four finger keepouts from the same neutral configuration.
def keepout(x, angle):
    plate = BRepPrimAPI_MakeBox(gp_Pnt(x - 4, -8, 68), 8, 10, 20).Shape()
    tr = gp_Trsf()
    tr.SetRotation(gp_Ax1(gp_Pnt(x, -8, 66), gp_Dir(1, 0, 0)), np.deg2rad(angle))
    return BRepBuilderAPI_Transform(plate, tr, True).Shape()


readings = {}
for suffix in ("measurements", "controls"):
    readings.update(
        json.loads((here.parent / f"assets/taste-{suffix}.json").read_text())["wrist"]
    )
view = (0.98, -0.26, 0.58)
xa, ya, _ = s.camera(view)
scenes = {}
for tag in ("astra", "opus", "neon", "ref"):
    src = roots[tag]
    sh = s.load_step(src / "carpal_tendon_bridge.step")
    result = readings[tag]["finger_sweep_mm3"]
    for sign, key in [(1, "original"), (-1, "palmar")]:
        for i, angle in enumerate((0, 22.5, 45, 67.5, 90)):
            trials = []
            for x in (-12, -4, 4, 12):
                plate = keepout(x, angle * sign)
                hit = BRepAlgoAPI_Common(plate, sh).Shape()
                trials.append((s.volume_mm3(hit), plate, hit))
            volume, plate, hit = max(trials, key=lambda a: a[0])
            assert abs(volume - result[key][i]) < 0.0001
        assert result[key][-1] == max(result[key])
        pieces = [(sh, (46, 153, 126))]
        if volume > 0.0001:
            pieces = [
                (BRepAlgoAPI_Cut(sh, plate).Shape(), (46, 153, 126)),
                (hit, (235, 56, 13)),
            ]
        elem = []
        for part, rgb in pieces:
            elem.append(
                (s.tessellate(part, 0.045, 0.25), s.sharp_edges(part, 24, 0.08), rgb)
            )
        # Retain the actual edges rather than obscuring contact with an opaque dummy finger.
        box = s.sharp_edges(plate, 20, 0.08)
        elem.append((np.empty((0, 3, 3)), box, (0, 0, 0)))
        scenes[(tag, key)] = elem
allparts = [m for elems in scenes.values() for m in elems]
box = s.project_bounds(
    [a for a, b, c in allparts if len(a)],
    [l for a, b, c in allparts for l in b],
    xa,
    ya,
)
for (tag, key), items in scenes.items():
    mesh, edges, palette = zip(*items)
    pic = s.render(
        mesh,
        [l for g in edges for l in g],
        view,
        880,
        720,
        box,
        margin=0.065,
        color=palette,
        edge_rgb=(39, 61, 78),
        edge_bias=0.12,
        ss=2,
        bg_top=(247, 246, 242),
        bg_bot=(230, 230, 224),
    )
    pic.save(out / f"sweep-{tag}-{key}.webp", quality=94, method=6)
    print(tag, key)
