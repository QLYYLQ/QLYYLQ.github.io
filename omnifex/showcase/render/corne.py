"""Rebuild the Corne comparison from three original KiCad projects.

Run with Pillow installed:
    python render/corne.py <hp_corne_v4 package> [--cli kicad-cli] [--pcb-python python3]
The defaults pick KiCad 10 on macOS. Only disposable copies are examined by KiCad.
No project contents beyond the measurements and rendered geometry are published.
"""
from pathlib import Path
import argparse
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile

ASSETS = Path(__file__).resolve().parent.parent / 'assets'
IMAGES = ASSETS / 'img/cases'
KICAD = Path('/Applications/KiCad/KiCad.app/Contents')
BOARDS = {
    'astar': ('samples/t_sonnet_20261110', 'Sonnet · A*'),
    'free': ('samples/t_sonnetfr_20261110', 'Sonnet · Freerouting 续做'),
    'upstream': ('grader_only/reference', 'Corne Cherry v4'),
}
PCB = 'corne-cherry.kicad_pcb'
VIEWS = ('clock', 'left', 'right')
W, H = 1280, 960


def geometry(folder):
    """Run inside KiCad's Python. Extract coordinates in mm, with no board writes."""
    import pcbnew as pcb

    def xy(p):
        return p.x / 1e6, p.y / 1e6

    def outline(item):
        a, z = xy(item.GetStart()), xy(item.GetEnd())
        kind = item.GetShapeStr()
        if kind == 'Line':
            return [a, z]
        if kind == 'Bezier Curve':
            controls = [a, xy(item.GetBezierC1()), xy(item.GetBezierC2()), z]
            def point(t):
                weights = ((1-t)**3, 3*t*(1-t)**2, 3*t*t*(1-t), t**3)
                return [sum(w*q for w, q in zip(weights, values)) for values in zip(*controls)]
            return [point(i/40) for i in range(41)]
        assert kind in ('Circle', 'Arc')
        x, y = xy(item.GetCenter())
        radius = item.GetRadius()/1e6
        angle, span = 0, math.tau
        if kind == 'Arc':
            angle = math.atan2(a[1]-y, a[0]-x)
            span = item.GetArcAngle().AsRadians()
        return [(x+radius*math.cos(t), y+radius*math.sin(t))
                for t in (angle+span*i/64 for i in range(65))]

    board = pcb.LoadBoard(str(folder/PCB))
    center = board.GetBoardEdgesBoundingBox().GetCenter().x / 1e6
    edges, tracks, vias, pads, holes, pins = [], [], [], [], [], {}
    clock = next(p.GetNetname() for fp in board.GetFootprints() if fp.GetReference() == 'U1'
                 for p in fp.Pads() if p.GetNumber() == '52')
    assert clock.endswith('QSPI_SCLK')
    for obj in board.GetTracks():
        a, z = xy(obj.GetStart()), xy(obj.GetEnd())
        width = (obj.GetWidth(pcb.F_Cu) if isinstance(obj, pcb.PCB_VIA) else obj.GetWidth())/1e6
        linked = obj.GetNetname() == clock
        if isinstance(obj, pcb.PCB_VIA):
            vias.append((a, width, obj.GetDrillValue()/1e6, linked))
        else:
            assert type(obj) is pcb.PCB_TRACK and obj.GetLayer() in (pcb.F_Cu, pcb.B_Cu)
            assert (a[0]<center) == (z[0]<center)
            tracks.append((a, z, width, obj.GetLayer() == pcb.F_Cu, linked))
    shapes = list(board.GetDrawings())
    for fp in board.GetFootprints():
        shapes.extend(fp.GraphicalItems())
        for pad in fp.Pads():
            pos = xy(pad.GetPosition())
            linked = pad.GetNetname() == clock
            if linked:
                pins[fp.GetReference()+'.'+pad.GetNumber()] = pos
            if pad.GetAttribute() != pcb.PAD_ATTRIB_NPTH:
                face = pcb.F_Cu if pad.IsOnLayer(pcb.F_Cu) else pcb.B_Cu
                poly = pad.GetEffectivePolygon(face)
                for i in range(poly.OutlineCount()):
                    pads.append(([xy(p) for p in poly.Outline(i).CPoints()], linked))
            if pad.GetDrillSize().x:
                holes.append((pos, xy(pad.GetDrillSize()), pad.GetOrientationDegrees()))
    assert 'U1.52' in pins and len(pins) == 2
    for item in shapes:
        if item.GetLayer() == pcb.Edge_Cuts:
            edges.append(outline(item))
    result = dict(center=center, tracks=tracks, vias=vias, pads=pads, holes=holes,
                  edges=edges, pins=pins, clock=clock)
    (folder/'geometry.json').write_text(json.dumps(result))


