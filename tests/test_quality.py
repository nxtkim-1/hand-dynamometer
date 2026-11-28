"""Each simulated fault type is recognised by the hand-written rules."""
import random

import pytest

import fake_data
import filters
import quality


@pytest.mark.parametrize("kind", fake_data.TRIAL_KINDS)
def test_rules_recognise_each_kind(kind):
    random.seed(1)
    readings = fake_data.lines_to_readings(fake_data.generate_curve(34.0, kind))
    features = quality.extract_features(filters.filter_readings(readings))
    assert quality.rule_check(features) == kind


def test_flat_curve_does_not_crash():
    flat = [{"time_ms": t, "force_kg": 0.0} for t in range(0, 5000, 20)]
    assert quality.extract_features(flat)["peak_kg"] == 0.0


def test_ml_check_does_not_depend_on_the_kg_scale():
    """Every model feature is a ratio, so a +/-10 % calibration error cannot change the label."""
    random.seed(5)
    for kind in fake_data.TRIAL_KINDS:
        readings = filters.filter_readings(fake_data.lines_to_readings(fake_data.generate_curve(30.0, kind)))
        scaled = [{"time_ms": r["time_ms"], "force_kg": r["force_kg"] * 1.1} for r in readings]
        a = quality.check_trial(readings, best_kg=31.0)
        b = quality.check_trial(scaled, best_kg=31.0 * 1.1)
        assert a["method"] == "ml" and a["label"] == b["label"]


def test_first_trial_has_relative_peak_one():
    assert quality.with_relative_peak({"peak_kg": 20.0}, None)["peak_rel"] == 1.0
    assert quality.with_relative_peak({"peak_kg": 15.0}, 30.0)["peak_rel"] == 0.5
