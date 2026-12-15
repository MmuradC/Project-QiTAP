# Troubleshooting

## `ModuleNotFoundError: qitap`

Run the installation from the repository root:

```bash
python3 install.py
```

or, inside the activated virtual environment:

```bash
python -m pip install -e Quantum
```

## The web page is blank or returns 404

Build the frontend:

```bash
cd Quantum/web/frontend
npm ci
npm run build
```

Then restart `python Quantum/web/backend/main.py`. The backend serves
`Quantum/web/frontend/dist/` when it exists.

## `npm` is not found

Node.js is required only to build the frontend from source. Use a release
archive with a prebuilt `dist/` directory, or install Node.js 24 or newer.

## Qiskit or QuTiP import errors

Install the pinned requirements into the active environment:

```bash
python -m pip install -r Quantum/requirements.txt
```

## Port 8000 is already in use

Stop the other process or change the port in `Quantum/web/backend/main.py` or
by adapting the launch command. The API binds to `127.0.0.1` by default.

## Simulation results look noisy or differ between runs

Measurement mode intentionally uses a heuristic depolarizing noise model and
sampling. Use statevector mode for ideal amplitudes and probabilities. Use a
fixed `seed` for reproducible synthetic spectroscopy.
