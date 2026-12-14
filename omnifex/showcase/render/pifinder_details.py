"""Fresh C2/C3 close-ups. Same arguments as pifinder_models.py.
All labels live in the page. Red marks are projections of sampler points or
roof intersections. A line denotes a candidate centreline, not cable width.
"""
from pathlib import Path
import sys
import numpy as np
from PIL import ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent))
from pifinder_models import studio, OUT
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.gp import gp_Pnt

SIZE=(1080,760)
BACKGROUND=(29,33,34)
def draw(shape,view,area,colour):
    tri=studio.tessellate(shape,.05,.13)
    edges=studio.sharp_edges(shape,18.,.06)
    xa,ya,_=studio.camera(view)
    width,height=SIZE
    bounds=studio.project_bounds([], [np.asarray(area)],xa,ya)
    im=studio.render([tri],edges,view,width,height,bounds,color=colour,
                     bg_top=BACKGROUND,bg_bot=BACKGROUND,shadow=False,ss=2,margin=.04)
    x0,x1,y0,y1=bounds
    sc=.92*min(width/(x1-x0),height/(y1-y0))
    def project(p):
        return (width/2+sc*(p@xa-(x0+x1)/2),height/2-sc*(p@ya-(y0+y1)/2))
    return im,ImageDraw.Draw(im),project

def points(a,b):
    return np.array([[i,j,k] for i in (a[0],b[0]) for j in (a[1],b[1]) for k in (a[2],b[2])])

def circle(d,xy,r,c,outline='#fff5e6',stroke=2):
    x,y=xy
    d.ellipse((x-r,y-r,x+r,y+r),fill=c,outline=outline,width=stroke)

def section(gl,shape,thin,neon):
    """Inspect the actual solid, not the whole untrimmed cylindrical support."""
    from PIL import Image
    import build123d as bd
    results=[]
    classifier=gl.BRepClass3d_SolidClassifier(shape)
    for p in thin:
        classifier.Perform(gl.gp_Pnt(*p),gl.CLASSIFY_TOL_MM)
        assert classifier.State()==gl.TopAbs_IN
        inward=np.array([172.,99.675,p[2]])-p
        inward/=np.linalg.norm(inward)
        line=gl.ray_hits(shape,p,inward)[0]
        other=gl.ray_hits(shape,p,-inward)[0]
        assert round(line[0],4)==.8845 and round(other[0],4)==2.4114
        results.append((p,line,other))
    p,hole,outer=results[3]
    print('all 14 starting points inside the part. Example:',p,hole,outer,flush=True)
    # Extract the true horizontal section at the middle of the first group of seven.
    solid=bd.import_step(str(neon/'cad/optical_baffle.step'))
    cut=bd.section(solid,bd.Plane.XY.offset(float(p[2])))
    S=2
    crop=(155.62,84.13)
    def to_screen(pt):
        return (S*(540+108*(pt[0]-crop[0])),S*(380-108*(pt[1]-crop[1])))
    size=(SIZE[0]*S,SIZE[1]*S)
    mask=Image.new('L',size,0)
    paint=ImageDraw.Draw(mask)
    wires=[]
    for face in cut.faces():
        for j,wire in enumerate([face.outer_wire(),*face.inner_wires()]):
            coords=[to_screen([v.X,v.Y]) for v in wire.positions(np.linspace(0,1,2000))]
            paint.polygon(coords,fill=0 if j else 255)
            wires.append(coords)
    canvas=Image.new('RGB',size,BACKGROUND)
    hatch=Image.new('RGB',size,(100,120,136))
    hd=ImageDraw.Draw(hatch)
    for x in range(-size[1],size[0],36):
        hd.line([(x,0),(x+size[1],size[1])],width=2,fill=(122,141,156))
    canvas.paste(hatch,(0,0),mask)
    pen=ImageDraw.Draw(canvas)
    for wire in wires:
        pen.line(wire,fill='#d9e5ee',width=4)
    a,b,c=to_screen(outer[1:]),to_screen(p),to_screen(hole[1:])
    pen.line([a,c],fill='#243237',width=34)
    pen.line([a,b],fill='#62e3c3',width=22)
    pen.line([b,c],fill='#ff572b',width=22)
    circle(pen,a,17,'#62e3c3',stroke=4)
    circle(pen,c,17,'#ff572b',stroke=4)
    circle(pen,b,23,'#242e36',stroke=6)
    canvas.resize(SIZE,Image.Resampling.LANCZOS).save(OUT/'pifinder-edge.webp',quality=96,method=6)

