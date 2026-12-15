#!/usr/bin/env python3
"""Install QiTAP Python dependencies and optionally rebuild the web UI."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read_version():
    for line in (ROOT / "VERSION").read_text(encoding="utf-8").splitlines():
        if line.startswith("package_version="):
            return line.split("=", 1)[1].strip()
    raise SystemExit("VERSION is missing a package_version line")


def run(command, cwd=None, dry_run=False):
    print("+", " ".join(str(part) for part in command))
    if dry_run:
        return
    completed = subprocess.run([str(part) for part in command], cwd=cwd, check=False)
    if completed.returncode != 0:
        raise SystemExit(completed.returncode)


def main(argv):
    parser = argparse.ArgumentParser(description=f"Install QiTAP {read_version()}")
    parser.add_argument("--skip-python", action="store_true", help="do not install Python dependencies or the qitap package")
    parser.add_argument("--rebuild-ui", action="store_true", help="force npm ci and npm run build")
    parser.add_argument("--dry-run", action="store_true", help="print commands without running them")
    args = parser.parse_args(argv)

    python_root = ROOT / "Quantum"
    frontend = python_root / "web" / "frontend"
    dist_index = frontend / "dist" / "index.html"

    if not args.skip_python:
        if not args.dry_run:
            run([sys.executable, "-m", "pip", "install", "-r", python_root / "requirements.txt"])
            run([sys.executable, "-m", "pip", "install", "-e", python_root])
        else:
            run([sys.executable, "-m", "pip", "install", "-r", python_root / "requirements.txt"], dry_run=True)
            run([sys.executable, "-m", "pip", "install", "-e", python_root], dry_run=True)

    if args.rebuild_ui or not dist_index.is_file():
        npm = shutil.which("npm")
        if npm is None:
            raise SystemExit("npm is required to build the web interface; install Node.js or use a release package")
        run([npm, "ci"], cwd=frontend, dry_run=args.dry_run)
        run([npm, "run", "build"], cwd=frontend, dry_run=args.dry_run)
    else:
        print(f"Web UI already built: {dist_index.relative_to(ROOT)}")

    print("QiTAP installation complete.")
    print("Start the API with: python Quantum/web/backend/main.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
