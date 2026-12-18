"""Index reviewed case artwork and check local references and content digests.

Run with --write only after checking the rendering paths and inputs. Hashes verify
the reviewed output did not change. They cannot prove how a new file was made.
"""
import argparse
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
ART = 'assets/img/cases/'
MANIFEST = ROOT/'assets/case-images.json'
# Page id, source, renderers, evidence, output families. Includes views that JS
# loads only after interaction and assets used just on the showcase homepage.
GROUPS = [
 ('dexterous','交卷和参考解的 STEP、绳路、姿势表与原始受力计算',
  'hb_explorer.py hb_cut.py hb_grip.py hb_grip_data.py hb_break_probe.py hb_break_render.py hb_stress_solve.py hb_stress.py hb_astra_probe.py hb_astra.py assets/hb-stress.js hb_live_mesh.py hb_live_poses.py hb_astra_live.py assets/hb-controls.js assets/hb-astra-live.js assets/hb-live.js assets/hb-scene.js assets/hb-cords.js',
  'hb-grip hb-break hb-stress hb-astra hb-live-poses hb-astra-live', 'hb-*.webp hb-view-cut.svg hb-stress*.png hb-stress.glb hb-live.glb hb-astra-live.glb'),
 ('mid','OpenSCAD 外壳、KiCad 主板和窗口左移实验。屏幕为自绘的 250 × 122 像素测试图。',
  'epaper_product.py mid_board.py mid_window.py','epaper-render mid-window','epaper-*.webp mid-board-*.webp'),
 ('pifinder','原始 STEP、排线路径和壁厚采样点','pifinder_models.py pifinder_details.py c3_pifinder_split.py','','pifinder-*.webp thumb-pifinder-01.png'),
 ('pwrman','固件仿真的采样次数、首报电流和恢复时刻。正文为交互式数据图。','c4_pwrman.py case-pwrman.html assets/case-pwrman.js','','thumb-pwrman-01.png'),
 ('glider','两份 KiCad 交卷的焊盘、过孔、走线和未连端点','glider_extract.py glider.cjs assets/glider-board.js','','glider-*.png'),
 ('gripper','两套 STEP 装配和支架截面。浏览器按四连杆尺寸计算中间姿势。碰撞检查只覆盖原来的 11 个位置。','gripper.py gripper_section.py gripper_live.py assets/gripper-live.js assets/case-gripper.js','','gripper-*.webp gripper-section.svg assets/gripper-live.bin'),
 ('enclosure','两份 STEP 的装配、护罩和分解图','enclosure.py','','enclosure-*.png'),
 ('rangefinder','两份 STEP 的正反面和电容槽特写','rangefinder.py','','rangefinder-*.png'),
 ('doser','两套原始 CAD 的装配与分解图','doser.py','','doser-*.webp doser-thumb.png'),
 ('pedal','自绘踏板示意图。开关按 C5 仿真时刻回放。六个旋钮控制合成试听，判分输入固定。','assets/img/cases/pedal-thumb.svg assets/case-pedal.js watch_pedal_check.py','','pedal-thumb.svg'),
 ('watch','自绘手表与电池示意图。表盘按 C4 的处理器工作占比折算累计工作时间。电流为一分钟的估算均值。','assets/img/cases/watch-thumb.svg case-watch.html assets/case-watch.js watch_pedal_check.py','','watch-thumb.svg'),
 ('racer','STEP 装配、光心剖面和 K07 光线投影','racer.py','','racer-*.webp racer-*-ray.svg racer-thumb.png'),
 ('index.html','Quiver PT3 题包原板、参考解、Neon 交付的三个 STEP','chassis_quiver.py','chassis-quiver','chassis-*.webp'),
 ('novelty.html','Corne 三版 KiCad 原板和重新计算的左右半板 DRC','corne.py','corne-routing','corne-*.webp'),
]


class Images(HTMLParser):
    def __init__(self, page):
        super().__init__()
        self.files = set()
        self.feed((ROOT/page).read_text())

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ('img', 'source'):
            for k in ('src', 'srcset'):
                for item in a.get(k,'').split(','):
                    if not item.strip():
                        continue
                    u = urlsplit(item.strip().split()[0])
                    assert not u.scheme and not u.netloc and u.path.startswith((ART,'assets/img/taste/')), item
                    self.files.add(u.path)
        if tag == 'image':
            raise ValueError('Check embedded images in inline SVG')


def build():
    content = json.loads((ROOT/'assets/content.json').read_text())
    cases = {item['id']:item for item in content['cases']['list']}
    assert set(cases) == {row[0] for row in GROUPS if not row[0].endswith('.html')}
    assert {c['href'] for c in cases.values()} == {p.name for p in ROOT.glob('case-*.html')}
    reviewed = set()
    groups = []
    for key, note, sources, data, families in GROUPS:
        page = cases[key]['href'] if key in cases else key
        scripts = [f if '/' in f or f.endswith('.html') else 'render/'+f for f in sources.split()]
        evidence = ['assets/'+f+'.json' for f in data.split()]
        if key in cases:
            evidence.insert(0,cases[key]['evidence'])
            if 'archive' in cases[key]:
                evidence.append(cases[key]['archive'])
        for f in scripts+evidence:
            assert (ROOT/f).is_file(), f
        files = {}
        for pattern in families.split():
            entries = sorted((ROOT if pattern.startswith('assets/') else ROOT/ART).glob(pattern))
            assert entries, pattern
            for f in entries:
                path = f.relative_to(ROOT).as_posix()
                assert path not in reviewed, path
                if f.suffix == '.svg':
                    for node in ElementTree.parse(f).iter():
                        assert node.tag.split('}')[-1] != 'image', path
                        for attr,value in node.items():
                            if attr.endswith('href'):
                                assert value.startswith('#'), path
                files[path] = hashlib.sha256(f.read_bytes()).hexdigest()
                reviewed.add(path)
        if key in cases:
            assert cases[key]['thumb'] in files
            assert Images(page).files.issubset(files), page
        groups.append(dict(page=page, source=note, render=scripts, evidence=evidence, sha256=files))
    # The teaching pairs on the homepage and the Taste page have their own
    # manifests. Keep the two case-study exports in both provenance records.
    examples = json.loads((ROOT/'assets/taste-images.json').read_text())['sha256']
    assert Images('taste.html').files == set(examples)
    for path, digest in examples.items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest() == digest, path
    for page in ('index.html','novelty.html','rollouts.html','taste.html'):
        extra = Images(page).files - reviewed - set(examples)
        assert not extra, (page, extra)
    assert content['hero']['image']['file'] in reviewed
    print(len(cases),'cases,',len(reviewed),'unique files including dynamic images and 3D')
    return dict(files=len(reviewed), pages=groups)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    data = build()
    if parser.parse_args().write:
        MANIFEST.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    elif data != json.loads(MANIFEST.read_text()):
        raise SystemExit('Check changed artwork, then update assets/case-images.json')
