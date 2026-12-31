# Hand Dynamometer (GripCheck)

<img src="website/public/images/photo_device_grip.jpg" alt="The v4.2 dynamometer held in one hand" width="380">

A 3D-printed grip-strength dynamometer built for about CA$90, with a browser app that records force over time.

[Try the app](https://gripcheck.vercel.app) (simulator included, no device needed) · [Design and verification report](docs/report/gripcheck_report.pdf)

## Status

- **Built and reading force on the bench.** Current design: v4.2, Jamar-style, five grip spans from 44 to 92 mm.
- **Not calibrated yet.** Forces use the load cell's datasheet value, so treat them as about ±10%.
- **10 samples per second for now.** Rate of force development needs at least 40, so the app shows it as n/a on the device.
- Results shown in this repo are simulated unless marked as measured.

Educational prototype. Not a medical device.

## How it works

1. The palm bar is fixed to the frame. The finger bar hangs from the free end of a 100 kg load cell, so the squeeze force passes through the load cell.
2. An HX711 amplifier and an Arduino Nano stream each reading over USB.
3. The browser reads the device over Web Serial and runs the test: three squeezes per hand, then a 30-second hold.
4. The report gives peak force, time to peak, rate of force development, fatigue and left/right difference, compared with published norms (Dodds et al., 2014).

## Where things are

| Folder | What's in it |
|---|---|
| `firmware/` | Arduino sketches. v1.1 stores the calibration on the device |
| `cad/` | Parametric CAD in Python, STEP and STL files, geometry checks |
| `website/` | The browser app and 3D parts viewer |
| `software/` | Serial logging, calibration and analysis |
| `docs/` | Design notes, build log, calibration plan, report |

## Run it

    pip install -r requirements.txt
    python webapp.py          # simulated squeezes at http://localhost:8000
    python -m pytest

Device setup, metric definitions and filter details: [docs/REFERENCE.md](docs/REFERENCE.md)

## Next

1. Calibrate with known masses.
2. Compare against a Jamar dynamometer.

## Authors

- **Thomas Kim** — hardware design, mechanical assembly, and Arduino firmware
- **Samuel Koo** — Python application, signal analysis, and normative comparison


## License

Software is released under the MIT License. Hardware design files, documentation, and images are released under CC BY 4.0. See [LICENSE](LICENSE) for details.