def summarize(g, report):
    split = g['center']
    def side(x):
        return 'left' if x < split else 'right'
    counts = {name: dict(segments=0, vias=0, unconnected=0) for name in ('left', 'right')}
    for a, z, *_ in g['tracks']:
        counts[side((a[0]+z[0])/2)]['segments'] += 1
    for a, *_ in g['vias']:
        counts[side(a[0])]['vias'] += 1
    faults = []
    for issue in report['unconnected_items']:
        pts = [[item['pos']['x'], item['pos']['y']] for item in issue['items']]
        half = side(pts[0][0])
        assert all(side(x) == half for x, _ in pts)
        net = re.search(r'\[(.*?)\]', issue['items'][0]['description'])
        counts[half]['unconnected'] += 1
        faults.append(dict(half=half, net=net.group(1) if net else None, items_mm=pts))
    faults.sort(key=lambda f: (f['half'], str(f['net']), f['items_mm']))
    counts['total'] = {k: counts['left'][k]+counts['right'][k] for k in counts['left']}
    runs = [dict(start=a, end=z, width=w, layer='F.Cu' if top else 'B.Cu')
            for a, z, w, top, linked in g['tracks'] if linked]
    vias = [a for a, _, _, linked in g['vias'] if linked]
    trace = dict(net=g['clock'], pins_mm=g['pins'], segments_mm=runs, vias_mm=vias,
                 length_mm=round(sum(math.dist(r['start'],r['end']) for r in runs), 6),
                 connected=not any(f['net'] == g['clock'] for f in faults))
    clearance = sum(v['type'] == 'clearance' and v['severity'] == 'error' for v in report['violations'])
    return dict(counts=counts, left_clock=trace, drc_clearance_errors=clearance, drc_unconnected=faults)


