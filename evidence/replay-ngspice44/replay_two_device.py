#!/usr/bin/env python3
"""Replay with the two used SKY130 transistor model families; the full PDK runner is unchanged."""
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))
import run_final as runner

runner.OUT = ROOT / 'results' / 'final_two_device'
runner.OUT.mkdir(parents=True, exist_ok=True)
pdklib = runner.MODEL.parent
corners = pdklib / 'corners'
local_lib = runner.OUT / 'two_device.lib.spice'
lines = []
for mode in ('tt', 'ss', 'ff', 'tt_mm'):
    source = corners / f'{mode[:2]}.spice'
    lines += [f'.lib {mode}', f'.param mc_mm_switch={int(mode.endswith("_mm"))}',
              '.param mc_pr_switch=0']
    includes = [line.split('"')[1] for line in source.read_text().splitlines()
                if line.startswith('.include') and any(part in line for part in
                    ('__nfet_01v8__', '__pfet_01v8__', '../all.spice'))]
    if len(includes) != 5:
        raise ValueError(f'Unexpected model list in {source}; use the documented PDK revision')
    for relative in includes:
        target = (corners / relative).resolve()
        if not target.is_file():
            raise FileNotFoundError(target)
        lines.append(f'.include "{target}"')
    lines.append(f'.endl {mode}')
local_lib.write_text('\n'.join(lines) + '\n')

full_run = runner.run
def run(exe, folder, name, deck, generated=()):
    old = 'models/libs.tech/ngspice/sky130.lib.spice'
    if deck.count(old) != 1:
        raise ValueError('Expected exactly one full-PDK reference in deck')
    return full_run(exe, folder, name, deck.replace(old, str(local_lib)), generated)

runner.run = run
os.environ.setdefault('OMP_NUM_THREADS', '1')
sys.exit(runner.main())
