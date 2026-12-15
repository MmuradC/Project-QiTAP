# Installation

## Requirements

- Python 3.11 or newer
- Node.js and npm only when building the web dashboard from source
- No external database or cloud service is required

## Release package

```bash
unzip qitap-0.2.0.zip
cd qitap-0.2.0
python3 -m venv .venv
source .venv/bin/activate
python3 install.py
python Quantum/web/backend/main.py
```

Open <http://127.0.0.1:8000>. The release package already contains the built
frontend in `Quantum/web/frontend/dist/`.

## Source checkout

```bash
git clone https://github.com/MmuradC/Project-QiTAP.git
cd Project-QiTAP
python3 -m venv .venv
source .venv/bin/activate
python3 install.py
```

`install.py` runs:

1. `pip install -r Quantum/requirements.txt`
2. `pip install -e Quantum`
3. `npm ci` and `npm run build` if `Quantum/web/frontend/dist/index.html` is missing

Use `python3 install.py --rebuild-ui` to force a frontend rebuild or
`--skip-python` to install/build only the UI.

## Frontend development

```bash
cd Quantum/web/frontend
npm ci
npm run dev
```

The backend should run on `http://127.0.0.1:8000`. The production build is
served directly by FastAPI from `dist/`.

## Verification

```bash
python3 verify.py
```

Use `--require-ui` in a release environment so a missing frontend build fails
verification.
