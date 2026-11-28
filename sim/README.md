# Simulations (Samuel Koo, 2026-11-28)

Everything in this folder is **simulation**. It tests the software against data whose true answer is known and
plans the bench tests. None of it measures the device, and no figure here may be quoted as device accuracy.

| Script | Question | Run time |
|---|---|---|
| `filter_mc.py` | Which signal gives the best peak and RFD at 10 / 50 / 80 samples/s? | ~30 s |
| `rfd_mc.py` | Does the adaptive RFD (`metrics.rfd_adaptive`) beat the previous RFD? | ~40 s |
| `calibration_mc.py` | Digital twin of VT-10: how likely is each pass criterion, and what would make it fail? | ~15 s |
| `../train_quality.py` | Trial-quality classifier on simulated sessions, split by person | ~25 s |

## 1. RFD: the window started up to one sample late

The true value comes from the noise-free curve at 1,000 samples/s. The previous RFD started its 200 ms window at the
first sample above 5 % of peak. The real crossing is up to one sample earlier, so the window sat where the curve is
already flattening and RFD read low. `metrics.rfd_adaptive` interpolates the crossing and fits the raw samples,
unless the rest signal is noisy (onset threshold < 6 x rest noise), where it keeps the filtered RFD.
0.002 kg is about the measured rest noise (+/-70 counts); the larger levels stand in for hand tremor, not measured yet.

```
[SIMULATION] RFD error, % of true value, 2000 trials per cell
 Hz noise kg | current bias   rmse | adaptive bias   rmse
 50    0.002 |        -3.74   5.43 |         -0.86   2.47
 50     0.05 |        -3.73   5.43 |         -0.87   2.50
 50     0.15 |        -3.56   5.40 |         -0.93   2.74
 50      0.3 |        -3.84   7.96 |         -1.83   7.15
 50      0.5 |        -6.63  19.85 |         -5.59  20.27
 80    0.002 |        -0.83   2.81 |          0.30   1.75
 80     0.05 |        -0.74   2.80 |          0.27   1.78
 80     0.15 |        -0.64   2.82 |          0.19   1.97
 80      0.3 |        -0.70   5.52 |         -0.12   5.24
 80      0.5 |        -2.39  14.47 |         -2.30  14.66
```

## 2. Raw vs filtered, all rates (previous RFD definition)

```
[SIMULATION] 2000 trials per cell. Error in % of the true value: mean (bias), s.d., RMSE.

 Hz noise kg          method | RFD bias  RFD sd RFD rmse | peak bias peak sd peak rmse
 10     0.05             raw |      n/a                  |      0.11    0.18      0.22
 10     0.05          butter |      n/a                  |      0.30    0.27      0.40
 10     0.05  moving_average |      n/a                  |     -0.17    0.11      0.20
 10     0.15             raw |      n/a                  |      0.54    0.56      0.78
 10     0.15          butter |      n/a                  |      0.57    0.49      0.75
 10     0.15  moving_average |      n/a                  |     -0.11    0.27      0.29
 10      0.5             raw |      n/a                  |      2.47    2.05      3.21
 10      0.5          butter |      n/a                  |      2.11    1.77      2.75
 10      0.5  moving_average |      n/a                  |      0.36    0.89      0.96
 50     0.05             raw |    -5.80    3.61     6.83 |      0.28    0.22      0.35
 50     0.05          butter |    -4.05    3.69     5.48 |      0.12    0.12      0.17
 50     0.05  moving_average |    -0.34    1.85     1.88 |      0.06    0.09      0.11
 50     0.15             raw |    -5.82    3.71     6.90 |      0.98    0.70      1.21
 50     0.15          butter |    -3.99    3.80     5.51 |      0.46    0.39      0.60
 50     0.15  moving_average |    -0.35    1.93     1.96 |      0.29    0.27      0.40
 50      0.5             raw |   -21.76   35.73    41.83 |      3.78    2.59      4.58
 50      0.5          butter |    -7.45   19.82    21.17 |      1.91    1.45      2.40
 50      0.5  moving_average |    -1.19   10.09    10.16 |      1.27    1.05      1.65
 80     0.05             raw |    -2.81    2.03     3.47 |      0.31    0.22      0.38
 80     0.05          butter |    -0.86    2.53     2.67 |      0.09    0.09      0.13
 80     0.05  moving_average |     0.57    2.33     2.40 |      0.09    0.09      0.13
 80     0.15             raw |    -2.90    2.18     3.62 |      1.08    0.74      1.31
 80     0.15          butter |    -0.77    2.60     2.71 |      0.35    0.31      0.47
 80     0.15  moving_average |     0.53    2.41     2.47 |      0.36    0.30      0.47
 80      0.5             raw |   -22.99   39.32    45.53 |      4.09    2.75      4.93
 80      0.5          butter |    -3.47   17.38    17.72 |      1.46    1.10      1.83
 80      0.5  moving_average |    -1.10   13.12    13.16 |      1.46    1.07      1.81

Best method (lowest RMSE) per cell:
  10 Hz, noise 0.05 kg: RFD -> n/a, peak -> moving_average
  10 Hz, noise 0.15 kg: RFD -> n/a, peak -> moving_average
  10 Hz, noise 0.5 kg: RFD -> n/a, peak -> moving_average
  50 Hz, noise 0.05 kg: RFD -> moving_average, peak -> moving_average
  50 Hz, noise 0.15 kg: RFD -> moving_average, peak -> moving_average
  50 Hz, noise 0.5 kg: RFD -> moving_average, peak -> moving_average
  80 Hz, noise 0.05 kg: RFD -> moving_average, peak -> moving_average
  80 Hz, noise 0.15 kg: RFD -> moving_average, peak -> butter
  80 Hz, noise 0.5 kg: RFD -> moving_average, peak -> moving_average
```

