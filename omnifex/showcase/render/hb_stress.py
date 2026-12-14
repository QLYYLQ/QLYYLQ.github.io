"""Plot tension on the exposed faces of the C9 C3D10 mesh. Run hb_stress_solve.py first."""
import itertools
import json
from functools import lru_cache
from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageColor
import struct
from scipy.spatial import cKDTree

BASE = Path(__file__).resolve().parents[1]
OUT = BASE/'assets/img/cases'
PAPER, INK, SUB, LINE = '#f7f5ef', '#171e24', '#475258', '#cbc9bf'
HOT, COOL = '#b4321d', '#184c7a'
COLORS = ['#143462','#175f9f','#149dac','#6ccaa5','#ffda63','#ff842e','#eb3724','#b20a37']
BREAKS = np.array([0, 10, 25, 40, 53.7, 125, 264.5, 426.7])
RGB = np.array([ImageColor.getrgb(s) for s in COLORS])
S = 2

def map_color(x):
    return np.stack([np.interp(x, BREAKS, channel) for channel in RGB.T], axis=-1)

def surface(mesh, arr):
    """Retain only exterior triangles, splitting each face at all 3 midside nodes."""
    X = arr['xyz']
    dist, idx = cKDTree(X).query(arr['mesh_xyz'])
    assert dist.max() < 1e-7 and len(np.unique(idx)) == len(X)
    table = dict(zip(arr['tags'], idx))
    tet = []
    start = False
    for line in mesh.read_text().splitlines():
        if line.startswith('*'):
            start = line.startswith('*ELEMENT') and 'C3D10' in line
        elif start and line.strip():
            tet.append([table[int(tag)] for tag in line.split(',')[1:]])
    assert tet and len(tet[0]) == 10
    # A C3D10 is straight-sided in the archived judge (SecondOrderLinear=1).
    # Match edge midpoints geometrically, independent of Gmsh's numbering.
    boundary = {}
    midpoint = {}
    for t in tet:
        for a,b in itertools.combinations(t[:4], 2):
            key = tuple(sorted((a,b)))
            if key not in midpoint:
                mid = (X[a]+X[b])/2
                err = np.linalg.norm(X[t[4:]]-mid, axis=1)
                assert err.min() < 1e-7
                midpoint[key] = t[4+err.argmin()]
        for face in itertools.combinations(sorted(t[:4]), 3):
            if face in boundary:
                del boundary[face]
            else:
                boundary[face] = next(i for i in t[:4] if i not in face)
    small = []
    for (a,b,c),inside in boundary.items():
        ab,bc,ac = midpoint[a,b],midpoint[b,c],midpoint[a,c]
        triangles=[(a,ab,ac),(ab,b,bc),(ac,bc,c),(ab,bc,ac)]
        if np.dot(np.cross(X[b]-X[a],X[c]-X[a]),X[inside]-X[a])>0:
            triangles=[(i,k,j) for i,j,k in triangles]
        small.extend(triangles)
    return np.array(small),len(tet)

def unit(v):
    return v/np.linalg.norm(v)

