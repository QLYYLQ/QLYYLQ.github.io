#!/usr/bin/env python3
"""Studio-quality offline renderer for STEP parts: shaded + B-Rep edges + SSAO.

No GUI, no CAD chrome: light background, 3-point lighting, thin dark feature edges.
Built on OCP tessellation + a numpy z-buffer rasteriser (same approach as
data/continuation_20261209/taste_critique_audit/render_audit.py, cleaned up for
single-part hero shots at 2000 px).
"""
import math
import numpy as np
from PIL import Image
from scipy.ndimage import uniform_filter

from OCP.STEPControl import STEPControl_Reader
from OCP.IFSelect import IFSelect_RetDone
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRep import BRep_Tool
from OCP.BRepAdaptor import BRepAdaptor_Curve, BRepAdaptor_Curve2d
from OCP.GCPnts import GCPnts_UniformDeflection
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp, BRepGProp_Face
from OCP.gp import gp_Pnt, gp_Vec
from OCP.TopAbs import TopAbs_EDGE, TopAbs_FACE, TopAbs_REVERSED
from OCP.TopExp import TopExp_Explorer
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS


def load_step(path):
    r = STEPControl_Reader()
    if r.ReadFile(str(path)) != IFSelect_RetDone:
        raise RuntimeError('cannot read STEP: %s' % path)
    r.TransferRoots()
    return r.OneShape()


def volume_mm3(shape):
    p = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape, p, 1e-6, False)
    return p.Mass()


def tessellate(shape, defl=0.10, ang=0.28):
    BRepMesh_IncrementalMesh(shape, defl, False, ang, True)
    out = []
    ex = TopExp_Explorer(shape, TopAbs_FACE)
    while ex.More():
        f = TopoDS.Face(ex.Current())
        ex.Next()
        loc = TopLoc_Location()
        t = BRep_Tool.Triangulation_s(f, loc)
        if t is None:
            continue
        tr = loc.Transformation()
        n = t.NbNodes()
        pts = np.empty((n, 3))
        for i in range(1, n + 1):
            p = t.Node(i).Transformed(tr)
            pts[i - 1] = (p.X(), p.Y(), p.Z())
        m = t.NbTriangles()
        idx = np.empty((m, 3), dtype=np.int64)
        rev = f.Orientation() == TopAbs_REVERSED
        for k in range(1, m + 1):
            a, b, c = t.Triangle(k).Get()
            idx[k - 1] = (a - 1, c - 1, b - 1) if rev else (a - 1, b - 1, c - 1)
        out.append(pts[idx])
    return np.concatenate(out, axis=0) if out else np.zeros((0, 3, 3))


def sharp_edges(shape, crease_deg=20.0, defl=0.10):
    """Sharp B-Rep edges as polylines (world coords)."""
    ef = {}
    ex = TopExp_Explorer(shape, TopAbs_FACE)
    while ex.More():
        f = TopoDS.Face(ex.Current())
        ex.Next()
        ee = TopExp_Explorer(f, TopAbs_EDGE)
        seen = set()
        while ee.More():
            e = TopoDS.Edge(ee.Current())
            ee.Next()
            h = hash(e)
            if h in seen:
                continue
            seen.add(h)
            if h in ef:
                ef[h][1].append(f)
            else:
                ef[h] = [e, [f]]

    polys = []
    for e, fl in ef.values():
        if BRep_Tool.Degenerated_s(e):
            continue
        keep = True
        if len(fl) == 1:
            # seam / degenerate boundary edge of a single face (e.g. hole cylinder seam) - not a real crease
            keep = False
        elif len(fl) == 2:
            try:
                nrm = []
                for f in fl:
                    c2 = BRepAdaptor_Curve2d(e, f)
                    u = 0.5 * (c2.FirstParameter() + c2.LastParameter())
                    uv = c2.Value(u)
                    gf = BRepGProp_Face(f)
                    pp, vv = gp_Pnt(), gp_Vec()
                    gf.Normal(uv.X(), uv.Y(), pp, vv)
                    if vv.Magnitude() > 1e-9:
                        vv.Normalize()
                        nrm.append(np.array([vv.X(), vv.Y(), vv.Z()]))
                if len(nrm) == 2:
                    d = float(np.clip(np.dot(nrm[0], nrm[1]), -1.0, 1.0))
                    keep = math.degrees(math.acos(d)) >= crease_deg
            except Exception:
                keep = True
        if not keep:
            continue
        try:
            c = BRepAdaptor_Curve(e)
            d = GCPnts_UniformDeflection(c, defl)
            if d.IsDone() and d.NbPoints() >= 2:
                pts = np.empty((d.NbPoints(), 3))
                for i in range(1, d.NbPoints() + 1):
                    p = c.Value(d.Parameter(i))
                    pts[i - 1] = (p.X(), p.Y(), p.Z())
                polys.append(pts)
        except Exception:
            pass
    return polys


