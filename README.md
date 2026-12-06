# Two-stage CMOS op-amp in SKY130

A transistor-level analog design project: adapt an eight-MOSFET amplifier to SKY130, identify why the baseline struggles with feedback, and validate a resized, series-RC-compensated design in ngspice.

**Final design:** 12 pF Miller capacitor in series with 45 kΩ, nominally driving 20 pF from a 1.8 V supply. This is **schematic-level simulation**, not layout, tape-out, or measured silicon.

![Signal path and series compensation](docs/signal-path.svg)

## Results

Historical nominal simulations use the typical SKY130 corner, 27 °C, 10 µA reference current and 20 pF output load.

| Metric | Baseline | Final RC design |
| --- | ---: | ---: |
| Gain at 10 Hz | 74.16 dB | 75.71 dB |
| Descending unity-gain crossing | 4.0185 MHz | 4.9328 MHz |
| Estimated unity-feedback phase margin | 20.23° | 97.65° |
| Overshoot on the 10 mV follower step | Not used for comparison | 0.00% at reported precision |
| Time to settle within 1% of the final output step | See baseline timing convention | 1.6675 µs from step start |
| Final follower tracking error at 0.910 V input | +2.252 mV | +1.431 mV |

- **Stability cross-check:** nominal voltage injection estimated 97.72° at 4.9218 MHz. This is a useful cross-check, not a full bidirectional return-ratio measurement.
- **Dynamic corners:** 54 historical AC/step cases across TT, SS, FF, three supplies, three temperatures and two loads. All met the exploratory ≥60° estimated phase margin and ≤5% overshoot gates. The worst observed values were 82.07° estimated margin and 2.57% overshoot.
- **Device screen:** 216 operating-point device checks across 27 conditions; minimum reported saturation headroom was 58.73 mV.
- **Local mismatch:** 100/100 historical DC runs completed; 92/100 were within ±10 mV. Seed 1058 repeated at +14.8742 mV. Sample counts are not a production yield estimate.

## Plots

![Nominal AC gain and phase](docs/figures/nominal-ac.svg)

[Nominal step response](docs/figures/nominal-step.svg) · [Historical PVT scatter plot](docs/figures/historical-pvt.svg) · [Historical mismatch histogram](docs/figures/historical-mismatch.png) · [Fresh replay evidence](evidence/replay-ngspice44/)

## Reproduce the simulations

Ubuntu or Ubuntu on WSL, from a clone of this repository:

```bash
bash setup_wsl.sh
python3 check_netlist.py
bash run_baseline.sh
python3 scripts/run_final.py nominal
python3 scripts/run_final.py pvt
python3 scripts/run_final.py mismatch
```

The SKY130 model files are downloaded separately. Simulation logs and generated traces go under the ignored `results/` directory. Sweep commands can take several minutes; use `--jobs 4` if your machine has sufficient memory and CPU. To generate figures from the nominal replay, install Python Matplotlib and run `python3 scripts/plot_results.py`.

Start with [the engineering write-up](docs/engineering.md) for sizing, compensation trade-offs, analysis definitions and evidence provenance. See also [baseline verification](VERIFICATION.md), the [baseline setup guide](PROJECT_GUIDE.md), and the [historical rounded PVT rows](evidence/historical/dynamic_pvt_summary.csv).

The starting topology is adapted from [Gheorghe and Marin, 2018, Fig. 1](https://www.wseas.org/multimedia/journals/circuits/2018/a425101-722.pdf). This is an independent SKY130 adaptation, not a reproduction of their 180 nm process or measured results.
