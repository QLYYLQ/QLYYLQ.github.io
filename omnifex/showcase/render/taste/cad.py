"""Three pairs of CAD teaching pieces, built and graded in millimetres.

From showcase/ run "$PROJECT/.venv/bin/python" -B render/taste/cad.py "$PROJECT"
using build123d 0.13, OCP 8, Pillow and Blender 5.3 on PATH. Use --check to
regrade and compare against the published JSON without rendering. The measurements
come from the exact solids. Blender Cycles receives meshes only after the
grade. For type on non-macOS hosts set OMNIFEX_BOLD_FONT to a bold face.
"""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


def plate(offset):
    import build123d as m
    piece = m.Box(62, 38, 7, align=(m.Align.MIN, m.Align.CENTER, m.Align.MIN))
    piece = m.fillet(piece.edges().filter_by(m.Axis.Z), radius=7)
    piece = m.chamfer(piece.edges().filter_by(m.Axis.Z, reverse=True), length=.45)
    slot = m.Pos(46, 0)*m.SlotOverall(21, 14, rotation=90)
    piece -= m.extrude(slot, amount=8)
    piece -= m.Pos(offset, 0, 3.5)*m.Cylinder(3, 8)
    slot_edges = [e for e in piece.edges()
                  if 35 < e.center().X < 55 and e.center().Z > 6.99 and abs(e.center().Y) < 11]
    return m.chamfer(slot_edges, length=.75)


def frame(opened):
    import build123d as m
    block = m.Box(76, 38, 14, align=(m.Align.CENTER, m.Align.CENTER, m.Align.MIN))
    block = m.fillet(block.edges().filter_by(m.Axis.Z), radius=6)
    block = m.chamfer(block.edges().filter_by(m.Axis.Z, reverse=True), length=.4)
    for x in [-32, 32]:
        for y in [-13, 13]:
            block -= m.Pos(x, y, 7)*m.Cylinder(3, 16)
    if opened:
        for sign in [-1, 1]:
            triangles = [
                [(-27, sign*15.8), (27, sign*15.8), (0, sign*1.6)],
                [(sign*28, 13), (sign*28, -13), (sign*3.6, 0)]
            ]
            for points in triangles:
                cutout = m.Polygon(points, align=None)
                cutout = m.fillet(cutout.vertices(), radius=2)
                block -= m.extrude(cutout, amount=16, dir=(0, 0, 1))
            slot = m.Pos(sign*32.5, 0)*m.SlotOverall(15, 5, rotation=90)
            block -= m.extrude(slot, amount=16)
    return block


def bracket(radius):
    import build123d as m
    part = m.Box(60, 34, 6, align=m.Align.MIN) + m.Box(60, 6, 28, align=m.Align.MIN)
    if radius:
        root = [e for e in part.edges() if abs(e.center().Y-6) < .001 and abs(e.center().Z-6) < .001]
        assert len(root) == 1
        part = m.fillet(root, radius)
    return part


