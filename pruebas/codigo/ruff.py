"""ruff, with the battery's own rules (configuracion/ruff.toml): pyflakes, the pycodestyle errors and the bugbear bugs. One test of the battery: run() ->
(checks, failures), or None if its tool is not installed."""
from __future__ import annotations

import os
import shutil
import subprocess

from _comun import ROOT, files

CONFIG = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "configuracion", "ruff.toml")


def run() -> tuple[int, list[str]] | None:
    if not shutil.which("ruff"):
        return None
    py = files(".py")
    if not py:
        return 0, []
    r = subprocess.run(["ruff", "check", "--config", CONFIG, "--output-format", "concise", "--no-cache", "--quiet", *py],
                       cwd=ROOT, capture_output=True, text=True)
    bad = [line for line in r.stdout.splitlines() if line.strip() and not line.startswith(("Found ", "[*] "))]
    if r.returncode and not bad:
        bad = [f"ruff no ha podido revisar: {(r.stderr or r.stdout).strip()[:300]}"]
    return len(py), bad
