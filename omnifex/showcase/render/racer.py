"""Render the two Racer submissions and slice the shroud through the optical centre.

Usage: python -B racer.py ASTRA/cad ASTRA_REPORT NEON/cad NEON_REPORT
Uses the original STEP files, optical centres from the scorer and its K07 ray geometry.
"""
import argparse
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
import studio

DEST = Path(__file__).resolve().parents[1] / "assets/img/cases"
BG = dict(bg_top=(249, 249, 246), bg_bot=(227, 232, 233))
SLATE = (95, 117, 130)


def mesh(path, ang=.18):
    return studio.tessellate(studio.load_step(path), .018, ang)


def car(cad, case, center):
    # The context supplies a left front rim, a left rear tire, and both axles.
    # Shaft centres are at y=1.5 and y=46, symmetric about x=-1.
    ctx = cad / 'context'
    rim = mesh(ctx/'wheel_rim.step', .37)
    tire = mesh(ctx/'wheel_tire_11p5mm.step', .4)
    def wheels(part, first_y):
        return np.concatenate([
            (part + [1., y-first_y, 0.])*[side, 1., 1.] - [1., 0., 0.]
            for y in [1.5, 46.] for side in [1., -1.]])
    scene = [case, wheels(rim, 1.5), wheels(tire, 46.), mesh(ctx/'motors.step'),
             mesh(ctx/'battery.step')]
    colors = [SLATE, (208, 145, 68), (56, 64, 71), (194, 196, 191), (124, 142, 147)]
    view = (1., -.83, -.58)
    x, y, _ = studio.camera(view)
    bounds = studio.project_bounds(scene, [], x, y)
    w, h, margin = 1280, 800, .04
    im = studio.render(scene, [], view, w, h, bounds, color=colors,
                       ss=2, margin=margin, spec_k=.18, ao_strength=1., **BG)
    a,b,c,d = bounds
    s = min(w/(b-a), h/(d-c))*(1-2*margin)
    p = np.array([*center, -4.65])
    px,py = w/2+s*(p@x-(a+b)/2), h/2-s*(p@y-(c+d)/2)
    draw = ImageDraw.Draw(im)
    for col, width in [('#fffdf6', 10), ('#f87f26', 6)]:
        draw.ellipse((px-74,py-74,px+74,py+74),outline=col,width=width)
    im.save(DEST/'racer-car.webp', quality=95,method=6)
    im.resize((800, 500), Image.Resampling.LANCZOS).save(DEST/'racer-thumb.png', optimize=True)


def detail(tag, case, center):
    view=(.28,-.5,-1.)
    x, y, _=studio.camera(view)
    p=np.array([*center, -3.95])
    bounds=(p@x-5.6,p@x+5.6,p@y-3.5,p@y+3.5)
    im=studio.render([case], [], view, 1120, 700, bounds, color=(119,142,157),
                     margin=0, ss=2, spec_k=.17, **BG)
    im.save(DEST/f'racer-{tag}.webp', quality=95,method=6)


def cross_section(case, center):
    """Slice triangles through the die along the vehicle's left/right axis."""
    m = case - [*center, 0.]
    segments = []
    for t in m[(m[:,:,1].min(axis=1) <= 0) & (m[:,:,1].max(axis=1) > 0)]:
        edge = []
        for a,b in zip(t,np.roll(t,1,axis=0)):
            if min(a[1],b[1]) <= 0 < max(a[1],b[1]):
                edge.append((a-a[1]/(a[1]-b[1])*(a-b))[[0,2]])
        if len(edge)==2 and abs(edge[1][1]-edge[0][1])>1e-7 and max(abs(p[0]) for p in edge)<2.8:
            segments.append(edge)
    # Walk each inner and outer face by height. Crop at the board's underside.
    z0 = -3.1
    heights = sorted({round(p[1],7) for line in segments for p in line if p[1] < z0} | {z0})
    outline = [[] for _ in range(4)]
    for low,high in zip(heights, heights[1:]):
        mid = (low+high)/2
        edges = sorted((a[0]+(b[0]-a[0])*(mid-a[1])/(b[1]-a[1]), a,b)
                       for a,b in segments if min(a[1],b[1])<=mid<max(a[1],b[1]))
        assert len(edges)==4
        for dst,(_,a,b) in zip(outline,edges):
            dst.extend((a[0]+(b[0]-a[0])*(z-a[1])/(b[1]-a[1]),z) for z in [low,high])
    return [outline[i]+outline[i+1][::-1] for i in [0,2]]


