"""Cut the actual guide pin and palm at z=-11 mm. See hb_explorer.py for source paths."""
import build123d as bd
import numpy as np
from hb_explorer import OPUS, OUT


def paths(part):
    shape = bd.import_step(str(OPUS/'hand'/f'{part}.step'))
    slices = bd.section(shape, bd.Plane.XY.offset(-11))
    for face in slices.faces():
        x, y, _ = face.bounding_box().min
        x1, y1, _ = face.bounding_box().max
        if x1 < 21 or x > 33 or y1 < -100 or y > -92:
            continue
        if part == 'pin_guide':
            assert np.allclose([x,y,x1,y1], [24.8,-96.8,29.3,-95.3])
        cmds = []
        for wire in face.wires():
            points = []
            for e in wire.order_edges():
                n = 2 if e.geom_type == bd.GeomType.LINE else 30
                edge = [e.position_at(t) for t in np.linspace(0,1,n)]
                if points and (points[-1]-edge[0]).length > (points[-1]-edge[-1]).length:
                    edge.reverse()
                points.extend(edge)
            cmds.append('M'+' '.join(f'{450+82*(p.X-27.05):.2f},{285-82*(p.Y+96.05):.2f}' for p in points)+'Z')
        yield '<path d="' + ' '.join(cmds) + '"/>'


if __name__ == '__main__':
    walls = ''.join(paths('palm'))
    pin = ''.join(paths('pin_guide'))
    (OUT/'hb-view-cut.svg').write_text(f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 560" role="img" aria-label="手掌剖面。黄色导向销长 4.50 毫米，左端离掌壁 0.30 毫米，右端只有 0.05 毫米。">
<defs>
  <pattern id="hatch" width="14" height="14" patternUnits="userSpaceOnUse">
    <path fill="#dde3e3" d="M0 0H14V14H0Z"/><path d="M0 0L14 14" stroke="#c4cecf" stroke-width="2"/>
  </pattern>
</defs>
<rect width="900" height="560" fill="#f9f8f4"/>
<g fill-rule="evenodd" stroke="#53676a" stroke-width="3" stroke-linejoin="round">
  <g fill="url(#hatch)">{walls}</g>
  <g fill="#f4aa37" stroke="#985211">{pin}</g>
</g>
<g fill="none" stroke="#b7410e" stroke-width="3.5">
  <path d="M253 230V155H98M637 244V155H802"/>
  <circle cx="253" cy="230" r="5" fill="#b7410e"/><circle cx="637" cy="244" r="5" fill="#b7410e"/>
</g>
<g fill="#98390e" font-family="monospace" font-size="35" font-weight="bold" text-anchor="middle">
  <rect x="65" y="83" width="214" height="60" fill="#f9f8f4"/>
  <rect x="621" y="83" width="214" height="60" fill="#f9f8f4"/>
  <text x="172" y="125">0.30 mm</text><text x="728" y="125">0.05 mm</text>
  <text x="450" y="297" fill="#392611">4.50 mm</text>
</g>
<g fill="#374948" font-family="sans-serif" font-size="28">
  <text x="55" y="428">掌壁</text>
  <path d="M740 430H822M740 421V439M822 421V439" stroke="#374948" stroke-width="3"/>
  <text x="781" y="408" text-anchor="middle">1 mm</text>
</g></svg>""")
