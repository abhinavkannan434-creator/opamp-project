#!/usr/bin/env python3
"""Static checks only — these do NOT validate SPICE electrical behavior."""
from pathlib import Path
import re
p=Path(__file__).parent
s=(p/'opamp_core.sp').read_text()
expected={
 'XM1': ('nmirror','nmirror','vdd','vdd','pfet','1','1'),
 'XM8': ('nfirst','nmirror','vdd','vdd','pfet','1','1'),
 'XM3': ('nmirror','inn','ntail','vss','nfet','10','0.5'),
 'XM7': ('nfirst','inp','ntail','vss','nfet','10','0.5'),
 'XM4': ('ibias','ibias','vss','vss','nfet','1.5','1'),
 'XM5': ('ntail','ibias','vss','vss','nfet','1.5','1'),
 'XM6': ('out','ibias','vss','vss','nfet','4','1'),
 'XM2': ('out','nfirst','vdd','vdd','pfet','12','0.5'),
}
for k,(d,g,src,bulk,t,w,l) in expected.items():
    pat=rf'(?mi)^{k}\s+{d}\s+{g}\s+{src}\s+{bulk}\s+sky130_fd_pr__{t}_01v8\s+w={w}\s+l={l}\s*$'
    assert re.search(pat,s),f'ERROR: missing/changed {k}'
assert len(re.findall(r'(?mi)^XM\d+\s',s))==8
assert re.search(r'(?mi)^C_MILLER\s+nfirst\s+out\s+\{CCOMP\}',s)
for f in ['baseline_dc.cir','baseline_ac.cir']:
    deck=(p/f).read_text()
    assert 'XAMP inp ' in deck and '.lib "models/libs.tech/ngspice/sky130.lib.spice" tt' in deck
print('PASS: 8 MOS instances, schematic node map, widths/lengths, compensation and testbench includes match the project specification.')
print('NOT TESTED: PDK installation, ngspice parsing, bias operating regions, simulation plots or numerical performance.')
