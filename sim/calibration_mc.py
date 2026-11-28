"""
sim/calibration_mc.py - Digital twin of the VT-10 calibration session (report GC-TR-002, section 8.1).

[SIMULATION / PREDICTION] Runs the exact VT-10 sequence on thousands of virtual devices and fits each one with
the same code as software/calibrate.py (pipeline.fit_calibration). It predicts how likely each pass criterion is,
and which unknown would make it fail. It does NOT measure the device: only hanging weighed masses does that.

Measured input: rest noise +/-70 counts (G1 bench test), treated as 1 standard deviation per sample (conservative).
Everything else is an assumption, varied by scenario:
  - true counts/kg: datasheet 42,952 +/- 10 %
  - cell nonlinearity / hysteresis: datasheet class (0.03 % / 0.02 % FS), or up to 0.5 % FS if the printed
    frame adds its own
  - warm-up drift: swept, because it was seen on the bench but never measured
  - masses: plates weighed on a 1 g kitchen scale, or nominal plate values (+/-2 %) if not weighed
  - hanger 2.0 kg (not in the report); steady reading = mean of 10 s at 10 samples/s

    python sim/calibration_mc.py             # 5,000 sessions per scenario
"""
import argparse
import random
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "software"))
from pipeline import fit_calibration  # noqa: E402

LB = 0.45359237
FS_KG = 100.0
DATASHEET = 42952.0
NOISE_COUNTS = 70.0
RATE_HZ = 10
HANGER_KG = 2.0
# VT-10 sequence: (load on the hanger in lb, seconds held). Hanger alone = 0.
UP = [(None, 30), (0, 20), (10, 20), (25, 20), (45, 20), (65, 120)]
DOWN = [(45, 20), (25, 20), (10, 20), (0, 20), (None, 30)]
CHECK_LB = 35
PLATES_LB = [10, 25, 35, 40, 45]   # from the team's set (one each of 2.5-50 lb)
COMBO = {0: [], 10: [10], 25: [25], 45: [45], 65: [40, 25]}


def plate_mass(load_lb, plate_err):
    """Applied mass in kg for a load in lb, using each plate's true mass (nominal x (1 + its error))."""
    return sum(p * LB * (1 + plate_err[p]) for p in COMBO[load_lb])


def session(rng, scenario, drift):
    k = DATASHEET * rng.uniform(0.9, 1.1)
    if scenario["frame"]:
        nonlin, hyst_fs = rng.uniform(-0.005, 0.005), rng.uniform(0, 0.005)
    else:
        nonlin, hyst_fs = rng.uniform(-0.0003, 0.0003), rng.uniform(0, 0.0002)
    true_err = {p: rng.gauss(0, scenario["plate_sd"]) for p in PLATES_LB}
    hanger_true = HANGER_KG * (1 + rng.gauss(0, scenario["plate_sd"]))
    # what the team writes down: weighed values (1 g scale) or nominal values
    def written(load_lb):
        true = plate_mass(load_lb, true_err) + hanger_true
        if scenario["weighed"]:
            return true + rng.gauss(0, 0.001 * (1 + len(COMBO[load_lb]))), true   # 1 g per weighing
        nominal = plate_mass(load_lb, {p: 0.0 for p in true_err}) + HANGER_KG
        return nominal, true

    t, rows, zero_start = 0.0, [], None
    def read(mass_true, loading, hold):
        nonlocal t
        hyst = hyst_fs * k * FS_KG * (mass_true / FS_KG) * (1 if loading else -1)
        ideal = k * mass_true * (1 + nonlin * mass_true / FS_KG) + hyst
        t_mid = t + hold - 5  # steady window = last 10 s
        n = int(10 * RATE_HZ)
        value = ideal + drift * t_mid + statistics.fmean(rng.gauss(0, NOISE_COUNTS) for _ in range(n))
        t += hold
        return value

    for load, hold in UP:
        if load is None:
            z = read(0.0, True, hold)
            zero_start = z if zero_start is None else zero_start
            rows.append({"mass_kg": 0.0, "net_counts": z, "direction": "up", "run": 1})
        else:
            w, true = written(load)
            rows.append({"mass_kg": w, "net_counts": read(true, True, hold), "direction": "up", "run": 1})
    for load, hold in DOWN:
        if load is None:
            z_end = read(0.0, False, hold)
            rows.append({"mass_kg": 0.0, "net_counts": z_end, "direction": "down", "run": 1})
        else:
            w, true = written(load)
            rows.append({"mass_kg": w, "net_counts": read(true, False, hold), "direction": "down", "run": 1})
    # check weight: the 35 lb plate alone, never used in the fit
    check_true = CHECK_LB * LB * (1 + true_err[35])
    check_written = check_true + rng.gauss(0, 0.001) if scenario["weighed"] else CHECK_LB * LB
    check_net = read(check_true, True, 20)

    fit = fit_calibration(rows, source="simulated", full_scale_kg=FS_KG, noise_counts=NOISE_COUNTS)
    return {
        "k_err_pct": 100 * (fit.counts_per_kg - k) / k,
        "check_err_pct": 100 * (fit.counts_to_kg(check_net) - check_written) / check_written,
        "r2": fit.r2,
        "zero_return": z_end - zero_start,
        "c1": abs(fit.counts_per_kg - DATASHEET) / DATASHEET <= 0.30,
        "range_kg": max(r["mass_kg"] for r in rows),
    }


SCENARIOS = {
    "datasheet cell, plates weighed": {"frame": False, "weighed": True, "plate_sd": 0.02},
    "frame adds up to 0.5% FS, plates weighed": {"frame": True, "weighed": True, "plate_sd": 0.02},
    "datasheet cell, nominal plates (not weighed)": {"frame": False, "weighed": False, "plate_sd": 0.02},
    "frame adds up to 0.5% FS, nominal plates": {"frame": True, "weighed": False, "plate_sd": 0.02},
}
DRIFTS = (0.0, 0.25, 0.5, 0.75, 1.0)  # counts per second during the ~6.5 min session


def pct(xs, q):
    s = sorted(xs)
    return s[min(len(s) - 1, int(q * len(s)))]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=5000)
    n = ap.parse_args().n
    rng = random.Random(2026)
    print(f"[PREDICTION from simulation] {n} virtual VT-10 sessions per row. Not a measurement.\n")
    print(f"{'scenario':46} {'drift/s':>7} | {'C3 pass':>7} {'|check err| 95%':>15} {'counts/kg err 95%':>17} "
          f"{'R2 median':>10} | {'C4 pass':>7}")
    for name, sc in SCENARIOS.items():
        for drift in DRIFTS if name.startswith("datasheet cell, plates") else (0.0,):
            res = [session(rng, sc, drift) for _ in range(n)]
            c3 = sum(abs(r["check_err_pct"]) <= 2 for r in res) / n
            c4 = sum(abs(r["zero_return"]) <= 200 for r in res) / n
            print(f"{name:46} {drift:7.2f} | {c3:7.1%} {pct([abs(r['check_err_pct']) for r in res], .95):14.3f}% "
                  f"{pct([abs(r['k_err_pct']) for r in res], .95):16.3f}% {statistics.median(r['r2'] for r in res):10.6f} | "
                  f"{c4:7.1%}")
    print("\nC1 (within 30 % of datasheet) and C2 (range >= 30 kg) pass by construction in every scenario;"
          " C5 and C6 need the real frame.")
