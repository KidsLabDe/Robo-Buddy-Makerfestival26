#!/usr/bin/env python3
"""Read-only KiCad 10 review of all three layouts, netlists and manufacturing exports."""
import csv
import json
from collections import Counter
from pathlib import Path
import subprocess
import tempfile
import zipfile

import pcbnew
import gen_pcb
import export_jlc as jlc


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def check_cli(pcb, tmp):
    for mode, source, flags in (
        ('erc', pcb.with_suffix('.kicad_sch'), []),
        ('drc', pcb, ['--refill-zones', '--all-track-errors', '--schematic-parity']),
    ):
        report = tmp / f'{pcb.stem}.{mode}.json'
        subprocess.run(['kicad-cli', 'sch' if mode == 'erc' else 'pcb', mode, *flags,
                        '--format', 'json', '-o', report, source], check=True)
        result = json.loads(report.read_text())
        if mode == 'drc':
            require(not result['unconnected_items'], result['unconnected_items'])
            require(not result['schematic_parity'], result['schematic_parity'])
            issues = result['violations']
        else:
            issues = [v for sheet in result['sheets'] for v in sheet['violations']]
        for issue in issues:
            require(issue['severity'] != 'error', (source, issue))
            print(source.name, issue['severity'], issue['type'],
                  ', '.join(i['description'] for i in issue['items']))