def project(X, indices, values, allowed, size, view, center, scale, origin):
    """Orthographic z buffer. Interpolate the solver's nodal principal stresses.
    Excluded point-contact zones use grey instead of a stress colour."""
    W,H = [int(n*S) for n in size]
    eye = unit(np.asarray(view, float))
    right = unit(np.cross([0.,0.,1.], eye))
    up = np.cross(eye, right)
    def at(points):
        shift = np.asarray(points)-center
        return np.stack([shift@right,-shift@up], -1)*scale+origin
    uv = at(X)*S
    depth = (X-center)@eye
    z = np.full((H,W),-np.inf,dtype=np.float32)
    field = np.zeros((H,W), np.float32)
    wm = np.zeros((H,W), np.float32)
    shade = np.ones((H,W), np.float32)
    normals = np.cross(X[indices[:,1]]-X[indices[:,0]], X[indices[:,2]]-X[indices[:,0]])
    normals /= np.linalg.norm(normals,axis=1)[:,None]
    normals[(normals@eye)<0] *= -1
    light = unit(eye*0.84+up*.60-right*.60)
    intensity = .81 + .24*np.maximum(0, normals@light)
    intensity += .04*np.maximum(0,normals@up)
    for tri,k in zip(indices,intensity):
        p = uv[tri]
        left,top = np.maximum(0, np.floor(p.min(0)).astype(int))
        x1,y1 = np.minimum([W,H], np.ceil(p.max(0)).astype(int))
        if x1<=left or y1<=top:
            continue
        a,b,c=p
        den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(den)<1e-8:
            continue
        rx=(np.arange(left,x1)+.5)-c[0]
        ry=(np.arange(top,y1)[:,None]+.5)-c[1]
        u=((b[1]-c[1])*rx+(c[0]-b[0])*ry)/den
        v=((c[1]-a[1])*rx+(a[0]-c[0])*ry)/den
        w=1-u-v
        def interp(t):
            return t[tri[0]]*u+t[tri[1]]*v+t[tri[2]]*w
        layer=np.s_[top:y1,left:x1]
        zi=interp(depth)
        front=(u>=-1e-6)&(v>=-1e-6)&(w>=-1e-6)&(zi>z[layer])
        if not front.any():
            continue
        z[layer][front]=zi[front]
        field[layer][front]=interp(values)[front]
        wm[layer][front]=interp(allowed)[front]
        shade[layer][front]=k
    fg=np.isfinite(z)
    pix=np.full((H,W,3),ImageColor.getrgb(PAPER),dtype=np.float32)
    pix[fg]=map_color(field[fg])
    pix[fg & (wm<.5)]=np.array([154.,164.,169.])
    pix[fg]*=shade[fg,None]
    return Image.fromarray(np.uint8(np.clip(pix,0,255))),at

@lru_cache(None)
def font(size,style):
    name = {'label':'STHeiti Medium.ttc', 'regular':'STHeiti Light.ttc',
            'number':'HelveticaNeue.ttc', 'mono':'SFNSMono.ttf'}[style]
    return ImageFont.truetype('/System/Library/Fonts/'+name,int(S*size),index=int(style=='number'))