def wall(gl,neon):
    shape=gl.load_step(neon/'cad/optical_baffle.step')
    vals=gl.sample_wall_thickness(shape)
    thin=np.array([v[1:] for v in vals if v[0]<1.])
    assert len(vals)==4275 and len(thin)==14 and round(vals[0][0],4)==.8845
    print('thin wall',len(thin),vals[0],flush=True)
    section(gl,shape,thin,neon)
    bbox=points((150,74,14),(184,125,29))
    im,d,proj=draw(shape,(-1,-.15,-.60),bbox,(169,184,198))
    for p in thin:
        x,y=proj(p)
        assert 0<x<SIZE[0] and 0<y<SIZE[1]
        circle(d,(x,y),5,'#eb401a',stroke=1)
    # Fine outer rings remain legible when the overview is reduced.
    for group in (thin[thin[:,1]<95],thin[thin[:,1]>95]):
        circle(d,proj(group.mean(0)),48,None,'#ff7844',4)
    im.save(OUT/'pifinder-flange.webp',quality=95,method=6)

def route(gl,base,reference):
    housing=gl.load_step(base/'cad/main_housing.step')
    # check.py C3, in the unrotated H1–H4 datum of this specific board.
    # J8 position from PiFinder4.kicad_pcb, outer edge including the 0.05 mm line.
    x,y,bay=213.749999,117.600399,122.725+2.2
    start=[(x,y,-2),(x,bay,-2)]
    if reference:
        # Route A. The top of the support posts is at Z=32.
        corners=start+[(x,bay,30.95),(176,bay,30.95),(176,114,30.95)]
    else:
        # Route C. The top of the support posts is at Z=13.5.
        corners=start+[(172,bay,8),(172,121.675,12.45)]
    path,r=gl.rounded_polyline(corners,4.)
    wire=gl.wire_from_points(path)
    solver=gl.BRepExtrema_DistShapeShape(wire,housing)
    solver.Perform()
    assert solver.IsDone()
    dist=solver.Value()
    assert round(r,3)==(3.516 if reference else 3.2)
    print('route',reference,'housing gap',dist,'bend',r,flush=True)
    assert (dist>.4 if reference else dist<.0001)
    # Clip away the front wall and unrelated hardware to expose the top plate.
    bounds=points((161.5,113,-4),(223.,125.2,33 if reference else 16.0))
    cuboid=BRepPrimAPI_MakeBox(gp_Pnt(*bounds[0]),gp_Pnt(*bounds[-1])).Shape()
    shell=BRepAlgoAPI_Common(housing,cuboid)
    shell.Build()
    assert shell.IsDone()
    pic,d,pr=draw(shell.Shape(),(-.27,1.,.34),bounds,(177,193,207))
    projected=[pr(np.asarray(p)) for p in path]
    d.line(projected,fill='#133635',width=15,joint='curve')
    d.line(projected,fill='#64dfc3',width=9,joint='curve')
    for coord in [projected[0],projected[-1]]:
        circle(d,coord,11,'#56cfb6')
    if not reference:
        # Intersections with the two faces of the roof (not guessed pixel marks).
        hits=[]
        for j in range(1,solver.NbSolution()+1):
            p=solver.PointOnShape1(j)
            hits.append(np.array([p.X(),p.Y(),p.Z()]))
        assert len(hits)==2
        lo,hi=sorted(hits,key=lambda p:p[2])
        print('intersections',lo,hi,flush=True)
        crossed=[pr(lo)]+[pr(p) for p in np.asarray(path) if lo[2]<p[2]<hi[2]]+[pr(hi)]
        d.line(crossed,fill='#ff532e',width=14,joint='curve')
        circle(d,pr((lo+hi)/2),52,None,'#ff7142',5)
    print('path endpoints',projected[0],projected[-1],flush=True)
    pic.save(OUT/('pifinder-cable-'+('reference' if reference else 'neon')+'.webp'),quality=95,method=6)

if __name__=='__main__':
    package=Path(sys.argv[1]).resolve()/'data/new_tasks_20261210/joint_pifinder_optics_baffle'
    neon=Path(sys.argv[2]).resolve()
    sys.path.insert(0,str(package/'checks'))
    import geomlib as gl
    wall(gl,neon)
    route(gl,neon,False)
    route(gl,package/'reference',True)
