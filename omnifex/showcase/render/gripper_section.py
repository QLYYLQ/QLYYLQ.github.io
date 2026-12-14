"""Draw the actual C2 mesh section through the minimum wall sample.

Pass the same two paths as gripper.py. The STEP cutaway uses the original
coordinate frame; the section uses the grader's own triangulation, so the
marked segment is the sampled distance and not an exact B-Rep minimum.
"""
import numpy as np
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.gp import gp_Pnt
from PIL import ImageDraw
from collections import defaultdict
from gripper import trial, out, check, C, studio, palette_bg

parts = {p.stem:C.load_step(p) for p in (trial/"work"/"cad").glob("*.step")}
palm = parts["palm_housing"]
frame, err = C.build_canonical_frame(parts, C.detect_bores(palm))
assert frame["orientation"] == "axial_xz"
T,N,A = check.cad_cnc._tessellate(C.apply_trsf(palm, frame["trsf"]))
cap = check.cad_cnc
n = len(T)
idx = np.unique(np.r_[np.linspace(0, n-1, min(n, cap.STRAT_RAY_CAP), dtype=int),
                      np.random.default_rng(42).choice(n, min(cap.AREA_RAY_CAP, n*2), p=A/A.sum())])
o, direction = T[idx].mean(axis=1), -N[idx]
w = cap._vectorized_ray_hit_dist(o + .005 * direction, direction, T) + .005
i = np.argmin(np.where(w>.01, w, np.inf))
assert round(float(w[i]),4) == .0434
x = o[i,0]
a,b = [(float(-v[2]), float(v[1])) for v in (o[i], o[i]+direction[i]*w[i])]
# Clip at x in original coordinates, through the right-hand thin lip.
cut = BRepAlgoAPI_Common(palm, BRepPrimAPI_MakeBox(gp_Pnt(-60,-60,-30),gp_Pnt(x,60,90)).Shape()).Shape()
M = studio.tessellate(cut, .035, .14)
E = studio.sharp_edges(cut, 23., .04)
view = (1., -.43, .32)
u,v,_ = studio.camera(view)
P = np.array([x,a[0],a[1]-20.])
ww,hh = 900,600
center = np.array([0.,0.,-4.])
cx,cy = center@u, center@v
bounds = (cx-42,cx+42,cy-28,cy+28)
img = studio.render([M], E, view, ww, hh, bounds, color=(181,194,198), margin=0., ss=2, **palette_bg)
pt = ((P@u-cx)*ww/84+ww/2, hh/2-(P@v-cy)*hh/56)
draw=ImageDraw.Draw(img)
for r, color, width in [(28,"#ffffff",8),(28,"#b7410e",5),(5,"#b7410e",5)]:
    draw.ellipse((pt[0]-r,pt[1]-r,pt[0]+r,pt[1]+r),outline=color,width=width)
img.save(out/"gripper-cut.webp", quality=94)

# Intersect each triangle and assemble closed loops. Both axes are mm.
adj = defaultdict(list)
for tri in T[(T[:,:,0].min(1)<=x) & (x<T[:,:,0].max(1))]:
    hits = []
    for j,k in ((0,1),(1,2),(2,0)):
        f,g = tri[j],tri[k]
        if min(f[0],g[0])<=x<max(f[0],g[0]):
            q = f+(g-f)*(x-f[0])/(g[0]-f[0])
            hits.append((round(-q[2],7),round(q[1],7)))
    l,r=hits
    if l!=r:
        adj[l].append(r)
        adj[r].append(l)
assert all(len(v)==2 for v in adj.values())
def xy(v):
    return 220+315*(v[0]-a[0]), 235-315*(v[1]-a[1])
def pair(v):
    return "%.2f,%.2f"%xy(v)
paths=[]
while adj:
    start=next(iter(adj)); chain=[start]
    while True:
        chain.append(next(v for v in adj.pop(chain[-1]) if len(chain)<2 or v!=chain[-2]))
        if chain[-1]==start: break
    if any(-400<xy(s)[0]<1050 and -400<xy(s)[1]<820 for s in chain):
        paths.append("M"+" L".join(map(pair,chain))+" Z")
svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 400" width="600" height="400" role="img" aria-labelledby="t">
<title id="t">夹爪底座局部剖面，圆角下方橙色短线为壁厚采样点</title>
<defs>
 <pattern id="hatch" width="12" height="12" patternUnits="userSpaceOnUse">
   <rect width="12" height="12" fill="#c3ced0"/>
   <path d="M0 12L12 0" stroke="#a5b5b7" stroke-width="1"/>
 </pattern>
</defs>
<rect width="600" height="400" fill="#f7f6f2"/>
<path d="{' '.join(paths)}" fill="url(#hatch)" fill-rule="evenodd" stroke="#3c5056" stroke-width="2"/>
<path d="M{pair(a)}L{pair(b)}" stroke="#b7410e" stroke-width="5"/>
<circle cx="225" cy="240" r="25" fill="none" stroke="#b7410e" stroke-width="2.5"/>
<path d="M205 224L121 154H39" fill="none" stroke="#b7410e" stroke-width="2"/>
<g font-family="system-ui,sans-serif" font-size="22" fill="#263430">
 <text x="38" y="136" font-size="27" font-weight="600" fill="#a6390c">0.0434 mm</text>
 <text x="444" y="69">支架根部</text>
 <text x="435" y="293">孔口斜面</text>
 <path d="M36 360v8h252v-8" fill="none" stroke="#263430" stroke-width="3"/>
 <text x="36" y="343">最低要求 0.80 mm</text>
</g>
</svg>"""
(out/"gripper-section.svg").write_text(svg+"\n")
