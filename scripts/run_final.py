#!/usr/bin/env python3
"""Replay the schematic-level 12 pF / 45 kΩ verification in ngspice."""
import argparse
import csv
from concurrent.futures import ThreadPoolExecutor
from itertools import product
import math
from pathlib import Path
import re
import shutil
import statistics
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "final"
MODEL = ROOT / "models" / "libs.tech" / "ngspice" / "sky130.lib.spice"
NUMBER = r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?"
FATAL = re.compile(r"(?im)^\s*(?:fatal\b|error\b)|timestep too small|no convergence")


def text(bench):
    return (ROOT / "benches" / f"final_{bench}.cir").read_text()


def case_folder(folder):
    folder.mkdir(parents=True, exist_ok=True)
    model = folder / "models"
    if not model.is_symlink() and not model.exists():
        model.symlink_to(ROOT / "models", target_is_directory=True)
    if model.resolve() != (ROOT / "models").resolve():
        raise ValueError(f"{model} does not point to this repository's models")
    shutil.copyfile(ROOT / "opamp_rc.sp", folder / "opamp_rc.sp")


def run(exe, folder, name, deck, generated=()):
    for item in generated:
        (folder / item).unlink(missing_ok=True)
    deck_path = folder / f"{name}.cir"
    deck_path.write_text(deck)
    log = folder / f"{name}.log"
    log.unlink(missing_ok=True)
    process = subprocess.run(
        [exe, "-b", "-o", log.name, deck_path.name],
        cwd=folder, capture_output=True, text=True, timeout=180,
    )
    contents = log.read_text(errors="replace") if log.exists() else ""
    if process.returncode or not contents or FATAL.search(contents + process.stderr):
        raise ValueError(f"ngspice failed in {log}: {process.stderr.strip() or 'inspect the log'}")
    for item in generated:
        path = folder / item
        if not path.is_file() or path.stat().st_size == 0:
            raise ValueError(f"ngspice did not produce {path}")
    return contents


def points(path, columns):
    rows = [tuple(map(float, s.split())) for s in path.read_text().splitlines() if s.strip()]
    if len(rows) < 2 or any(
        len(row) != columns or not all(map(math.isfinite, row)) for row in rows
    ):
        raise ValueError(f"invalid waveform data in {path}")
    if any(a[0] > b[0] for a, b in zip(rows, rows[1:])):
        raise ValueError(f"unordered waveform in {path}")
    return rows


def ac_metrics(folder, mag_name, phase_name):
    mag = points(folder / mag_name, 2)
    phase = points(folder / phase_name, 2)
    if [row[0] for row in mag] != [row[0] for row in phase]:
        raise ValueError("AC magnitude and phase grids differ")
    if len(mag) != 801 or not math.isclose(mag[0][0], 10) or not math.isclose(mag[-1][0], 1e9):
        raise ValueError("incomplete AC sweep")
    for i, ((f1, d1), (f2, d2)) in enumerate(zip(mag, mag[1:])):
        if d1 >= 0 > d2:
            weight = d1 / (d1 - d2)
            hz = 10 ** (math.log10(f1) + weight * (math.log10(f2) - math.log10(f1)))
            cross_phase = phase[i][1] + weight * (phase[i + 1][1] - phase[i][1])
            return dict(gain_at_10_hz_db=mag[0][1], unity_gain_hz=hz,
                        crossover_phase_deg=cross_phase, phase_margin_est_deg=180 + cross_phase)
    raise ValueError("no descending 0 dB crossing")


def transient_metrics(folder):
    rows = points(folder / "transient.csv", 4)
    if any(a != b for a, _, b, _ in rows) or rows[-1][0] < 39.999e-6:
        raise ValueError("invalid or incomplete transient waveform")
    before = next(row[3] for row in reversed(rows) if row[0] < 5e-6)
    final = rows[-1][3]
    swing = final - before
    if swing <= 0:
        raise ValueError("no positive output step")
    post = [(t, out) for t, _, _, out in rows if t >= 5.01e-6]
    last_bad = max((i for i, (_, out) in enumerate(post) if abs(out - final) > .01 * swing),
                   default=-1)
    if last_bad + 1 == len(post):
        raise ValueError("transient did not settle")
    settled = post[last_bad + 1][0]
    return dict(pre_step_output_v=before, final_output_v=final,
                tracking_error_mv=1000 * (final - rows[-1][1]),
                overshoot_pct=max(0.0, 100 * (max(out for _, out in post) - final) / swing),
                settling_from_start_us=1e6 * (settled - 5e-6),
                settling_from_end_us=1e6 * (settled - 5.01e-6))


def case_deck(bench, corner, voltage, temp, load):
    deck = text(bench)
    changes = [
        (r'(\.lib "[^"]+" )tt\b', rf'\g<1>{corner}'),
        (r'\bVDDVAL=1\.8\b', f"VDDVAL={voltage:.2f}"),
        (r'(?m)^\.temp 27$', f".temp {temp}"),
        (r'\bCLOAD=20p\b', f"CLOAD={load}p"),
    ]
    for pattern, replacement in changes:
        deck, count = re.subn(pattern, replacement, deck)
        if count != 1:
            raise ValueError(f"expected one {pattern!r} in {bench} deck, found {count}")
    return deck


