# Gheorghe–Marin two-stage CMOS op-amp — SKY130 adaptation

**Status:** Figure-1 connectivity statically checked. **No electrical simulation has been executed in the preparation environment.** No performance numbers are claimed.

## Source and scope
Alexandru Gabriel Gheorghe and Mihai Eugen Marin, *Two Stage Op-Amp Design Verification and Optimization by Symbolic Computation*, WSEAS Transactions on Circuits and Systems 17 (2018), Fig. 1, p. 181: https://www.wseas.org/multimedia/journals/circuits/2018/a425101-722.pdf

This is a **topology/dimension interpretation** of Fig. 1 using SKY130 1.8 V transistor models. It is **not** an exact reproduction of the original 180 nm foundry simulation. The original PDK is not distributed with the paper.

## Exact transistor map (interpreted from Figure 1)

| Instance | Type | Drain | Gate | Source | Bulk | W (um) | L (um) | Function |
|---|---|---|---|---|---|---:|---:|---|
| M1 | PMOS | nmirror | nmirror | vdd | vdd | 1 | 1 | diode load |
| M8 | PMOS | nfirst | nmirror | vdd | vdd | 1 | 1 | mirrored load |
| M3 | NMOS | nmirror | inn | ntail | vss | 10 | 0.5 | negative input |
| M7 | NMOS | nfirst | inp | ntail | vss | 10 | 0.5 | positive input |
| M4 | NMOS | ibias | ibias | vss | vss | 1.5 | 1 | diode bias device |
| M5 | NMOS | ntail | ibias | vss | vss | 1.5 | 1 | differential-pair tail current |
| M6 | NMOS | out | ibias | vss | vss | 4 | 1 | output current sink |
| M2 | PMOS | out | nfirst | vdd | vdd | 12 | 0.5 | second gain stage |

Miller capacitor **C_MILLER = 1.8 pF** from `nfirst` to `out`, with baseline CLOAD = 20 pF. The paper's schematic does NOT specify the supply/bias current values in Fig. 1 clearly enough to assume they are 1.8 V and 10 uA; those are our explicit SKY130 **starting assumptions**. Ground = 0 V; input DC = 0.9 V. 1.8 V is a nominal supply for the selected SKY130 devices.

**Structural checks done:** M1 and M4 diode-connected; M1/M8 gates common; M3/M7 share `ntail`; M5/M6 mirror M4; M2 and M6 meet at `out`; compensation connects `nfirst` and `out`; bulk ties use supply rails. See `check_netlist.py`.

**NOT verified:** transistor inversion/saturation, branch currents, output DC rail headroom, loop stability, gain, phase margin, transient settling, power. Those require running ngspice with the actual SKY130 PDK.

## Windows installation (Windows 10/11 with WSL2 recommended)

1. Open **PowerShell as Administrator**:
   ```powershell
   wsl --install -d Ubuntu
   ```
   Reboot if Windows requests it, then open **Ubuntu**, complete the Linux username/password setup.
2. Download and extract `opamp_project.zip` into your Windows **Downloads** directory. In Ubuntu, navigate to the extracted folder (`/mnt/c/Users/<YOUR_WINDOWS_USER>/Downloads/opamp_project`); optionally move the folder to your Linux home for faster simulations.
3. In Ubuntu:
   ```bash
   cd /mnt/c/Users/<YOUR_WINDOWS_USER>/Downloads/opamp_project
   bash setup_wsl.sh
   bash run_baseline.sh
   python3 analyze_results.py
   ```
4. Review `results/dc.log` and `results/ac.log`. Do not use any reported metrics unless ngspice finishes without model/parser/convergence errors and output DC values are plausible.

`setup_wsl.sh` installs ngspice, Python, git via Ubuntu package manager and clones a redistribution of `open_pdks`-processed SKY130 model files at https://github.com/chrisklaus83188/sky130-ngspice-models . The repository identifies original open_pdks build `b344c97eacc2aaf8e14ae7e43e2e9dc0871de2c0`. The package is free but is a third-party packaging of foundry models; for production work prefer your own reproducible official `open_pdks` or `ciel` installation.

## Files
- `opamp_core.sp`: eight-MOS transistor level subcircuit; `CCOMP` is parameterized.
- `baseline_dc.cir`: unity-follower DC check and 10 mV step response; writes `transient.csv`.
- `baseline_ac.cir`: DC closed-loop bias / AC open-loop amplifier test; writes gain and phase files.
- `check_netlist.py`: checks node map, device sizes, and top-level netlist structure only.
- `analyze_results.py`: parses ngspice outputs and estimates gain crossing and settling time (with caveats).
- `run_baseline.sh`: runs both SPICE testbenches and captures actual simulator logs.
- `setup_wsl.sh`: environment setup.

## Key validation gates before optimization
1. **Check model loading:** confirm none of the logs say missing model, unknown subcircuit or syntax error.
2. **Check DC biases:** expected VDD = 1.8 V, VCM = 0.9 V. Check `v(ibias)`, `v(xamp.ntail)`, `v(xamp.nfirst)`, and `v(out)` are finite/in range. Gate-source voltages and overdrives must be checked before assuming MOS devices are saturated.
3. **Check feedback polarity:** the Fig.1 input `inp` must give positive output response in the intended low-frequency small-signal path; analyze `ac_phase_deg.csv`.
4. **Check open-loop AC method:** `RDC` + `CAC` biases the open-loop testbench in a closed DC loop and isolates at AC. This is a **provisional** approach, not a verified loop-gain measurement of a loaded feedback circuit. Confirm frequency decade, unity crossing, and sign before reporting PM.
5. **Check closed-loop dynamics:** the 10 mV step should stay within headroom and eventually settle. If not, revise bias and/or design and document changes explicitly.
6. **Report only measured values:** compare original paper's published results only qualitatively across the 180-nm to SKY130 technology change.

## MCP integration
MCP is an orchestration layer, not a simulator. A local AI agent with a safe shell execution tool can invoke `bash run_baseline.sh` and `python3 analyze_results.py`, read logs, then make parameter updates and re-run. Do **not** let an agent overwrite the original baseline or report performance before validation. No MCP server is included in this package and none is required for initial physical verification.
