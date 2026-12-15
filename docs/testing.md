# Tests

## Python package and API tests

```bash
cd Quantum
python -m pytest -q
```

The suite covers:

- transmon energy levels and anharmonicity;
- Ej/Ec extraction and charge-offset insensitivity;
- the simple chi calculation;
- OAR and design validation;
- API health, analysis, export and simulation endpoints;
- measurement and statevector simulation modes;
- reproducible spectroscopy.

## Release and packaging tests

```bash
python -m unittest discover -s tests -p "test_release.py" -v
```

These tests require the frontend production build. Build it with:

```bash
cd Quantum/web/frontend
npm ci
npm run build
```

The archive test builds the release archive twice and checks that the bytes and
SHA-256 checksum are identical.

## Full verification

```bash
python3 verify.py --require-ui
```
