#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
test -f models/libs.tech/ngspice/sky130.lib.spice || { echo 'PDK missing: run bash setup_wsl.sh first'; exit 2; }
python3 check_netlist.py
mkdir -p results
ngspice -b baseline_dc.cir -o results/dc.log
ngspice -b baseline_ac.cir -o results/ac.log
for name in transient.csv ac_mag_db.csv ac_phase_deg.csv; do
  if [ -f "$name" ]; then mv -f "$name" results/; fi
done
printf 'Logs and data (if produced): %s/results\n' "$PWD"
if grep -iE 'fatal error|unknown subckt|singular matrix|timestep too small|no convergence|error:' results/*.log; then
 printf 'Review simulation warnings/errors above before trusting any values.\n'
fi
