"""Two CAD figures for the HACKberry case.

python -B hb_astra.py /path/to/extracted/workspace
Uses studio.py, panel.py, build123d. The first figure renders selected STEP solids in their
delivered open pose and slices the crank pin at the fork. The second cuts the palm and a
different pin on its true axis. Dashed lines or tinted areas are annotations.
"""
from pathlib import Path
import argparse
import json
import math

import build123d as bd
import numpy as np
from PIL import Image, ImageDraw

import studio
import panel as P

OUT = Path(__file__).resolve().parents[1] / 'assets/img/cases'
VIEW = (.76, -.42, 1.05)
BG = (240, 242, 244)
GOLD = (226, 144, 51)
BLUE = (61, 109, 166)
PIN = (187, 60, 43)
GEAR = (58, 137, 114)
INK = (32, 48, 63)
SCALE = 2


def color(n):
    if n == 'guide_pin_0':
        return PIN
    if n.startswith(('pin_horn', 'cap', 'servo_horn', 'stud')):
        return GOLD
    if n.startswith(('push_rod', 'fork', 'key')):
        return BLUE
    if n.startswith(('link', 'pin')):
        return (92, 130, 155)
    if n.startswith(('rack', 'sector')):
        return GEAR
    if n == 'guide_pin_1':
        return (154, 163, 172)
    return (209, 214, 218)


def render(work):
    paths = [f for f in sorted((work/'hand').glob('*.step'))
             if f.stem.startswith(('cap', 'key', 'stud', 'rack', 'sector', 'guide_pin', 'fork',
                                   'push_rod', 'pin', 'link')) or '_half_' in f.stem]
    paths.append(work/'fixed/servo_horn.step')
    meshes = [studio.tessellate(studio.load_step(f), .055, .19) for f in paths]
    x, y, _ = studio.camera(VIEW)
    bounds = studio.project_bounds(meshes, [], x, y)
    a, b, c, d = bounds
    w, h = 1600, 750
    scale = min(w/(b-a), h/(d-c))*.90
    for f, m in zip(paths, meshes):
        if f.stem in {'pin_horn','guide_pin_0','rack_middle','fork','servo_horn','push_rod'}:
            p = (m.min((0,1))+m.max((0,1)))/2
            print(f.stem, round(w/2+scale*(p@x-(a+b)/2)), round(h/2-scale*(p@y-(c+d)/2)))
    return studio.render(meshes, [], VIEW, w, h, bounds, color=[color(f.stem) for f in paths],
                         margin=.05, ss=2, bg_top=BG, bg_bot=BG, spec_k=.18, ao_strength=1.)


def section(work, part, x):
    sh = bd.import_step(str(work/'hand'/(part+'.step')))
    sec = bd.section(sh, bd.Plane.YZ.offset(x))
    def pts(w):
        ts = np.linspace(0, 1, max(220, round(w.length*35)), endpoint=False)
        return np.array([(p.Y, p.Z) for p in w.positions(ts)])
    return [(pts(f.outer_wire()), [pts(h) for h in f.inner_wires()]) for f in sec.faces()]


def paint(mask, edges, project):
    d = ImageDraw.Draw(mask)
    for outer, holes in edges:
        d.polygon([project(p) for p in outer], fill=255)
        for h in holes:
            d.polygon([project(p) for p in h], fill=0)


def text(d, p, s, size=38, color=INK, anchor='mm'):
    P.text(d, tuple(int(t*SCALE) for t in p), s, size*SCALE, color, anchor=anchor)


def stroke(d, pts, color, w=3):
    d.line([tuple(SCALE*v for v in p) for p in pts], fill=color, width=w*SCALE, joint='curve')


def arrow(d, a, b, col, width=6, length=24):
    a, b = np.array(a), np.array(b)
    v = (b-a)/np.linalg.norm(b-a)
    u = np.array([-v[1],v[0]])
    stroke(d, [a,b-length*.8*v], col, width)
    d.polygon([tuple(p*SCALE) for p in [b,b-length*v+.44*length*u,b-length*v-.44*length*u]],fill=col)


