# hand-dynamometer

A low-cost, 3D-printed grip strength dynamometer built around a load cell, an HX711 amplifier, and an Arduino, together with a browser application (**GripCheck**, with interactive 3D CAD) that administers a standardized grip test, analyzes the full force-time curve, and compares the result with published normative data.

**Live Web App & Interactive 3D CAD:** [gripcheck.vercel.app](https://gripcheck.vercel.app) · [nxtkim-1.github.io/hand-dynamometer](https://nxtkim-1.github.io/hand-dynamometer/)

> **Educational project.** This device is not a medical device and is not intended for diagnosis or clinical decision-making.

<p align="center">
  <img src="images/compact_v3_assembled.png" alt="v3 Split-Grip dynamometer (CAD render)" width="300">
  &nbsp;&nbsp;&nbsp;
  <img src="images/jamar_v4_view.png" alt="v4 Jamar-style print-ready dynamometer (CAD render)" width="300">
</p>

---

## Architecture

The constraint this project is built around: **every gram of force travels through one mechanical load path, and every number on screen traces back to a saved raw sample.**

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#f2f5ff", "primaryBorderColor": "#445566", "primaryTextColor": "#111111", "lineColor": "#333333", "fontSize": "15px"}}}%%
flowchart TD
  L["Load cell"] --> H["HX711 amplifier"] --> N["Nano firmware v1.1"]
  N -- "USB serial" --> F["Analysis core<br/>webapp.py / grip_test.py"]
  N -- "Web Serial" --> B["Browser pages"]
  B -- "trial upload" --> F
  F --> FIL["Filtering"] --> M["Metrics"]
  M --> Q["Quality check"]
  M --> G["Norms comparison"] --> R["Report (HTML/PDF)"]
  F --> SESS[("Saved sessions")]
  CAL["Calibrate page"] -. "scale + sign in EEPROM" .-> N
  linkStyle default stroke:#333333,stroke-width:1.5px,color:#111111
```

1. The Nano reads the HX711 and prints one line per sample. `force_kg = net / counts_per_kg`, where `counts_per_kg` is the datasheet estimate (about +/-10%) until a measured calibration is saved; the start-up lines announce which, and every report carries the same banner.
2. The app reaches the device two ways: the server reads it over USB (`python webapp.py --device`), or the visitor's browser reads it over Web Serial and uploads each trial. The public demo (`GRIPCHECK_DEMO=1`) simulates every squeeze instead. All three routes run the same protocol, metrics and report code.
3. Each recording's real sample rate is measured, metrics are computed on a zero-phase filtered curve, and the raw signal is saved unchanged.
4. Rate of force development is reported as n/a below 40 Hz sampling rather than estimated from too few samples (the HX711 runs at 10 Hz until its RATE pin is tied high).
5. The best of three trials per hand is compared with Dodds et al. (2014) norms; clinical cut-offs are reported only for users aged 65 and over.

Design decisions, verification status and what is not yet measured: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Hardware

A handheld grip-strength instrument built around a **CZL601 100 kg load cell**, an **HX711** amplifier, and an **Arduino Nano**. Calibration uses known masses through the same load path as a real squeeze.

- **Current active build — v3 Split-Grip:** The split-grip barrel handle has a **flat chamfered top** and sits on a **closed 57 × 82 mm electronics box** (~204 mm tall) for the Nano, HX711, and coiled, uncut cable. All four v3 parts are modeled in `cad/dynamometer_cad.py` and in Onshape — **[Hand Dynamometer v3](https://cad.onshape.com/documents/14d87426a9f5f0f89acb0ff1/w/cbee608c747a369f00bd9d19/e/3240b9b82e6414542f1a770b)**. The **grey palm half** bolts to the bottom of the load cell, and the **black finger half** bolts to its top across a 3 mm seam, so every squeeze passes through the load cell (`docs/12_design.md`).
- **New v4 Jamar-Style (Print-Ready):** An ergonomic two-handle clinical dynamometer ([`cad/jamar_v4.py`](cad/jamar_v4.py), [`docs/13_jamar_concept.md`](docs/13_jamar_concept.md)) built around the exact same CZL601 cell, `6 × M6 × 25` bolts, Nano, HX711, and uncut cable. Engineered as a **5-part flat-bed print** across **2 Bambu `256 × 256 mm` plates** (`36.1 mm` max Z-height, **0 supports**, `~399 g` PETG), featuring a scalloped 4-finger trigger, contoured palm bar with captive M5 hex nuts across 5 grip spans (`26–66 mm`), enclosed `18.5 mm` cable/coil pod + Nano/HX711 bay with a rear USB window, and automated `100 kg` stress/clearance verification (`cad/output/jamar_v4/print_ready/`).

**CAD status:** All v3 Onshape part studios regenerate cleanly ([docs/14_cad_open_items.md](docs/14_cad_open_items.md)), and the v4 Jamar-style assembly passes all automated CAD, force-path (`0.000 mm³` overlap, `≥ 3.2 mm` clearance), electronics, cable-coil, and stress checks.

## Renders & Screenshots

- **v4 Jamar-Style Print-Ready:** [Assembly](images/jamar_v4_view.png) · [Cross-section](images/jamar_v4_section.png) · [2-plate flat-bed layout](images/jamar_v4_print_plates.png) · [Open electronics & cable bay](images/jamar_v4_open_bay.png)
- **v3 Onshape proof captures:** [Palm half](docs/proofs/palm-half.png) · [Finger half](docs/proofs/finger.png) · [Bay cover](docs/proofs/cover.png) · [Base test](docs/proofs/base.png)

<p align="center">
  <img src="images/jamar_v4_section.png" alt="v4 Jamar-style section view showing ergonomic palm arch, 4-finger trigger, load cell, Nano, HX711 and cable coil" width="380">
  <img src="images/jamar_v4_print_plates.png" alt="v4 Jamar-style 2-plate flat-bed Bambu print layout (0 supports, max 36.1 mm Z)" width="380">
</p>

---

## Motivation

Grip strength is one of the simplest and most widely used indicators of overall muscle function. It is associated with mobility, recovery after surgery, and all-cause mortality, and it is a core criterion in current definitions of sarcopenia. Clinical dynamometers such as the Jamar, however, report only a single peak value and cost several hundred dollars.

This project was undertaken to examine whether an inexpensive device could reproduce that peak measurement while also recording the entire force-time curve. Access to the full curve allows metrics that a mechanical dial cannot provide, including the rate at which force develops and the extent to which it declines during sustained effort.

Grip strength is a validated clinical measure and a diagnostic criterion for sarcopenia (EWGSOP2: < 27 kg for men, < 16 kg for women). In the PURE study of about 140,000 people, it predicted mortality better than systolic blood pressure. This device logs the full force–time curve (80 samples per second recommended; see "Run with the Arduino").

---

## Features

- **Web app (GripCheck).** `python webapp.py` opens the test in the browser: a participant form (age, sex, dominant hand, and optional ID, height, weight and injury history), posture instructions, a 3-2-1 countdown, a live force graph, immediate feedback on each trial with the option to repeat it, timed rest periods, and a final report that can be saved as a PDF with the same layout.
- **Standardized protocol.** The application guides the user through three maximal trials per hand, alternating hands to allow recovery, followed by a 30-second sustained-effort fatigue test. Posture instructions and verbal encouragement are fixed in the code so that every trial is administered identically, in keeping with the American Society of Hand Therapists (ASHT) recommendations.
- **Live visualization.** Force is plotted in real time on a scrolling five-second window while each trial is recorded.
- **Five force-time metrics.** Peak force, time to peak force, rate of force development (RFD), fatigue index, and bilateral asymmetry are computed for every session.
- **Normative comparison.** The best grip is compared with age- and sex-specific values from Dodds et al. (2014) and reported as a percentile band, a Z-score, an estimated percentile, and a T-score. The EWGSOP2 and AWGS 2019 cut-offs for low grip strength are applied to users aged 65 and over.
- **Complete data retention.** Every session is saved under a unique timestamp as a raw force-time file, a per-trial summary file, and a centile plot, so that new metrics can later be computed from existing recordings without repeating the test.
- **Hardware-independent development.** A single setting (`USE_FAKE`) switches between the Arduino and a realistic simulated signal, which allows the entire application to be run and tested without the device.
- **Live HTML report.** A browser page opens after the first trial and refreshes as each recording finishes, showing peak force, trial-to-trial coefficient of variation, force-time curves, and the normative comparison.
- **Signal filtering and RFD.** Peak force is read from a zero-phase, 4th-order Butterworth low-pass filter (10 Hz); the raw signal is saved unchanged. RFD uses the raw signal with the onset interpolated between samples whenever the rest signal is quiet (onset threshold at least 6 x the rest noise), and the filtered curve otherwise. In 2,000 simulated trials per condition (`sim/rfd_mc.py`, truth from the noise-free curve at 1,000 samples/s), this cut the RFD error (RMSE) at device-like noise from 5.4 % to 2.5 % at 50 samples/s and from 2.8 % to 1.8 % at 80 samples/s, and matched the filtered RFD at high noise. The previous method started the RFD window at the first sample above 5 % of peak, up to one sample late, which biased RFD low by about 4 % at 50 samples/s. Simulation only: raw and filtered RFD still have to be compared on device recordings.
- **Session history.** `history.py` uses pandas to combine every saved session into a dashboard of best peak force, coefficient of variation, and fatigue index over time.
- **Automatic trial-quality check.** Each maximal trial is classified as good, false start, slip, or submaximal effort from five shape features, and the operator is warned immediately so that the trial can be repeated. The Random Forest sees each peak as a fraction of the same hand's best earlier peak instead of absolute kilograms, so a weak person's full effort is not mistaken for low effort and a calibration error cannot change the label. On simulated sessions from 1,000 people (peak 10-60 kg, 3 trials per hand, split by person, 5 splits) it reached a macro-F1 of 0.991 +/- 0.003 at 10 samples/s and 0.995 at 50 samples/s, against 0.918 for the hand-tuned rules (`python train_quality.py`). Because the training data are simulated, this shows the model separates the simulator's shapes, not real faults.
- **Hardware safeguards.** The app accepts both the simulator's two-column format and the firmware's four-column format, measures the real sample rate of every recording, adapts the filter to it, reports RFD as n/a when sampling is too slow to estimate it, and stops with a clear message if the firmware has not been calibrated.
- **Automated tests.** A pytest suite (102 tests) checks the metrics against curves with known answers, verifies that filtering does not shift the signal in time, and runs the full protocol end to end, in the terminal app and in the web app, with simulated data and with a simulated Arduino that speaks the real firmware format.

### Example output
![Grip strength plotted on Dodds et al. (2014) centile curves](images/centile_plot.png)

---

## How to run

The top-level Python app runs a standardized grip test on the device, or on fake data while the hardware is being built.

### Requirements
Python 3.9 or later.

```bash
pip install -r requirements.txt
```

### Run the web app (recommended)
```bash
python webapp.py
```
A browser tab opens at **http://localhost:8000**. Follow the instructions on screen; press **Download PDF** on the final report to save it. The newest report is always at http://localhost:8000/report. The app only accepts connections from this computer. (Port 8000 is used because macOS reserves 5000 for AirPlay.)

### Public online demo
The repository includes `render.yaml`, so the web app can be published on [Render](https://render.com) for free:
1. Sign in to Render with GitHub and choose **New → Blueprint**.
2. Select this repository. Render reads `render.yaml`, installs `requirements.txt`, and starts the app with gunicorn.
3. After a few minutes the demo is live at `https://<service-name>.onrender.com`.

The online demo runs with `GRIPCHECK_DEMO=1`: every squeeze is simulated (no device can be connected over the internet), each visitor's test is kept separate, and each report is reachable only through its own private link. On the free plan the server sleeps after about 15 minutes without visitors, so the first page load afterwards can take up to a minute.

### Run in the terminal
```bash
python grip_test.py
```
Enter age, sex, and dominant hand when prompted, then press Enter before each trial. Results are printed to the terminal and saved to the `sessions/` folder.

### Run with the Arduino

No code needs editing. Plug the dynamometer in by USB and close the Arduino IDE's Serial Monitor (only one program can use the port).

**Windows, double-click:** `check_device.bat` runs a one-minute check (hands off, squeeze, let go) and prints PASS/WARN/FAIL with fixes. `start_gripcheck.bat` then opens GripCheck with the device. The first run installs the Python packages into `.venv` (Python 3.12 from python.org must be installed, with "Add python.exe to PATH" ticked).

**From a terminal (any OS):**
```bash
python software/check_device.py      # health check
python webapp.py --device            # web app, port found automatically
python grip_test.py --device         # terminal version
python webapp.py --device --port COM7   # only if several serial devices are plugged in
```

**In the browser (Chrome or Edge):** run `python webapp.py`, or open a deployed GripCheck site, and press **Connect device** on the first screen. The browser reads the device through Web Serial and the server analyses each trial exactly as in the other routes. On a deployed site, nothing has to be installed on the visitor's computer.

**Firmware:** upload `firmware/grip_firmware_tillaart/grip_firmware_tillaart.ino` (Rob Tillaart's HX711 library) or `firmware/grip_firmware/grip_firmware.ino` (Bogdan Necula's). Both print `t_ms,raw,net,force_kg` at 115200 baud and re-zero on `T`. Only the Tillaart sketch (v1.1) can store a calibration from the website.

**Calibration status (2026-11-23): estimated.** The firmware starts from the datasheet value of 42,952 counts/kg (about ±10 %), not from known masses, and the app and every report say so in a banner.

**Calibrate from the website (firmware v1.1).** Open the **Calibrate** page on [gripcheck.vercel.app](https://gripcheck.vercel.app/calibrate) in Chrome or Edge, connect the device, and follow the steps: squeeze to check the direction (it can fix a backwards cell on the device), zero, hang one to four weighed masses, check on one more, then **Save to device**. The counts per kg and the date are stored in the Nano's EEPROM, the firmware then reports `# calibration=measured YYYY-MM-DD`, and the estimated-calibration banner goes away. Download the calibration record (CSV) it offers: it holds every reading behind the number. The firmware also takes the commands directly over serial (`C <counts_per_kg> [YYYYMMDD]`, `S <1|-1>`, `R`, `I`; see the top of the sketch). The Python app's `CALIBRATION` flag in `grip_test.py` is separate and still has to be set by hand.

**Sample rate:** the HX711 runs at 10 samples/s until its RATE pin is tied high (80 samples/s). At 10 Hz everything works except rate of force development, which is reported as n/a.

### Run the tests
```bash
python -m pytest
```

### Other scripts
| Command | Purpose |
|---|---|
| `python fake_data.py` | Plots one simulated maximal trial and one simulated fatigue trial |
| `python metrics.py` | Computes all metrics on simulated curves as a quick self-check |
| `python grip_compare.py` | Prints normative reports for four example cases |
| `python filters.py` | Compares raw, moving-average and Butterworth RFD over 300 simulated trials |
| `python sim/filter_mc.py` | Raw vs Butterworth vs moving average at 10/50/80 samples/s and three noise levels (2,000 trials each) |
| `python sim/rfd_mc.py` | Previous RFD vs the adaptive RFD (2,000 trials per condition) |
| `python sim/calibration_mc.py` | Digital twin of the VT-10 calibration: predicted pass rates for C3 and C4 (prediction, not a measurement) |
| `python history.py` | Builds a dashboard of all saved sessions |
| `python quality.py` | Shows the rule-based quality check on one curve of each fault type |
| `python train_quality.py` | Trains and evaluates the trial-quality classifier |


## Project structure

```
hand-dynamometer/
├── grip_test.py        # Main application: protocol, live plot, saving, summary
├── metrics.py          # Peak force, time to peak, RFD, fatigue index, asymmetry
├── grip_compare.py     # Comparison with Dodds et al. (2014) norms and clinical cut-offs
├── fake_data.py        # Simulated force-time curves (good and faulty trials) for hardware-free testing
├── webapp.py           # Browser version of the test (Flask): same protocol, metrics and report
├── render.yaml         # Settings for the public online demo on Render
├── web/                # Web app pages: index.html, style.css, app.js (live graph, countdown)
├── report.py           # HTML session report (live in the terminal app, final in both; prints to PDF)
├── filters.py          # Moving-average and Butterworth filters, sample-rate estimate
├── history.py          # pandas dashboard of all sessions
├── quality.py          # Rule-based and ML trial-quality check
├── train_quality.py    # Trains the Random Forest classifier
├── models/             # Saved quality model
├── tests/              # pytest suite
├── requirements.txt
├── cad/
│   ├── dynamometer_cad.py      # v3 Split-Grip parametric design + checks
│   ├── jamar_v4.py             # v4 Jamar-style flat-bed print-ready design + checks
│   ├── render_final.py         # v3 renders -> images/
│   ├── render_jamar_v4.py      # v4 assembly, section, bay & 2-plate renders -> images/
│   ├── draw_final.py           # Dimensioned drawing
│   ├── output/                 # v3 STL + STEP per part, assembly.step
│   ├── output/print_ready/     # v3 STLs oriented for printing
│   ├── output/jamar_v4/        # v4 STEPs, STLs & print_ready/ (2 plates, 0 supports)
│   └── archive/                # Earlier design iterations
├── website/                    # React + Three.js interactive 3D CAD viewer & Web Serial GripCheck app
├── firmware/
│   └── grip_firmware/          # Arduino sketch
├── software/                   # logger.py, calibrate.py, analyze_hold.py: serial logging and calibration
├── data/                       # dodds2014_norms.csv, example calibration points
├── docs/                       # Design notes, incl. 12_design.md and 13_jamar_concept.md (v4 print-ready)
├── images/             # Renders, drawings, and photos
├── practice/           # Earlier development versions, kept for reference
└── sessions/           # Saved test sessions (excluded from version control)
```

### Data format
The simulator sends one line per sample at 50 samples per second; the firmware sends four columns:
```
timestamp_ms,force_kg               (simulator)
timestamp_ms,raw,net,force_kg       (firmware)
```
The app reads the first column as time and the last column as force, so both formats work without changes. Lines that are not data, such as `# tared`, are skipped.

---

## Metric definitions

| Metric | Definition |
|---|---|
| **Onset** | The first sample at which force exceeds 5% of the trial's peak. A relative threshold is used so that sensor noise is not mistaken for the start of a squeeze. |
| **Peak force (kg)** | The highest force recorded during the trial. The best of three trials per hand is reported, consistent with the method used to construct the normative data. |
| **Time to peak (ms)** | The time from onset to peak force. |
| **Rate of force development (N/s)** | The slope of a least-squares line fitted to force (converted to newtons, 1 kg = 9.81 N) over the first 200 ms after onset. Fitting a line to all points in the window, rather than using only the first and last points, reduces the influence of individual noisy samples. |
| **Fatigue index (%)** | (Peak force − mean force during the final second of the 30 s effort) ÷ peak force × 100. The final second is averaged rather than taken as a single point to reduce the effect of noise. |
| **Bilateral asymmetry** | The ratio of left-hand to right-hand peak force, together with the percentage by which the weaker hand is weaker. The commonly cited "10% rule" for the dominant hand is not applied, because the literature does not support it consistently; the values are reported without a verdict. |

---

## Normative data

Normative grip strength values are transcribed from Table 2 of:

Dodds RM, Syddall HE, Cooper R, et al. (2014). Grip Strength across the Life Course: Normative Data from Twelve British Studies. *PLoS ONE* 9(12): e113637. https://doi.org/10.1371/journal.pone.0113637 (CC BY 4.0)

The measurement is matched to the row with the closest age and the same sex. The Z-score uses that row's mean and standard deviation, and the T-score uses the young-adult peak (age 32) from the same study.

### Why 27 kg and 16 kg?
The EWGSOP2 cut-offs for low grip strength (men < 27 kg, women < 16 kg) correspond to a T-score of −2.5 relative to the young-adult peak reported by Dodds et al. (2014):
- Men: 51.9 − 2.5 × 9.9 = 27.15 kg
- Women: 31.4 − 2.5 × 6.1 = 16.15 kg

Both EWGSOP2 (Cruz-Jentoft et al., 2019) and AWGS 2019 (Chen et al., 2020) define these cut-offs for older adults, so they are reported only for users aged 65 and over.

---

## Validation (in progress)

The software has been developed and tested using simulated signals. Validation of the physical device is planned in two stages:

1. **Calibration.** Known masses will be applied across the measurement range (at least five points), and linearity will be reported as maximum deviation as a percentage of full scale rather than R², since R² is close to 1 for almost any load cell and therefore says little about accuracy.
2. **Agreement with a clinical device.** Paired measurements will be taken with this device and a Jamar hydraulic dynamometer under the same ASHT protocol, and agreement will be assessed with Bland-Altman analysis (bias and 95% limits of agreement). Correlation alone is not used, because two devices can be perfectly correlated while still disagreeing by a constant amount.

Results will be added to this section once the hardware is complete.

**Design and verification report:** [`docs/report/gripcheck_report.pdf`](docs/report/gripcheck_report.pdf) (GC-TR-002 Rev 1.0, LaTeX source alongside). It covers the v4.2 design, requirements and their verification status, risk summary, standards assessment and every verification test so far. The v4.2 proof load (VT-09) and calibration (VT-10) are **not yet tested**: their protocol and pass criteria are fixed in the report before testing, and the bench procedure with expected readings is in [`docs/16_vt10_bench_guide.md`](docs/16_vt10_bench_guide.md).

---

## Limitations

- All results shown in this repository were produced with **simulated data**. They demonstrate that the analysis pipeline works, not that the device is accurate.
- The normative data come from British cohorts and may not represent other populations.
- The comparison uses the nearest age band rather than interpolating between bands.
- The trial-quality model was trained only on simulated curves (10 and 50 samples/s); it has not yet been tested on real fault trials.
- The estimated percentile assumes that grip strength is normally distributed within each age band, which is an approximation.
- Any future validation will involve a small number of participants (the authors), so it will indicate feasibility rather than establish clinical accuracy.

---

## Authors

- **Thomas Kim** — hardware design, mechanical assembly, and Arduino firmware
- **Samuel Koo** — Python application, signal analysis, and normative comparison


## License

Software is released under the MIT License. Hardware design files, documentation, and images are released under CC BY 4.0. See [LICENSE](LICENSE) for details.
