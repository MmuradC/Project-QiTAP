#!/usr/bin/env python3
"""Verify a QiTAP checkout or release package."""

from __future__ import annotations

import argparse
import importlib
import os
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parent
MIN_PYTHON = (3, 11, 0)
REQUIRED_PATHS = (
    "README.md",
    "LICENSE",
    "VERSION",
    "CHANGELOG.md",
    "SECURITY.md",
    "install.py",
    "verify.py",
    "docs/install.md",
    "docs/testing.md",
    "docs/troubleshooting.md",
    "Quantum/pyproject.toml",
    "Quantum/qitap/core.py",
    "Quantum/qitap/qiskit_sim.py",
    "Quantum/qitap/validation.py",
    "Quantum/web/backend/main.py",
    "Quantum/web/frontend/package.json",
    "Quantum/tests/test_core.py",
)
REQUIRED_IMPORTS = (
    "numpy",
    "scipy",
    "matplotlib",
    "qutip",
    "qiskit",
    "qiskit_aer",
    "fastapi",
    "uvicorn",
    "fpdf",
)


def version():
    for line in (ROOT / "VERSION").read_text(encoding="utf-8").splitlines():
        if line.startswith("package_version="):
            return line.split("=", 1)[1].strip()
    raise SystemExit("VERSION is missing a package_version line")


def main(argv):
    parser = argparse.ArgumentParser(description="Verify a QiTAP checkout or release package")
    parser.add_argument("--require-ui", action="store_true", help="fail when the frontend build is missing")
    parser.add_argument("--require-node", action="store_true", help="fail when npm is missing")
    args = parser.parse_args(argv)

    errors = []
    warnings = []
    print(f"QiTAP {version()}")
    print(f"Location: {ROOT}")

    if sys.version_info < MIN_PYTHON:
        errors.append(f"Python {MIN_PYTHON[0]}.{MIN_PYTHON[1]}+ required; found {sys.version.split()[0]}")
    else:
        print(f"[ok] Python {sys.version.split()[0]}")

    missing = [path for path in REQUIRED_PATHS if not (ROOT / path).is_file()]
    for path in missing:
        errors.append(f"missing required file: {path}")
    if not missing:
        print(f"[ok] {len(REQUIRED_PATHS)} required files are present")

    for module in REQUIRED_IMPORTS:
        try:
            importlib.import_module(module)
        except Exception as error:
            errors.append(f"cannot import {module}: {error}")
    if not any(error.startswith("cannot import") for error in errors):
        print("[ok] Python dependencies import successfully")

    frontend_dist = ROOT / "Quantum" / "web" / "frontend" / "dist" / "index.html"
    if frontend_dist.is_file():
        print(f"[ok] Frontend build: {frontend_dist.relative_to(ROOT)}")
    elif args.require_ui:
        errors.append("frontend build is missing; run: cd Quantum/web/frontend && npm ci && npm run build")
    else:
        warnings.append("frontend build is missing; run npm ci && npm run build before serving the web UI")

    npm = shutil.which("npm")
    if npm:
        print(f"[ok] npm: {npm}")
    elif args.require_node:
        errors.append("npm is not available on PATH")
    else:
        warnings.append("npm is not available; Node.js is only needed to rebuild the frontend")

    sys.path.insert(0, str(ROOT / "Quantum"))
    try:
        import qitap

        analyzer = qitap.TransmonAnalyzer(Ej=15.0, Ec=0.25)
        params = analyzer.get_parameters()
        if not (params["f01"] > 0 and params["alpha"] < 0):
            errors.append("core transmon sanity check failed")
        else:
            print(f"[ok] Transmon sanity check: f01={params['f01']:.4f} GHz, alpha={params['alpha']:.4f} GHz")
    except Exception as error:
        errors.append(f"core transmon sanity check failed: {error}")

    for warning in warnings:
        print(f"[warn] {warning}")
    for error in errors:
        print(f"[fail] {error}", file=sys.stderr)

    if errors:
        print(f"verification failed: {len(errors)} error(s), {len(warnings)} warning(s)")
        return 1
    print(f"verification passed with {len(warnings)} warning(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
