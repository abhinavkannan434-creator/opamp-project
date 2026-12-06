# Historical ngspice 45.2 evidence

- `dynamic_pvt_summary.csv`: rounded values transcribed from the 54 final 45 kΩ dynamic runs. One row per process/supply/temperature/load case.
- `device_headroom_summary.csv`: the minimum reported device margin in each of the 27 resized-circuit operating-point conditions. The original screen covered eight devices per condition; this CSV does not contain all 216 raw readings.
- `mismatch_summary.csv`: aggregate from the historic 100-seed local-mismatch run, including the worst-seed repeat. This is not a fabricated 100-row sample file. Use the runner to generate a fresh full distribution.

See the [engineering notes](../../docs/engineering.md) for conditions, limitations and selected exploratory results. The separate [replay folder](../replay-ngspice44/) labels newer runs by simulator version.
