"""metrics.rfd_adaptive: raw RFD with an interpolated onset when quiet, filtered RFD when noisy."""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "sim"))
import filters  # noqa: E402
import metrics  # noqa: E402
from filter_mc import clean_curve, sample  # noqa: E402


def test_without_raw_the_metrics_are_unchanged():
    curve = sample(clean_curve(34, 0.15), 50, 0.05, random.Random(1))
    smooth = filters.filter_readings(curve)
    assert metrics.trial_metrics(smooth)["rfd_n_per_s"] == metrics.rfd_n_per_s(smooth)


def test_interpolated_onset_lies_between_the_samples():
    readings = [{"time_ms": 0, "force_kg": 0.0}, {"time_ms": 20, "force_kg": 0.0},
                {"time_ms": 40, "force_kg": 10.0}, {"time_ms": 60, "force_kg": 20.0}]
    # threshold = 5 % of 20 kg = 1 kg, crossed one tenth of the way from 20 ms to 40 ms
    assert metrics.onset_ms_interpolated(readings) == 22.0


def test_quiet_signal_rfd_is_closer_to_the_truth():
    rng = random.Random(4)
    old_err, new_err = [], []
    for _ in range(40):
        truth = clean_curve(rng.uniform(15, 50), rng.uniform(0.08, 0.3))
        true_rfd = metrics.rfd_n_per_s(truth)
        raw = sample(truth, 50, 0.002, rng)
        smooth = filters.filter_readings(raw)
        old_err.append(abs(metrics.rfd_n_per_s(smooth) - true_rfd) / true_rfd)
        new_err.append(abs(metrics.rfd_adaptive(raw, smooth) - true_rfd) / true_rfd)
    assert sum(new_err) < 0.7 * sum(old_err)


def test_noisy_rest_falls_back_to_the_filtered_rfd():
    raw = sample(clean_curve(12, 0.15), 50, 0.5, random.Random(2))
    smooth = filters.filter_readings(raw)
    assert metrics.rfd_adaptive(raw, smooth) == metrics.rfd_n_per_s(smooth)
