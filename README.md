<p align="center">
  <img src="docs/images/logo.svg" alt="QiTAP logo" width="96">
</p>

<h1 align="center">QiTAP</h1>

<p align="center">
  <b>Quantum Integrated Transmon Analysis Platform</b>
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="MIT license"></a>
  <a href="https://github.com/MmuradC/Project-QiTAP/releases/latest"><img src="https://img.shields.io/badge/version-v0.2.0-success" alt="Version 0.2.0"></a>
  <img src="https://img.shields.io/badge/Python-3.11%2B-3776ab" alt="Python 3.11 or newer">
  <img src="https://img.shields.io/badge/React-19-61dafb" alt="React 19">
  <img src="https://img.shields.io/badge/FastAPI-0.136-009688" alt="FastAPI">
</p>

## What is QiTAP?

QiTAP is a Python and web-based toolkit for modeling superconducting transmon
qubits. It builds and diagonalizes the charge-basis Hamiltonian with QuTiP,
extracts the qubit transition frequency and anharmonicity, evaluates design
criteria and presents the results through a FastAPI backend and a React
dashboard.

The project is intended for numerical exploration, design-space studies and
interactive demonstrations. It is not a certified design tool or a replacement
for a full electromagnetic and pulse-level simulation.

## Features

- **Transmon Hamiltonian:** charge-basis construction and diagonalization with QuTiP.
- **Parameter extraction:** f01, anharmonicity alpha, f12, Ej/Ec and self-Kerr.
- **Resonator model:** simple dispersive-shift estimate and design validation.
- **Validation profiles:** configurable `DesignValidator` and TEKNOFEST OAR profile.
- **Qiskit demonstrations:** noisy measurement counts and ideal statevector output.
- **Synthetic spectroscopy:** power- and averaging-dependent line-shape demo.
- **Visualization:** energy spectrum, 3D potential sketch, anharmonicity and chi scans.
- **Exports:** PDF parameter report and JSON design export.
- **Web dashboard:** React and TypeScript interface with responsive plots.

## Architecture

```text
Quantum/
├── qitap/                    Core Python package
│   ├── core.py               Transmon, CPW and resonator models
│   ├── qiskit_sim.py         Idealized Qiskit circuit demonstrations
│   ├── validation.py         Design and OAR validation
│   └── visualization.py      Matplotlib figures rendered as base64 PNG
├── web/
│   ├── backend/main.py       FastAPI API and static frontend server
│   └── frontend/             React + TypeScript + Vite dashboard
├── examples/                 CLI analysis and Qiskit examples
└── tests/                    Core and API tests
```

The browser sends analysis parameters to the FastAPI backend. The backend uses
the QuTiP-based core to compute the level spectrum, returns JSON reports and
base64 figures, and serves the built React dashboard from `web/frontend/dist`.

## Quick Start

### Option 1: Release package

