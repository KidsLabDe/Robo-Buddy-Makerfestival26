#!/usr/bin/env python3
"""Layout of the two daughterboards: tof/ (VL53L0X, 3x) and linie/ (3x ITR8307).

    python3 hardware/robobuddy-s3/tools/gen_pcb_platinchen.py

Placement by hand, tracks by Freerouting (small boards, a few seconds;
without Freerouting by maze.py),
GND pour on both sides.

ToF board, 10 x 12.5 mm, stands upright behind its hole in the shell. Front
(F side) = sensor face, KiCad top = up. The right-angle 1.27 mm header sits
on the back (B side), its pins leave through the bottom edge into the socket
J5/J6/J7 of the main board. Pin 1 is on the left as seen from the front; the
sockets on the main board are turned to match (see gen_pcb.py).

Line board, 26 x 14 mm (mock-up: 10, made longer to the rear for the connector), hangs under the base on two spacers (holes at the
spacers of the mock-up, CAD (6, 19) and (6, 41)). KiCad X = CAD y - 17,
KiCad Y = CAD x - 1 (front at the top). Sensors on the bottom, looking at the
floor (their bodies sit in board cutouts); connector and passives on the top, the cable goes up through the
cable hole of the base at CAD (6.5, 30).
"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import gen_pcb as g  # noqa: E402  (patches KiCad's iterators)
import pcbnew  # noqa: E402
import route  # noqa: E402
import gen_sch as schematic  # noqa: E402

mm = pcbnew.FromMM

BOARDS = {
    # 10 x 12.5. JLC assembles nothing below 10 x 10 mm. Was 7.5 x 10: the
    # extra 2.5 mm of width are all on the pin-1 side (low X), so sensor and
    # header stayed where they were and the board edge on the XSHUT side does
    # not move closer to the left side wall (front ToF J5). Then the IR
    # receiver U2 came on top (2.5 mm more height, everything else moved down by
    # 2.5) and the header got pin 1 (IR) on the low-X side: pins 2-6 sit where
    # pins 1-5 were. The passives went to the back, the receiver needs the room.
    # Rev 0.3: 13 x 12.5. The IR LED D1 came on the front, left of the ToF
    # sensor, and the 7-pin header got its new pin 1 (XSHUT) on the low-X side
    # as well: everything else moved 3 mm to +X, pins 2-7 sit where 1-6 were.
    # Driver Q1 and R2-R4, C4 on the back, left of the old passives.
    'tof': dict(size=(13.0, 12.5), parts={
        'U1': (9.25, 7.5, 180, False),
        'U2': (8.0, 2.8, 0, False),
        'D1': (2.1, 7.8, 90, False),
        'C1': (5.6, 4.8, 0, True),
        'C2': (5.6, 2.4, 0, True),
        'R1': (10.6, 4.8, 0, True),
        'C3': (10.6, 2.4, 0, True),
        'Q1': (1.9, 3.0, 90, True),
        'R2': (2.0, 6.6, 0, True),
        'C4': (2.0, 8.5, 0, True),
        'R3': (5.8, 6.6, 0, True),
        'R4': (5.8, 8.4, 0, True),
        'J1': ('header', 11.3, False, 7.98),
    }, holes=[], text=('ToF', 10.6, 8.2), stitch=[(12.2, 0.8), (8.3, 6.0), (4.0, 0.8)]),
    'linie': dict(size=(26.0, 14.0), parts={
        # sensors on the bottom, their bodies sit in the cutouts of the footprint
        'U1': (7.0, 5.0, 0, True), 'U2': (13.0, 5.0, 0, True), 'U3': (19.0, 5.0, 0, True),
        'R1': (2.0, 8.4, 0, False), 'R4': (5.6, 8.4, 0, False), 'C1': (2.0, 10.3, 0, False),
        'R2': (5.6, 10.3, 0, False), 'R5': (2.0, 12.2, 0, False), 'C2': (5.6, 12.2, 0, False),
        'R3': (20.4, 8.4, 0, False), 'R6': (24.0, 8.4, 0, False), 'C3': (20.4, 10.3, 0, False),
        'C4': (24.0, 10.3, 0, False),
        'J1': (13.0, 13.0 - 2.575, 0, False),      # opening (local +Y) to the rear edge
        'H1': (2.0, 5.0, 0, False), 'H2': (24.0, 5.0, 0, False),
    }, holes=['H1', 'H2'], text=('LINIE  1  2  3', 13.0, 1.5)),
}


def header_orientation(fp, row_y, centre_x):
    """Right-angle header on the back: row along +X with pad 1 left, pins
    pointing down (+Y) past the bottom edge, centred on centre_x."""
    if not fp.IsFlipped():
        fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    for rot in (0, 90, 180, 270):
        fp.SetOrientationDegrees(rot)
        fp.SetPosition(pcbnew.VECTOR2I(0, 0))
        last = str(max(int(p.GetNumber()) for p in fp.Pads()))
        p1, p5 = fp.FindPadByNumber('1').GetPosition(), fp.FindPadByNumber(last).GetPosition()
        box = fp.GetCourtyard(pcbnew.B_CrtYd).BBox()
        if p5.x - p1.x > mm(5) and abs(p5.y - p1.y) < mm(0.01) and box.GetBottom() > p1.y + mm(3):
            fp.SetPosition(pcbnew.VECTOR2I(mm(centre_x) - (p1.x + p5.x) // 2, mm(row_y) - p1.y))
            return
    sys.exit('header orientation not found')


def link_symbol(fp, name, ref, component):
    """Retain the library, symbol identity and fields for KiCad parity checks."""
    fp.SetFPID(pcbnew.LIB_ID(*component['fp'].split(':', 1)))
    path = pcbnew.KIID_PATH()
    path.push_back(pcbnew.KIID(schematic.uid('root', name)))
    path.push_back(pcbnew.KIID(schematic.uid('sym', ref)))
    fp.SetPath(path)
    for key in ('LCSC', 'Description', 'Kit'):
        if not fp.HasField(key):
            field = pcbnew.PCB_FIELD(fp, pcbnew.FIELD_T_USER, key)
            field.SetVisible(False)
            fp.Add(field)
            field.thisown = False
        fp.GetField(key).SetText(component['fields'].get(key, ''))


def build(name, spec):
    sch = os.path.join(PROJ, name, f'robobuddy-s3-{name}.kicad_sch')
    pcb = os.path.join(PROJ, name, f'robobuddy-s3-{name}.kicad_pcb')
    g.SCH = sch
    # design rules and net classes of the main board, edge clearance 0.25:
    # the ITR8307 pads sit 0.3 mm from their own cutout (land pattern of the
    # footprint); JLC routes edges with 0.2 mm copper clearance
    pro = pcb[:-10] + '.kicad_pro'
    main = json.load(open(os.path.join(PROJ, 'robobuddy-s3.kicad_pro'), encoding='utf-8'))
    mine = json.load(open(pro, encoding='utf-8'))
    mine['board']['design_settings'] = main['board']['design_settings']
    mine['board']['design_settings']['rules']['min_copper_edge_clearance'] = 0.25
    mine['net_settings'] = main['net_settings']
    mine['net_settings']['netclass_patterns'] = [{'netclass': 'Power', 'pattern': '/GND'}]
    json.dump(mine, open(pro, 'w', encoding='utf-8'), indent=2)
    comps, pads = g.netlist()
    board = pcbnew.NewBoard(pcb)
    nets = {}
    for n in sorted(set(pads.values())):
        ni = pcbnew.NETINFO_ITEM(board, n)
        board.Add(ni)
        nets[n] = ni
    w, h = spec['size']
    fps = {}
    for ref, c in sorted(comps.items()):
        fp = g.load_fp(c['fp'])
        fp.SetReference(ref)
        fp.SetValue(c['value'])
        fp.Value().SetVisible(False)
        fp.Reference().SetVisible(False)
        link_symbol(fp, name, ref, c)
        for pad in fp.Pads():
            n = pads.get((ref, pad.GetNumber()))
            if n in nets:
                pad.SetNet(nets[n])
        board.Add(fp)
        fps[ref] = fp
        p = spec['parts'][ref]
        if p[0] == 'header':
            header_orientation(fp, p[1], p[3] if len(p) > 3 else w / 2)
            # its silkscreen outline sits on the pins that stick out of the
            # edge: move it to Fab (Remove() upsets KiCad 10's Python binding)
            for gr in list(fp.GraphicalItems()):
                if gr.GetLayer() == pcbnew.F_SilkS:
                    gr.SetLayer(pcbnew.F_Fab)
                elif gr.GetLayer() == pcbnew.B_SilkS:
                    gr.SetLayer(pcbnew.B_Fab)
            continue
        x, y, rot, bottom = p
        if bottom:
            fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        fp.SetOrientationDegrees(rot)
        fp.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
    for ref in spec['holes']:
        fps[ref].SetLocalClearance(mm(0.5))
    for (ax, ay), (bx, by) in (((0, 0), (w, 0)), ((w, 0), (w, h)), ((w, h), (0, h)), ((0, h), (0, 0))):
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(pcbnew.VECTOR2I(mm(ax), mm(ay)))
        s.SetEnd(pcbnew.VECTOR2I(mm(bx), mm(by)))
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetWidth(mm(0.1))
        board.Add(s)
    msg, tx, ty = spec['text']
    t = pcbnew.PCB_TEXT(board)
    t.SetText(msg)
    t.SetPosition(pcbnew.VECTOR2I(mm(tx), mm(ty)))
    t.SetLayer(pcbnew.F_SilkS if name == 'linie' else pcbnew.B_SilkS)
    t.SetMirrored(name != 'linie')
    t.SetTextSize(pcbnew.VECTOR2I(mm(0.8), mm(0.8)))
    t.SetTextThickness(mm(0.12))
    board.Add(t)
    board.Save(pcb)

    # route: Freerouting on the bare board, then GND pours on both sides.
    # Without Freerouting (java + jar): pours first, then the grid router.
    board = pcbnew.LoadBoard(pcb)
    use_fr = os.path.exists(route.JAR)
    if use_fr:
        with tempfile.TemporaryDirectory() as d:
            route.import_ses(board, route.freeroute(board, d, name, 0.25, 30))
    if not use_fr and os.environ.get('BARE_FIRST', '1') == '1':
        # grid router on the bare board first, GND included: with the pours
        # already in place it cannot join pour islands that the signal
        # tracks cut off (e.g. the GND pin of the header).
        import maze
        maze.PCB, maze.LAYERS = pcb, (pcbnew.F_Cu, pcbnew.B_Cu)
        pcbnew.SaveBoard(pcb, board)
        for _ in range(2):
            maze.finish(board)
    for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
        z = pcbnew.ZONE(board)
        z.SetLayer(layer)
        z.SetNet(board.FindNet('/GND'))
        z.SetLocalClearance(mm(0.25))
        z.SetMinThickness(mm(0.2))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
        o = z.Outline()
        o.NewOutline()
        for x, y in ((0, 0), (w, 0), (w, h), (0, h)):
            o.Append(mm(x), mm(y))
        o.Inflate(mm(-0.4), pcbnew.CORNER_STRATEGY_CHAMFER_ALL_CORNERS, mm(0.01))
        board.Add(z)
    # GND vias that tie the two pours together where they would not touch
    # otherwise (placed by hand in free spots; the DRC below must stay clean)
    stitch = []
    for x, y in spec.get('stitch', []):
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
        v.SetWidth(mm(0.5))
        v.SetDrill(mm(0.3))
        v.SetNet(board.FindNet('/GND'))
        board.Add(v)
        stitch.append(v)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(pcb, board)
    if not use_fr:
        import maze
        maze.PCB, maze.LAYERS = pcb, (pcbnew.F_Cu, pcbnew.B_Cu)
        for _ in range(3):
            maze.finish(board)
    rep = route.drc_report(pcb)
    kinds = {}
    for v in rep['violations']:
        kinds[v['type']] = kinds.get(v['type'], 0) + 1
    print(f'{name}: offen {len(rep["unconnected_items"])}, DRC {kinds}')


def main():
    # optional: names of the boards to build (default: all)
    for name, spec in BOARDS.items():
        if len(sys.argv) == 1 or name in sys.argv[1:]:
            build(name, spec)


if __name__ == '__main__':
    main()
