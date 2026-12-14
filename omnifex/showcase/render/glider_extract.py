"""Export a display-only crop of both original Glider submissions with KiCad 10.

Called by glider.cjs. The input directory contains astra/ and opus/, each with
board/pcb.kicad_pcb and drc.json from `kicad-cli pcb drc --all-track-errors
--format json --refill-zones --severity-error`. The original boards stay local.
"""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

import pcbnew as pcb

LAYERS = {pcb.F_Cu: 0, pcb.B_Cu: 1, pcb.In1_Cu: 2, pcb.In2_Cu: 3}
REFS = {'U1', 'U15', 'D9', 'D10', 'J4', 'RN7', 'RN10', 'RN12', 'R46'}


def mm(value):
    return round(value / 1e6, 3)


def xy(point):
    return mm(point.x), mm(point.y)


def visible(p, q):
    # Crop in board coordinates, leaving a margin around the interactive views.
    return (min(p[0], q[0]) < 152 and max(p[0], q[0]) > 73
            and min(p[1], q[1]) < 114 and max(p[1], q[1]) > 49)


def label(net):
    if net.startswith('DPI_'):
        return net[4:]
    if 'TMDS_' in net:
        return net.split('TMDS_')[-1]
    return ''


def export(directory, evidence):
    native = directory / 'board/pcb.kicad_pcb'
    if sha256(native.read_bytes()).hexdigest() != evidence['board_sha256']:
        raise ValueError(f'Board hash mismatch for {directory.name}')
    board = pcb.LoadBoard(str(native.resolve()))
    gaps = {}
    for gap in json.loads((directory / 'drc.json').read_text())['unconnected_items']:
        a, b = gap['items']
        net = re.search(r'\[([^]]+)\]', a['description']).group(1)
        gaps[label(net) or net] = [p['pos'][axis] for p in (a, b) for axis in ('x', 'y')]

    traces, vias, pads, refs = [], [], [], {}
    stats = defaultdict(lambda: [0, 0, 0])
    for track in board.GetTracks():
        name = label(track.GetNetname())
        is_via = isinstance(track, pcb.PCB_VIA)
        if name:
            # Accumulate the whole net at native precision before cropping.
            stats[name][1 if is_via else 2] += 1
            if not is_via:
                stats[name][0] += track.GetLength()
        p, q = xy(track.GetStart()), xy(track.GetEnd())
        if not visible(p, q):
            continue
        if is_via:
            vias.append([*p, mm(track.GetWidth(pcb.F_Cu)), mm(track.GetDrillValue()), name])
        else:
            traces.append([*p, *q, mm(track.GetWidth()), LAYERS[track.GetLayer()], name])
    for counts in stats.values():
        counts[0] = mm(counts[0])

    for footprint in board.GetFootprints():
        ref = footprint.GetReference()
        if ref in REFS:
            refs[ref] = xy(footprint.GetPosition())
        for pad in footprint.Pads():
            p = xy(pad.GetPosition())
            if not visible(p, p):
                continue
            w, h = xy(pad.GetSize())
            if round(pad.GetOrientationDegrees(), 2) % 180 == 90:
                w, h = h, w
            pads.append([*p, w, h, LAYERS[footprint.GetLayer()],
                         int(pad.GetShape() == pcb.PAD_SHAPE_CIRCLE), label(pad.GetNetname())])
    if stats != evidence['length_vias_segments']:
        raise ValueError(f'Net totals differ for {directory.name}')
    return dict(tr=traces, via=vias, pads=pads, refs=refs, gaps=gaps, stats=stats)


if __name__ == '__main__':
    source, reference = map(Path, sys.argv[1:])
    models = json.loads(reference.read_text())['models']
    data = {model: export(source / model, models[model]) for model in ('astra', 'opus')}
    print(json.dumps(data, separators=(',', ':')))
