# Verification

| Check | Result |
| --- | --- |
| `python3 check_netlist.py` | PASS. Eight MOS instances, expected node map, widths and lengths, compensation connection and testbench includes. |
| `bash -n setup_wsl.sh` and `bash -n run_baseline.sh` | PASS in Ubuntu on WSL. |
| Baseline preflight without models | Correctly stopped with the missing-PDK message. |
| Model provisioning | Downloaded the referenced third-party model repository at commit `84a539fb024ab87ad9b46c9008c0deb298e250c0`. The PDK stays outside this repository. |
| Electrical performance | No validated result available at publication. ngspice 45.2 started the DC deck with the downloaded model library. No gain, phase-margin or settling figures are asserted here. |

The initial supplied project described structural verification only. The table records the checks run for this publication. See [the guide](PROJECT_GUIDE.md) for what each bench measures and how to interpret it.