def ray_diagram(tag, case, center, blocked):
    polys = cross_section(case, center)
    theta = math.radians(65)
    cap = .295*math.tan(math.asin(math.sin(theta)/1.55))
    def xy(p):
        return np.array([336+104*p[0],82+104*(-p[1]-3.10)])
    def point(p):
        return '%.2f,%.2f' % tuple(xy(p))
    def offset(p):
        return p[0]-cap-(-p[1]-3.75)*math.tan(theta)
    hits = []
    for a,b in zip(polys[1],polys[1][1:]+polys[1][:1]):
        if offset(a)*offset(b)<0:
            hits.append(np.array(a)+(np.array(b)-a)*offset(a)/(offset(a)-offset(b)))
    assert bool(hits)==blocked
    end = max(hits,key=lambda p:p[0]) if blocked else (cap,-3.75)
    start = (cap+1.85*math.tan(theta), -5.60)
    walls = ''.join('<polygon fill="#445864" points="' + ' '.join(map(point,p)) + '"/>' for p in polys)
    ray = f'<path d="M {point(start)} L {point(end)}" stroke="#bf4318" stroke-width="5"/>'
    if not blocked:
        ray += f'<path d="M {point(end)} L {point((0,-3.455))}" stroke="#bf4318" stroke-width="4"/>'
    dot = xy(end if blocked else (0,-3.455))
    ray += f'<circle cx="{dot[0]}" cy="{dot[1]}" r="8" fill="#bf4318" stroke="white" stroke-width="3"/>'
    # Triangle shows the central 35° half-angle in air, not the K05 volume test.
    hfov = 208*math.tan(math.radians(35))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 434" font-family="system-ui,sans-serif" font-size="31" text-anchor="middle">
<rect width="800" height="434" fill="#f9f9f6"/>
<rect x="0" y="18" width="800" height="64" fill="#d2ded9"/>
<text x="400" y="61" fill="#345045">传感器板</text>
<rect x="238.4" y="82" width="208" height="67.6" fill="#ddcba9"/>
<text x="287" y="131" font-size="26" fill="#393226">芯片</text>
{walls}
<text x="41" y="151" font-size="26" fill="#364b54">罩壁</text>
<path d="M336 149.6 L{336-hfov:.2f} 357.6 H{336+hfov:.2f} Z" fill="#c9e5d8"/>
<text x="336" y="321" fill="#205c45">正下方</text>
<path d="M0 358 H800 V434 H0Z" fill="#e3e5e7"/>
<path d="M0 358 H800" stroke="#6a7781" stroke-width="3"/>
<text x="400" y="405" fill="#323f49">赛道</text>
{ray}
<path d="M687 304l30 3-10 21z" fill="#bf4318"/>
<text x="689" y="264" fill="#a3320b">65° 斜光</text>
</svg>'''
    (DEST/f'racer-{tag}-ray.svg').write_text(svg+'\n')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for tag in ['astra','neon']:
        parser.add_argument(tag,type=Path)
        parser.add_argument(tag+'_report',type=Path)
    args=parser.parse_args()
    for tag in ['neon','astra']:
        cad=getattr(args,tag)
        d=json.loads(getattr(args,tag+'_report').read_text())
        center=d['sensor_pose']['opt_center_asm']
        case=mesh(cad/'main_enclosure.step',.1)
        if tag=='neon':car(cad,case,center)
        detail(tag,case,center)
        ray_diagram(tag,case,center,tag=="neon")


if __name__=='__main__':
    main()
