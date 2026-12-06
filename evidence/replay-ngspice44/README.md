# Fresh ngspice 44.2 verification

This replay is separate from the historical ngspice 45.2 evidence. It used the published final 12 pF / 45 kΩ netlist and the original SKY130 model-package commit `84a539fb024ab87ad9b46c9008c0deb298e250c0`. These are schematic-level simulated results, not measured silicon.

| Evidence | Replay outcome |
| --- | --- |
| [Nominal and injection](nominal_summary.csv) | 75.71 dB at 10 Hz; 4.9328 MHz unity gain; 97.65° estimated phase margin; 1.6675 µs to 1% from step start. Voltage-injection estimate: 97.72°. |
| [All dynamic cases](pvt_summary.csv) | 54/54 completed and met the historical screening gates. Minimum estimated phase margin: 82.071°; maximum overshoot: 2.567%; maximum 1% settling from edge end: 1.8225 µs. |
| [Mismatch per seed](mismatch_per_seed.csv) and [statistics](mismatch_statistics.csv) | 100/100 sample runs completed with zero warnings. 92/100 were within ±10 mV. Seed 1058 repeated at +14.8742 mV. Seeds 101 and 1058 repeats are not included in the sample statistics. |

## Full-library cross-check and faster replay

The full-library nominal and voltage-injection traces were reproduced first. Several full-library PVT processes timed out under concurrency in this environment, so the complete matrix was rerun with a smaller set of model includes. The [replay helper](replay_two_device.py) selects the original 1.8 V NMOS and PMOS model and mismatch entries plus the common model options from the same package and revision. It does not change model parameters, netlists, test conditions or seeds. It omits models not instantiated in this design.

The two-device nominal waveforms and all 21 completed overlapping full-library AC/transient cases matched byte for byte. All 22 overlapping mismatch runs matched the original full-library printed input, output and current-mirror node voltages. All 54 final PVT records agreed with the 45.2 archived values at their printed precision; the mismatch run reproduced the recorded summary and repeat values.

Use the [normal full-library runner](../../scripts/run_final.py) for the original workflow. To replay the faster variant from the repository root with ngspice and the pinned model package installed:

```bash
python3 evidence/replay-ngspice44/replay_two_device.py nominal
python3 evidence/replay-ngspice44/replay_two_device.py pvt
python3 evidence/replay-ngspice44/replay_two_device.py mismatch
```

The helper writes to `results/final_two_device/`. Historical data, including the separate device-headroom screen, remain in [the historical evidence folder](../historical/). The device-headroom and preliminary noise studies were not part of this fresh replay.
