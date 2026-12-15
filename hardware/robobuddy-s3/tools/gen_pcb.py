#!/usr/bin/env python3
"""Historical Rev 0.1 layout helper. Rev 0.2 is routed in KiCad.

Create robobuddy-s3.kicad_pcb: outline, footprints with nets, placement,
GND pour. No tracks yet (tools/route.py).

    python3 hardware/robobuddy-s3/tools/gen_pcb.py

Coordinates below are in the frame of cad/MF26-RoboBuddy-S3-Mockup.sc
(= the powerboard frame + (8, 4.5)): x from the display (front) to the drag
wheel (rear), y across the robot, mirror line y = 30. On the board x becomes
the KiCad Y axis (front at the top), y the KiCad X axis, as on the powerboard.
Outline = sketch PlatineUmriss of the mock-up (same as the powerboard, front
edge at x = 5.5 behind the display tab).
"""
import math
import os
import subprocess
import sys
import tempfile

import numpy as np
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
sys.path.append(os.path.join(os.path.dirname(PROJ), 'powerboard', 'tools'))   # only for sexp.py; local modules first
from sexp import find, find1, parse  # noqa: E402

# KiCad's SWIG iterators still call .next(), which Python 3.14 no longer has
if not hasattr(pcbnew.SwigPyIterator, 'next'):
    pcbnew.SwigPyIterator.next = pcbnew.SwigPyIterator.__next__

SCH = os.path.join(PROJ, 'robobuddy-s3.kicad_sch')
PCB = os.path.join(PROJ, 'robobuddy-s3.kicad_pcb')
FP_DIR = '/usr/share/kicad/footprints'

OX, OY = 100.0, 100.0  # where CAD (x, y) = (0, 0) lands on the KiCad sheet
mm = pcbnew.FromMM

SLOPE = 0.74
MID = 30.0
OUTLINE = [(5.5, 3.4), (36.5, 3.4), (38.5, 4.128), (59.0, 19.298),
           (59.0, 40.702), (38.5, 55.872), (36.5, 56.6), (5.5, 56.6)]
_n = math.hypot(1, SLOPE)
ALONG_LO, OUT_LO = (1 / _n, SLOPE / _n), (SLOPE / _n, -1 / _n)
ALONG_HI, OUT_HI = (1 / _n, -SLOPE / _n), (SLOPE / _n, 1 / _n)


def y_lo(x):
    return 4.128 + SLOPE * (x - 38.5)


def y_hi(x):
    return 2 * MID - y_lo(x)


def V(x, y):
    """CAD (x, y) -> KiCad position."""
    return pcbnew.VECTOR2I(mm(OX + y), mm(OY + x))


def rot_for(local, cad):
    """KiCad orientation (deg) that turns the footprint's local direction
    `local` into the CAD direction `cad`. KiCad: y down, positive = CCW on
    screen; CAD (x, y) is KiCad (Y, X)."""
    kx, ky = cad[1], cad[0]
    a_l = math.atan2(-local[1], local[0])
    a_k = math.atan2(-ky, kx)
    return round(math.degrees(a_k - a_l), 3) % 360


def rotate(local, deg):
    """Footprint-local vector -> KiCad vector for orientation `deg`."""
    t = math.radians(deg)
    lx, ly = local
    return lx * math.cos(t) + ly * math.sin(t), -lx * math.sin(t) + ly * math.cos(t)


def origin_for(point_cad, local, deg):
    """Footprint origin (CAD) so that its local point `local` lands on `point_cad`."""
    kx, ky = rotate(local, deg)
    return point_cad[0] - ky, point_cad[1] - kx


def on_edge(lo, x, depth):
    """Point `depth` mm inside the slanted edge, at CAD x on the edge."""
    if lo:
        return x - OUT_LO[0] * depth, y_lo(x) - OUT_LO[1] * depth
    return x - OUT_HI[0] * depth, y_hi(x) - OUT_HI[1] * depth


