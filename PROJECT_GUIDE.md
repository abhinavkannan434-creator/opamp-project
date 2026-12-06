# Project guide

## Start here

An operational amplifier, or op-amp, compares two voltages. If the voltage at its positive input rises a little above the negative input, the intended response is for the output to rise. Connecting the output back to the negative input lets the circuit correct the difference. This connection is called **negative feedback**. In the unity-gain testbench, the output feeds directly back to the negative input, so it should follow the positive input once the circuit settles.

The project models the circuit at transistor level in ngspice. The reference is Figure 1 of a 2018 paper on a 180 nm amplifier. This project interprets its topology and transistor sizes for the SKY130 1.8 V transistor models. The process models and test conditions differ from the paper. [Gheorghe and Marin, 2018, Figure 1](https://www.wseas.org/multimedia/journals/circuits/2018/a425101-722.pdf)

## Follow the signal

1. **Bias current.** The testbench supplies a 10 µA reference to M4. M4 has its gate tied to its drain, so the reference current establishes a gate voltage at `ibias`. M5 and M6 share this voltage. M5 sets the input pair's tail current. M6 sinks current at the output. The actual branch currents depend on the transistor models and node voltages.
2. **Voltage comparison.** M3 and M7 share the tail current. Their gates sense `inn` and `inp`. A small difference between those voltages shifts current between the two transistors.
3. **First-stage gain.** M1 and M8 form a PMOS current mirror. M1 sets the gate voltage at `nmirror` and M8 feeds the `nfirst` branch. This converts the input pair's current imbalance into a voltage change at `nfirst`.
4. **Second-stage gain.** M2 responds to `nfirst` and pulls up at `out`. M6 pulls down at the same node. The balance of those currents and the output load determine the output response.
5. **Compensation.** The 1.8 pF Miller capacitor connects `nfirst` to `out`. It changes how the amplifier responds as frequency rises, which affects feedback stability and settling. The baseline uses a capacitor alone. It contains no series nulling resistor.

The core ports are `inp`, `inn`, `out`, `vdd`, `vss`, and `ibias`, in that order. The baseline uses a 1.8 V supply, 0 V ground, 0.9 V input bias, 10 µA reference, 1.8 pF compensation and 20 pF load at the typical process corner (`tt`). See the [original notes](BASELINE_NOTES.md) for all eight drain, gate, source and bulk connections and the device widths and lengths in micrometres.

## What each file does

| File | Purpose |
| --- | --- |
| `opamp_core.sp` | Reusable transistor circuit. Change `CCOMP` at the instance to study a different compensation capacitance. |
| `baseline_dc.cir` | Finds the unity follower's steady-state voltages, then raises the input from 0.900 to 0.910 V around 5 µs and simulates to 40 µs. |
| `baseline_ac.cir` | Holds the inverting input in a DC feedback loop through a 1 GΩ resistor and near AC ground through a capacitor to the bias reference. Sweeps from 10 Hz to 1 GHz at 100 points per decade. |
| `check_netlist.py` | Verifies the eight expected MOS instances, node map, sizes and compensation connection, plus testbench structure. |
| `setup_wsl.sh` | Installs ngspice, Python and Git in Ubuntu and downloads the third-party model package to `models/`. |
| `run_baseline.sh` | Checks inputs, runs both testbenches and collects simulator logs and data in `results/`. |
| `analyze_results.py` | Reads ngspice output, estimates 0 dB crossings with log-frequency interpolation and estimates settling against a late-window average. |
| `BASELINE_NOTES.md` | Original project notes, including transistor dimensions, setup context and verification gates. |

## Run the project and read the results

Clone this repository into Ubuntu or WSL Ubuntu. Use `python3 check_netlist.py` first. Run `bash setup_wsl.sh` if you need the tools and models. It uses sudo for system packages and clones the model files over the network. The exact model library the decks expect is `models/libs.tech/ngspice/sky130.lib.spice`. Then run `bash run_baseline.sh` and `python3 analyze_results.py`. Model files and generated results stay outside Git.

- **DC operating point.** Open `results/dc.log`. Check the input, output, bias, tail, mirror and first-stage voltages and verify that none of the relevant nodes are unexpectedly pinned to the supply rails. Confirm branch currents and device operating regions before interpreting gain. ngspice reports supply source current using its source sign convention.
- **AC gain and phase.** Read `results/ac.log`, `ac_mag_db.csv` and `ac_phase_deg.csv` inside `results/`. Gain is the output-to-input AC ratio in decibels. A 0 dB crossing means equal AC amplitudes. Phase shows how far the output leads or lags. The script's phase-margin number is a candidate based on the observed phase at that crossing. Confirm low-frequency sign, feedback polarity and loop-gain measurement before reporting it as a stability result.
- **Transient response.** Plot input and output in `results/transient.csv`. A step gives a direct view of overshoot, ringing and settling. The script uses the late-window average as the target and checks a band of ±1% of the measured swing. A finite record and a plausible late-time steady state are needed for that estimate.
- **Troubleshooting.** A missing PDK message means the model library is absent at the expected path. Missing subcircuit or parse errors indicate that model loading must be corrected before interpreting results. Read both logs even if output files exist. A missing 0 dB crossing or unsettled output can be a real finding, so retain the setup and logs when comparing runs.

## What this repository demonstrates

The circuit translation, written device map, DC/AC/transient testbenches, structural verification and analysis scripts are in the repository. The structural checker passed for all eight MOS instances. Both Bash scripts passed syntax checks. See [verification](VERIFICATION.md) for the ngspice execution outcome.

This snapshot covers the baseline circuit. It does not contain a separate optimized RC compensation variant, fabrication data, extracted layout, corner sweeps or measured silicon. Keep the baseline as a controlled reference when comparing a future compensation variant. Change one parameter at a time and record the model revision, test conditions, raw logs and outputs.
