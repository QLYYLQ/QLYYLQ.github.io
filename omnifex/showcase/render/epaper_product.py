r"""Render original Weathergotchi case solids, with an invented one-bit test image.

Run with Python + Pillow. OpenSCAD and Blender 5 must be on PATH.
  python epaper_product.py --v1 V1/CAD --reference reference/CAD \
      --neon neon/work/CAD --sonnet sonnet/work/CAD \
      --shifted test/CAD --recheck recheck.json

All distances use mm. M09 positions the glass. The display below represents
the GDEY0213B74 outline and active area only. No photos, fonts, or recordings.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

FILE = Path(__file__).resolve()
ASSETS = FILE.parents[1] / 'assets'
OUT = ASSETS / 'img/cases'
MODES = ('front', 'detail', 'shells')
MODELS = ('neon', 'sonnet', 'shifted', 'reference', 'v1')
GLASS = (59.2, 29.2, 1.0)
AA = (2.70, 2.75, 48.55, 23.7046)


def test_pattern(path):
    """Draw an original 250×122 monochrome instrument pattern, no font needed."""
    from PIL import Image, ImageDraw
    im = Image.new('1', (250, 122), 1)
    pen = ImageDraw.Draw(im)

    def digit(char, x, y, w=36, h=68, thick=7):
        # Flat-tipped seven segments drawn on the actual pixel grid.
        codes = {'2': 'abdeg', '3': 'abcdg', '6': 'acdefg',
                 '5': 'acdfg', '4': 'bcfg'}
        t = thick
        mid = y + h//2
        for seg in codes[char]:
            if seg in 'adg':
                a = {'a': y, 'g': mid - t//2, 'd': y+h-t}[seg]
                pen.polygon([(x+1, a), (x+w-2, a), (x+w-t//2-1, a+t-1),
                             (x+t//2, a+t-1)], fill=0)
            else:
                a = x if seg in 'ef' else x+w-t
                b, c = ((y+1, mid-2) if seg in 'bf' else (mid+2, y+h-2))
                pen.rectangle((a, b, a+t-1, c), fill=0)

    digit('2', 1, 9)
    digit('3', 46, 9)
    pen.rectangle((89, 69, 96, 76), fill=0)
    digit('6', 103, 9)
    pen.ellipse((144, 9, 155, 20), fill=0)
    pen.ellipse((147, 12, 152, 17), fill=1)
    # Small sun emerging from a cloud, above a droplet and humidity gauge.
    x, y = 216, 22
    for n in range(10):
        a = n*math.pi/5
        pen.line([(round(x+r*math.cos(a)), round(y+r*math.sin(a)))
                  for r in (15, 20)], width=3, fill=0)
    pen.ellipse((x-11, y-11, x+11, y+11), fill=0)
    pen.ellipse((x-7, y-7, x+7, y+7), fill=1)
    for pad, color in ((0, 0), (3, 1)):
        for cx, cy, r in ((187, 33, 9), (200, 28, 14), (213, 34, 8)):
            r -= pad
            pen.ellipse((cx-r, cy-r, cx+r, cy+r), fill=color)
        pen.rectangle((186+pad, 32, 214-pad, 42-pad), fill=color)
    pen.polygon([(175, 54), (168, 65), (182, 65)], fill=0)
    pen.ellipse((168, 59, 182, 73), fill=0)
    pen.ellipse((171, 65, 174, 69), fill=1)
    digit('5', 189, 52, 14, 24, 3)
    digit('4', 206, 52, 14, 24, 3)
    pen.line([(225, 74), (239, 53)], width=2, fill=0)
    for x, y in ((228, 57), (237, 70)):
        pen.ellipse((x-3,y-3,x+3,y+3), outline=0, width=2)
    pen.line((162, 6, 162, 78), fill=0)
    # Trend strip; values are illustrative, not sensor data.
    for x in range(2, 248, 14):
        for y in range(88, 119, 5):
            pen.point((x,y), fill=0)
    points = [(0,111), (13,109), (21,103), (33,103), (42,106),
              (57,105), (68,98), (78,100), (100,89), (111,93), (122,91),
              (138,103), (147,100), (168,106), (186,97), (196,99),
              (214,89), (226,91), (237,87), (245,87)]
    pen.line(points, width=2, fill=0)
    pen.ellipse((241,83,249,91), fill=0)
    pen.line((0,118,249,118), fill=0)
    im.convert('RGB').save(path)


def prepare(src, kind, reports, work):
    dst = work / kind
    dst.mkdir(exist_ok=True)
    hashes = {}
    for path in src.glob('*.scad'):
        sha = hashlib.sha256(path.read_bytes()).hexdigest()
        if kind != 'v1':
            assert reports[kind]['inputs_sha256'][path.name] == sha, path
        hashes[path.name] = sha
        shutil.copyfile(path, dst / path.name)
    for side in ('front', 'back'):
        unit = 'case_' + side + '.scad'
        wrap = dst / ('build_' + side + '.scad')
        wrap.write_text(f'include <constants.scad>\nuse <{unit}>\n'
                        'echo(split=frontPlateTotalH);\n'
                        f'case{side.title()}();\n')
        stl = dst / (side + '.stl')
        proc = subprocess.run(['openscad', '--backend=Manifold', '--export-format',
                               'binstl', '-o', str(stl), str(wrap)],
                              text=True, capture_output=True)
        if proc.returncode:
            raise RuntimeError(proc.stderr)
        split = float(proc.stderr.split('ECHO: split = ')[1].splitlines()[0])
    src = {'sha256': hashes, 'split_z': split}
    if kind != 'v1':
        m09 = reports[kind]['checks']['M09']['detail']
        gx, gy = m09['glass_origin_xy']
        src['glass_xyz'] = [gx, gy, round(m09['bezel_h_mm'] + 0.02, 5)]
        src['active_xywh'] = [round(gx + AA[0], 5), round(gy + AA[1], 5), *AA[2:]]
        src['checked_window_xy'] = m09['window_xy']
    return src


def main():
    from PIL import Image
    parser = argparse.ArgumentParser(description=__doc__)
    for m in MODELS:
        parser.add_argument('--'+m, type=Path)
    parser.add_argument('--recheck', type=Path, help='Report for the corrected copy of the Sonnet enclosure')
    parser.add_argument('--views', nargs='+', choices=MODES, default=MODES)
    parser.add_argument('--width', type=int, default=1600)
    parser.add_argument('--samples', type=int, default=28)
    parser.add_argument('--device', default='CPU', choices=['CPU','METAL','CUDA','OPTIX'])
    parser.add_argument('--out', type=Path, default=OUT)
    parser.add_argument('--work', type=Path)
    args = parser.parse_args()
    reports = json.loads((ASSETS/'case-mid.json').read_text())['submissions']
    if not any(getattr(args,m) for m in MODELS):
        parser.error("Supply at least one CAD directory")
    if args.shifted and not (args.sonnet and args.recheck):
        parser.error("--shifted also needs --sonnet and --recheck")
    if args.shifted:
        original=(args.sonnet/'case_front.scad').read_text()
        shifted=(args.shifted/'case_front.scad').read_text()
        assert original.replace('winX0 = notchX - viewFpcMargin - viewL;',
                                'winX0 = glassX0 + 2.30;') == shifted
        r=json.loads(args.recheck.read_text())
        detail=next(c['detail'] for c in r['checks'] if c['id'].startswith('M09_'))
        assert detail['glass_origin_xy']==reports['sonnet']['checks']['M09']['detail']['glass_origin_xy']
        reports['shifted']={'inputs_sha256':{Path(k).name:v for k,v in r['inputs_sha256'].items()},
                            'checks':{'M09':{'detail':detail}}}
    with tempfile.TemporaryDirectory(prefix='omnifex-display-') as tmp:
        work = args.work or Path(tmp)
        work = work.resolve()
        work.mkdir(exist_ok=True, parents=True)
        test_pattern(work/'display.png')
        items = {k: prepare(getattr(args,k), k, reports, work)
                 for k in MODELS if getattr(args,k)}
        data = {'models': items, 'samples': args.samples, 'device': args.device,
                'views': args.views, 'width': args.width}
        (work/'render.json').write_text(json.dumps(data))
        subprocess.run(['blender','--background','--factory-startup',
                        '--python-exit-code','1','--python', str(FILE),
                        '--',str(work)],check=True)
        args.out.mkdir(parents=True,exist_ok=True)
        for name in items:
            for view in args.views:
                if (name=='v1' and view!='shells') or (name=='shifted' and view=='shells'):
                    continue
                with Image.open(work/f'{name}-{view}.png') as im:
                    im.save(args.out/f'epaper-{name}-{view}.webp',quality=94,method=6)
        if args.out == OUT and tuple(items) == MODELS and tuple(args.views) == MODES:
            (ASSETS/'epaper-render.json').write_text(json.dumps({
                'source': 'OpenSCAD / caseFront() and caseBack() in millimetres',
                'position': 'M09 glass origin, active offset and display stack',
                'pattern': 'Original 250x122 one-bit illustration. No sensor data.',
                'models': items,
                'views': json.loads((work/'views.json').read_text())},
                indent=2)+'\n')


def render(work):
    import bpy
    from mathutils import Vector, Matrix
    config = json.loads((work/'render.json').read_text())
    scene = bpy.context.scene
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()
    scene.render.engine='CYCLES'
    device = config['device']
    if device!='CPU':
        p = bpy.context.preferences.addons['cycles'].preferences
        p.compute_device_type=device
        p.refresh_devices()
        for gpu in p.devices:
            gpu.use = gpu.type==device
        scene.cycles.device='GPU'
    scene.cycles.samples = config['samples']
    scene.cycles.max_bounces=5
    scene.cycles.diffuse_bounces=3
    scene.cycles.use_denoising=True
    scene.cycles.use_adaptive_sampling=True
    scene.cycles.adaptive_threshold=.03
    scene.render.resolution_x = config['width']
    scene.render.resolution_y = config['width']*5//8
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.render.use_persistent_data=True
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    world = scene.world
    world.use_nodes=True
    bg = world.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value=(.84,.90,1.,1.)
    bg.inputs['Strength'].default_value=.28

    def plastic(label, base, bevel=.11, rough=.42, relief=.012):
        mat = bpy.data.materials.new(label)
        mat.use_nodes=True
        tree=mat.node_tree
        bsdf=tree.nodes.get('Principled BSDF')
        bsdf.inputs['Base Color'].default_value=(*base,1.)
        bsdf.inputs['Roughness'].default_value=rough
        if bevel:
            rim=tree.nodes.new('ShaderNodeBevel')
            rim.inputs['Radius'].default_value=bevel
            rim.samples=5
            normal=rim.outputs[0]
            if relief:
                coord=tree.nodes.new('ShaderNodeTexCoord')
                noise=tree.nodes.new('ShaderNodeTexNoise')
                noise.inputs['Scale'].default_value=13.
                noise.inputs['Detail'].default_value=2.
                tree.links.new(coord.outputs['Object'],noise.inputs['Vector'])
                bump=tree.nodes.new('ShaderNodeBump')
                bump.inputs['Strength'].default_value=.25
                bump.inputs['Distance'].default_value=relief
                tree.links.new(noise.outputs[0],bump.inputs['Height'])
                tree.links.new(normal,bump.inputs['Normal'])
                normal=bump.outputs[0]
            tree.links.new(normal,bsdf.inputs['Normal'])
        return mat

    face = plastic('Slate polymer',(.1,.19,.225),.13,.43,.016)
    body = plastic('Graphite polymer',(.082,.117,.136),.14,.40,.018)
    border = plastic('Charcoal display border',(.055,.068,.07),0)
    paper = plastic('Test display',(.7,.7,.7),0,.66)
    tree=paper.node_tree
    texture=tree.nodes.new('ShaderNodeTexImage')
    texture.image=bpy.data.images.load(str(work/'display.png'))
    texture.interpolation='Closest'
    ink=tree.nodes.new('ShaderNodeMixRGB')
    ink.inputs[1].default_value=(.003,.006,.008,1.)
    ink.inputs[2].default_value=(.69,.73,.69,1.)
    tree.links.new(texture.outputs['Color'],ink.inputs[0])
    tree.links.new(ink.outputs[0],tree.nodes['Principled BSDF'].inputs['Base Color'])
    floor=plastic('Studio background',(.79,.80,.81),0,.85)
    bpy.ops.mesh.primitive_plane_add(size=1500)
    ground=bpy.context.object
    ground.data.materials.append(floor)
    bpy.ops.object.camera_add()
    cam=bpy.context.object
    cam.data.type='ORTHO'
    cam.data.clip_end=1000
    scene.camera=cam
    origin=Vector((0,0,10))
    def light(co, watt, span, color):
        bpy.ops.object.light_add(type='AREA',location=co)
        ob=bpy.context.object
        ob.data.shape='DISK'
        ob.data.size=span
        ob.data.energy=watt
        ob.data.color=color
        ob.rotation_euler=(origin-ob.location).to_track_quat('-Z','Y').to_euler()
    light((-67,52,97),155000,56,(1.,.92,.8))
    light((62,-58,92),47000,94,(.82,.91,1.))
    light((38,115,42),76000,76,(.80,.91,1.))
    light((-12,-100,28),17500,102,(1.,.95,.91))

    def mesh(name,side,mat):
        bpy.ops.wm.stl_import(filepath=str(work/name/(side+'.stl')),
                              forward_axis='Y',up_axis='Z',use_mesh_validate=True)
        ob=bpy.context.object
        ob.data.materials.append(mat)
        ob.data.transform(Matrix.Rotation(math.pi,4,'X'))
        return ob

    def limits(ob):
        vs=[Vector(pt) for pt in ob.bound_box]
        return tuple(Vector(f(p[i] for p in vs) for i in range(3)) for f in (min,max))

    def monitor(meta,delta):
        x,y,z=meta['glass_xyz']
        ax,ay,w,h=meta['active_xywh']
        bpy.ops.mesh.primitive_cube_add(size=1)
        glass=bpy.context.object
        glass.dimensions=Vector(GLASS)
        glass.location=delta+Vector((x+GLASS[0]/2,-y-GLASS[1]/2,-z-GLASS[2]/2))
        glass.data.materials.append(border)
        bpy.ops.mesh.primitive_plane_add(size=1)
        screen=bpy.context.object
        screen.dimensions=(w,h,0)
        screen.location=delta+Vector((ax+w/2,-ay-h/2,-z+.003))
        screen.data.materials.append(paper)
        return glass,screen

    shots={}
    def shot(name,view,at,scale,tilt=0,turn=0):
        rot=Matrix.Rotation(math.radians(turn),3,'Z')@Matrix.Rotation(math.radians(tilt),3,'X')
        cam.rotation_euler=rot.to_euler()
        cam.location=Vector(at)+rot@Vector((0,0,250))
        cam.data.ortho_scale=scale
        bpy.context.view_layer.update()
        label=name+'-'+view
        shots[label]={'ortho_width_mm':scale,'tilt_deg':tilt,'turn_deg':turn}
        if view in ('front','detail'):
            from bpy_extras.object_utils import world_to_camera_view
            def projected(u,v):
                pt=offset+Vector((u,-v,-meta['glass_xyz'][2]))
                q=world_to_camera_view(scene,cam,pt)
                return [round(q.x,6),round(1-q.y,6)]
            ax,ay,w,h=meta['active_xywh']
            shots[label]['active_bounds_normalized_tl_br']=[projected(ax,ay),projected(ax+w,ay+h)]
            shots[label]['checked_window_left_normalized_x']=projected(meta['checked_window_xy'][0],ay)[0]
        scene.render.filepath=str(work/(label+'.png'))
        bpy.ops.render.render(write_still=True)

    for name, meta in config['models'].items():
        front=mesh(name,'front',face)
        back=mesh(name,'back',body)
        bpy.context.view_layer.update()
        flo,fhi=limits(front)
        blo,bhi=limits(back)
        mid=(flo+fhi)*.5
        height=meta['split_z']-blo.z
        offset=Vector((-mid.x,-mid.y,height))
        front.location=offset
        back.location=offset-Vector((0,0,meta['split_z']))
        models=[front,back]
        if name!='v1':
            glass,screen=monitor(meta,offset)
            models.extend([glass,screen])
            if 'front' in config['views']:
                shot(name,'front',(0,0,height/2),94,19)
            if 'detail' in config['views']:
                ax,ay,w,h=meta['active_xywh']
                shot(name,'detail',offset+Vector((ax+8.5,-ay-8.7,-1.)),30.8)
            glass.hide_render=screen.hide_render=True
        if 'shells' in config['views'] and name!='shifted':
            front.location=Vector((-mid.x-29,-mid.y-22,-flo.z))
            back.location=Vector((-mid.x+29,-mid.y+22,-blo.z))
            shot(name,'shells',(0,0,height*.31),184,32,15)
        for ob in models:
            bpy.data.objects.remove(ob,do_unlink=True)
    (work/'views.json').write_text(json.dumps(shots))


if __name__=='__main__':
    if '--' in sys.argv:
        render(Path(sys.argv[sys.argv.index('--')+1]))
    else:
        main()