At 10 samples/s RFD is not computed (3 points in 200 ms). Peak force error at realistic noise (<= 0.15 kg) is under
1 % for every method at every rate, so the peak does not depend much on the filter choice.

## 3. Calibration digital twin (VT-10)

Runs the report's VT-10 sequence (hanger, +10, +25, +45, +65 lb held 2 min, back down, 35 lb check plate) on virtual
devices and fits each with `software/pipeline.fit_calibration`, the code `calibrate.py` uses.
Measured input: rest noise 70 counts (1 s.d., conservative). Assumed: true counts/kg 42,952 +/- 10 %, plate errors
2 % s.d., 1 g kitchen scale, hanger 2 kg, 10 s steady window at 10 samples/s.

```
[PREDICTION from simulation] 5000 virtual VT-10 sessions per row. Not a measurement.

scenario                                       drift/s | C3 pass |check err| 95% counts/kg err 95%  R2 median | C4 pass
datasheet cell, plates weighed                     0.0 |  100.0%          0.021%            0.020%   1.000000 |  100.0%
datasheet cell, plates weighed                     0.2 |  100.0%          0.027%            0.021%   1.000000 |  100.0%
datasheet cell, plates weighed                     0.5 |  100.0%          0.034%            0.021%   1.000000 |  100.0%
datasheet cell, plates weighed                     0.8 |  100.0%          0.040%            0.021%   1.000000 |    0.1%
datasheet cell, plates weighed                     1.0 |  100.0%          0.046%            0.022%   1.000000 |    0.0%
frame adds up to 0.5% FS, plates weighed           0.0 |  100.0%          0.310%            0.340%   0.999988 |  100.0%
datasheet cell, nominal plates (not weighed)       0.0 |   63.0%          4.463%            2.289%   0.999804 |  100.0%
frame adds up to 0.5% FS, nominal plates           0.0 |   62.7%          4.441%            2.380%   0.999792 |  100.0%

C1 (within 30 % of datasheet) and C2 (range >= 30 kg) pass by construction in every scenario; C5 and C6 need the real frame.
```

What it predicts for the session:
1. **Weigh every plate and the hanger.** With nominal plate values the check-weight error (C3, <= 2 %) passes only
   about 63 % of the time; with weighed plates it passes in every run, and the counts/kg error stays under 0.35 % (95th
   percentile) even if the printed frame adds 0.5 % FS of non-linearity and hysteresis.
2. **Let the device warm up until drift is below about 0.5 counts/s.** The session lasts about 6.5 min, so a drift of
   0.75 counts/s already moves zero by more than the C4 limit of 200 counts. Measure drift on a rest recording first
   (`software/pipeline.RestStats.drift_counts_per_s`).
