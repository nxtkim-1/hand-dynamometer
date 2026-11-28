"""
train_quality.py - Train and evaluate the trial-quality classifier on simulated sessions.

Each simulated person does 3 maximal trials per hand, like the real protocol, with a true peak between 10 and
60 kg (weak older adults to strong young adults). Each trial is good or one of three faults. The model sees
five shape features; instead of absolute peak_kg it sees peak_rel (this peak / the best earlier peak of the
same hand), so a weak person's full effort is not mistaken for low effort.

Evaluation splits by PERSON (nobody in the test set was seen in training), at 10 samples/s (the device today)
and 50 samples/s, and repeats over several random splits.
Everything here is simulated: it shows the model separates the simulator's shapes, not real faults.

    python train_quality.py            # evaluate, then train on everyone and save models/quality_model.joblib
    python train_quality.py --no-save  # evaluate only
"""

import random
import sys

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score

import fake_data
import filters
import quality

KINDS = fake_data.TRIAL_KINDS
OLD_FEATURES = quality.FEATURE_NAMES          # the previous model: includes absolute peak_kg
NEW_FEATURES = quality.ML_FEATURES            # peak_rel instead of peak_kg


def decimate(lines, rate_hz):
    """The simulator records at 50 samples/s; keep every k-th line to mimic a slower device."""
    step = max(1, round(fake_data.SAMPLE_RATE_HZ / rate_hz))
    return lines[::step]


def make_sessions(n_people, seed, rate_hz=50):
    """One row per trial, with the person id so the split can be done by person."""
    random.seed(seed)
    rows = []
    for person in range(n_people):
        true_peak = random.uniform(10, 60)
        for hand in ("dominant", "other"):
            hand_peak = true_peak * (1.0 if hand == "dominant" else random.uniform(0.85, 1.0))
            best = None
            for _ in range(3):
                kind = random.choice(KINDS)
                lines = fake_data.generate_curve(hand_peak * random.uniform(0.95, 1.0), kind)
                smooth = filters.filter_readings(fake_data.lines_to_readings(decimate(lines, rate_hz)))
                f = quality.with_relative_peak(quality.extract_features(smooth), best)
                f.update(label=kind, person=person, weak=true_peak < 20)
                rows.append(f)
                best = max(best or 0.0, f["peak_kg"])
    return pd.DataFrame(rows)


def evaluate(df, features, train_people, test_people):
    tr, te = df[df.person.isin(train_people)], df[df.person.isin(test_people)]
    model = RandomForestClassifier(n_estimators=200, random_state=0, n_jobs=-1).fit(tr[features], tr.label)
    pred = model.predict(te[features])
    weak_good = (te.weak & (te.label == "good")).to_numpy()
    return {"acc": accuracy_score(te.label, pred), "f1": f1_score(te.label, pred, average="macro"),
            "weak_good_called_submax": float(np.mean(pred[weak_good] == "submaximal")) if weak_good.any() else 0.0}


def rules(df, test_people):
    te = df[df.person.isin(test_people)]
    pred = np.array([quality.rule_check(r) for r in te[OLD_FEATURES].to_dict("records")])
    weak_good = (te.weak & (te.label == "good")).to_numpy()
    return {"acc": accuracy_score(te.label, pred), "f1": f1_score(te.label, pred, average="macro"),
            "weak_good_called_submax": float(np.mean(pred[weak_good] == "submaximal"))}


def report(rate_hz, n_people=1000, splits=5):
    df = make_sessions(n_people, seed=rate_hz, rate_hz=rate_hz)
    out = {"rules": [], "old RF (peak_kg)": [], "new RF (peak_rel)": []}
    rng = np.random.default_rng(0)
    for _ in range(splits):
        people = rng.permutation(n_people)
        train, test = people[: int(0.75 * n_people)], people[int(0.75 * n_people):]
        out["rules"].append(rules(df, test))
        out["old RF (peak_kg)"].append(evaluate(df, OLD_FEATURES, train, test))
        out["new RF (peak_rel)"].append(evaluate(df, NEW_FEATURES, train, test))
    print(f"\n{rate_hz} samples/s: {len(df)} trials from {n_people} simulated people, "
          f"{splits} person-level 75/25 splits (mean ± s.d.)")
    print(f"{'method':20} {'macro-F1':>15} {'accuracy':>15} {'weak good -> submaximal':>25}")
    for name, runs in out.items():
        cell = lambda k: f"{np.mean([r[k] for r in runs]):.3f} ± {np.std([r[k] for r in runs]):.3f}"
        print(f"{name:20} {cell('f1'):>15} {cell('acc'):>15} {cell('weak_good_called_submax'):>25}")
    return df


if __name__ == "__main__":
    report(50)
    df10 = report(10)
    if "--no-save" not in sys.argv:
        import joblib
        both = pd.concat([make_sessions(1000, seed=50, rate_hz=50), df10])  # the device may run at 10 or 80 Hz
        model = RandomForestClassifier(n_estimators=200, random_state=0, n_jobs=-1).fit(both[NEW_FEATURES], both.label)
        quality.MODEL_PATH.parent.mkdir(exist_ok=True)
        joblib.dump(model, quality.MODEL_PATH)
        print(f"\nSaved model ({len(both)} trials, features {NEW_FEATURES}) to {quality.MODEL_PATH.name}")