def check_board(pcb, board):
    gen_pcb.SCH = str(pcb.with_suffix('.kicad_sch'))
    components, pins = gen_pcb.netlist()
    pads = {}
    smd = []
    joints = Counter()
    for fp in board.GetFootprints():
        ref = str(fp.GetReference())
        part = components[ref]
        require(fp.GetFPIDAsString() == part['fp'], f'{ref} footprint')
        require(jlc.field(fp, 'LCSC') == part['fields'].get('LCSC', ''), f'{ref} LCSC')
        occupied = set()
        for pad in fp.Pads():
            key = (ref, str(pad.GetNumber()))
            net = str(pad.GetNetname())
            require(net == pins.get(key, ''), (key, net, pins.get(key)))
            if net:
                pads[key] = net.removeprefix('/')
            if pad.GetAttribute() == pcbnew.PAD_ATTRIB_SMD:
                smd.append(pad)
            if jlc.field(fp, 'LCSC') and pad.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH:
                point = pad.GetPosition()
                occupied.add((point.x, point.y, pad.GetAttribute()))
        for _, _, kind in occupied:
            joints['THT' if kind == pcbnew.PAD_ATTRIB_PTH else 'SMD'] += 1
    require(set(pads) == set(pins), f'{pcb.name} missing pads {set(pins)-set(pads)}')
    vias = [t for t in board.GetTracks() if t.GetClass() == 'PCB_VIA']
    for via in vias:
        for pad in smd:
            require(not pad.HitTest(via.GetPosition(), via.GetDrillValue() // 2),
                    f'Via touches {pad.GetParentFootprint().GetReference()}.{pad.GetNumber()}')
    print(pcb.name, len(pads), 'pins including NC,', len(vias), 'vias,', dict(joints))
    return pads


def check_interfaces(main, tof, line):
    def row(board, ref, count):
        return [board[ref, str(i)] for i in range(1, count + 1)]

    for ref, side in [('J5', 'V'), ('J6', 'L'), ('J7', 'R')]:
        actual = [name.removesuffix('_' + side) for name in row(main, ref, 6)]
        require(actual == row(tof, 'J1', 6), ref)
    require(row(main, 'J9', 6) == [n.replace('IR_K', 'LINE_IR_K') for n in row(line, 'J1', 6)], 'J9')
    for ref, nets in {
        'J1': 'J_BATP BATN', 'J2': 'SERVO_L_S V5_SERVO GND', 'J3': 'SERVO_R_S V5_SERVO GND',
        'J4': '3V3 GND TFT_SCK TFT_MOSI TFT_DC TFT_CS TFT_RST',
        'Q10': 'J_BATP BATN Q1_G', 'Q11': 'VBUS GND SERVO_EN', 'Q12': 'VBUS GND USB_N',
        'R31': 'USB_DN MCU_DN', 'R32': 'USB_DP MCU_DP', 'R33': 'DRIVE_REQ SERVO_EN',
        'R10': 'SERVO_EN GND', 'U12': 'VSYS GND VSYS',
        'R1': 'Q1_G BAT_CELL', 'R35': 'J_BATP BATN', 'R36': '3V3 USB_N',
        'R27': 'VSYS BZ_MID', 'R38': 'BZ_MID BZ_P',
        'Q1': 'Q1_G BAT_CELL J_BATP', 'Q7': 'Q1_G BAT_CELL J_BATP',
        'U6': 'BOOST_FB SERVO_EN BAT+ GND BOOST_SW V5_SERVO',
        'U11': 'USB_DP GND USB_DN USB_DN VBUS USB_DP',
    }.items():
        require(row(main, ref, len(nets.split())) == nets.split(), ref)
    require(main['U12', '5'] == '3V3', 'LDO output')
    for pin, net in [(5, 'XSHUT_R'), (6, 'SERVO_R'), (7, 'IR_R'), (15, 'I2C_SDA'),
                     (16, 'I2C_SCL'), (22, 'XSHUT_V'), (23, 'MCU_DN'), (24, 'MCU_DP'),
                     (27, 'XSHUT_U'), (30, 'USB_N'), (31, 'SERVO_L'), (32, 'DRIVE_REQ'),
                     (33, 'XSHUT_L'), (37, 'IR_L'), (38, 'IR_V')]:
        require(main['U4', str(pin)] == net, ('U4', pin))
    for ref in ('U3', 'U7'):
        require(main[ref, '3'] == main[ref, '6'] == 'VSYS_IN', ref)


def content(data):
    ignore = (b'CreationDate', b'G04 Created by KiCad', b'; DRILL file KiCad', b'GenerationSoftware')
    return [s for s in data.splitlines() if not any(k in s for k in ignore)]


def check_export(name, pcb, board, orig):
    bom, cpl, _, _ = jlc.assembly(name, board)
    for file in map(Path, (bom, cpl)):
        require(file.read_bytes() == (orig / file.name).read_bytes(), file.name)
    with open(bom, newline='') as f:
        rows = list(csv.DictReader(f))
    with open(cpl, newline='') as f:
        locations = list(csv.DictReader(f))
    refs = [r for part in rows for r in part['Designator'].split(',')]
    require(len(set(refs)) == len(refs) and Counter(refs) == Counter(p['Designator'] for p in locations), name)
    archive = Path(jlc.gerbers(name, str(pcb), board.GetCopperLayerCount()))
    with zipfile.ZipFile(archive) as a, zipfile.ZipFile(orig / archive.name) as b:
        require(sorted(a.namelist()) == sorted(b.namelist()), archive.name)
        for key in a.namelist():
            require(content(a.read(key)) == content(b.read(key)), key)
        print(len(a.namelist()), 'Gerber/drill/job files,', len(set(r['LCSC'] for r in rows)),
              'LCSC IDs,', dict(Counter(p['Layer'] for p in locations)))


def check_order(orig):
    """Match the 15-set purchasing list to the three individual BOMs."""
    with (orig.parent / 'Bedarf-15-Sets.csv').open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f, delimiter=';'))
    require(len(set(row['LCSC'] for row in rows)) == len(rows), 'duplicate purchasing rows')
    total = Counter()
    for (name, _), column, quantity in zip(jlc.BOARDS, ('15 Hauptplatinen', '45 ToF mit IR', '15 Linie'),
                                           (15, 45, 15), strict=True):
        expected = Counter()
        with (orig / (name + '_bom.csv')).open(newline='') as f:
            for part in csv.DictReader(f):
                expected[part['LCSC']] += quantity * len(part['Designator'].split(','))
        actual = Counter({r['LCSC']: int(r[column]) for r in rows})
        require(actual == expected, (name, actual - expected, expected - actual))
        total.update(expected)
    require({r['LCSC']: int(r['Gesamt ohne Reserve']) for r in rows} == dict(total), 'parts total')
    print(f'15 sets: {len(total)} different LCSC IDs and {sum(total.values())} parts')


def main():
    orig = Path(jlc.OUT)
    with tempfile.TemporaryDirectory() as work:
        tmp = Path(work)
        jlc.OUT = work
        boards = []
        for name, file in jlc.BOARDS:
            pcb = Path(file)
            check_cli(pcb, tmp)
            board = pcbnew.LoadBoard(file)
            boards.append(check_board(pcb, board))
            check_export(name, pcb, board, orig)
        check_interfaces(*boards)
        check_order(orig)
    print('All checks passed. Check component orientation and actual hardware separately.')


if __name__ == '__main__':
    main()
