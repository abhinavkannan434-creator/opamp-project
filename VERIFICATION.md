# Verification

The supplied netlist passed its structural checks for all eight MOS instances, dimensions, node connections, compensation and testbench includes. Both Bash scripts passed syntax checks. The baseline runner reported the expected missing-PDK error before provisioning.

Both original decks completed on Ubuntu under WSL using ngspice 45.2, the SKY130 typical corner at 27 °C, and model package commit `84a539fb024ab87ad9b46c9008c0deb298e250c0`. The output below comes from the supplied parser and simulator logs. The model files are downloaded separately.

| Metric | Baseline result |
| --- | --- |
| DC output for a 0.900 V input | 0.902197 V |
| End of transient after input rises to 0.910 V | 0.912252 V at 40 µs |
| Estimated 1% settling time | 0.9675 µs relative to the end of the input edge, using the parser’s late-window estimate |
| Gain at 10 Hz | 74.16 dB |
| 0 dB crossing | 4.01854 MHz |
| Phase at crossing | Approximately −159.8° |
| Candidate phase margin | 20.23° based on the provisional AC bench. The low-frequency phase was approximately +0.093° at 10 Hz. A dedicated loop-gain measurement is still needed. |

The AC sweep produced 801 rows and the transient produced 8,014. These are nominal baseline simulation results. The repository does not establish device-region margins, behavior across process corners, optimized RC compensation, or fabricated performance.

[DC and transient simulator log](evidence/dc.log.txt) · [AC simulator log](evidence/ac.log.txt) · [Beginner guide](PROJECT_GUIDE.md)