# Each example isolates one check. All six pieces are made solely for this comparison.
def sample_text():
    return [
        {
            "id": "cb19", "code": "CB19", "title": "螺丝孔旁还剩多少材料？",
            "short": "螺孔边距", "context": "只把直径 6 毫米的圆孔往里挪 14 毫米。",
            "why": "螺丝朝板边挤压孔壁时，挡在它前面的材料越薄，就越容易撕开。",
            "detail": "程序在板厚的一半处向外量 12 个方向，取孔心到边缘的最短距离。这个距离除以孔径，所得的比值从 0.67 增到 3，边距一项从 0 分升到 100 分。两种设计都给工具留足了空间，工具能否伸入单独检查。",
            "metric": "孔心到板边",
            "low": {"value": "4 mm", "caption": "扣掉 3 毫米的半径，孔壁到板边只剩 1 毫米。",
                    "alt": "圆孔紧挨左边，孔心离板边 4 毫米。"},
            "high": {"value": "18 mm", "caption": "孔壁到板边有 15 毫米，螺丝孔大小没变。",
                     "alt": "同一块板的圆孔移到内侧，孔心离板边 18 毫米。"}
        },
        {
            "id": "cb20", "code": "CB20", "title": "四个安装孔不动，能少用多少料？",
            "short": "镂空减重", "context": "两块底板的外形尺寸都是 76 × 38 × 14 毫米。",
            "why": "挖去中间的材料，留下两根交叉的筋。如果用同一种金属，镂空这块能减重 54%。",
            "detail": "把底板装进刚好容下它的盒子，材料占盒内体积的比例从 95% 降到 44%。图里只比较用料。还需要在相同载荷下验证刚度，才能决定能否采用镂空方案。",
            "metric": "材料体积",
            "low": {"value": "38.4 cm³", "caption": "四角钻了孔，中间还是实心的。",
                    "alt": "整块金属底板，四个安装孔分布在角上。"},
            "high": {"value": "17.7 cm³", "caption": "中间留出四个三角形空隙，两端各开一道槽。",
                     "alt": "同尺寸底板，四角的安装孔由外框和两根交叉的筋连起来。"}
        },
        {
            "id": "cb21", "code": "CB21", "title": "支架拐弯处为什么要做圆角？",
            "short": "内侧圆角", "context": "看支架的内侧，竖板和底板在这里相接。",
            "why": "支架受弯时，力会集中在尖角附近。把内角做成圆弧，能让这里受力更均匀。",
            "detail": "两只支架都没有螺丝孔，程序只看内角。它按修圆的长度占比打分，整条都修圆时得 75.87 分。实际能承受多大的力还要另算。",
            "metric": "内角半径",
            "low": {"value": "0 mm", "caption": "两块板垂直相接，留下一整条尖角。",
                    "alt": "直角支架内侧两面交成一条棱。"},
            "high": {"value": "8 mm", "caption": "沿着 60 毫米长的内角，整条都修圆了。",
                     "alt": "支架两面之间有一段半径 8 毫米的圆滑过渡。"}
        }
    ]


