#!/usr/bin/env python3
"""Quick top/bottom pictures of the board (copper, courtyards, fab, edge)."""
import os, subprocess, sys
PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PCB = os.path.join(PROJ, 'robobuddy-s3.kicad_pcb')
out = sys.argv[1] if len(sys.argv) > 1 else '/tmp'
for side, layers in (('top', 'F.Cu,F.Fab,F.CrtYd,F.SilkS,Edge.Cuts'), ('bottom', 'B.Cu,B.Fab,B.CrtYd,B.SilkS,Edge.Cuts')):
    svg = os.path.join(out, f'{side}.svg')
    cmd = ['kicad-cli', 'pcb', 'export', 'svg', '--mode-single', '--fit-page-to-board', '--exclude-drawing-sheet',
           '-l', layers, '-o', svg, PCB]
    if side == 'bottom':
        cmd.insert(4, '--mirror')
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run(['rsvg-convert', '-w', '1100', '-b', 'white', svg, '-o', svg[:-4] + '.png'], check=True)
    print(svg[:-4] + '.png')
