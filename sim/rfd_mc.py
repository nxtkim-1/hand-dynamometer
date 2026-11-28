"""
sim/rfd_mc.py - Current RFD (filtered curve, first sample above 5 %) vs metrics.rfd_adaptive.

[SIMULATION] Same simulated trials as sim/filter_mc.py (peak 10-60 kg, rise tau 0.08-0.30 s, truth from the
noise-free curve at 1000 samples/s), at 50 and 80 samples/s and five noise levels. 0.002 kg is about the
measured rest noise of the device (+/-70 counts at 42,952 counts/kg); larger levels stand in for hand tremor,
which has not been measured.

    python sim/rfd_mc.py            # 2,000 trials per cell
"""
import argparse
import math
import random
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import filters  # noqa: E402
import metrics  # noqa: E402
from filter_mc import clean_curve, sample  # noqa: E402

RATES_HZ = (50, 80)
NOISE_KG = (0.002, 0.05, 0.15, 0.3, 0.5)


def run(n, seed=11):
    rng = random.Random(seed)
    out = {}
    for _ in range(n):
        truth = clean_curve(rng.uniform(10, 60), rng.uniform(0.08, 0.30))
        true_rfd = metrics.rfd_n_per_s(truth)
        for r in RATES_HZ:
            for s in NOISE_KG:
                raw = sample(truth, r, s, rng)
                smooth = filters.filter_readings(raw)
                for name, v in (("current", metrics.rfd_n_per_s(smooth)), ("adaptive", metrics.rfd_adaptive(raw, smooth))):
                    out.setdefault((r, s, name), []).append(100 * (v - true_rfd) / true_rfd)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=2000)
    n = ap.parse_args().n
    res = run(n)
    print(f"[SIMULATION] RFD error, % of true value, {n} trials per cell")
    print(f"{'Hz':>3} {'noise kg':>8} | {'current bias':>12} {'rmse':>6} | {'adaptive bias':>13} {'rmse':>6}")
    for r in RATES_HZ:
        for s in NOISE_KG:
            c, a = res[(r, s, "current")], res[(r, s, "adaptive")]
            rm = lambda xs: math.sqrt(sum(x * x for x in xs) / len(xs))
            print(f"{r:>3} {s:>8} | {statistics.mean(c):12.2f} {rm(c):6.2f} | {statistics.mean(a):13.2f} {rm(a):6.2f}")
