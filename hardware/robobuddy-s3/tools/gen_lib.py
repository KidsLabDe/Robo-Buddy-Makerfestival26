#!/usr/bin/env python3
"""Projektbibliothek robobuddy-s3.kicad_sym.

FS8205A und TPS61023 kommen unverändert aus dem Powerboard, dazu das Mikrofon.

    python3 hardware/robobuddy-s3/tools/gen_lib.py
"""
import copy
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
sys.path.append(os.path.join(PROJ, '..', 'powerboard', 'tools'))   # only for sexp.py; local modules first

import gen_lib as pb  # noqa: E402
from sexp import Sym, dump, find, find1, parse  # noqa: E402


def mp34dt05():
    # Pinout laut ST DS12470 (MP34DT05-A), Tabelle 1
    pins = [
        pb.pin('power_in', '1', 'VDD', 0, 7.62, 270),
        pb.pin('input', '2', 'LR', -10.16, 0, 0),
        pb.pin('input', '3', 'CLK', -10.16, -2.54, 0),
        pb.pin('output', '4', 'DOUT', 10.16, 0, 180),
        pb.pin('power_in', '5', 'GND', 0, -7.62, 90),
    ]
    return pb.symbol('MP34DT05-A', 'U', 'robobuddy-s3:ST_HCLGA-4LD_3x4mm', 'https://www.st.com/resource/en/datasheet/mp34dt05-a.pdf',
                     'MEMS-Mikrofon PDM, Schall von oben (ST). Pinout laut Datenblatt Tab. 1: '
                     '1 VDD, 2 LR, 3 CLK, 4 DOUT, 5 GND (Ring). LR an GND = Daten bei fallender Flanke',
                     (-7.62, 5.08, 7.62, -5.08), pins)


def lm66100_oring():
    """LM66100 fuer die zweite ideale Diode: VOUT als passiv, damit ERC zwei
    zusammengeschaltete Ausgaenge (ORing, gewollt) nicht als Fehler meldet."""
    tree = parse(open('/usr/share/kicad/symbols/Power_Management.kicad_sym', encoding='utf-8').read())
    s = copy.deepcopy({x[1]: x for x in find(tree, 'symbol')}['LM66100DCK'])
    s[1] = 'LM66100_ORing'
    for sub in find(s, 'symbol'):
        sub[1] = sub[1].replace('LM66100DCK', 'LM66100_ORing')
        for pn in find(sub, 'pin'):
            if find1(pn, 'number')[1] == '6':
                pn[1] = Sym('passive')
    return s


def tlv757_dyd():
    # TI TLV757P, table 4-1. The bottom pad shares the GND pin number.
    pins = [
        pb.pin('power_in', '1', 'IN', -10.16, 2.54, 0),
        pb.pin('power_in', '2', 'GND/EP', 0, -7.62, 90),
        pb.pin('input', '3', 'EN', -10.16, -2.54, 0),
        pb.pin('no_connect', '4', 'NC', 10.16, -2.54, 180),
        pb.pin('power_out', '5', 'OUT', 10.16, 2.54, 180),
    ]
    return pb.symbol('TLV75733PDYD', 'U', 'robobuddy-s3:TI_DYD0005A',
                     'https://www.ti.com/lit/ds/symlink/tlv757p.pdf',
                     '3.3 V LDO, DYD thermal pad tied to GND',
                     (-7.62, 5.08, 7.62, -5.08), pins)


def write_symbols():
    lib = [Sym('kicad_symbol_lib'), [Sym('version'), 20231120], [Sym('generator'), 'gen_lib.py'],
           [Sym('generator_version'), '1'], pb.fs8205a(), pb.tps61023(), mp34dt05(), lm66100_oring(), tlv757_dyd()]
    with open(os.path.join(PROJ, 'robobuddy-s3.kicad_sym'), 'w', encoding='utf-8') as f:
        f.write(dump(lib) + '\n')


if __name__ == '__main__':
    write_symbols()
