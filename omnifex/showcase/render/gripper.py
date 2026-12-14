"""Build SSG-48 comparison frames directly from STEP and the C2/C3 pose solver.

Usage: python -B gripper.py <mech_ssg48_adaptive_gripper package> <Neon trial>
Dependencies: studio.py, the Omnifex CAD environment and shared taste checks.
No model-supplied code is executed. Poses are the grader's discrete checks.
"""
import sys
import json
import hashlib
from pathlib import Path
import numpy as np
from PIL import Image
import studio

pkg, trial = (Path(path).resolve() for path in sys.argv[1:3])
sys.path.insert(0, str(pkg / "checks"))
import check
import cadlib as C

assets = Path(__file__).resolve().parents[1] / "assets"
out = assets / "img" / "cases"
palette = {
    "palm_housing": (170, 183, 189),
    "distal_finger": (235, 139, 70),
    "proximal_finger": (68, 88, 104),
    "drive_crank": (83, 147, 167),
}
camera = (0.26, -0.99, 0.25)
palette_bg = dict(bg_top=(247, 246, 242), bg_bot=(230, 230, 224))
xaxis, yaxis, _ = studio.camera(camera)
# Rotate from the judge's XY plane to the renderer's XZ.
upright = np.array([[1., 0., 0.], [0., 0., 1.], [0., -1., 0.]])

def projects(assembly):
    for mesh, _, _ in assembly:
        yield mesh

def pose_sequence(src, wall_min):
    parts = {name: C.load_step(src / f"{name}.step") for name in palette}
    frame, err = C.build_canonical_frame(parts, C.detect_bores(parts["palm_housing"]))
    assert not err
    cp = {name: C.apply_trsf(shape, frame["trsf"]) for name, shape in parts.items()}
    m1 = check.check_c1(cp, frame)["metrics"]
    c2, poses = check.check_c2(cp, m1)
    assert len(poses) == 11
    assert c2["metrics"]["wall"]["palm_housing"]["min"] == wall_min
    print(src.name, flush=True)
    meshes = {name: (studio.tessellate(shape, .045, .20),
                     studio.sharp_edges(shape, 25, .06)) for name, shape in cp.items()}
    frames = []
    for pose in poses:
        pt = []
        # Use the same transforms and mirrored finger copies as C3.
        base = {k:np.eye(3) for k in ("drive_crank", "proximal_finger", "distal_finger")}
        for name in base:
            base[name] = np.vstack([np.zeros(3), base[name]])
        _, axes = check._pose_shapes_and_samples(cp, base, pose, m1)
        for name, role in [("palm_housing", None), ("drive_crank", "crank"),
                           ("proximal_finger", "prox"), ("distal_finger", "dist")]:
            mesh, edges = meshes[name]
            for side in ("R", "L") if role else ("R",):
                if role:
                    xyz = axes[role + side]
                    shift = xyz[0] @ upright
                    tr = (xyz[1:] - xyz[0]) @ upright
                else:
                    shift = np.zeros(3)
                    tr = upright
                pt.append((mesh @ tr + shift, [e @ tr + shift for e in edges], palette[name]))
        frames.append(pt)
    return frames, [round(p["aperture"], 3) for p in poses]

def measurements(data):
    """Public engineering measurements quoted in the marks table."""
    return {r["id"].split("_")[0]:{
              part: {k:v for k,v in values.items() if isinstance(v,(int,float))}
              for part,values in r["detail"]["parts"].items()}
            for r in data["checks"]
            if r["id"].startswith("CB") and r["credit"]<1 and "parts" in r["detail"]}

def plates(tag, src, report_path):
    data = json.loads(report_path.read_text())
    frames, gaps = pose_sequence(src, data["checks"][2]["metrics"]["wall"]["palm_housing"]["min"])
    bounds = studio.project_bounds([mesh for f in frames for mesh in projects(f)], [], xaxis, yaxis)
    print(tag, gaps, bounds, flush=True)
    for i in [0, 10, 5, 1, 2, 3, 4, 6, 7, 8, 9]:
        frame = frames[i]
        meshes, lines, colors = zip(*frame)
        edges = [line for part in lines for line in part]
        im = studio.render(meshes, edges, camera, 800, 720, bounds, color=colors, **palette_bg, ss=2)
        im.save(out / f"gripper-{tag}-{i}.webp", quality=90, method=5)
        print(tag, i, flush=True)
    return {
        "id": data["task_id"],
        "report_sha256": hashlib.sha256(report_path.read_bytes()).hexdigest(),
        "step_sha256": {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(src.glob("*.step"))},
        "gap_mm": gaps,
        "required": [{"item": r["id"],"passed": r["passed"], "detail": r["detail"]}
                     for r in data["checks"] if r["required"]],
        "walls_mm": data["checks"][2]["metrics"]["wall"],
        "taste": {k: data["taste"][k] for k in ("taste_pct", "hygiene_multiplier", "special_pct", "basic_eng_pct")},
        "scores": {r["id"].split("_")[0]: r["credit"] for r in data["checks"] if not r["required"]},
        "measurements": measurements(data),
        "special": {r["id"].split("_")[0]: {k:v for k,v in r["detail"].items() if k != "rsi_metrics"}
                    for r in data["checks"] if r["id"].startswith("S")},
    }

if __name__ == "__main__":
    result = {
        "neon": plates("neon", trial / "work/cad", trial / "wsl_grade_gs65/delivery/report.json"),
        "ref": plates("ref", pkg / "reference/cad", pkg / "checks/results_matrix/reference.json"),
    }
    (assets / "case-gripper.json").write_text(json.dumps(result, indent=2, ensure_ascii=False)+"\n")
    thumb = Image.new("RGB", (960, 600))
    # Keep a single physical scale across the two closed-pose assemblies.
    for x, tag, src in [(0, "neon", trial/"work/cad"), (440, "ref", pkg/"reference/cad")]:
        frame = pose_sequence(src, result[tag]["walls_mm"]["palm_housing"]["min"])[0][0]
        meshes, lines, colors = zip(*frame)
        edges = [line for part in lines for line in part]
        xmin, xmax, ymin, ymax = studio.project_bounds(meshes, edges, xaxis, yaxis)
        cx, cy = (xmin+xmax)/2, (ymin+ymax)/2
        w = 440 if tag == "neon" else 520
        hw = 82*w/600
        bounds = (cx-hw, cx+hw, cy-82, cy+82)
        img = studio.render(meshes, edges, camera, w, 600, bounds, color=colors, margin=0., **palette_bg, ss=2)
        thumb.paste(img, (x,0))
    thumb.save(out / "gripper-thumb.webp", quality=94)