def proj_x(lo, p):
    """x of the point on the slanted edge closest to CAD point p."""
    along = ALONG_LO if lo else ALONG_HI
    x0 = 38.5
    y0 = y_lo(x0) if lo else y_hi(x0)
    t = (p[0] - x0) * along[0] + (p[1] - y0) * along[1]
    return x0 + t * along[0]


# ---------------------------------------------------------------- placement --
FIXED = {}      # ref: (x, y, rot, bottom)


def fix(ref, x, y, rot, bottom=False):
    FIXED[ref] = (x, y, rot, bottom)


def fix_local(ref, point, local, rot, bottom=False):
    fix(ref, *origin_for(point, local, rot), rot, bottom)


# ESP: antenna (local -Y) to the rear edge, module end 0.2 mm inside. Fab
# outline local y -9.75 ... 10.25, 15.4 wide. Centre y = 32 as in the mock-up:
# room for the drag-wheel pin H2 at (56.5, 23).
ESP_END = 58.8
fix('U4', ESP_END - 9.75, 32.4, rot_for((0, -1), (1, 0)))
ANT_KEEPOUT = (54.1, 24.7, 59.5, 40.1)            # antenna area: no copper (module pads end at x 53.9)
USB_FANOUT = (42.6, 18.6, 45.4, 21.4)              # behind J8: room for usb_fanout()
EN_ESCAPE = (13.4, 10.3, 14.6, 12.0)               # beside U6 pin 2 (EN, SOT-563): room for a via
# USB-C on the low-y slant, plug face (local +Y, 3.65) on the board edge
_x = proj_x(True, (47.57, 15.41))
fix_local('J8', on_edge(True, _x, 0.0), (0, 3.65), rot_for((0, 1), OUT_LO))
# slide switch on the high-y slant, lever (local +Y) out, body front on the edge
_x = proj_x(False, (49.0, 45.6))
fix_local('SW1', on_edge(False, _x, 0.0), (0, 2.85), rot_for((0, 1), OUT_HI))
# ToF sockets: pin row along the slant, centre 2.5 mm from the edge (mock-up).
# 1x6: pin 1 (IR) came later, on the pin-1 side; pins 2-6 (local y 1.27-6.35)
# sit where pins 1-5 of the old 1x5 socket were, so the anchor is the centre
# of pins 2-6 (local 3.81), not of the whole row.
fix_local('J6', on_edge(True, 41.5, 2.5), (0, 3.81), rot_for((0, 1), ALONG_LO))
fix_local('J7', on_edge(False, 41.5, 2.5), (0, 3.81), rot_for((0, 1), (-ALONG_HI[0], -ALONG_HI[1])))
fix_local('J5', (6.9, 8.5), (0, 3.81), rot_for((0, 1), (0, -1)))
# Pin 1 of every ToF socket lies on the left as seen from outside, looking at
# the sensor: the ToF board has pin 1 on the left of its sensor face.
# display: horizontal socket, opening (local -X) to the front, pin row on x = 17.6,
# centred on y = 30. Pin 1 ends up at high y.
_r = rot_for((-1, 0), (-1, 0))
fix_local('J4', (17.6, 30.0), (0, 7.62), _r)
# battery: JST-PH, opening (local +Y) towards low y, plug comes from there
fix_local('J1', (24.3, 27.0), (0, 4.4), rot_for((0, 1), (0, -1)))
# servo headers: row along x as in the mock-up, pin 1 (signal) at the front
for ref, y in (('J2', 9.5), ('J3', 50.5)):
    fix_local(ref, (26.0, y), (0, 2.54), rot_for((0, 1), (1, 0)))