def render(work):
    import bpy
    from mathutils import Matrix, Vector
    from bpy_extras.object_utils import world_to_camera_view

    opt = json.loads((work/'job.json').read_text())
    scene = bpy.context.scene
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()
    scene.render.engine = 'CYCLES'
    scene.cycles.max_bounces = 5
    scene.cycles.diffuse_bounces = 3
    scene.cycles.samples = opt['samples']
    scene.cycles.use_denoising = True
    scene.cycles.adaptive_threshold = .022
    scene.cycles.use_adaptive_sampling = True
    scene.render.use_persistent_data = True
    scene.render.resolution_x = opt['width']
    scene.render.resolution_y = 3*opt['width']//5
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.world.use_nodes = True
    sky = scene.world.node_tree.nodes.get('Background')
    sky.inputs['Color'].default_value = (.78, .85, 1, 1)
    sky.inputs['Strength'].default_value = .30

    def material(label, rgb, satin=True):
        mat = bpy.data.materials.new(label)
        mat.use_nodes = True
        tree = mat.node_tree
        bsdf = tree.nodes.get('Principled BSDF')
        bsdf.inputs['Base Color'].default_value = (*rgb, 1)
        bsdf.inputs['Roughness'].default_value = .30 if satin else .9
        bsdf.inputs['Metallic'].default_value = .67 if satin else 0.
        if satin:
            bevel = tree.nodes.new('ShaderNodeBevel')
            bevel.inputs['Radius'].default_value = .105
            bevel.samples = 4
            grain = tree.nodes.new('ShaderNodeTexNoise')
            grain.inputs['Scale'].default_value = 6.2
            grain.inputs['Detail'].default_value = 2.0
            coord = tree.nodes.new('ShaderNodeTexCoord')
            tree.links.new(coord.outputs['Object'], grain.inputs['Vector'])
            bump = tree.nodes.new('ShaderNodeBump')
            bump.inputs['Distance'].default_value = .018
            bump.inputs['Strength'].default_value = .23
            tree.links.new(grain.outputs['Fac'], bump.inputs['Height'])
            tree.links.new(bevel.outputs['Normal'], bump.inputs['Normal'])
            tree.links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
        return mat

    steel = material('Anodised alloy', (.213, .273, .316))
    copper = material('Bore highlight', (.86, .109, .026))
    teal = material('Relief highlight', (.019, .315, .206))
    edge = material('Milled trim', (.65, .72, .75))
    bpy.ops.mesh.primitive_plane_add(size=1000)
    floor = bpy.context.object
    floor.data.materials.append(material('Paper', (1.48, 1.38, 1.13), False))
    bpy.ops.object.camera_add()
    cam = bpy.context.object
    cam.data.type = 'ORTHO'
    cam.data.clip_end = 1000
    scene.camera = cam

    def light(xyz, power, width, height, color):
        pos = Vector(xyz)
        bpy.ops.object.light_add(type='AREA', location=pos)
        light = bpy.context.object
        light.data.shape = 'RECTANGLE'
        light.data.size = width
        light.data.size_y = height
        light.data.energy = power
        light.data.color = color
        light.rotation_euler = (Vector((0, 0, 7))-pos).to_track_quat('-Z', 'Y').to_euler()

    light((-70, 38, 112), 184000, 62, 67, (1., .957, .89))
    light((75, -44, 70), 21500, 58, 82, (.78, .9, 1.))
    light((4, 88, 40), 62000, 98, 21, (.84, .93, 1.))
    light((8, -110, 22), 19500, 89, 22, (1., .95, .89))

    for spec in opt['parts']:
        name = spec['name']
        group = name.split('-')[0]
        bpy.ops.wm.stl_import(filepath=str(work/(name+'.stl')), forward_axis='Y', up_axis='Z')
        part = bpy.context.object
        origin = Vector(spec['origin'])
        part.location = -origin
        part.location.z = 0
        part.data.materials.append(steel)
        part.data.materials.append(copper if name.endswith('low') else teal)
        part.data.materials.append(edge)

        # Colour only the specified features, keeping the model unmodified.
        for face in part.data.polygons:
            x, y, z = face.center
            if group == 'cb19' and abs(math.hypot(x-spec['offset'], y)-3) < .01:
                face.material_index = 1
            if group != 'cb21' and .69 < abs(face.normal.z) < .72:
                face.material_index = 2
            if (group == 'cb20' and z > 0.01 and z < 13.99 and abs(face.normal.z) < .01
                    and abs(x) < 28.5 and abs(y) < 16):
                face.material_index = 1
            if (group == 'cb21' and y > 6.001 and y < 13.999 and 6.001 < z < 13.999
                    and face.normal.y > 0 and face.normal.z > 0):
                face.material_index = 1
        center = Vector((0, 0, origin.z))
        tilt, yaw, width, displacement = spec['view']
        rot = Matrix.Rotation(math.radians(yaw), 3, 'Z')@Matrix.Rotation(math.radians(tilt), 3, 'X')
        cam.rotation_euler = rot.to_euler()
        cam.location = center+rot@Vector((0, displacement, 250))
        cam.data.ortho_scale = width
        bpy.context.view_layer.update()

        def project(x, y, z):
            p = world_to_camera_view(scene, cam, Vector((x, y, z))+part.location)
            return [round(p.x*1200, 3), round((1-p.y)*720, 3)]

        projected = [project(*p) for p in ((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1))]
        (work/(name+'-camera.json')).write_text(json.dumps(projected))
        scene.render.filepath = str(work/(name+'.png'))
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(part, do_unlink=True)


