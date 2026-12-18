"""Render paired C9 fields and C6 readings. Pass the directory of solver exports."""

from pathlib import Path
from itertools import product
import json, sys
import numpy as np

here = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(here))
import hb_stress as hs

assets = here.parent / "assets"
hs.BREAKS = np.array([0, 0.2, 0.5, 0.8, 1.0, 1.5, 3.0, 5.0])
poses = {}
for model, limit, count, views in [
    (
        "opus",
        53.7,
        4264,
        [
            ("link", (0.96, 0.61, 0.36), (18.8, -100.5, 1.45), 18.5),
            ("bore", (1, 0.23, 0.08), (23.27, -100.5, 3.5), 111),
        ],
    ),
    ("astra", 241.0, 17988, [("fork", (1, 0.36, 0.35), (17.82, -74, 4), 7.15)]),
]:
    source = Path(sys.argv[1]) / model
    rows = json.loads((source / "poses.json").read_text())
    assert {tuple(r["angles"]) for r in rows} == set(product([0, 40, 80], repeat=3))
    poses[model] = {",".join(map(str, r["angles"])): r["ratio"] for r in rows}
    field = np.load(source / "field.npz")
    print(model, field["xyz"].shape, field["principal"].max(), flush=True)
    faces, _ = hs.surface(source / "mesh.inp", field)
    assert len(field["xyz"]) == count
    for name, camera, centre, scale in views:
        img, _ = hs.project(
            field["xyz"],
            faces,
            field["principal"] / limit,
            field["judged"],
            (500, 364),
            camera,
            centre,
            scale,
            (250, 182),
        )
        img.save(assets / f"img/taste/load-{name}.webp", quality=95, method=6)
(assets / "hand-poses-check.json").write_text(json.dumps(poses, indent=2) + "\n")