class Canvas:
    def __init__(self,w,h):
        self.im=Image.new('RGB',(int(w*S),int(h*S)),PAPER)
        self.draw=ImageDraw.Draw(self.im)
    def txt(self,x,y,s,size=26,col=INK,style='label',anchor='lm'):
        self.draw.text((S*x,S*y),s,font=font(size,style),fill=col,anchor=anchor)
    def line(self,pts,col=LINE,w=2):
        self.draw.line([tuple(S*np.array(p)) for p in pts],fill=col,width=int(S*w),joint='curve')
    def dot(self,x,y,r,stroke=INK,fill=None,w=2):
        self.draw.ellipse((S*(x-r),S*(y-r),S*(x+r),S*(y+r)),fill=fill,outline=stroke,width=int(S*w))
    def paste(self,other,x,y):
        self.im.paste(other.im if isinstance(other,Canvas) else other,(int(x*S),int(y*S)))
    def save(self,path):
        w,h=self.im.size
        self.im.resize((w//S,h//S),Image.Resampling.LANCZOS).save(path,optimize=True)

def export_glb(file, mesh, points, val, allowed):
    """One two-sided indexed primitive. Preserve STEP numbers (mm) and +Z up.
    Use linear RGB for glTF; added edge midpoints sample the stress ramp more closely."""
    ids,local=np.unique(mesh,return_inverse=True)
    f=local.reshape((-1,3))
    pos,stress,mask=points[ids],val[ids],allowed[ids].astype(float)
    # One extra subdivision of the linear triangle field before applying the colour scale.
    edges=np.sort(f[:,[(0,1),(1,2),(2,0)]].reshape(-1,2),axis=1)
    unique,inverse=np.unique(edges,axis=0,return_inverse=True)
    i,j,k=f.T
    a,b,c=(inverse.reshape((-1,3))+len(pos)).T
    tris=np.array([(i,a,c),(a,j,b),(a,b,c),(c,b,k)]).transpose(0,2,1).reshape((-1,3))
    pos=np.vstack([pos,pos[unique].mean(axis=1)]).astype('<f4')
    stress=np.r_[stress,stress[unique].mean(1)]
    mask=np.r_[mask,mask[unique].mean(1)]
    color=map_color(stress)
    color[mask<.5]=[154,164,169]
    srgb=color/255
    rgb=np.where(srgb<=.04045,srgb/12.92,((srgb+.055)/1.055)**2.4).astype('<f4')
    assert len(pos)<65535
    ind=tris.astype('<u2')
    views,accessors,blob=[],[],b''
    # Preserve the *scalar* as well as the default colour. In the browser the
    # field can then be rescaled before colour mapping, including at thresholds.
    field=np.stack([stress,mask],axis=1).astype('<f4')
    for buffer,kind,target,code in [(pos,'VEC3',34962,5126),(rgb,'VEC3',34962,5126),
                                    (ind,'SCALAR',34963,5123),(field,'VEC2',34962,5126)]:
        raw=buffer.tobytes()
        views.append(dict(buffer=0,byteOffset=len(blob),byteLength=len(raw),target=target))
        acc=dict(bufferView=len(views)-1,componentType=code,count=buffer.size if kind=='SCALAR' else len(buffer),type=kind)
        if not accessors:
            acc.update(min=pos.min(axis=0).tolist(),max=pos.max(axis=0).tolist())
        accessors.append(acc)
        blob+=raw+b'\0'*(-len(raw)%4)
    doc={'asset':{'version':'2.0','generator':'Omnifex C9 / CalculiX'},'scene':0,
         'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0,'name':'lever_l1'}],
         'meshes':[{'primitives':[{'attributes':{'POSITION':0,'COLOR_0':1,'_FIELD':3},'indices':2,'material':0}]}],
         'materials':[{'doubleSided':True,'pbrMetallicRoughness':{'metallicFactor':0,'roughnessFactor':1},
                       'extensions':{'KHR_materials_unlit':{}}}],
         'extensionsUsed':['KHR_materials_unlit'],'buffers':[{'byteLength':len(blob)}],
         'bufferViews':views,'accessors':accessors,
         'extras':{'coordinateUnit':'mm','up':'+Z','_FIELD':['MPa','judged'],'load':'closing, stalled, 0/0/0 degrees'}}
    head=json.dumps(doc,separators=(',',':')).encode()
    head+=b' '*(-len(head)%4)
    file.write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(blob)+len(head),len(head),0x4e4f534a)
                     +head+struct.pack('<II',len(blob),0x004e4942)+blob)
    print(file.name,len(pos),'vertices',len(ind),'faces',file.stat().st_size,'bytes')

def measure(work):
    import build123d as bd
    faces=bd.import_step(str(work/'lever_l1.step')).faces()
    # Locate the transverse bore and both parallel flanks crossing its height.
    bore=next(f for f in faces if f.geom_type.name=='CYLINDER' and
              abs(f.axis_of_rotation.position.Z-3.5)<.001)
    flat=[f.center().Y for f in faces if f.geom_type.name=='PLANE'
          and abs(f.normal_at().Y)>.9999 and f.bounding_box().min.Z<3.5<f.bounding_box().max.Z]
    low,high=sorted(flat)
    y=bore.axis_of_rotation.position.Y
    result={'bar_width_mm':round(high-low,4),'bore_diameter_mm':round(2*bore.radius,4),
            'ligament_mm':[round(y-bore.radius-low,4),round(high-y-bore.radius,4)]}
    assert result['ligament_mm']==[.05,.05]
    return result

def arrow(cv,start,end,col=INK,w=3,head=14):
    direction=unit(np.subtract(end,start).astype(float))
    normal=np.array([-direction[1],direction[0]])
    a=np.array(end)-direction*head
    cv.line([start,a+direction],col,w)
    cv.draw.polygon([tuple(S*np.array(p)) for p in [end,a+normal*head*.38,a-normal*head*.38]],fill=col)

def measure_line(c,x0,x1,y):
    arrow(c,((x0+x1)/2+1,y),(x0,y),w=2)
    arrow(c,((x0+x1)/2-1,y),(x1,y),w=2)

def panel_title(c,n,title):
    c.txt(30,38,n,22,HOT,'mono')
    c.txt(82,38,title,31)
    c.line([(28,76),(572,76)])