Download `qitap-0.2.0.zip` from the
[latest release](https://github.com/MmuradC/Project-QiTAP/releases/latest),
extract it and install the Python package:

```bash
unzip qitap-0.2.0.zip
cd qitap-0.2.0
python3 -m venv .venv
source .venv/bin/activate
python3 install.py
```

The release archive includes the prebuilt web dashboard, so Node.js is not
needed to start the application.

```bash
python Quantum/web/backend/main.py
```

Open <http://127.0.0.1:8000>.

### Option 2: From source

```bash
git clone https://github.com/MmuradC/Project-QiTAP.git
cd Project-QiTAP
python3 -m venv .venv
source .venv/bin/activate
python3 install.py
```

`install.py` installs the Python dependencies and the editable `qitap` package.
If the frontend build is missing, it runs `npm ci` and `npm run build` when
Node.js and npm are available.

Start the API:

```bash
python Quantum/web/backend/main.py
```

For frontend development with hot reload:

```bash
cd Quantum/web/frontend
npm run dev
```

## Python Usage

```python
from qitap.core import TransmonAnalyzer
from qitap.validation import OARValidator

analyzer = TransmonAnalyzer(Ej=15.0, Ec=0.25, f_r=6.1, g=0.05)
params = analyzer.get_parameters()
print(params)

report = OARValidator().validate(params)
print(report["overall_passed"])
```

Run the bundled examples from `Quantum/`:

```bash
cd Quantum
python -m examples.run_analysis
python -m examples.run_qiskit_sim
```

## API Reference

### `GET /health`

Returns `{ "status": "ok" }`.

### `POST /api/analyze`

Request:

```json
{
  "Ej": 15.0,
  "Ec": 0.25,
  "ng": 0.0,
  "n_max": 15,
  "f_r": 6.1,
  "g": 0.05
}
```

Returns `params` including `f01`, `alpha`, `f12`, `Ej/Ec`, `ej_ec`,
`self_kerr`, and optional `chi`/`delta`, plus a `validation_report` with
individual checks and `overall_passed`.

### `POST /api/simulate`

Use `"mode": "measurement"` for noisy Hadamard counts, or
`"mode": "statevector"` for amplitudes and probabilities without measurement.
The response includes `hamiltonian_model` and `physics_metrics` alongside the
circuit result.

### `POST /api/export/report`

Returns a PDF summary of the analyzed parameters.

### `POST /api/export`

Returns a timestamped JSON design export.

### `POST /api/spectroscopy`

Returns a synthetic Lorentzian sweep with Gaussian noise. The response includes
`frequencies`, `signals`, `peak_freq`, `type`, `q_factor` and `width_mhz`.
Requests accept `seed` for reproducible noise.

### Visualization endpoints

- `POST /api/visualize/3d`
- `POST /api/visualize/levels`
- `POST /api/visualize/anharmonicity`
- `POST /api/visualize/chi`

Each returns `{ "image": "<base64 PNG>" }`.

## Validation

Two validators are available:

- `DesignValidator`: configurable f01 range, anharmonicity threshold, Ej/Ec
  range and optional chi threshold.
- `OARValidator`: the TEKNOFEST preliminary-design criteria used by the
  bundled examples, including an anharmonicity threshold of `0.05 * f01` and an
  Ej/Ec range of 50 to 100.

The thresholds are design checks, not physical laws. Verify current program
rules before using them for a submission.

## Model Scope and Limitations

- **Hamiltonian:** the transmon is truncated to a charge basis with a
  configurable `n_max`. Convergence should be checked for extreme parameter
  choices.
- **Dispersive shift:** `chi` is the simple estimate `g^2 / delta`, not a
  full transmon-resonator Jaynes-Cummings diagonalization.
- **Qiskit simulation:** the circuit is an idealized two-level Hadamard or RX
  demonstration. The depolarizing noise rate is a heuristic function of alpha;
  it is not calibrated to a physical device and is not a pulse-level simulation.
- **Spectroscopy endpoint:** curves are synthetic line shapes for interface
  demonstration and are not measured laboratory data.
- **CPW formulas:** the coplanar-waveguide model is a quasi-static approximation.

## Tests

```bash
cd Quantum
pytest -q
```

```bash
python -m unittest discover -s tests -p "test_release.py" -v
```

The Python suite covers Hamiltonian checks, OAR validation, API routes, PDF/JSON
exports, seeded spectroscopy and measurement/statevector simulation modes. The
release tests cover metadata consistency and deterministic packaging.

## Compatibility

| Component | Verified |
|---|---|
| Python | 3.12 in the test environment; 3.11+ supported |
| QuTiP | 5.2.3 |
| Qiskit / Qiskit Aer | 2.4.1 / 0.17.2 |
| FastAPI / Uvicorn | 0.136.1 / 0.46.0 |
| React / Vite | 19 / 8 |
| Node.js | 24 recommended for frontend builds |

## Project Structure

```text
.
├── Quantum/                  Python package, API, frontend, examples and tests
├── docs/                     Installation, testing and troubleshooting guides
├── tests/                    Release and packaging tests
├── install.py                Dependency installer and optional UI builder
├── verify.py                 Environment and source verification
├── build_package.py          Deterministic release archive builder
├── VERSION                   Package version
├── CHANGELOG.md              Release history
├── SECURITY.md               Security notes
└── LICENSE                   MIT license
```

## Documentation

- [Installation](docs/install.md)
- [Testing](docs/testing.md)
- [Troubleshooting](docs/troubleshooting.md)
- [Changelog](CHANGELOG.md)
- [Security](SECURITY.md)

## Packaging and Releases

```bash
python3 build_package.py --out dist
```

The command builds `qitap-0.2.0.zip` and `SHA256SUMS`. Pushing a `v*` tag
triggers GitHub Actions to test the project, build the frontend and attach the
archive to the release.

## License

MIT. See [LICENSE](LICENSE).