def annotate(work, spec):
    from PIL import Image, ImageDraw, ImageFont

    key = spec['name']
    hi = key.endswith('high')
    cam = json.loads((work/(key+'-camera.json')).read_text())
    base = Image.open(work/(key+'.png')).convert('RGBA').resize((1200, 720), Image.Resampling.LANCZOS)
    scale = 3
    layer = Image.new('RGBA', (1200*scale, 720*scale))
    pen = ImageDraw.Draw(layer)
    accent = '#075c42' if hi else '#b0330d'
    paper = '#f2efe8'

    # Recreate the orthographic camera map from its projected origin and axes.
    def p(x, y, z):
        return tuple(cam[0][i] + sum(offset*(coord[i]-cam[0][i]) for offset, coord in zip((x, y, z), cam[1:]))
                     for i in (0, 1))

    def u(point):
        return tuple(round(value*scale) for value in point)

    def line(points, color, width):
        pen.line([u(pair) for pair in points], fill=color, width=round(scale*width), joint='curve')

    def dot(point, r, color):
        x, y = point
        pen.ellipse([u((x-r, y-r)), u((x+r, y+r))], fill=color)

    def text(point, value):
        path = os.environ.get('OMNIFEX_BOLD_FONT', '/System/Library/Fonts/Supplemental/Arial Bold.ttf')
        font = ImageFont.truetype(path, 59*scale)
        pen.text(u(point), value, font=font, anchor='lm', fill=accent, stroke_fill=paper, stroke_width=2*scale)

    if key.startswith('cb19'):
        # Extend the two datums to the same horizontal dimension, projected at the top face.
        d = spec['offset']
        x0, y = p(0, 0, 7)
        x1 = p(d, 0, 7)[0]
        a = 90
        for color, width in [(paper, 8), (accent, 4)]:
            for x in [x0, x1]:
                line([(x, a-33), (x, y)], color, width)
            line([(x0-62, a), (x1+66, a)], color, width)
            line([(x1-18, y), (x1+18, y)], color, width)
            line([(x1, y), (x1, y+18)], color, width)
        for x, s in [(x0, -1), (x1, 1)]:
            pen.polygon([u((x, a)), u((x+32*s, a-10)), u((x+32*s, a+10))], fill=accent)
        dot((x0, y), 9, paper)
        dot((x0, y), 6, accent)
        text((x1+82, a), f'{d} mm')
    if key.startswith('cb21'):
        if hi:
            alpha = [i*math.pi/128 for i in range(65)]
            profile = [p(60, 14-8*math.cos(a), 14-8*math.sin(a)) for a in alpha]
        else:
            profile = [p(60, 6, 14), p(60, 6, 6), p(60, 14, 6)]
            line([p(0, 6, 6), p(60, 6, 6)], '#e35d35', 8)
        line(profile, paper, 19)
        line(profile, accent, 11)
    return Image.alpha_composite(base, layer.resize(base.size, Image.Resampling.LANCZOS)).convert('RGB')


def grade(shape, code, judge):
    assert shape.is_valid and len(shape.solids()) == 1
    row, = (r for r in judge.evaluate_cad_horizontal_rows(shape.wrapped)
            if r['taste_item'] == code)
    detail = row['detail']
    assert detail['scope'] == 'scored' and row['credit'] == detail['credit']
    assert 0 <= row['credit'] <= 1
    if code == 'CB19':
        b, = detail['worst_bores']
        assert b['diameter_mm'] == 6 and b['depth_mm'] == 7 and b['access_frac'] == 1
        fields = b
    elif code == 'CB20':
        assert not detail['coupled_constraint_violated']
        fields = {key: detail[key] for key in (
            'part_vol_mm3', 'part_area_mm2', 'bbox_dims_mm', 'cad_bbox_fill_ratio',
            'cad_rib_slenderness_idx', 'c_fill', 'c_rib')}
    else:
        assert detail['n_bores'] == 0 and detail['active_halves'] == ['relief']
        fields = {key: detail[key] for key in (
            'l_concave_fillet_mm', 'l_sharp_concave_mm', 'cad_concave_relief_frac', 'c_relief')}
    return {'credit': row['credit'], 'breakdown': fields}