def lever(X,mesh,values,mask):
    c=Canvas(600,700)
    panel_title(c,'01','整根杠杆')
    im,projected=project(X,mesh,values,mask,(600,620),(.88,.68,.4),[23.35,-100.5,3.5],31.,(231,283))
    c.paste(im,0,80)
    px,py=projected([23.325,-100.50005,3.50])
    py+=80
    c.dot(px,py,65,HOT,None,3)
    c.line([(px+65,py),(348,py)],HOT,2)
    c.txt(360,py-24,'中间销孔',28,HOT)
    c.txt(360,py+20,'销的推力 31.66 N',24,SUB)
    c.line([(187,222),(154,186),(54,186)],SUB,2)
    c.txt(56,158,'上方转轴',24,SUB)
    c.line([(280,620),(329,579),(501,579)],SUB,2)
    c.txt(337,548,'绳子系在这里',24,SUB)
    return c

def zoom(X,mesh,values,mask,info):
    c=Canvas(600,700)
    panel_title(c,'02','销孔侧面受拉')
    im,pr=project(X,mesh,values,mask,(554,550),(1,.36,.15),[23.35,-100.5,3.5],162.,(237,273))
    c.paste(im,23,111)
    peak=pr(info['node_max_mm'])+np.array([23,111])
    x,y=peak
    c.dot(x,y,29,'#ffffff',None,3)
    c.line([(x+21,y-21),(514,230),(574,230)],INK,2.5)
    c.txt(573,197,'高应力区',24,HOT,anchor='rm')
    # Projection of the reaction on the small bore. Length is not a force scale.
    f=np.array(info['loads'][0]['force_N'])
    u=unit(pr(f)-pr(np.zeros(3)))
    a=np.array([223,388])
    arrow(c,a,a+107*u,HOT,6,23)
    c.txt(275,433,'销推力',23,HOT,anchor='mm')
    c.txt(300,678,'红色越深，局部拉应力越高',22,SUB,anchor='mm')
    return c

def dimension(m):
    c=Canvas(600,700)
    panel_title(c,'03','孔边还剩多厚？')
    cx,cy=300,340
    scale=146
    half=scale*m['bar_width_mm']/2
    radius=scale*m['bore_diameter_mm']/2
    x1,x2=cx-half,cx+half
    # This view uses the circular boundary of the STEP, not a fitted FEM outline.
    c.draw.rectangle((x1*S,172*S,x2*S,510*S),fill='#dbe3e5')
    for x in (x1,x2):
        c.line([(x,172),(x,510)],SUB,2)
        c.line([(x,125),(x,166)],SUB,1)
    c.dot(cx,cy,radius,SUB,PAPER,2)
    measure_line(c,x1,x2,144)
    c.txt(cx,112,'杆宽 2.20 mm',26,INK,anchor='mm')
    measure_line(c,cx-radius,cx+radius,cy)
    c.txt(cx,cy-33,'孔径 2.10 mm',26,INK,anchor='mm')
    for sign in (-1,1):
        x=cx+sign*half
        inner=cx+sign*radius
        c.line([((x+inner)*.5,cy-25),((x+inner)*.5,cy+25)],HOT,7)
        arrow(c,(x+sign*58,cy),(x+sign*5,cy),HOT,3,16)
        c.line([(x+sign*58,cy),(x+sign*58,521),(cx+sign*138,563)],HOT,2)
    c.txt(cx,563,'两侧各剩',27,INK,anchor='mm')
    c.txt(cx,626,'0.05 mm',56,HOT,'number',anchor='mm')
    return c

def legend(c,x,y,w):
    # Equal-width intervals on a piecewise linear scale, with all breakpoints shown.
    n=int(w*S)
    vals=np.interp(np.linspace(0,7,n),np.arange(8),BREAKS)
    im=Image.fromarray(map_color(vals).astype(np.uint8)[None]).resize((n,int(26*S)))
    c.paste(im,x,y)
    for j,tick in enumerate(['≤0','10','25','40','53.7','125','264.5','426.7']):
        p=x+w*j/7
        c.line([(p,y+27),(p,y+37)],INK,1.5)
        c.txt(p,y+57,tick,23,HOT if j==4 else INK,'number' if j in (4,6) else 'label',anchor='mm')

