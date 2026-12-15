#!/usr/bin/env python3
"""Write the files for JLCPCB orders (PCB + assembly) to fertigung/, for the
main board and both daughterboards.

    python3 hardware/robobuddy-s3/tools/export_jlc.py

Per board <name>:
- <name>_gerber.zip   Gerber + drill files, upload as "Gerber file"
- <name>_bom.csv      Comment, Designator, Footprint, LCSC
- <name>_cpl.csv      Designator, Mid X, Mid Y, Layer, Rotation

Only parts with an LCSC number end up in BOM and CPL (test points and holes
have none). Copied from the powerboard; the rotation table below was checked
there. New parts (and every bottom-side part) still need a look in JLC's
placement viewer.

JLC's part models are not always oriented like KiCad's footprints. The
rotation in the CPL is corrected per LCSC part (JLC_ROTATION), checked in
JLC's placement viewer on 8 Oct 2026: pin 1 of every part on the footprint's
pin-1 mark. The correction depends on the part, not only on the footprint
(both FS8205A and DW01A are SOT-23-6, but need 180 and 270 degrees). Check
new parts in the viewer and add them here.
"""
import csv
import os
import subprocess
import sys
import tempfile
import zipfile

import pcbnew

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_pcb import PCB, PROJ  # noqa: E402  (also patches KiCad's iterators for Python 3.14)

BOARDS = [('robobuddy-s3', PCB),
          ('robobuddy-s3-tof', os.path.join(PROJ, 'tof', 'robobuddy-s3-tof.kicad_pcb')),
          ('robobuddy-s3-linie', os.path.join(PROJ, 'linie', 'robobuddy-s3-linie.kicad_pcb'))]

OUT = os.path.join(PROJ, 'fertigung')

# Degrees added to KiCad's orientation (counter-clockwise, like the CPL);
# 270 = 90 degrees clockwise.
JLC_ROTATION = {
    'C15127': 180,    # AO3401A, SOT-23
    'C908265': 180,   # FS8205A, SOT-23-6
    'C919459': 180,   # TPS61023, SOT-563
    'C2927799': 270,  # DW01A, SOT-23-6
    'C2869734': 270,  # LM66100, SC-70-6
    'C16581': 270,    # TP4056, ESOP-8
    'C49851': 270,    # INA226, VSSOP-10
    'C91199': 180,    # VL53L0X, ST_VL53L1x footprint (JLC viewer 14 Dec 2026: model pin 1 opposite)
    # JLC viewer 15 Dec 2026 (S3 Rev 0.3):
    'C20917': 180,    # AO3400A, SOT-23 (like AO3401A)
    'C52895': 180,    # BSS138, SOT-23
    'C8545': 180,     # 2N7002, SOT-23
    'C22399950': 270, # TLV75733P, DYD (model pins top/bottom)
    'C2688664': 90,   # MP34DT05TR-A, HCLGA 3x4 (model long side along x)
    'C2937625': 90,   # 1x3 2.54 header, vertical (model row along x)
    'C22438073': 90,  # 1x7 1.27 socket, vertical (model row along x)
    'C22438148': 270, # 1x7 2.54 socket, right angle (model body towards -y at 0)
    'C7519': 270,     # USBLC6-2SC6, SOT-23-6 (like DW01A)
    'C2649389': 270,  # PCA9536DGKR, VSSOP-8 (model pins left/right at 0)
    'C3178291': 180,  # VL53L4CD, ST_VL53L1x footprint (like VL53L0X; U8 on the bottom checked)
    'C81632': 90,     # ITR8307/S17/TR8 (model leads along x; line board, bottom, checked)
    'C7464751': 180,  # NTD3528 IR LED: model anode (+, big pad) opposite our pad 2
    'C22438193': 90,  # 1x7 1.27 header, right angle (ToF J1, bottom: pins off the edge)
}