def dynamic(exe, folder, corner="tt", voltage=1.8, temp=27, load=20):
    case_folder(folder)
    ac_names = ("ac_mag_db.csv", "ac_phase_deg.csv")
    run(exe, folder, "ac", case_deck("ac", corner, voltage, temp, load), ac_names)
    run(exe, folder, "transient", case_deck("transient", corner, voltage, temp, load),
        ("transient.csv",))
    return ac_metrics(folder, *ac_names) | transient_metrics(folder)


def mismatch(exe, folder, seed):
    case_folder(folder)
    deck, count = re.subn(r"(?m)^\.option seed=1058$", f".option seed={seed}", text("mismatch"))
    if count != 1:
        raise ValueError("seed option not found")
    log = run(exe, folder, "mismatch", deck)

    def voltage(node):
        match = re.search(rf"(?m)^v\({re.escape(node)}\)\s*=\s*({NUMBER})", log)
        if not match:
            raise ValueError(f"missing v({node}) in {folder / 'mismatch.log'}")
        return float(match[1])

    vin, vout = voltage("inp"), voltage("out")
    return dict(vin_v=vin, vout_v=vout, tracking_error_mv=1000 * (vout - vin),
                nmirror_v=voltage("xamp.nmirror"),
                warning_count=len(re.findall(r"(?im)^\s*warning\b", log)))


def save(path, rows):
    fields = list(dict.fromkeys(key for row in rows for key in row))
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("nominal", "pvt", "mismatch"))
    parser.add_argument("--ngspice", default="ngspice", help="ngspice executable or path")
    parser.add_argument("--jobs", type=int, choices=range(1, 5), default=1,
                        help="independent simulator processes for PVT and mismatch")
    args = parser.parse_args()
    exe = shutil.which(args.ngspice)
    if not exe:
        parser.error(f"ngspice executable not found: {args.ngspice}")
    exe = str(Path(exe).resolve())
    if not MODEL.is_file():
        parser.error(f"SKY130 models absent: {MODEL}; use bash setup_wsl.sh")
    output = OUT / args.mode
    output.mkdir(parents=True, exist_ok=True)
    rows = []

    def record(label, metadata, calculate):
        try:
            row = metadata | calculate() | {"status": "ok"}
        except (ValueError, OSError, subprocess.SubprocessError) as err:
            row = metadata | {"status": "failed", "error": str(err)}
            print(f"{label}: failed: {err}", file=sys.stderr, flush=True)
        return row

    if args.mode == "nominal":
        rows.append(record("nominal", {"bench": "ac/transient"}, lambda: dynamic(exe, output)))

        def loop():
            names = ("loopgain_db.csv", "loopgain_phase.csv")
            run(exe, output, "loop", text("loop"), names)
            return ac_metrics(output, *names)

        rows.append(record("loop cross-check", {"bench": "voltage-injection"}, loop))
    elif args.mode == "pvt":
        def pvt_case(case):
            corner, volts, temp, load = case
            label = f"{corner}_{volts:.2f}V_{temp}C_cl{load}"

            def measure():
                data = dynamic(exe, output / label, corner, volts, temp, load)
                return data | {"provisional_pass": data["phase_margin_est_deg"] >= 60
                              and data["overshoot_pct"] <= 5}

            return record(label, dict(corner=corner, supply_v=volts, temperature_c=temp,
                                      load_pf=load), measure)

        cases = product(("tt", "ss", "ff"), (1.62, 1.80, 1.98), (-40, 27, 125), (20, 100))
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            rows = list(pool.map(pvt_case, cases))
    else:
        def mismatch_case(case):
            seed, sample = case
            label = f"{'seed' if sample else 'repeat'}_{seed}"
            return record(label, dict(seed=seed, run_type="sample" if sample else "repeat"),
                          lambda: mismatch(exe, output / label, seed))

        cases = [(seed, True) for seed in range(1001, 1101)] + [(101, False), (1058, False)]
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            rows = list(pool.map(mismatch_case, cases))
        samples = [r for r in rows if r["run_type"] == "sample" and r["status"] == "ok"]
        errors = [r["tracking_error_mv"] for r in samples]
        if len(errors) >= 2:
            save(output / "statistics.csv", [dict(samples=len(errors),
                warnings=sum(r["warning_count"] for r in samples), mean_mv=statistics.mean(errors),
                sample_stddev_mv=statistics.stdev(errors), min_mv=min(errors), max_mv=max(errors),
                within_10_mv=sum(abs(e) <= 10 for e in errors),
                within_20_mv=sum(abs(e) <= 20 for e in errors),
                worst_seed=max(samples, key=lambda row: abs(row["tracking_error_mv"]))["seed"])])

    save(output / "summary.csv", rows)
    failures = sum(row["status"] != "ok" for row in rows)
    print(f"{len(rows) - failures}/{len(rows)} runs completed; {output / 'summary.csv'}")
    if args.mode == "pvt":
        passes = sum(bool(r.get("provisional_pass")) for r in rows)
        print(f"{passes}/{len(rows)} met the provisional PVT screening criteria")
        return int(passes != len(rows))
    return int(bool(failures))


if __name__ == "__main__":
    sys.exit(main())
