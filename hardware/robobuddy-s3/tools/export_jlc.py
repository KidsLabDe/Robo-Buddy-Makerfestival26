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
}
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
            rot = (fp.GetOrientationDegrees() + JLC_ROTATION.get(field(fp, 'LCSC'), 0)) % 360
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
