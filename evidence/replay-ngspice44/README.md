# Fresh spot checks

These are separate from the historical ngspice 45.2 records. The nominal AC, follower transient, voltage-injection cross-check, TT low-supply, cold PVT spot checks at both loads, and DC mismatch seed 1058 were rerun with ngspice 44.2 and SKY130 model package commit `84a539fb024ab87ad9b46c9008c0deb298e250c0`. The expanded workflow generates full data under `results/final/`; only selected evidence is committed here.

The initial standalone Debian binary reported a missing global `spinit` file from its nonstandard installation location. The standard installation described in the README is not affected by that packaging issue. The selected circuit results are provided separately from the simulator startup message.
