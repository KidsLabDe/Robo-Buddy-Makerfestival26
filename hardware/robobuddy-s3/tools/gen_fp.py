#!/usr/bin/env python3
"""Generate robobuddy-s3.pretty: footprints that KiCad does not ship.

    python3 hardware/robobuddy-s3/tools/gen_fp.py

Pad numbers follow the pin numbers of the symbols used in gen_sch.py, so the
netlist maps without renumbering. Dimensions from the datasheets (JLC/LCSC).
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
PB = os.path.join(os.path.dirname(PROJ), 'powerboard')
sys.path.insert(0, os.path.join(PB, 'tools'))

import gen_lib as pb  # noqa: E402
from sexp import Sym, dump  # noqa: E402

OUT = os.path.join(PROJ, 'robobuddy-s3.pretty')


def pad(num, x, y, w, h, shape='roundrect', layers=('F.Cu', 'F.Paste', 'F.Mask'), name=''):
    node = [Sym('pad'), num, Sym('smd'), Sym(shape), [Sym('at'), x, y], [Sym('size'), w, h],
            [Sym('layers'), *layers]]
    if shape == 'roundrect':
        node.append([Sym('roundrect_rratio'), 0.25])
    node.append([Sym('uuid'), pb.uid(name, 'pad', num, x, y)])
    return node


def footprint(name, descr, tags, body, crt, pads, silk=(), model=None):
    """body/crt: (w, h) centred boxes. silk: list of (x1, y1, x2, y2) lines."""
    bw, bh = body
    cw, ch = crt
    items = [Sym('footprint'), name,
             [Sym('version'), 20240108], [Sym('generator'), 'gen_fp.py'], [Sym('generator_version'), '1'],
             [Sym('layer'), 'F.Cu'], [Sym('descr'), descr], [Sym('tags'), tags],
             pb.fptext('Reference', 'REF**', 0, -ch / 2 - 1.0, 'F.SilkS'),
             pb.fptext('Value', name, 0, ch / 2 + 1.0, 'F.Fab'),
             [Sym('attr'), Sym('smd')]]
    items += pb.box('F.Fab', -bw / 2, -bh / 2, bw / 2, bh / 2, 0.1)
    items += pb.box('F.CrtYd', -cw / 2, -ch / 2, cw / 2, ch / 2, 0.05)
    for x1, y1, x2, y2 in silk:
        items.append(pb.line('F.SilkS', x1, y1, x2, y2, 0.12))
    items += pads
    if model:
        items.append([Sym('model'), model, [Sym('offset'), [Sym('xyz'), 0, 0, 0]],
                      [Sym('scale'), [Sym('xyz'), 1, 1, 1]], [Sym('rotate'), [Sym('xyz'), 0, 0, 0]]])
    with open(os.path.join(OUT, f'{name}.kicad_mod'), 'w', encoding='utf-8') as f:
        f.write(dump(items) + '\n')


def mic():
    """MP34DT05-A, HCLGA 3 x 4 mm, ST DS12239 Fig. 12 (land pattern, top view).
    Pin-1 corner (Vdd) bottom right. 1 Vdd, 2 LR, 3 CLK, 4 DOUT, 5 GND ring."""
    n = 'ST_HCLGA-4LD_3x4mm'
    ps = [pad('1', 0.4, 0.675, 0.4, 0.95, name=n), pad('2', 0.4, -0.675, 0.4, 0.95, name=n),
          pad('3', -0.4, -0.675, 0.4, 0.95, name=n), pad('4', -0.4, 0.675, 0.4, 0.95, name=n),
          pad('5', -1.225, 0, 0.35, 2.3, name=n), pad('5', 1.225, 0, 0.35, 2.3, name=n),
          pad('5', 0, -1.75, 1.3, 0.35, name=n), pad('5', 0, 1.75, 1.3, 0.35, name=n)]
    s = [(-1.6, -2.1, -0.75, -2.1), (0.75, -2.1, 1.6, -2.1), (-1.6, 2.1, -0.75, 2.1),
         (1.6, 2.1, 0.9, 2.1), (1.6, 1.3, 1.6, 2.1)]   # gap + pin-1 mark bottom right
    footprint(n, 'ST MP34DT05-A HCLGA-4LD 3x4x1 mm, Land pattern DS12239 Fig. 12, Schallloch oben',
              'MEMS microphone PDM HCLGA', (3, 4), (3.6, 4.6), ps, s)


def switch():
    """XKB TS-1187A, 5.1 x 5.1 mm SMD tact switch. Datasheet PCB layout: pads
    1.0 x 0.75 at x = +-3.0, y = +-1.875. A-B (top) and C-D (bottom) are joined
    inside, so both top pads are 1 and both bottom pads are 2 (Switch:SW_Push)."""
    n = 'SW_TS-1187A'
    ps = [pad('1', -3.0, -1.875, 1.0, 0.75, name=n), pad('1', 3.0, -1.875, 1.0, 0.75, name=n),
          pad('2', -3.0, 1.875, 1.0, 0.75, name=n), pad('2', 3.0, 1.875, 1.0, 0.75, name=n)]
    s = [(-2.55, -1.2, -2.55, 1.2), (2.55, -1.2, 2.55, 1.2),
         (-2.0, -2.65, 2.0, -2.65), (-2.0, 2.65, 2.0, 2.65)]
    footprint(n, 'XKB TS-1187A 5,1x5,1 mm Taster SMD, C318884', 'switch tactile SMD', (5.1, 5.1), (7.8, 5.8), ps, s)


def buzzer():
    """Huaneng MLT-5020, 5 x 5 x 2 mm magnetic buzzer. Three terminals, 1.5 x 0.8,
    on the left and right edge, 3.5 between terminal centres top to bottom (datasheet
    bottom view); chamfered corner has none.
    Top view: + bottom left, - bottom right, mechanical pad top left.
    Land: terminal + 0.4 mm outside the body. Pad 1 = + (Device:Buzzer)."""
    n = 'Buzzer_MLT-5020'
    ps = [pad('1', -1.95, 1.75, 1.9, 1.0, name=n), pad('2', 1.95, 1.75, 1.9, 1.0, name=n),
          pad('', -1.95, -1.75, 1.9, 1.0, name=n)]
    s = [(-2.6, -0.65, -2.6, 0.65), (2.6, -0.65, 2.6, 0.65),
         (-0.8, -2.6, 1.6, -2.6), (1.6, -2.6, 2.6, -1.6), (2.6, -1.6, 2.6, -0.65),
         (-0.8, 2.6, 0.8, 2.6), (-3.2, 2.0, -3.2, 2.6)]   # + mark beside pad 1
    footprint(n, 'Huaneng MLT-5020 Magnetbuzzer 5x5x2 mm, C94598. Pad 1 = +, Schallloch oben',
              'buzzer magnetic SMD', (5, 5), (7.0, 5.8), ps, s)


def led():
    """TOGIALED TJ-S1615SW6TGLCCYRGB-A5, 1.6 x 1.5 mm, common anode.
    Datasheet top view: 2 top left, 1 top right, 3 bottom left, 4 bottom right;
    1 = anode, 2 = B, 3 = G, 4 = R. Recommended pads 0.85 x 0.55, 2.6 x 1.6 overall.
    Pads are named after the Device:LED_RGBA pins (1 RK, 2 GK, 3 BK, 4 A)."""
    n = 'LED_RGB_1615'
    ps = [pad('4', 0.875, -0.525, 0.85, 0.55, name=n),   # physical 1, anode
          pad('3', -0.875, -0.525, 0.85, 0.55, name=n),  # physical 2, blue
          pad('2', -0.875, 0.525, 0.85, 0.55, name=n),   # physical 3, green
          pad('1', 0.875, 0.525, 0.85, 0.55, name=n)]    # physical 4, red
    s = [(-0.3, -1.05, 0.3, -1.05), (-0.3, 1.05, 0.3, 1.05), (1.55, -1.05, 1.55, -0.4)]  # anode mark
    footprint(n, 'TOGIALED TJ-S1615SW6TGLCCYRGB-A5 RGB 1,6x1,5 mm gemeinsame Anode, C273610. '
              'Pads nach Device:LED_RGBA nummeriert (phys. 1=A ist Pad 4)',
              'LED RGB 1615 common anode', (1.6, 1.5), (3.1, 2.1), ps, s)


def tlv757_dyd():
    """TI DYD0005A, 4228946/C, land pattern and 125 µm stencil.
    The exposed pad is internally connected to pin 2. Both lands go to GND.
    """
    name = 'TI_DYD0005A'
    pads = []
    for num, x, y in [('1', -1.2825, -0.95), ('2', -1.2825, 0), ('3', -1.2825, 0.95),
                      ('4', 1.2825, 0.95), ('5', 1.2825, -0.95), ('2', 0, 0)]:
        w, h = (0.934, 1.7) if x == 0 else (0.865, 0.6)
        land = pad(num, x, y, w, h, name=name)
        land[-2][1] = round(0.05 / min(w, h), 6)
        pads.append(land)
    footprint(name, 'TI TLV75733PDYDR, SOT-23-5 with exposed GND pad (DYD0005A)',
              'TI DYD thermal', (1.6, 2.9), (3.94, 3.42), pads,
              [(-0.74, -1.55, 0.74, -1.55), (-0.74, 1.55, 0.74, 1.55),
               (-1.68, -1.55, -1.3, -1.55)])


def ir_led():
    """NationStar NTD3528I7, 940 nm, 3.5 x 2.8 mm, 30 deg (C7464751).
    Datasheet p. 5, recommended pads: (2) cathode 1.2 x 2.2, gap 0.4,
    (1) anode 2.0 x 2.2, 3.6 overall, notch at the cathode. Pads are named
    after Device:LED (1 K, 2 A): pad 1 is the small cathode pad."""
    n = 'LED_NTD3528_IR'
    ps = [pad('1', -1.2, 0, 1.2, 2.2, name=n),   # cathode, physical (2)
          pad('2', 0.8, 0, 2.0, 2.2, name=n)]    # anode, physical (1)
    s = [(-1.9, -1.55, 1.9, -1.55), (-1.9, 1.55, 1.9, 1.55), (-2.2, -1.55, -2.2, 1.55)]  # K mark left
    footprint(n, 'NationStar NTD3528I7 IR-LED 940 nm 3,5x2,8 mm, C7464751. Pad 1 = Kathode (Device:LED)',
              'LED IR 3528 940nm', (3.5, 2.8), (4.4, 3.5), ps, s)


def itr8307_tr8():
    """Everlight ITR8307/S17/TR8(B) (C81632), SMD gull wing, datasheet
    DRX-083-215 p. 2: body 2.7 (lead direction) x 3.4, 1.5 high, leads 0.5
    wide on 1.8 pitch, 4.6 tip to tip. Turned so the leads point along y,
    pin numbers like KiCad's Everlight_ITR8307 (same symbol): 1 K, 2 A on
    the left, 3 C, 4 E on the right; LED (1, 2) and transistor (3, 4) are
    the two windows. No board cutout: the TR8 sits on the board, window
    away from it. Pads 0.8 x 1.3 from 1.45 to 2.75 (lead 1.35 to 2.3)."""
    n = 'Everlight_ITR8307_S17_TR8'
    ps = [pad('1', -0.9, 2.1, 0.8, 1.3, name=n), pad('2', -0.9, -2.1, 0.8, 1.3, name=n),
          pad('3', 0.9, 2.1, 0.8, 1.3, name=n), pad('4', 0.9, -2.1, 0.8, 1.3, name=n)]
    s = [(-1.85, -1.2, -1.85, 1.2), (1.85, -1.2, 1.85, 1.2),
         (-1.85, 1.2, -1.45, 1.2), (-1.3, 3.0, -0.5, 3.0)]   # pin-1 marks at pad 1
    footprint(n, 'Everlight ITR8307/S17/TR8(B) reflective opto, SMD 3,4x2,7 mm, C81632, '
              'leads along y, no cutout', 'ITR8307 opto reflective', (3.4, 2.7), (4.2, 6.0), ps, s)


def main():
    os.makedirs(OUT, exist_ok=True)
    tlv757_dyd()
    mic()
    switch()
    buzzer()
    led()
    ir_led()
    itr8307_tr8()
    shutil.copy(os.path.join(PB, 'powerboard.pretty', 'R_1206_3216Metric_Kelvin.kicad_mod'), OUT)
    print('\n'.join(sorted(os.listdir(OUT))))


if __name__ == '__main__':
    main()
