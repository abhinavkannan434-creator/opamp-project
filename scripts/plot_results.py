#!/usr/bin/env python3
"""Plot nominal replay traces and rounded historical PVT observations."""
import argparse
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--traces", type=Path, default=ROOT / "results/final/nominal")
parser.add_argument("--output", type=Path, default=ROOT / "results/figures")
args = parser.parse_args()
args.output.mkdir(exist_ok=True, parents=True)
plt.rcParams.update({"svg.fonttype": "none", "font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.titleweight": "bold"})
BLUE, ORANGE = "#17618b", "#bb5b22"

def data(name):
    with (args.traces / name).open() as stream:
        return list(zip(*(tuple(map(float, s.split())) for s in stream if s.strip())))

def save(fig, name):
    path = args.output / f"{name}.svg"
    fig.savefig(path, bbox_inches="tight", metadata={"Date": None})
    path.write_text("\n".join(line.rstrip() for line in path.read_text().splitlines()) + "\n")
    plt.close(fig)

freq, gain = data("ac_mag_db.csv")
_, phase = data("ac_phase_deg.csv")
t, inp, _, out = data("transient.csv")
with (ROOT / "evidence/historical/dynamic_pvt_summary.csv").open() as stream:
    cases = list(csv.DictReader(stream))

fig, (a, b) = plt.subplots(2, 1, figsize=(7.4, 4.8), sharex=True, layout="constrained")
a.set_title("Nominal AC response · TT, 1.8 V, 27 °C, 20 pF", loc="left")
a.semilogx(freq, gain, color=BLUE); a.axhline(0, color="0.5", ls=":", lw=1)
a.set_ylabel("Magnitude (dB)")
b.semilogx(freq, phase, color=ORANGE); b.set_ylabel("Phase (°)"); b.set_xlabel("Frequency (Hz)")
for ax in (a, b):
    ax.grid(which="major", alpha=.2)
save(fig, "nominal-ac")

fig, ax = plt.subplots(figsize=(7.4, 3.6), layout="constrained")
ax.set_title("10 mV follower step · TT, 1.8 V, 27 °C, 20 pF", loc="left")
time = [x*1e6 for x in t]
ax.plot(time, inp, color=ORANGE, label="Input command", ls="--")
ax.plot(time, out, color=BLUE, label="Output")
ax.set(xlim=(4.75,8), xlabel="Time (µs)", ylabel="Voltage (V)")
ax.grid(alpha=.2); ax.legend(loc="lower right", frameon=False)
save(fig, "nominal-step")

fig, ax = plt.subplots(figsize=(7.4, 3.6), layout="constrained")
ax.set_title("54 historical PVT and load cases · 12 pF + 45 kΩ", loc="left")
for load, color, marker in (("20",BLUE,"o"),("100",ORANGE,"D")):
    sub = [r for r in cases if r["load_pf"] == load]
    ax.scatter([float(r["estimated_phase_margin_deg"]) for r in sub],
               [float(r["overshoot_pct"]) for r in sub], label=f"{load} pF",
               color=color, marker=marker, alpha=.72, edgecolors="white", linewidths=.4)
ax.axvline(60, color="0.5", ls=":", lw=1); ax.axhline(5, color="0.5", ls=":", lw=1)
ax.set(xlim=(58,110), ylim=(-.22,5.5), xlabel="Estimated phase margin (°)", ylabel="Overshoot (%)")
ax.grid(alpha=.2); ax.legend(loc="upper right", frameon=False, title="Load")
save(fig, "historical-pvt")