def draw(name, mode, g, data):
    from PIL import Image, ImageDraw, ImageFont
    detail = mode == 'clock'
    if detail:
        pins = g['pins']
        cpu = pins['U1.52']
        flash = next(p for ref, p in pins.items() if ref != 'U1.52')
        cx, cy = [(a+b)/2 for a,b in zip(cpu,flash)]
        width = 24
    else:
        pts = [p for e in g['edges'] for p in e if (p[0] < g['center']) == (mode=='left')]
        cx, cy = [(min(v)+max(v))/2 for v in zip(*pts)]
        width = 152
    aa = 2
    scale = W * aa / width
    def pt(p):
        return (round((p[0]-cx)*scale+W*aa/2), round((p[1]-cy)*scale+H*aa/2))

    bg = '#0c141b'
    image = Image.new('RGB',(W*aa,H*aa),bg)
    d = ImageDraw.Draw(image)
    def dot(a,diameter,color):
        x,y = pt(a)
        r = max(1, round(diameter*scale/2))
        d.ellipse((x-r,y-r,x+r,y+r),fill=color)
    def line(a,z,w,color):
        d.line((pt(a),pt(z)),fill=color,width=max(1,round(w*scale)))
        dot(a,w,color)
        dot(z,w,color)

    for edge in g['edges']:
        d.line([pt(p) for p in edge],fill='#738894',width=aa*2,joint='curve')
    for top in (False, True):
        color = ('#945937' if top else '#276565') if detail else ('#ffac65' if top else '#45c9be')
        for a,z,w,front,_ in g['tracks']:
            if front == top:
                line(a,z,w,color)
    for path,_ in g['pads']:
        d.polygon([pt(p) for p in path],fill='#73858d' if detail else '#abbfc6')
    for (x,y),(w,h),rotation in g['holes']:
        angle = math.radians(-rotation)
        radius = min(w,h)/2
        delta = abs(w-h)/2
        if h>w:
            angle += math.pi/2
        dx,dy = delta*math.cos(angle),delta*math.sin(angle)
        tips = ((x-dx,y-dy),(x+dx,y+dy))
        line(*tips,2*radius+0.16,'#53646e')
        line(*tips,2*radius,bg)
    for a,w,drill,_ in g['vias']:
        dot(a,w,'#a3a89a' if detail else '#f0ecd7')
        dot(a,drill,bg)
    if detail:
        clock = data['left_clock']
        gold, rose = '#ffdc62', '#ff6779'
        if not clock['connected']:
            a = cpu
            if clock['segments_mm']:
                assert len(clock['segments_mm']) == 1 and clock['segments_mm'][0]['start'] == cpu
                a = clock['segments_mm'][0]['end']
            def along(t):
                return [u+(v-u)*t for u,v in zip(a,flash)]
            n = round(math.dist(a,flash)/1.0)
            for i in range(n):
                line(along((i+.15)/n),along((i+.57)/n),.40,bg)
                line(along((i+.15)/n),along((i+.57)/n),.22,rose)
        for w,color in ((.48,bg),(.26,gold)):
            for run in clock['segments_mm']:
                line(run['start'],run['end'],w,color)
        for via in clock['vias_mm']:
            dot(via,.60,gold)
            dot(via,.30,bg)
        if not clock['connected'] and clock['segments_mm']:
            dot(a,.58,rose)
        for path,highlight in g['pads']:
            if highlight:
                d.polygon([pt(p) for p in path],fill=gold)
        # Leaders leave the pad away from the clock route. Text stays legible after downsampling.
        font = ImageFont.truetype('Helvetica.ttc' if sys.platform == 'darwin' else 'DejaVuSans.ttf', 45*aa)
        for pos, label, sign in [(cpu,'RP2040',1),(flash,'Flash',1 if clock['connected'] else -1)]:
            x,y = pt(pos)
            tx = min(max(x, 120*aa), (W-120)*aa)
            ty = y+sign*128*aa
            d.line([(x,y),(tx,ty)],fill=bg,width=aa*10)
            d.line([(x,y),(tx,ty)],fill='#faf2d5',width=aa*5)
            dot(pos,.52,bg)
            dot(pos,.32,'#ffffff')
            d.rounded_rectangle((tx-aa*114,ty-aa*39,tx+aa*114,ty+aa*39),radius=aa*10,
                                fill='#10202b',outline='#faf2d5',width=aa*3)
            d.text((tx,ty),label,anchor='mm',font=font,fill='#fff8df',stroke_width=aa)
    else:
        # The fabrication rails span both halves. Clip at the panel's actual midline.
        mid = pt((g['center'],0))[0]
        if mode == 'left' and mid < W*aa:
            d.rectangle((mid,0,W*aa,H*aa),fill=bg)
        if mode == 'right' and mid > 0:
            d.rectangle((0,0,mid,H*aa),fill=bg)
        # KiCad stores positions of the reported objects, not distances to the closest copper.
        for fault in data['drc_unconnected']:
            if fault['half'] != mode:
                continue
            for p in fault['items_mm']:
                dot(p,1.95,bg)
                dot(p,1.53,'#ff6374')
                dot(p,.48,'#fff6e2')
    image.resize((W,H),Image.Resampling.LANCZOS).save(IMAGES/f'corne-{name}-{mode}.webp',quality=94,method=5)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('package',type=Path)
    parser.add_argument('--cli', default=str(KICAD/'MacOS/kicad-cli') if KICAD.exists() else 'kicad-cli')
    parser.add_argument('--pcb-python', default=str(KICAD/'Frameworks/Python.framework/Versions/Current/bin/python3')
                        if KICAD.exists() else 'python3')
    args = parser.parse_args()
    workspace = json.loads((args.package/'workspace.json').read_text())
    template = json.loads((args.package/'checks/data/baseline.json').read_text())['template_pro']
    pro = json.dumps(template,sort_keys=True).encode()
    flags = ['pcb','drc','--format','json','--severity-all','--schematic-parity','--refill-zones']
    output = dict(project=workspace['upstream_repo'],start=workspace['start_commit'],v4=workspace['answer_commits'][0],
                  upstream_license=(args.package/'public/LICENSE').read_text(),
                  template_sha256=hashlib.sha256(pro).hexdigest(), command='kicad-cli '+' '.join(flags),
                  kicad=subprocess.check_output([args.cli,'version'],text=True).strip(),
                  note='Coordinates are in mm. DRC reports pairs of disconnected items. Their reported positions are not gap lengths.',
                  comparisons={})
    for name,(subdir,label) in BOARDS.items():
        with tempfile.TemporaryDirectory(prefix='corne-') as tmp:
            folder = Path(tmp)/'pcb'
            shutil.copytree(args.package/subdir/'corne-cherry/pcb',folder,
                            ignore=shutil.ignore_patterns('*.kicad_dru','*.svg'))
            (folder/'corne-cherry.kicad_pro').write_bytes(pro)
            env = dict(os.environ,KICAD_CONFIG_HOME=str(Path(tmp)/'cfg'))
            subprocess.run([args.cli,*flags,'-o','drc.json',PCB],cwd=folder,env=env,check=True)
            subprocess.run([args.pcb_python,'-B',str(Path(__file__).resolve()),'--extract',str(folder)],
                           cwd=folder,env=env,check=True)
            g = json.loads((folder/'geometry.json').read_text())
            data = summarize(g,json.loads((folder/'drc.json').read_text()))
            data.update(label=label,pcb_sha256=hashlib.sha256((folder/PCB).read_bytes()).hexdigest())
            output['comparisons'][name] = data
            print(name, data['counts'],data['left_clock']['length_mm'],flush=True)
            for mode in VIEWS:
                draw(name,mode,g,data)
    (ASSETS/'corne-routing.json').write_text(json.dumps(output,indent=2,ensure_ascii=False)+'\n')


if __name__ == '__main__':
    if sys.argv[1:2] == ['--extract']:
        geometry(Path(sys.argv[2]))
    else:
        main()
