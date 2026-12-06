#!/usr/bin/env python3
"""Analyze ONLY real outputs created by ngspice. Never fabricates results."""
from pathlib import Path
import math
p=Path(__file__).parent/'results'
def read_data(name):
    f=p/name
    if not f.exists(): raise FileNotFoundError(f'Missing {f}; run bash run_baseline.sh first')
    out=[]
    for line in f.read_text().splitlines():
        try: out.append([float(x) for x in line.split()])
        except ValueError: pass
    if not out: raise ValueError(f'No numeric samples in {f}')
    return out
mag=read_data('ac_mag_db.csv'); phase=read_data('ac_phase_deg.csv')
if len(mag)!=len(phase): raise ValueError('AC files have different lengths')
freq=[r[0] for r in mag]; gain=[r[1] for r in mag]; ph=[r[1] for r in phase]
print('AC samples:',len(freq))
print('Gain at minimum simulated frequency:',f'{gain[0]:.4g} dB at {freq[0]:.4g} Hz')
crossings=[]
for i in range(len(freq)-1):
    if (gain[i]>=0 and gain[i+1]<0) or (gain[i]<=0 and gain[i+1]>0):
        a=(0-gain[i])/(gain[i+1]-gain[i]); lg=math.log10(freq[i])+a*(math.log10(freq[i+1])-math.log10(freq[i]))
        phase_i=ph[i]+a*(ph[i+1]-ph[i])
        # Relative to phase near DC; require conventional negative feedback sign.
        crossings.append((10**lg,phase_i))
if not crossings:
    print('No 0-dB gain crossing found: cannot establish unity gain frequency or phase margin.')
else:
    for f, phase_deg in crossings:
        print(f'0-dB crossing: {f:.6g} Hz; phase at crossing (unwrapped): {phase_deg:.4g} deg')
        print(f'Candidate PM = {180+phase_deg:.4g} deg ONLY if low-frequency gain phase ~0 deg and negative-feedback polarity is verified.')
trans=read_data('transient.csv')
# wrdata contains time/input/time/output (when multiple columns)
t= [r[0] for r in trans]
y= [r[-1] for r in trans]
print(f'Transient: {len(trans)} samples; Vout initial={y[0]:.6g} V; last={y[-1]:.6g} V')
pre=[v for tt,v in zip(t,y) if 4e-6 <= tt < 4.9e-6]
post=[v for tt,v in zip(t,y) if tt>=35e-6]
if pre and post:
    a=sum(pre)/len(pre); b=sum(post)/len(post); swing=abs(b-a)
    print(f'Pre-step output ~{a:.6g} V; late output ~{b:.6g} V; output change={swing:.6g} V')
    if swing>=1e-4:
        tol=0.01*swing
        idx=[i for i,(tt,v) in enumerate(zip(t,y)) if tt>=5.01e-6 and abs(v-b)>tol]
        settle=(t[idx[-1]+1]-5.01e-6) if idx and idx[-1]+1<len(t) else (0.0 if not idx else None)
        print('1% settling time estimate:', 'not reached in simulated interval' if settle is None else f'{settle*1e6:.6g} us')
        print('Check that the late output has reached steady state before trusting this estimate.')
