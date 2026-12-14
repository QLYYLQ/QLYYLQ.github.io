"""Render the LGAL Doser 5 case from the two original CAD directories.

Usage: python -B doser.py REFERENCE/cad SUBMISSION/cad
Requires the same dependencies as studio.py. No CAD is modified or regenerated.
"""
import argparse
from pathlib import Path
import numpy as np
from PIL import ImageDraw
import studio

DEST = Path(__file__).resolve().parents[1] / "assets/img/cases"
VIEW = (-.41, 1., .84)  # show top and rear (+Y) wall
X, Y, _ = studio.camera(VIEW)
COLORS = [(61, 81, 97), (218, 220, 216), (189, 128, 62)]
BGC = dict(bg_top=(249, 249, 246), bg_bot=(227, 232, 233))
W, H = 1280, 800
MARGIN = .045


def load(folder):
    return [studio.load_stl(folder / (name + ".stl")) for name in
            ("doser_housing", "pump_faceplate", "thermal_backbar")]


def z_hits(mesh, x, y):
    """Ray-cast the delivered cap in the vertical direction at each test point."""
    t = mesh - [x, y, 0]
    a, b, c = np.moveaxis(t, 1, 0)
    def determinant(p, q):
        return p[:, 0]*q[:, 1] - q[:, 0]*p[:, 1]
    weights = np.column_stack((determinant(b, c), determinant(c, a), determinant(a, b)))
    weights = weights[np.abs(weights.sum(axis=1)) > 1e-11]
    triangles = t[np.abs(determinant(b-a, c-a)) > 1e-11]
    weights /= weights.sum(axis=1, keepdims=True)
    mask = (weights >= -1e-10).all(axis=1)
    return sorted(set((weights[mask]*triangles[mask, :, 2]).sum(axis=1).round(6)))


def mark_switch(im, bounds, is_neon):
    left, right, bottom, top = bounds
    scale = min(W/(right-left), H/(top-bottom)) * (1-2*MARGIN)
    def xy(pos):
        return (W/2 + scale*(pos@X - (left+right)/2), H/2 - scale*(pos@Y - (bottom+top)/2))
    d = ImageDraw.Draw(im)
    z = 62 if is_neon else 61
    p = xy(np.array([112., 114., z]))
    stroke = '#c54316' if is_neon else '#1b7055'
    print('Button projection:', p, 'zoom origin:', (p[0]/W*100, p[1]/H*100))
    for color, width in [('#ffffff', 10), (stroke, 6)]:
        d.ellipse((p[0]-41, p[1]-41, p[0]+41, p[1]+41), outline=color, width=width)
    if is_neon:
        # The smaller rectangular opening is on the rear wall.
        a = xy(np.array([112., 134., 28.75]))
        print("Rear opening:", a)
        for color, width in [('#ffffff', 8), (stroke, 4)]:
            d.ellipse((a[0]-44, a[1]-44, a[0]+44, a[1]+44), outline=color, width=width)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("submission", type=Path)
    args = parser.parse_args()
    models = [load(args.reference), load(args.submission)]
    for i, model in enumerate(models):
        hits = [z_hits(model[1], 112 + 3.5*np.cos(a), 114 + 3.5*np.sin(a))
                for a in np.arange(8)*np.pi/4] + [z_hits(model[1], 112, 114)]
        print('SW1 vertical intersections (mm):', hits)
        assert all(row == ([55., 62.] if i else []) for row in hits)
        print("Net headroom at board center (mm):", z_hits(model[1], 150, 87.5)[0] - [12,20][i] - 1.6)
    for mode, offset in [('closed', (0, 0, 0)), ('exploded', (0, 113, -107))]:
        rendered = [[m+[0, 0, dz] for m, dz in zip(model, offset)] for model in models]
        bounds = studio.project_bounds(rendered[0]+rendered[1], [], X, Y)
        for i, tag in enumerate(('ref', 'neon')):
            im = studio.render(rendered[i], [], VIEW, W, H, bounds, color=COLORS,
                               margin=MARGIN, ss=2, spec_k=.15, ao_strength=1., **BGC)
            if mode == 'closed':
                mark_switch(im, bounds, bool(i))
                if i:
                    from PIL import Image
                    im.resize((800, 500), Image.Resampling.LANCZOS).save(DEST / "doser-thumb.png", optimize=True)
            im.save(DEST / f"doser-{tag}-{mode}.webp", quality=94, method=6)


if __name__ == '__main__':
    main()
