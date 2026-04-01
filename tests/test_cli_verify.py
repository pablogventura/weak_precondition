"""Subcomando ``weak-precondition verify``."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC_PY = ROOT / "weak_precondition" / "demos" / "verify_spec_contador.py"
SPEC_JSON = ROOT / "weak_precondition" / "demos" / "verify_spec_contador.json"


def test_cli_verify_spec_contador_py_exit_0() -> None:
    r = subprocess.run(
        [sys.executable, "-m", "weak_precondition.cli", "verify", str(SPEC_PY), "-q"],
        cwd=str(ROOT),
        check=False,
        capture_output=True,
        text=True,
    )
    assert r.returncode == 0, r.stderr


def test_cli_verify_spec_contador_json_exit_0() -> None:
    r = subprocess.run(
        [sys.executable, "-m", "weak_precondition.cli", "verify", str(SPEC_JSON), "-q"],
        cwd=str(ROOT),
        check=False,
        capture_output=True,
        text=True,
    )
    assert r.returncode == 0, r.stderr