def camera(view, up=(0.0, 0.0, 1.0)):
    v = np.asarray(view, float)
    v /= np.linalg.norm(v)
    u = np.asarray(up, float)
    if abs(np.dot(v, u)) > 0.96:
        u = np.array([0.0, 1.0, 0.0])
    xa = np.cross(u, v)
    xa /= np.linalg.norm(xa)
    ya = np.cross(v, xa)
    return xa, ya, v


def project_bounds(meshes, polys, xa, ya):
    pts = [T.reshape(-1, 3) for T in meshes if len(T)]
    for p in polys:
        if len(p):
            pts.append(p)
    P = np.concatenate(pts, axis=0)
    px, py = P @ xa, P @ ya
    return px.min(), px.max(), py.min(), py.max()


def _bg(W, H, top=(252, 253, 254), bot=(235, 238, 242)):
    t = np.linspace(0.0, 1.0, H)[:, None, None]
    top, bot = np.array(top, float), np.array(bot, float)
    return np.repeat(np.repeat(top[None] * (1 - t) + bot[None] * t, W, axis=1), 1, axis=2)


def render(meshes, polys, view, W, H, bounds, color=(226, 126, 58),
           edge_rgb=(28, 34, 42), bg=True, margin=0.055, ao_strength=0.85,
           bg_top=(252, 253, 254), bg_bot=(235, 238, 242),
           crease_k=0.86, edge_bias=0.35, spec_k=0.34, matte=1.0, shadow=True,
           ss=2, key_dir=None):
    """Render meshes with a studio look. Renders at ss x resolution then downsamples."""
    xa, ya, v = camera(view)
    x_lo, x_hi, y_lo, y_hi = bounds
    span_x, span_y = max(x_hi - x_lo, 1e-3), max(y_hi - y_lo, 1e-3)
    S = max(1, int(ss))
    Ws, Hs = W * S, H * S
    mx, my = Ws * margin, Hs * margin
    scale = min((Ws - 2 * mx) / span_x, (Hs - 2 * my) / span_y)
    cx, cy = 0.5 * (x_lo + x_hi), 0.5 * (y_lo + y_hi)

    keep_m = [m for m in meshes if len(m)]
    if isinstance(color, (list, tuple)) and len(color) and isinstance(color[0], (list, tuple, np.ndarray)):
        cols = [c for m, c in zip(meshes, color) if len(m)]
    else:
        cols = [color] * len(keep_m)
    T = np.concatenate(keep_m, axis=0)
    C = np.concatenate([np.repeat(np.array(c, float)[None, :], len(m), axis=0) for m, c in zip(keep_m, cols)], axis=0)

    N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    nn = np.linalg.norm(N, axis=1)
    good = nn > 1e-11
    T, N, nn, C = T[good], N[good], nn[good], C[good]
    N /= nn[:, None]
    flip = (N @ v) < 0
    N[flip] = -N[flip]

    L_key = 0.60 * v - 0.50 * xa + 0.60 * ya
    L_key /= np.linalg.norm(L_key)
    L_fill = 0.52 * v + 0.74 * xa - 0.26 * ya
    L_fill /= np.linalg.norm(L_fill)
    L_rim = -0.34 * v + 0.22 * xa + 0.90 * ya
    L_rim /= np.linalg.norm(L_rim)
    H_half = L_key + v
    H_half /= np.linalg.norm(H_half)

    up_w = np.array([0.0, 0.0, 1.0])
    d_key = np.maximum(0.0, N @ L_key)
    d_fill = np.maximum(0.0, N @ L_fill)
    d_rim = np.maximum(0.0, N @ L_rim)
    d_hemi = 0.5 + 0.5 * (N @ up_w)
    fres = (1.0 - np.clip(N @ v, 0.0, 1.0)) ** 3
    spec = np.maximum(0.0, N @ H_half) ** 46

    illum = (matte * (0.34 + 0.20 * d_hemi) + 0.54 * d_key + 0.20 * d_fill
             + 0.09 * d_rim + 0.10 * fres)
    lit = C * illum[:, None]
    # slight highlight tint towards warm white
    shaded = np.clip(lit + np.array([255.0, 250.0, 244.0])[None, :] * spec_k * spec[:, None], 0, 255)

    sx = (T @ xa - cx) * scale + Ws / 2
    sy = Hs / 2 - (T @ ya - cy) * scale
    sz = T @ v

    zb = np.full((Hs, Ws), -1e18)
    img = _bg(Ws, Hs, bg_top, bg_bot) if bg else np.full((Hs, Ws, 3), 255.0)
    nbuf = np.zeros((Hs, Ws, 3), np.float32)
    fbuf = np.zeros((Hs, Ws), bool)

    order = np.argsort(sz.mean(axis=1))
    for k in order:
        x0 = max(0, int(math.floor(sx[k].min())))
        x1 = min(Ws - 1, int(math.ceil(sx[k].max())))
        y0 = max(0, int(math.floor(sy[k].min())))
        y1 = min(Hs - 1, int(math.ceil(sy[k].max())))
        if x1 < x0 or y1 < y0:
            continue
        ax_, ay_ = sx[k, 0], sy[k, 0]
        bx, by = sx[k, 1], sy[k, 1]
        cx_, cy_ = sx[k, 2], sy[k, 2]
        den = (by - cy_) * (ax_ - cx_) + (cx_ - bx) * (ay_ - cy_)
        if abs(den) < 1e-9:
            continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        w0 = ((by - cy_) * (X - cx_) + (cx_ - bx) * (Y - cy_)) / den
        w1 = ((cy_ - ay_) * (X - cx_) + (ax_ - cx_) * (Y - cy_)) / den
        w2 = 1.0 - w0 - w1
        m = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
        if not m.any():
            continue
        z = w0 * sz[k, 0] + w1 * sz[k, 1] + w2 * sz[k, 2]
        sub = zb[y0:y1 + 1, x0:x1 + 1]
        upd = m & (z > sub)
        if not upd.any():
            continue
        sub[upd] = z[upd]
        img[y0:y1 + 1, x0:x1 + 1][upd] = shaded[k]
        nbuf[y0:y1 + 1, x0:x1 + 1][upd] = N[k]
        fbuf[y0:y1 + 1, x0:x1 + 1][upd] = True

    fg = fbuf
    z_span = max(float(zb[fg].max() - zb[fg].min()), 1.0) if fg.any() else 1.0

    if fg.any():
        z_clean = np.where(fg, zb, float(zb[fg].min()))
        ao = np.ones((Hs, Ws))
        for rad, wt in ((3 * S, 0.30), (8 * S, 0.24), (20 * S, 0.16)):
            s_ = uniform_filter(z_clean * fg, size=2 * rad + 1, mode='nearest')
            c_ = np.maximum(uniform_filter(fg.astype(float), size=2 * rad + 1, mode='nearest'), 1e-6)
            diff = np.clip((s_ / c_ - zb) / (0.05 * z_span), 0.0, 1.0)
            ao -= wt * diff * ao_strength
        ao = np.clip(ao, 0.60, 1.0)
        img[fg] *= ao[fg, None]

    if fg.any():
        em = np.zeros((Hs, Ws), bool)
        for dy, dx in ((1, 0), (0, 1)):
            f_sh = np.roll(np.roll(fbuf, dy, 0), dx, 1)
            z_sh = np.roll(np.roll(zb, dy, 0), dx, 1)
            n_sh = np.roll(np.roll(nbuf, dy, 0), dx, 1)
            em |= (fg != f_sh)
            em |= fg & f_sh & (np.abs(zb - z_sh) > 0.02 * z_span)
            em |= fg & f_sh & ((nbuf * n_sh).sum(2) < crease_k)
        em[0, :] = em[-1, :] = em[:, 0] = em[:, -1] = False
        img[em] = img[em] * 0.55 + np.array(edge_rgb, float) * 0.45

    seg_a, seg_b = [], []
    for p in polys:
        if len(p) > 1:
            seg_a.append(p[:-1])
            seg_b.append(p[1:])
    if seg_a:
        A = np.concatenate(seg_a)
        B = np.concatenate(seg_b)
        ax = (A @ xa - cx) * scale + Ws / 2
        ay = Hs / 2 - (A @ ya - cy) * scale
        az = A @ v
        bx = (B @ xa - cx) * scale + Ws / 2
        by = Hs / 2 - (B @ ya - cy) * scale
        bz = B @ v
        steps = np.maximum(np.abs(bx - ax), np.abs(by - ay)).astype(np.int64) + 2
        steps = np.clip(steps, 2, 8192)
        cnt = steps - 1
        tot = int(cnt.sum())
        if tot > 0:
            rep = np.repeat(np.arange(len(cnt)), cnt)
            starts = np.cumsum(cnt) - cnt
            j = np.arange(tot) - np.repeat(starts, cnt)
            t = j / np.repeat(steps - 1, cnt)
            px = ax[rep] + t * (bx[rep] - ax[rep])
            py = ay[rep] + t * (by[rep] - ay[rep])
            pz = az[rep] + t * (bz[rep] - az[rep])
            ix = np.rint(px).astype(np.int64)
            iy = np.rint(py).astype(np.int64)
            ok = (ix >= 0) & (ix < Ws) & (iy >= 0) & (iy < Hs)
            ix, iy, pz = ix[ok], iy[ok], pz[ok]
            vis = pz >= zb[iy, ix] - edge_bias
            ix, iy = ix[vis], iy[vis]
            img[iy, ix] = img[iy, ix] * 0.28 + np.array(edge_rgb, float) * 0.72
            if S > 1:
                ix2 = np.clip(ix + 1, 0, Ws - 1)
                img[iy, ix2] = img[iy, ix2] * 0.55 + np.array(edge_rgb, float) * 0.45

    if shadow and fg.any():
        cov = fbuf.astype(float)
        rad = max(11, int(round(Hs * 0.030)))
        shd = uniform_filter(np.roll(cov, int(round(Hs * 0.018)), axis=0), size=2 * rad + 1, mode='nearest')
        shd = np.clip(shd * 0.30, 0.0, 1.0)
        img *= (1.0 - 0.22 * shd[:, :, None])

    out = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), 'RGB')
    if S > 1:
        out = out.resize((W, H), Image.LANCZOS)
    return out


def bbox_size(shape):
    from OCP.Bnd import Bnd_Box
    from OCP.BRepBndLib import BRepBndLib
    b = Bnd_Box()
    BRepBndLib.Add_s(shape, b)
    lo, hi = b.CornerMin(), b.CornerMax()
    return (hi.X() - lo.X(), hi.Y() - lo.Y(), hi.Z() - lo.Z())


def load_stl(path):
    with open(path, 'rb') as fh:
        data = fh.read()
    if data[:5].lower() == b'solid' and b'facet' in data[:400]:
        txt = data.decode('ascii', 'ignore').split()
        idx = [i for i, w in enumerate(txt) if w == 'vertex']
        v = np.array([float(x) for i in idx for x in txt[i + 1:i + 4]], dtype=np.float64)
        return v.reshape(-1, 3, 3)
    n = int(np.frombuffer(data[80:84], dtype=np.uint32)[0])
    arr = np.frombuffer(data[84:84 + n * 50], dtype=np.uint8).reshape(n, 50)
    f = arr[:, :48].copy().view(np.float32).reshape(n, 12)
    return f[:, 3:12].reshape(n, 3, 3).astype(np.float64)
