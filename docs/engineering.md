# Engineering notes and verification

## Circuit and design changes

The NMOS differential pair M3/M7 compares the inputs. The PMOS current mirror M1/M8 converts the current difference into a first-stage voltage at `nfirst`. M2 provides the second gain stage against the M6 current sink. M4/M5 establish the differential-pair bias. The 10 µA reference is an external testbench source, not a self-contained bias generator.

| Devices | Baseline W/L (µm/µm) | Final W/L (µm/µm) |
| --- | --- | --- |
| M1/M8 | 1/1 | 3/1 |
| M4/M5 | 1.5/1 | 3/1 |
| M3/M7 | 10/0.5 | unchanged |
| M6 | 4/1 | unchanged |
| M2 | 12/0.5 | unchanged |

The [baseline core](../opamp_core.sp) uses 1.8 pF alone from `nfirst` to `out`. The [resized RC core](../opamp_rc.sp) inserts a resistor between `nfirst` and `ncomp` and a capacitor between `ncomp` and `out`. Historical subcircuit defaults remain intact (5 pF and 1 kΩ). The [final testbenches](../benches/) explicitly override them with 12 pF and 45 kΩ.

## Why these changes were made

1. **Baseline stability:** the capacitor-only circuit had useful gain but only about 20.2° estimated phase margin at the nominal load. Capacitor sweeps (1–12 pF, then 16–80 pF) explored the trade-off; an earlier 20 pF *compensation* setting gave about 53.2°. Compensation capacitance and external load capacitance are distinct.
2. **Series resistor and load:** exploratory series-R sweeps and 5–100 pF load sweeps showed that a favorable nominal response did not guarantee low ringing at larger loads. A series resistor changes the feedforward path through the Miller capacitor and can move a zero. This project did not independently extract the zero location.
3. **Bias and corner behavior:** a slow-process, low-supply screen exposed inadequate device headroom before resizing. Increasing M1/M8 and M4/M5 widths improved the tested operating point. The [rounded headroom summary](../evidence/historical/device_headroom_summary.csv) lists the minimum reported device margin at each condition, not all 216 raw device rows.
4. **Tuning decision:** a 12 pF / 35 kΩ design exceeded 5% overshoot in three of 18 screening cases, at 100 pF and high temperature (up to 6.35%). Focused retuning compared four combinations; 12 pF / 45 kΩ was selected and taken through the wider 54-case screen. This was an engineering selection, not proof of a global optimum.

Focused 100 pF tuning, historical worst observations across that subset:

| CCOMP / RZERO | Min. estimated PM | Max. overshoot | Worst 1% settling |
| --- | ---: | ---: | ---: |
| 12 pF / 40 kΩ | 78.28° | 4.21% | 1.7925 µs |
| 12 pF / 45 kΩ | 82.07° | 2.57% | 1.6775 µs |
| 16 pF / 35 kΩ | 80.47° | 2.79% | 2.0125 µs |
| 16 pF / 40 kΩ | 84.77° | 1.15% | 1.5875 µs |

## Measurement definitions

- **AC:** a 1 GΩ path restores the DC follower bias and a 10 µF capacitor holds the inverting input at AC common. Evaluate 10 Hz–1 GHz, 100 points/decade. Interpolate the descending 0 dB crossover on log frequency; the reported margin estimate is 180° plus the unwrapped phase at crossover. The nominal voltage-injection bench keeps DC feedback and uses an AC source in the feedback wire with the ratio `-V(out)/V(inn)`. It does not establish a rigorous return ratio for every corner.
- **Transient:** use a negative-feedback voltage follower. The rising step starts at 5.000 µs, ends at 5.010 µs, goes from 0.900 to 0.910 V and is observed through 40 µs. Settling means entry into the ±1% band around the final output, with no later exit in the recorded window. The historical nominal report used step **start**; the historical dynamic sweep used edge **end**. Overshoot is relative to the final output, not the command. Finite recording and DC offset affect interpretation.
- **PVT:** TT, SS and FF; 1.62, 1.80 and 1.98 V; −40, 27 and 125 °C; 20 and 100 pF. Historical gain spans 71.68–78.59 dB; worst 1% settling was 1.8225 µs from edge end. The [CSV](../evidence/historical/dynamic_pvt_summary.csv) is transcribed from the rounded terminal table, not a recovered raw simulator CSV.
- **Mismatch:** use `tt_mm` alone (local device mismatch, not global process variation), 0.900 V DC input and the final design at nominal supply, temperature and load. Seeds 1001–1100; historical mean +1.9917 mV, sample SD 5.0666 mV, range −11.7334 to +14.8742 mV, 92/100 within ±10 mV and 100/100 within ±20 mV. The [historical mismatch summary](../evidence/historical/mismatch_summary.csv) is included, but the original full 100-row data were not recovered. A fresh run regenerates traces and results, with simulator-version differences noted separately.
- **Experimental noise:** earlier integrated follower results at 10 Hz–1 MHz, –10 MHz and –100 MHz were 71.26, 95.62 and 104.15 µV RMS at the output, respectively. These preliminary runs had simulator conductance warnings and cannot serve as final noise specifications.

## Reproducibility

The archived testbenches use SKY130 model-package commit `84a539fb024ab87ad9b46c9008c0deb298e250c0`. After setup, compare it with `git -C models rev-parse HEAD`. If you want to test the archived version and the hashes differ, use a separate model checkout at that commit rather than overwriting local changes. Record the ngspice version alongside the model commit.

## Evidence scope

Historical results above were obtained in the original ngspice 45.2 workflow. The public baseline logs, final circuit and testbenches, rounded historical PVT and headroom rows, and separately labeled fresh rerun evidence are included where available. Exploratory tuning and provisional noise are preserved as selected results, not claimed as a complete raw archive. No DRC, LVS, layout extraction, fabricated measurements, or production qualification is represented.
