"""shellcheck on every shell script (.sh), warnings and errors. One test of the battery: run() -> (checks, failures), or None if its tool is not
installed."""
from __future__ import annotations

import shutil
import subprocess

from _comun import ROOT, files


def run() -> tuple[int, list[str]] | None:
    if not shutil.which("shellcheck"):
        return None
    sh = files(".sh")
    if not sh:
        return 0, []
    r = subprocess.run(["shellcheck", "--severity=warning", "--format=gcc", *sh], cwd=ROOT, capture_output=True, text=True)
    bad = [line for line in r.stdout.splitlines() if line.strip()]
    if r.returncode and not bad:
        bad = [f"shellcheck no ha podido revisar: {r.stderr.strip()[:300]}"]
    return len(sh), bad