3. Noise is not the limit: averaging 100 samples per step reduces 70 counts to about 7 counts (0.16 g).

The real accuracy, non-linearity, hysteresis and R^2 come only from the VT-10 session itself.

## 4. Trial-quality classifier

```

50 samples/s: 6000 trials from 1000 simulated people, 5 person-level 75/25 splits (mean ± s.d.)
method                      macro-F1        accuracy   weak good -> submaximal
rules                  0.919 ± 0.003   0.917 ± 0.004             0.011 ± 0.010
old RF (peak_kg)       0.995 ± 0.002   0.995 ± 0.002             0.008 ± 0.007
new RF (peak_rel)      0.995 ± 0.003   0.995 ± 0.002             0.008 ± 0.007

10 samples/s: 6000 trials from 1000 simulated people, 5 person-level 75/25 splits (mean ± s.d.)
method                      macro-F1        accuracy   weak good -> submaximal
rules                  0.918 ± 0.007   0.916 ± 0.007             0.003 ± 0.006
old RF (peak_kg)       0.987 ± 0.002   0.987 ± 0.002             0.029 ± 0.016
new RF (peak_rel)      0.991 ± 0.003   0.991 ± 0.003             0.006 ± 0.008

Saved model (12000 trials, features ['baseline_frac', 'rise_time_ms', 'dip_frac', 'hold_cv', 'peak_rel']) to quality_model.joblib
```

The previous model (absolute peak_kg, trained on 20-50 kg curves) scored macro-F1 0.978 at 10 samples/s on 1,000 new
simulated people. The new model scores 0.991 and, because every feature is a ratio, cannot be changed by a
calibration error. Simulated faults only: a confusion matrix on labelled device trials is still needed.

## 5. Larger runs (2026-11-28)

Same scripts with `--n 10000`; the results match the 2,000-run tables, so the conclusions are stable.

```
[SIMULATION] RFD error, % of true value, 10000 trials per cell
 Hz noise kg | current bias   rmse | adaptive bias   rmse
 50    0.002 |        -3.88   5.47 |         -0.86   2.43
 50     0.05 |        -3.84   5.45 |         -0.86   2.46
 50     0.15 |        -3.71   5.44 |         -0.93   2.78
 50      0.3 |        -3.87   8.16 |         -1.86   7.53
 50      0.5 |        -7.12  20.84 |         -5.96  20.94
 80    0.002 |        -0.87   2.77 |          0.32   1.74
 80     0.05 |        -0.82   2.77 |          0.29   1.77
 80     0.15 |        -0.73   2.83 |          0.18   2.00
 80      0.3 |        -0.85   5.92 |         -0.30   5.81
 80      0.5 |        -3.31  17.33 |         -3.14  17.53

[PREDICTION from simulation] 10000 virtual VT-10 sessions per row. Not a measurement.

scenario                                       drift/s | C3 pass |check err| 95% counts/kg err 95%  R2 median | C4 pass
datasheet cell, plates weighed                    0.00 |  100.0%          0.021%            0.020%   1.000000 |  100.0%
datasheet cell, plates weighed                    0.25 |  100.0%          0.027%            0.021%   1.000000 |  100.0%
datasheet cell, plates weighed                    0.50 |  100.0%          0.034%            0.022%   1.000000 |  100.0%
datasheet cell, plates weighed                    0.75 |  100.0%          0.040%            0.021%   1.000000 |    0.1%
datasheet cell, plates weighed                    1.00 |  100.0%          0.047%            0.022%   1.000000 |    0.0%
frame adds up to 0.5% FS, plates weighed          0.00 |  100.0%          0.311%            0.337%   0.999989 |  100.0%
datasheet cell, nominal plates (not weighed)      0.00 |   62.2%          4.444%            2.293%   0.999807 |  100.0%
frame adds up to 0.5% FS, nominal plates          0.00 |   63.3%          4.390%            2.336%   0.999790 |  100.0%

C1 (within 30 % of datasheet) and C2 (range >= 30 kg) pass by construction in every scenario; C5 and C6 need the real frame.
```
