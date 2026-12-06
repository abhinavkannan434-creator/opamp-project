#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
sudo apt-get update
sudo apt-get install -y ngspice git python3
if [ ! -e models/libs.tech/ngspice/sky130.lib.spice ]; then
  git clone https://github.com/chrisklaus83188/sky130-ngspice-models.git models
fi
test -f models/libs.tech/ngspice/sky130.lib.spice
python3 check_netlist.py
ngspice --version
printf '\nSetup complete. Run: bash run_baseline.sh\n'