def circle(d, x, y, r, col):
    for c, w in [(P.WHITE,9),(col,5)]:
        d.ellipse(tuple(SCALE*t for t in (x-r,y-r,x+r,y+r)), outline=c, width=w*SCALE)


def save(im, name):
    im = im.resize((1600,960), Image.Resampling.LANCZOS)
    im.save(OUT/f'hb-astra-{name}.webp',quality=96,method=6)


def drive(work, scene):
    im = Image.new('RGB', (1600*SCALE,960*SCALE), BG)
    im.paste(scene.resize((1600*SCALE,750*SCALE), Image.Resampling.LANCZOS))
    d = ImageDraw.Draw(im)
    # Leader coordinates refer to the fixed camera, with the roots on the left.
    text(d,(72,77),'三组齿轮和齿条',42,P.GREEN,'lm')
    stroke(d,[(388,75),(470,75),(533,137)],P.GREEN,3)
    text(d,(970,68),'推杆',42,BLUE,'lm')
    stroke(d,[(1011,102),(1011,155),(1052,279)],BLUE,3)
    text(d,(1287,68),'摇臂组件',42,P.AMBER,'lm')
    stroke(d,[(1374,102),(1374,126),(1387,143)],P.AMBER,3)
    circle(d,1444,290,44,P.AMBER)
    stroke(d,[(1444,332),(1444,401),(1396,449)],P.AMBER,3)
    stroke(d,[(1104,270),(1104,202),(1140,166)],PIN,3)
    text(d,(1173,134),'导向销',39,PIN)
    # The inset aligns the slot, not the world. The pin centre is projected
    # from the two independently submitted poses. The cut omits the flange.
    d.rounded_rectangle((976*SCALE,447*SCALE,1558*SCALE,920*SCALE),radius=14*SCALE,fill=P.WHITE)
    text(d,(1267,502),'摇臂销在长槽里滑动',40,P.AMBER)
    fork = section(work,'fork',28.4)
    pin_cut = section(work,'pin_horn',28.4)
    pose = json.loads((work/'poses.json').read_text())
    T = np.array([[2,1],[-1,2]])/math.sqrt(5)
    slot = next(h[0] for o,h in fork if h)
    centre = ((slot@T).min(0)+(slot@T).max(0))/2
    for p,x,label in [('open',1125,'张开'),('half',1409,'半握')]:
        def place(pt):
            return tuple(SCALE*(np.array([x,696])+np.array([74,-74])*(pt@T-centre)))
        frame = Image.new('L',im.size,0)
        ImageDraw.Draw(frame).rounded_rectangle(tuple(SCALE*v for v in (x-129,545,x+129,847)),radius=8*SCALE,fill=255)
        mask = Image.new('L',im.size,0)
        paint(mask,fork,place)
        mask.paste(0,mask=frame.point(lambda v:255-v))
        im.paste(BLUE,mask=mask)
        motion = np.linalg.inv(pose[p]['fork'])@pose[p]['pin_horn']
        def moved(pt):
            return place((motion@np.array([28.4,*pt,1]))[1:3])
        p_mask = Image.new('L',im.size,0)
        paint(p_mask,pin_cut,moved)
        im.paste(GOLD,mask=p_mask)
        c = np.array(p_mask.getbbox()).reshape(2,2).mean(0)/SCALE
        d.ellipse(tuple(z*SCALE for z in [c[0]-9,c[1]-9,c[0]+9,c[1]+9]),fill=INK)
        text(d,(x,881),label,37)
    stroke(d,[(64,750),(893,750)],P.LINE,2)
    text(d,(64,808),'张开到半握，摇臂销沿槽滑了 0.70 毫米。',40,INK,'lm')
    text(d,(64,881),'判分器没认出这里的传动方式。',39,P.MUT,'lm')
    save(im,'drive')


