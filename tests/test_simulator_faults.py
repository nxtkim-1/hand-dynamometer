"""Each fault the simulator picks must reach the quality check end to end (report GC-TR-002 open issue)."""
import random

import pytest

import fake_data
import filters
import quality


@pytest.mark.parametrize("kind", fake_data.TRIAL_KINDS)
def test_make_lines_returns_the_chosen_fault(kind):
    random.seed(3)
    readings = fake_data.lines_to_readings(fake_data.make_lines("right", "max", 5, kind=kind))
    label = quality.rule_check(quality.extract_features(filters.filter_readings(readings)))
    assert label == kind


def test_default_run_contains_faults():
    random.seed(7)
    labels = []
    for _ in range(200):
        readings = fake_data.lines_to_readings(fake_data.make_lines("right", "max", 5))
        labels.append(quality.rule_check(quality.extract_features(filters.filter_readings(readings))))
    faults = sum(label != "good" for label in labels)
    assert 20 <= faults <= 70  # FAKE_BAD_RATE = 0.2 of 200 trials, with room for chance and rule errors