fix('H1', 56.5, 23.0, 0)          # pin of the base (Unterteil)
fix('SW3', 35.4, 25.5, 0)          # BOOT
fix('SW2', 35.4, 38.5, 0)          # RESET
# LEDs at the rear wall, low-y side beside H1 (the antenna area is copper-free)
fix('D4', 55.2, 19.2, rot_for((1, 0), (0, 1)))
fix('D1', 53.0, 21.9, rot_for((1, 0), (1, 0)))
# bottom: ToF looking down (hole in the base), line sensor connector, cable
# through the gap between the servos (y 27 ... 33) to the hole at (6.5, 30)
fix('U8', 40.5, 30.0, 0, bottom=True)
fix_local('J9', (32.4, 30.0), (0, 2.575), rot_for((0, 1), (-1, 0)), bottom=True)
fix('U9', 31.0, 30.5, 0)           # IMU, near the middle
fix('U6', 14.0, 13.0, 0)           # boost converter; EN_ESCAPE keeps its EN pin reachable
# test points under the ESP in a grid (pogo pins from below), 3 mm apart so
# that the labels (1.2 mm in front of each pad) do not collide
for i in range(8):
    fix(f'TP{i + 1}', 45.5 + 3.0 * (i // 4), 26.5 + 3.0 * (i % 4), 0, bottom=True)
fix('U10', 23.0, 43.0, 0)          # mic, sound port up
fix('BZ1', 28.5, 40.0, 0)

# SMD groups: (anchor CAD (x, y), refs, bottom). Each part goes, in this
# order, to the free spot nearest to the anchor (see place_free).
GROUPS = [
    ((49.0, 22.5), ['R28', 'R29', 'R30'], True),      # LED resistors below, between ESP pads 34-36 and D1
    ((14.0, 13.0), ['L1', 'C10', 'C11', 'C12', 'C13', 'C14', 'R8', 'C7', 'R10', 'R11'], False),
    ((14.0, 48.0), ['Q1', 'Q7', 'R15', 'Q2', 'Q6', 'U2', 'U5', 'C15', 'R1', 'R2', 'R3', 'C1'], False),
    ((33.5, 14.5), ['U1', 'C2', 'C3', 'R4', 'R5'], False),
    ((40.0, 17.0), ['U11', 'R6', 'R9'], False),
    ((33.5, 20.5), ['U12', 'C16', 'U7'], False),
    ((41.0, 43.5), ['Q5', 'R7', 'U3', 'C4', 'C5'], False),
    ((36.5, 32.0), ['C17', 'C18', 'C19', 'R12', 'R16'], False),
    ((8.0, 13.0), ['R19'], False),
    ((40.5, 14.0), ['R20'], False),
    ((40.5, 46.5), ['R21'], False),
    ((31.0, 33.0), ['C22', 'C23'], False),
    ((23.0, 40.0), ['C24', 'C25'], False),
    ((26.0, 14.0), ['R13', 'R17', 'R18'], False),
    ((26.0, 46.0), ['R14'], False),          # series resistor of the right servo, next to J3
    ((30.0, 45.5), ['Q9', 'D2', 'R27', 'R25', 'R26'], False),
    ((40.5, 34.5), ['C20', 'C21', 'R22', 'R23'], True),
    ((35.0, 35.5), ['Q8', 'R24'], True),
]
RES = 0.1          # mm per raster cell
EDGE_KEEP = 0.25   # courtyard to board edge
SEARCH = 16.0      # mm around the anchor
NOFIT = []


def netlist():
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, 'n.net')
        subprocess.run(['kicad-cli', 'sch', 'export', 'netlist', '-o', out, SCH], check=True,
                       stdout=subprocess.DEVNULL)
        t = parse(open(out, encoding='utf-8').read())
    comps = {}
    for c in find(find1(t, 'components'), 'comp'):
        ref = find1(c, 'ref')[1]
        fields = {}
        for f in find(find1(c, 'fields') or [], 'field'):
            vals = [x for x in f[1:] if isinstance(x, str) and not isinstance(x, list)]
            fields[find1(f, 'name')[1]] = vals[-1] if vals else ''
        comps[ref] = dict(value=find1(c, 'value')[1], fp=find1(c, 'footprint')[1], fields=fields)
    pads = {}
    for n in find(find1(t, 'nets'), 'net'):
        name = find1(n, 'name')[1]
        for node in find(n, 'node'):
            pads[(find1(node, 'ref')[1], find1(node, 'pin')[1])] = name
    return comps, pads


def load_fp(fpid):
    lib, name = fpid.split(':')
    path = os.path.join(PROJ, 'robobuddy-s3.pretty') if lib == 'robobuddy-s3' else \
        os.path.join(FP_DIR, f'{lib}.pretty')
    fp = pcbnew.FootprintLoad(path, name)
    if fp is None:
        sys.exit(f'footprint not found: {fpid}')
    return fp


def courtyard(fp, bottom=False):
    side = pcbnew.B_CrtYd if bottom else pcbnew.F_CrtYd
    c = fp.GetCourtyard(side)
    box = c.BBox() if c.OutlineCount() else fp.GetBoundingBox(False)
    return pcbnew.ToMM(box.GetWidth()), pcbnew.ToMM(box.GetHeight()), box


def place(fp, x, y, rot, bottom=False):
    if bottom and not fp.IsFlipped():
        fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    fp.SetOrientationDegrees(rot)
    fp.SetPosition(V(x, y))


class Raster:
    """Occupancy of both board sides at RES, rows = CAD x, columns = CAD y."""

    def __init__(self):
        from PIL import Image, ImageDraw
        self.Image, self.Draw = Image, ImageDraw
        xs = [p[0] for p in OUTLINE]
        ys = [p[1] for p in OUTLINE]
        self.x0, self.y0 = min(xs), min(ys)
        self.h = int(math.ceil((max(xs) - self.x0) / RES)) + 1
        self.w = int(math.ceil((max(ys) - self.y0) / RES)) + 1
        inside = self.Image.new('1', (self.w, self.h), 0)
        self.Draw.Draw(inside).polygon([((y - self.y0) / RES, (x - self.x0) / RES) for x, y in OUTLINE], fill=1)
        board = np.array(inside, dtype=bool)
        k = int(round(EDGE_KEEP / RES))          # erode by EDGE_KEEP
        er = board.copy()
        for dx in range(-k, k + 1):
            for dy in range(-k, k + 1):
                er &= np.roll(np.roll(board, dx, 0), dy, 1)
        self.occ = {False: ~er, True: ~er.copy()}

    def k2c(self, p):
        """KiCad point (nm) -> CAD (x, y)."""
        return pcbnew.ToMM(p.y) - OY, pcbnew.ToMM(p.x) - OX

    def mask(self, polys):
        """Bool mask and its (row0, col0) for the given CAD polygons."""
        pts = [q for poly in polys for q in poly]
        r0 = int(math.floor((min(p[0] for p in pts) - self.x0) / RES)) - 1
        c0 = int(math.floor((min(p[1] for p in pts) - self.y0) / RES)) - 1
        r1 = int(math.ceil((max(p[0] for p in pts) - self.x0) / RES)) + 1
        c1 = int(math.ceil((max(p[1] for p in pts) - self.y0) / RES)) + 1
        img = self.Image.new('1', (c1 - c0 + 1, r1 - r0 + 1), 0)
        d = self.Draw.Draw(img)
        for poly in polys:
            d.polygon([((y - self.y0) / RES - c0, (x - self.x0) / RES - r0) for x, y in poly], fill=1)
        return np.array(img, dtype=bool), r0, c0

    def free(self, m, r0, c0, side):
        h, w = m.shape
        if r0 < 0 or c0 < 0 or r0 + h > self.h or c0 + w > self.w:
            return False
        return not np.any(self.occ[side][r0:r0 + h, c0:c0 + w] & m)

    def mark(self, m, r0, c0, sides):
        r, c = max(r0, 0), max(c0, 0)
        sub = m[r - r0:, c - c0:]
        h, w = min(sub.shape[0], self.h - r), min(sub.shape[1], self.w - c)
        sub = sub[:h, :w]
        grown = sub.copy()
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            grown |= np.roll(np.roll(sub, a, 0), b, 1)
        for side in sides:
            self.occ[side][r:r + h, c:c + w] |= grown

    def rect(self, box, sides):
        x0, y0, x1, y1 = box
        self.mark(*self.mask([[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]]), sides)


def crt_polys(r, fp, bottom):
    """Courtyard of a placed footprint as CAD polygons. The ESP: its module
    outline + 0.25 (its own courtyard includes the 45 mm antenna keepout)."""
    if str(fp.GetReference()) == 'U4':
        x, y = FIXED['U4'][:2]
        return [[(x - 10.5, y - 7.95), (x + 10.0, y - 7.95), (x + 10.0, y + 7.95), (x - 10.5, y + 7.95)]]
    c = fp.GetCourtyard(pcbnew.B_CrtYd if bottom else pcbnew.F_CrtYd)
    if not c.OutlineCount():
        b = fp.GetBoundingBox(False)
        return [[r.k2c(pcbnew.VECTOR2I(b.GetLeft(), b.GetTop())), r.k2c(pcbnew.VECTOR2I(b.GetRight(), b.GetTop())),
                 r.k2c(pcbnew.VECTOR2I(b.GetRight(), b.GetBottom())), r.k2c(pcbnew.VECTOR2I(b.GetLeft(), b.GetBottom()))]]
    out = []
    for i in range(c.OutlineCount()):
        o = c.Outline(i)
        out.append([r.k2c(o.CPoint(k)) for k in range(o.PointCount())])
    return out


def is_tht(fp):
    return any(p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH) for p in fp.Pads())


