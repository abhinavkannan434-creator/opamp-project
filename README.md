# Two-stage CMOS operational amplifier in SKY130

This project turns a published two-stage amplifier circuit into an eight-transistor SKY130 SPICE model, with scripts to check its connections, simulate it, and interpret the outputs. Start with the [complete beginner guide](PROJECT_GUIDE.md). The [original project notes](BASELINE_NOTES.md) document the transistor dimensions and baseline assumptions.

## Quick start

In Ubuntu or Ubuntu on WSL, from the project directory:

```bash
python3 check_netlist.py
bash setup_wsl.sh
bash run_baseline.sh
python3 analyze_results.py
```

The first command checks the source without a PDK. The setup script installs dependencies and downloads the SKY130 models separately. See the guide for the actual verification results and their limits.