# KiCad puts the origin of pin headers and sockets on pin 1, JLC centres its
# model on the CPL point. For these footprints the CPL gets the centre of the
# numbered pads instead.
CENTRE_ON_PADS = ('PinHeader_', 'PinSocket_')
LAYERS = 'F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts'


def field(fp, name):
    return str(fp.GetFieldText(name)) if fp.HasField(name) else ''


def gerbers(name, pcb, copper):
    with tempfile.TemporaryDirectory() as d:
        layers = LAYERS + (',In1.Cu,In2.Cu' if copper == 4 else '')
        subprocess.run(['kicad-cli', 'pcb', 'export', 'gerbers', '-l', layers, '--check-zones',
                        '--subtract-soldermask', '-o', d + '/', pcb], check=True, stdout=subprocess.DEVNULL)
        subprocess.run(['kicad-cli', 'pcb', 'export', 'drill', '--format', 'excellon', '--excellon-units', 'mm',
                        '--excellon-separate-th', '-o', d + '/', pcb], check=True, stdout=subprocess.DEVNULL)
        path = os.path.join(OUT, f'{name}_gerber.zip')
        with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
            for name in sorted(os.listdir(d)):
                z.write(os.path.join(d, name), name)
    return path


def assembly(name, board):
    parts = []
    for fp in board.GetFootprints():
        lcsc = field(fp, 'LCSC')
        if not lcsc or field(fp, 'Kit'):
            continue
        parts.append(fp)
    groups = {}
    for fp in parts:
        key = (str(fp.GetValue()), str(fp.GetFPID().GetLibItemName()), field(fp, 'LCSC'))
        groups.setdefault(key, []).append(str(fp.GetReference()))
    bom = os.path.join(OUT, f'{name}_bom.csv')
    with open(bom, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['Comment', 'Designator', 'Footprint', 'LCSC'])
        def order(ref):     # C2 before C10
            return ref.rstrip('0123456789'), int(ref.lstrip('ABCDEFGHIJKLMNOPQRSTUVWXYZ') or 0)
        rows = [(sorted(refs, key=order), key) for key, refs in groups.items()]
        for refs, (value, footprint, lcsc) in sorted(rows, key=lambda r: order(r[0][0])):
            w.writerow([value, ','.join(refs), footprint, lcsc])
    cpl = os.path.join(OUT, f'{name}_cpl.csv')
    with open(cpl, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation'])
        for fp in sorted(parts, key=lambda p: str(p.GetReference())):
            p = fp.GetPosition()
            if str(fp.GetFPID().GetLibItemName()).startswith(CENTRE_ON_PADS):
                pads = [q.GetPosition() for q in fp.Pads() if str(q.GetNumber()).isdigit()]
                p = pcbnew.VECTOR2I(int(sum(q.x for q in pads) / len(pads)), int(sum(q.y for q in pads) / len(pads)))
            rot = fp.GetOrientationDegrees()
            if fp.GetLayer() == pcbnew.B_Cu:
                # KiCad flips bottom footprints left-right and reports 180 for
                # one that is not turned; JLC wants the angle of the mirrored
                # part (JLC viewer 15 Dec 2026: J9, Q8, U8, line U1-U3)
                rot = 180 - rot
            rot = (rot + JLC_ROTATION.get(field(fp, 'LCSC'), 0)) % 360
            w.writerow([str(fp.GetReference()), f'{pcbnew.ToMM(p.x):.3f}mm', f'{-pcbnew.ToMM(p.y):.3f}mm',
                        'Top' if fp.GetLayer() == pcbnew.F_Cu else 'Bottom', f'{rot:.1f}'])
    return bom, cpl, len(parts), len(groups)


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, pcb in BOARDS:
        board = pcbnew.LoadBoard(pcb)
        z = gerbers(name, pcb, board.GetCopperLayerCount())
        bom, cpl, n, types = assembly(name, board)
        print(f'{name}: {board.GetCopperLayerCount()} Lagen, {os.path.basename(z)}, BOM {types} Typen / {n} Teile, CPL')


if __name__ == '__main__':
    main()