def place_free(fps):
    """Mark the fixed parts, then put every group part on the free spot
    (raster RES) nearest to its group's anchor. THT parts block both sides."""
    r = Raster()
    r.rect(ANT_KEEPOUT, (False, True))
    r.rect(USB_FANOUT, (False, True))
    r.rect(EN_ESCAPE, (False,))
    for ref, (x, y, rot, bottom) in FIXED.items():
        fp = fps[ref]
        sides = (False, True) if is_tht(fp) else (bottom,)
        r.mark(*r.mask(crt_polys(r, fp, bottom)), sides)
    n = int(SEARCH / RES)
    step = 2   # cells between candidates
    offs = sorted(((dr, dc) for dr in range(-n, n + 1, step) for dc in range(-n, n + 1, step)),
                  key=lambda o: o[0] * o[0] + o[1] * o[1])
    for (ax, ay), refs, bottom in GROUPS:
        for ref in refs:
            fp = fps[ref]
            place(fp, ax, ay, 0, bottom)
            m, r0, c0 = r.mask(crt_polys(r, fp, bottom))
            for dr, dc in offs:
                if r.free(m, r0 + dr, c0 + dc, bottom):
                    place(fp, ax + dr * RES, ay + dc * RES, 0, bottom)
                    r.mark(m, r0 + dr, c0 + dc, (bottom,))
                    break
            else:
                print(f'PASST NICHT: {ref}')
                NOFIT.append(ref)


