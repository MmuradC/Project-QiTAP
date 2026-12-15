"""Release metadata and deterministic packaging tests."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import tomllib
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import build_package  # noqa: E402


class ReleaseTests(unittest.TestCase):
    def test_versions_are_synchronized(self):
        version = build_package.version_of(ROOT)
        self.assertEqual(version, "0.2.0")

        pyproject = tomllib.loads((ROOT / "Quantum" / "pyproject.toml").read_text(encoding="utf-8"))
        self.assertEqual(pyproject["project"]["version"], version)

        frontend = json.loads((ROOT / "Quantum" / "web" / "frontend" / "package.json").read_text(encoding="utf-8"))
        self.assertEqual(frontend["name"], "qitap-frontend")
        self.assertEqual(frontend["version"], version)

        init_text = (ROOT / "Quantum" / "qitap" / "__init__.py").read_text(encoding="utf-8")
        match = re.search(r'__version__\s*=\s*"([0-9.]+)"', init_text)
        self.assertIsNotNone(match)
        self.assertEqual(match.group(1), version)

        backend = (ROOT / "Quantum" / "web" / "backend" / "main.py").read_text(encoding="utf-8")
        self.assertIn(f'FastAPI(title="QiTAP API", version="{version}")', backend)

    def _build(self, out: Path):
        completed = subprocess.run(
            [sys.executable, str(ROOT / "build_package.py"), "--source", str(ROOT), "--out", str(out)],
            cwd=ROOT,
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr + completed.stdout)

    def test_release_archive_is_deterministic_and_complete(self):
        if not (ROOT / "Quantum" / "web" / "frontend" / "dist" / "index.html").is_file():
            self.skipTest("frontend build is not present; run npm ci && npm run build in Quantum/web/frontend")
        version = build_package.version_of(ROOT)
        with tempfile.TemporaryDirectory() as first_tmp, tempfile.TemporaryDirectory() as second_tmp:
            first = Path(first_tmp)
            second = Path(second_tmp)
            self._build(first)
            self._build(second)
            name = f"qitap-{version}.zip"
            first_hash = hashlib.sha256((first / name).read_bytes()).hexdigest()
            second_hash = hashlib.sha256((second / name).read_bytes()).hexdigest()
            self.assertEqual(first_hash, second_hash)
            expected_line = f"{first_hash}  {name}\n"
            self.assertEqual((first / "SHA256SUMS").read_text(encoding="utf-8"), expected_line)

            with zipfile.ZipFile(first / name) as archive:
                names = set(archive.namelist())
            root = f"qitap-{version}"
            for required in (
                "README.md",
                "LICENSE",
                "VERSION",
                "CHANGELOG.md",
                "SECURITY.md",
                "install.py",
                "verify.py",
                "build_package.py",
                "docs/install.md",
                "Quantum/pyproject.toml",
                "Quantum/qitap/core.py",
                "Quantum/web/backend/main.py",
                "Quantum/web/frontend/dist/index.html",
                "tests/test_release.py",
            ):
                self.assertIn(f"{root}/{required}", names)
            self.assertFalse(any("node_modules/" in item for item in names))
            self.assertFalse(any("__pycache__/" in item or item.endswith(".pyc") for item in names))
            self.assertFalse(any("qitap.egg-info/" in item for item in names))
            self.assertFalse(any(".venv/" in item for item in names))

    def test_cli_scripts_have_help(self):
        for script in ("install.py", "verify.py", "build_package.py"):
            completed = subprocess.run(
                [sys.executable, str(ROOT / script), "--help"],
                cwd=ROOT,
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(completed.returncode, 0, completed.stderr)
            self.assertIn("usage:", completed.stdout.lower())


if __name__ == "__main__":
    unittest.main()