def prepare(root, work, check):
    import build123d
    sys.path.insert(0, str(root/'tools/taste'))
    import cad_horizontal as judge

    hashes = {f: hashlib.sha256((root/'tools/taste'/f).read_bytes()).hexdigest()
              for f in ('cad_horizontal.py', 'ramps.py', 'taste_rows.py')}
    pairs = sample_text()
    parts = []
    # Camera spec in local co-ordinates: tilt, azimuth, orthographic width and vertical offset.
    settings = [
        (plate, (4, 18), [31, 0, 3.5], [47, 0, 79, 4.3]),
        (frame, (False, True), [0, 0, 7], [22, -11, 102, .4]),
        (bracket, (0, 8), [30, 17, 14], [72, 130, 98, 0])
    ]
    for pair, (make, values, origin, view) in zip(pairs, settings, strict=True):
        code = pair['code']
        pair.update(source='tools/taste/cad_horizontal.py · evaluate_cad_horizontal_rows',
                    version=judge.VERSION, source_sha256=hashes)
        for side, arg in zip(('low', 'high'), values, strict=True):
            shape = make(arg)
            name = pair['id']+'-'+side
            entry = pair[side]
            entry.update(grade(shape, code, judge), image=f'assets/img/taste/{name}.webp')
            if not check:
                build123d.export_stl(shape, work/(name+'.stl'), tolerance=.005, angular_tolerance=.045)
                parts.append(dict(name=name, offset=arg, origin=origin, view=view))
        assert pair['low']['credit'] < pair['high']['credit']

    bore, relief, corner = pairs
    # x/y here start at the lower-left corner. The solid builder centres y at the midline.
    bore.update(dimensions=[62, 38, 7], holeY=19, holeDiameter=6, cornerRadius=7,
                slot=dict(x=46, y=19, width=14, height=21), series=[])
    for step in range(8, 37):
        distance = step/2
        sample = grade(plate(distance), 'CB19', judge)
        measured = sample['breakdown']
        assert measured['e_min_mm'] == distance and measured['w_min_mm'] == distance-3
        bore['series'].append(dict(distance=distance, credit=sample['credit'], edge=measured['c_ed']))
    assert bore['series'][0]['credit'] == bore['low']['credit'] == .30
    assert bore['series'][-1]['credit'] == bore['high']['credit'] == 1
    credits = [p['credit'] for p in bore['series']]
    assert credits == sorted(credits)
    before, after = (relief[s]['breakdown'] for s in ('low', 'high'))
    assert before['bbox_dims_mm'] == after['bbox_dims_mm'] == [76, 38, 14]
    assert round(100*(1-after['part_vol_mm3']/before['part_vol_mm3'])) == 54
    for side in ('low', 'high'):
        assert relief[side]['value'] == '%.1f cm³' % (relief[side]['breakdown']['part_vol_mm3']/1000)
    assert corner['low']['breakdown']['l_sharp_concave_mm'] == 60
    assert corner['high']['breakdown']['l_concave_fillet_mm'] == 60
    assert corner['high']['credit'] == .7587
    return pairs, parts


def main():
    from PIL import Image

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project', type=Path)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    site = Path(__file__).resolve().parents[2]
    out = site/'assets/img/taste'
    data = site/'assets/taste-cad.json'
    with TemporaryDirectory(prefix='omnifex-cad-taste-') as folder:
        work = Path(folder)
        pairs, parts = prepare(args.project.resolve(), work, args.check)
        if args.check:
            assert json.loads(data.read_text(encoding='utf-8')) == pairs
        else:
            job = dict(width=1600, samples=40, parts=parts)
            (work/'job.json').write_text(json.dumps(job))
            subprocess.run([os.getenv('BLENDER', 'blender'), '-b', '--factory-startup', '-t', '6',
                            '--python-exit-code', '1', '-P', str(Path(__file__).resolve()), '--', str(work)],
                           check=True)
            out.mkdir(exist_ok=True, parents=True)
            for spec in parts:
                image = annotate(work, spec)
                image.save(out/(spec['name']+'.webp'), quality=95, method=6)
            data.write_text(json.dumps(pairs, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
        for pair in pairs:
            print(pair['code'], pair['low']['credit'], pair['high']['credit'])
            for side in ('low', 'high'):
                with Image.open(site/pair[side]['image']) as image:
                    assert image.size == (1200, 720)
                    image.load()


if __name__ == '__main__':
    if '--' in sys.argv and '-P' in sys.argv:
        render(Path(sys.argv[-1]))
    else:
        main()