def outline(board):
    for (ax, ay), (bx, by) in zip(OUTLINE, OUTLINE[1:] + OUTLINE[:1]):
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(V(ax, ay))
        s.SetEnd(V(bx, by))
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetWidth(mm(0.1))
        board.Add(s)


def rect_zone(board, box, layers):
    x0, y0, x1, y1 = box
    z = pcbnew.ZONE(board)
    z.SetIsRuleArea(True)
    z.SetDoNotAllowTracks(True)
    z.SetDoNotAllowVias(True)
    z.SetDoNotAllowZoneFills(True)
    z.SetDoNotAllowPads(False)
    z.SetDoNotAllowFootprints(False)
    ls = pcbnew.LSET()
    for layer in layers:
        ls.AddLayer(layer)
    z.SetLayerSet(ls)
    o = z.Outline()
    o.NewOutline()
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        p = V(x, y)
        o.Append(p.x, p.y)
    board.Add(z)


def gnd_pour(board, net, layer):
    z = pcbnew.ZONE(board)
    z.SetLayer(layer)
    z.SetNet(net)
    z.SetLocalClearance(mm(0.3))
    z.SetMinThickness(mm(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    o = z.Outline()
    o.NewOutline()
    for x, y in OUTLINE:
        p = V(x, y)
        o.Append(p.x, p.y)
    o.Inflate(mm(-0.5), pcbnew.CORNER_STRATEGY_CHAMFER_ALL_CORNERS, mm(0.01))
    board.Add(z)


def text(board, msg, x, y, layer, size=0.8, rot=0):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(msg)
    t.SetPosition(V(x, y))
    t.SetLayer(layer)
    t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
    t.SetTextThickness(mm(size * 0.15))
    t.SetTextAngleDegrees(rot)
    if layer == pcbnew.B_SilkS:
        t.SetMirrored(True)
    board.Add(t)


LABELS = [  # text, CAD x, y, rotation, layer
    ('S + -', 26.0, 12.0, 90, 'F'), ('S + -', 26.0, 48.0, 90, 'F'),
    ('AKKU', 15.0, 27.0, 0, 'F'), ('LINIE', 31.6, 25.2, 0, 'B'),
    ('ToF', 40.5, 26.0, 0, 'B'),
    ('RoboBuddy S3', 51.3, 32.0, 0, 'B'), ('MF26 v0.1', 52.8, 32.0, 0, 'B'),
    ('BOOT', 35.4, 22.3, 90, 'F'), ('RESET', 32.0, 38.5, 0, 'F'),
]
TP_NAMES = {'TP1': 'B+', 'TP2': 'GND', 'TP3': 'VB', 'TP4': 'VS', 'TP5': '5V',   # short: 3 mm apart
            'TP6': '3V3', 'TP7': 'TX', 'TP8': 'RX'}


def labels(board, fps):
    for msg, x, y, rot, side in LABELS:
        text(board, msg, x, y, pcbnew.F_SilkS if side == 'F' else pcbnew.B_SilkS, 0.8, rot)
    for ref, name in TP_NAMES.items():
        p = fps[ref].GetPosition()
        t = pcbnew.PCB_TEXT(board)
        t.SetText(name)
        t.SetPosition(pcbnew.VECTOR2I(p.x, p.y - mm(1.2)))
        t.SetLayer(pcbnew.B_SilkS)
        t.SetMirrored(True)
        t.SetTextSize(pcbnew.VECTOR2I(mm(0.8), mm(0.8)))
        t.SetTextThickness(mm(0.15))
        board.Add(t)


def usb_fanout(board, j8):
    """Pre-routed, locked crossing of the USB pairs at J8. The socket has one
    row: ... A5 B7 A6 A7 B6 ... (0.5 mm pitch), so D- (B7, A7) and D+ (A6, B6)
    interleave. A7 drops through a small via right behind its pad and joins B7
    on the bottom; D+ joins A6 and B6 on the top with a bridge behind the
    via. The autorouter only has to continue from the two ends; it does not
    get this right on its own."""
    def pad(n):
        return next(p for p in j8.Pads() if p.GetNumber() == n)
    th = math.radians(j8.GetOrientationDegrees())
    n = (-math.sin(th), -math.cos(th))          # local -Y: away from the plug face
    def at(p, d):
        c = p.GetPosition()
        return pcbnew.VECTOR2I(int(c.x + mm(d) * n[0]), int(c.y + mm(d) * n[1]))
    dp, dn = board.FindNet('/USB_DP'), board.FindNet('/USB_DN')
    def track(a, b, layer, net, w):
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(a)
        t.SetEnd(b)
        t.SetLayer(layer)
        t.SetWidth(mm(w))
        t.SetNet(net)
        t.SetLocked(True)
        board.Add(t)
    def via(p, net):
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(p)
        v.SetWidth(mm(0.5))
        v.SetDrill(mm(0.3))
        v.SetNet(net)
        v.SetLocked(True)
        board.Add(v)
    a5, a6, a7, b5, b6, b7 = pad('A5'), pad('A6'), pad('A7'), pad('B5'), pad('B6'), pad('B7')
    row = (b7.GetPosition().x - a5.GetPosition().x, b7.GetPosition().y - a5.GetPosition().y)
    row = (row[0] / math.hypot(*row), row[1] / math.hypot(*row))     # along the pad row, A5 -> B7
    def off(p, s, d):
        q = at(p, d)
        return pcbnew.VECTOR2I(int(q.x + mm(s) * row[0]), int(q.y + mm(s) * row[1]))
    # CC1 and CC2 drop to a via right behind their pads; otherwise the VBUS
    # tracks of both sides close them in
    for p, s, net in ((a5, -0.1, '/CC1'), (b5, 0.1, '/CC2')):
        cc = board.FindNet(net)
        track(p.GetPosition(), at(p, 0.9), pcbnew.F_Cu, cc, 0.15)
        track(at(p, 0.9), off(p, s, 1.3), pcbnew.F_Cu, cc, 0.15)
        via(off(p, s, 1.3), cc)
    # D-: A7 -> via -> bottom -> via behind B7 <- B7 on top
    track(a7.GetPosition(), at(a7, 1.25), pcbnew.F_Cu, dn, 0.2)
    via(at(a7, 1.25), dn)
    track(at(a7, 1.25), at(a7, 2.6), pcbnew.B_Cu, dn, 0.2)
    track(at(a7, 2.6), at(b7, 2.6), pcbnew.B_Cu, dn, 0.2)
    via(at(b7, 2.6), dn)
    track(b7.GetPosition(), at(b7, 2.6), pcbnew.F_Cu, dn, 0.2)
    # D+: A6 and B6 on top, bridged behind the D- via
    track(a6.GetPosition(), at(a6, 2.0), pcbnew.F_Cu, dp, 0.15)
    track(b6.GetPosition(), at(b6, 2.0), pcbnew.F_Cu, dp, 0.15)
    track(at(a6, 2.0), at(b6, 2.0), pcbnew.F_Cu, dp, 0.2)


def main():
    comps, pads = netlist()
    if 'Q10' in comps:
        sys.exit('Rev 0.2 uses a routed KiCad board. This placement script only supports Rev 0.1.')
    board = pcbnew.NewBoard(PCB)
    # 4 layers: In1 is a solid GND plane (layer type power, so Freerouting
    # does not route on it but drops vias to it), In2 is a third signal layer.
    # On 2 layers the front edge of the ESP did not fit (7 connections open).
    board.SetCopperLayerCount(4)
    board.SetLayerType(pcbnew.In1_Cu, pcbnew.LT_POWER)
    nets = {}
    for name in sorted(set(pads.values())):
        if name.startswith('unconnected-'):
            continue
        n = pcbnew.NETINFO_ITEM(board, name)
        board.Add(n)
        nets[name] = n

    fps = {}
    for ref, c in sorted(comps.items()):
        if ref.startswith('#'):
            continue
        fp = load_fp(c['fp'])
        fp.SetReference(ref)
        fp.SetValue(c['value'])
        fp.Value().SetVisible(False)
        fp.Reference().SetVisible(False)   # assembly goes by coordinates
        for k in ('LCSC', 'Description'):
            if c['fields'].get(k):
                fld = pcbnew.PCB_FIELD(fp, pcbnew.FIELD_T_USER, k)
                fld.SetText(c['fields'][k])
                fld.SetVisible(False)
                fp.Add(fld)
        for pad in fp.Pads():
            net = pads.get((ref, pad.GetNumber()))
            if net in nets:
                pad.SetNet(nets[net])
        if ref == 'U4':        # the module's own keepout covers 45 x 20 mm; use ANT_KEEPOUT instead
            for z in list(fp.Zones()):
                fp.Remove(z)
            for g in list(fp.GraphicalItems()):
                if g.GetLayer() == pcbnew.F_CrtYd:
                    fp.Remove(g)
            box = pcbnew.PCB_SHAPE(fp)
            box.SetShape(pcbnew.SHAPE_T_RECT)
            box.SetStart(pcbnew.VECTOR2I(mm(-7.95), mm(-10.0)))
            box.SetEnd(pcbnew.VECTOR2I(mm(7.95), mm(10.5)))
            box.SetLayer(pcbnew.F_CrtYd)
            box.SetWidth(mm(0.05))
            fp.Add(box)
        board.Add(fp)
        fps[ref] = fp

    for ref, (x, y, rot, bottom) in FIXED.items():
        place(fps[ref], x, y, rot, bottom)
    # the NPTH pegs of the USB socket: without a clearance of their own the
    # GND pour runs right up to the hole (KiCad 10 ignores the hole clearance)
    for pad in fps['J8'].Pads():
        if pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
            pad.SetLocalClearance(mm(0.3))
    for ref in ('H1',):    # a plastic pin, not a screw: courtyard = hole + 0.25
        fp = fps[ref]
        fp.SetLocalClearance(mm(0.5))
        for g in list(fp.GraphicalItems()):
            if g.GetLayer() in (pcbnew.F_CrtYd, pcbnew.F_SilkS, pcbnew.F_Fab):
                fp.Remove(g)
        c = pcbnew.PCB_SHAPE(fp)
        c.SetShape(pcbnew.SHAPE_T_CIRCLE)
        c.SetCenter(fp.GetPosition())
        c.SetEnd(fp.GetPosition() + pcbnew.VECTOR2I(mm(1.35), 0))
        c.SetLayer(pcbnew.F_CrtYd)
        c.SetWidth(mm(0.05))
        fp.Add(c)
    place_free(fps)
    placed = set(FIXED) | {r for _, refs, _ in GROUPS for r in refs}
    missing = set(fps) - placed
    if missing:
        sys.exit(f'not placed: {sorted(missing)}')

    outline(board)
    rect_zone(board, ANT_KEEPOUT, (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu))
    gnd_pour(board, nets['/GND'], pcbnew.In1_Cu)
    gnd_pour(board, nets['/GND'], pcbnew.B_Cu)
    # footprint silkscreen that reaches over the board edge (USB socket, ESP
    # antenna end) goes to Fab: JLC would cut it anyway
    edge = pcbnew.SHAPE_POLY_SET()
    board.GetBoardPolygonOutlines(edge, False)
    edge.Inflate(-mm(0.25), pcbnew.CORNER_STRATEGY_CHAMFER_ALL_CORNERS, mm(0.01))
    for fp in fps.values():
        for gr in fp.GraphicalItems():
            if gr.GetLayer() not in (pcbnew.F_SilkS, pcbnew.B_SilkS):
                continue
            bb = gr.GetBoundingBox()
            corners = [pcbnew.VECTOR2I(x, y) for x in (bb.GetLeft(), bb.GetRight()) for y in (bb.GetTop(), bb.GetBottom())]
            if not all(edge.Contains(c) for c in corners):
                gr.SetLayer(pcbnew.F_Fab if gr.GetLayer() == pcbnew.F_SilkS else pcbnew.B_Fab)
    labels(board, fps)
    board.BuildConnectivity()
    usb_fanout(board, fps['J8'])
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    board.Save(PCB)
    print(f'{len(fps)} footprints, {len(nets)} nets -> {PCB}')


if __name__ == '__main__':
    main()