def draw(work,info,mesh,arr):
    args=(arr['xyz'],mesh,arr['principal'],arr['judged'])
    first=lever(*args)
    second=zoom(*args,info)
    third=dimension(info['section'])
    c=Canvas(1800,1000)
    c.txt(32,52,'三根手指被挡在伸直位置，舵机还在用力',42)
    c.txt(1764,52,'C9    /    HACKberry    /    Opus 5.5',24,SUB,'mono',anchor='rm')
    c.line([(30,102),(1770,102)],INK,2)
    for x,p in [(0,first),(600,second),(1200,third)]:
        c.paste(p,x,106)
        if x:
            c.line([(x,130),(x,790)])
    c.line([(30,822),(1770,822)],INK,2)
    c.txt(34,866,'最大主拉应力  /  MPa',26)
    c.txt(34,920,'灰色区域不参与判分',21,SUB)
    legend(c,338,870,735)
    c.line([(1180,858),(1180,960)])
    for x,label,txt,col in ((1224,'树脂上限','53.7 MPa',INK),(1482,'判分应力','264.5 MPa',HOT)):
        c.txt(x,869,label,23,SUB)
        c.txt(x,929,txt,43,col,'number')
    c.save(OUT/'hb-stress.png')
    # Rearrange the panels for narrow screens; preserve the actual FEM colours and geometry.
    c=Canvas(660,2400)
    for i,p in enumerate([first,second,third]):
        c.paste(p,30,10+700*i)
        c.line([(55,710+700*i),(605,710+700*i)],INK,2)
    c.txt(54,2150,'最大主拉应力  /  MPa',23)
    c.txt(603,2150,'灰色不计分',21,SUB,anchor='rm')
    legend(c,56,2185,536)
    c.txt(56,2305,'树脂上限',24,SUB)
    c.txt(336,2305,'判分应力',24,SUB)
    c.txt(56,2350,'53.7 MPa',34,INK,'number')
    c.txt(336,2350,'264.5 MPa',34,HOT,'number')
    c.save(OUT/'hb-stress-mobile.png')

def main(work):
    info=json.loads((work/'solver.json').read_text())
    arr=np.load(work/'C9.npz')
    mesh,n=surface(work/'mesh.inp',arr)
    info.update(task_id='relay_hackberry_layer2b',check='C9',part='lever_l1',
                report='data/continuation_20261214/showcase_regrade_t35/dexterous/opus.json',
                input='data/hard_tasks_20261204/relay_hackberry/layer2b/grader_only/samples/opus_layer2b_new',
                section=measure(work),elements=n,element_type='C3D10',
                volume_threshold_mm3=4*np.pi*info['peak_radius_mm']**3/3)
    info['source_scripts']=['render/hb_stress_solve.py','render/hb_stress.py']
    info['assets']={'desktop':'assets/img/cases/hb-stress.png','mobile':'assets/img/cases/hb-stress-mobile.png',
                    'mesh':'assets/img/cases/hb-stress.glb'}
    info['interactive']='在同一线弹性模型中，保持姿势和接触位置不变，同倍缩放全部载荷和应力场。只用于演示，归档成绩取 100% 堵转载荷。'
    info['description']='舵机试图合拢，三指都被挡在伸直位置。按销孔和绳端所受的力计算树脂杠杆的最大主拉应力。'
    info['criterion']='按各节点的最大主拉应力从高到低累加对应体积。达到半径 0.3 mm 球的等效体积时，取该节点的应力判分。'
    info['limits']='线弹性静力计算用于定位受力集中区，不能确定裂纹何时、从哪里起裂或怎样扩展。'
    info['display']=dict(scalar_MPa=BREAKS.tolist(),srgb=COLORS,excluded='#9aa4a9',
                         interpolation='piecewise linear between ticks, values below zero clamped at blue',
                         eye=[1,.36,.15],up=[0,0,1],center_mm=[23.35,-100.5,3.5])
    k=arr['judged'] & (arr['principal']>=info['graded_MPa'])
    info['high_stress_zone']=dict(nodes=int(k.sum()),min_mm=arr['xyz'][k].min(0).tolist(),
                                  max_mm=arr['xyz'][k].max(0).tolist())
    export_glb(OUT/'hb-stress.glb',mesh,arr['xyz'],arr['principal'],arr['judged'])
    (BASE/'assets/hb-stress.json').write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n')
    draw(work,info,mesh,arr)

if __name__=='__main__':
    main(Path(sys.argv[1]).resolve())
