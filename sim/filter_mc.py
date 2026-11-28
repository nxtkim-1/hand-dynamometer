"""
sim/filter_mc.py - Which signal should RFD and peak come from: raw, Butterworth or moving average?

[SIMULATION] Monte Carlo over many simulated maximal trials, at the sample rates the device can run
(10 Hz today, 80 Hz after the RATE-pin change; 50 Hz is the simulator's rate) and at three noise levels.
Each trial has its own peak (10-60 kg) and rise time (tau 0.08-0.30 s). The true values come from the same
curve without noise at 1000 samples/s. Errors are in percent of the true value, so strong and weak people count equally.

    python sim/filter_mc.py            # 2,000 trials per cell
    python sim/filter_mc.py --n 500    # quicker
"""
import argparse
import math
import random
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import filters  # noqa: E402
import metrics  # noqa: E402

RATES_HZ = (10, 50, 80)
NOISE_KG = (0.05, 0.15, 0.5)
METHODS = ("raw", "butter", "moving_average")


def clean_curve(peak, tau, start_kg=0.0):
    """Noise-free maximal trial at 1000 samples/s, same shape as fake_data.max_grip_curve."""
    out = []
    for t_ms in range(0, 5000):
        t = t_ms / 1000
        if t < 0.5:
            f = start_kg
        elif t < 3.5:
            f = start_kg + (peak - start_kg) * (1 - math.exp(-(t - 0.5) / tau)) * (1 - 0.03 * (t - 0.5))
        else:
            f = peak * (1 - 0.03 * 3.0) * max(0.0, 1 - (t - 3.5) / 0.3)
        out.append({"time_ms": t_ms, "force_kg": f})
    return out


def sample(curve, rate_hz, noise_kg, rng):
    """What the device would print: every 1000/rate ms (whole ms, like Arduino millis()) plus noise."""
    n = int(5 * rate_hz)
    return [{"time_ms": round(i * 1000 / rate_hz),
             "force_kg": max(0.0, curve[round(i * 1000 / rate_hz)]["force_kg"] + rng.gauss(0, noise_kg))}
            for i in range(n)]


def run(n_trials, seed=0):
    rng = random.Random(seed)
    cells = {(r, s, m): {"rfd": [], "peak": []} for r in RATES_HZ for s in NOISE_KG for m in METHODS}
    for _ in range(n_trials):
        peak, tau = rng.uniform(10, 60), rng.uniform(0.08, 0.30)
        truth = clean_curve(peak, tau)
        true_rfd = metrics.rfd_n_per_s(truth)
        true_peak = metrics.find_peak(truth)["force_kg"]
        for r in RATES_HZ:
            for s in NOISE_KG:
                raw = sample(truth, r, s, rng)
                for m in METHODS:
                    sig = raw if m == "raw" else filters.filter_readings(raw, m)
                    rfd = metrics.rfd_n_per_s(sig)
                    if rfd is not None:
                        cells[(r, s, m)]["rfd"].append(100 * (rfd - true_rfd) / true_rfd)
                    cells[(r, s, m)]["peak"].append(100 * (metrics.find_peak(sig)["force_kg"] - true_peak) / true_peak)
    return cells


def rmse(xs):
    return math.sqrt(sum(x * x for x in xs) / len(xs))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=2000)
    n = ap.parse_args().n
    cells = run(n)
    print(f"[SIMULATION] {n} trials per cell. Error in % of the true value: mean (bias), s.d., RMSE.\n")
    print(f"{'Hz':>3} {'noise kg':>8} {'method':>15} | {'RFD bias':>8} {'RFD sd':>7} {'RFD rmse':>8} | "
          f"{'peak bias':>9} {'peak sd':>7} {'peak rmse':>9}")
    for (r, s, m), c in cells.items():
        rfd = (f"{statistics.mean(c['rfd']):8.2f} {statistics.stdev(c['rfd']):7.2f} {rmse(c['rfd']):8.2f}"
               if len(c["rfd"]) > 1 else f"{'n/a':>8} {'':>7} {'':>8}")
        print(f"{r:>3} {s:>8} {m:>15} | {rfd} | {statistics.mean(c['peak']):9.2f} "
              f"{statistics.stdev(c['peak']):7.2f} {rmse(c['peak']):9.2f}")
    print("\nBest method (lowest RMSE) per cell:")
    for r in RATES_HZ:
        for s in NOISE_KG:
            best = lambda k: min(METHODS, key=lambda m: rmse(cells[(r, s, m)][k]) if cells[(r, s, m)][k] else 1e9)
            print(f"  {r:>2} Hz, noise {s} kg: RFD -> {best('rfd') if cells[(r, s, 'raw')]['rfd'] else 'n/a'}, "
                  f"peak -> {best('peak')}")