def pin(work):
    # Orthographic longitudinal section. The pin is shown at +3 mm for both
    # directions. The original outline lets the reader see the displacement.
    from PIL import ImageChops
    im = Image.new('RGB', (1600*SCALE,960*SCALE), BG)
    d = ImageDraw.Draw(im)
    palm = section(work,'palm',27.25)
    pin_cut = section(work,'guide_pin_0',27.25)
    pin_step = bd.import_step(str(work/'hand/guide_pin_0.step'))
    shaft = max(pin_step.faces().filter_by(bd.GeomType.CYLINDER),key=lambda f:f.area)
    start = np.array(tuple(shaft.axis_of_rotation.position))[1:]
    axis = np.array(tuple(shaft.axis_of_rotation.direction))[1:]
    assert np.allclose(axis,np.array([1,2])/math.sqrt(5)) and abs(shaft.radius-1.5)<1e-5
    def render_panel(x0,direction,title,caption,col):
        def project(q):
            return tuple(SCALE*(np.array([x0+257,800])+np.array([33,-33])*(q-start)))
        def mask(edges,delta=0):
            m = Image.new('L',im.size,0)
            paint(m,edges,lambda p:project(p+delta))
            m.paste(0,mask=panel.point(lambda v:255-v))
            return m
        panel = Image.new('L',im.size,0)
        ImageDraw.Draw(panel).rectangle(tuple(SCALE*v for v in [x0,143,x0+730,832]),fill=255)
        im.paste((251,252,253), mask=panel)
        palm_section = mask(palm)
        im.paste((196,205,213),mask=palm_section)
        # Diagonal lines mark the cut face of the palm.
        hatch = Image.new('L',im.size,0)
        hd = ImageDraw.Draw(hatch)
        for x in range(-720,740,25):
            stroke(hd,[(x+x0,840),(x+x0+700,140)],255,2)
        im.paste((171,183,195),mask=ImageChops.multiply(hatch,palm_section))
        original = mask(pin_cut)
        im.paste((222,228,232), mask=original)
        shifted = mask(pin_cut,direction*3)
        im.paste((103,129,154),mask=shifted)
        # Require an actual STEP-volume overlap before showing an interference.
        # Pixel rounding alone can tint coincident edges on the sliding fit.
        from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
        moved = pin_step.moved(bd.Location((0.,*(direction*3))))
        palm_step = bd.import_step(str(work/'hand/palm.step'))
        common = BRepAlgoAPI_Common(palm_step.wrapped,moved.wrapped).Shape()
        if studio.volume_mm3(common)>1e-6:
            im.paste(PIN,mask=ImageChops.multiply(shifted,palm_section))
        # Mark the old boundary in dashes.
        for poly,_ in pin_cut:
            for j in range(0,len(poly)-8,22):
                path = [np.asarray(project(p))/SCALE for p in poly[j:j+11]]
                stroke(d,path,INK,2)
        a = np.asarray(project(start+axis*10.6+direction*3))/SCALE
        arrow(d,a+direction*[20,-20],a+direction*[152,-152],col,7,29)
        text(d,(x0+365,81),title,48,col)
        text(d,(x0+365,891),caption,38,INK)
        if abs(direction[0])<.01:
            text(d,(x0+145,565),'撞上孔壁',36,PIN)
            stroke(d,[(x0+197,597),(x0+229,625),(x0+259,641)],PIN,3)
        else:
            text(d,(x0+167,322),'偏离竖直 26.6°',38,P.GREEN)
            stroke(d,[(x0+307,322),(a[0]-12,322)],P.GREEN,3)
            for z in range(20,169,16):
                stroke(d,[a+[0,-z],a+[0,-z-8]],P.MUT,3)
            arc = [a+128*np.array([math.sin(t),-math.cos(t)])
                   for t in np.linspace(0,math.acos(axis[1]),30)]
            stroke(d,arc,P.GREEN,3)
    render_panel(45,np.array([0.,1.]),'判分器沿竖直方向试拔','向上移 3 毫米，销和孔壁重叠',PIN)
    render_panel(825,axis,'沿导向销的轴线试拔','沿轴移 3 毫米，销和孔壁不重叠',P.GREEN)
    save(im,'pin')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('work',type=Path)
    args=parser.parse_args()
    drive(args.work,render(args.work))
    pin(args.work)


if __name__=='__main__':
    main()
