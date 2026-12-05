"""yamllint on every YAML file (.yml, .yaml), workflows included, with the battery's rules (configuracion/yamllint.yml): errors fail, warnings
do not. A repo with no YAML passes with nothing to check. One test of the battery: run() -> (checks, failures), or None if its tool is not
installed."""
from __future__ import annotations

import os
import shutil
import subprocess

from _comun import ROOT, files

CONFIG = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "configuracion", "yamllint.yml")


def run() -> tuple[int, list[str]] | None:
    if not shutil.which("yamllint"):
        return None
    ym = files(".yml", ".yaml")
    if not ym:
        return 0, []
    r = subprocess.run(["yamllint", "-c", CONFIG, "-f", "parsable", *ym], cwd=ROOT, capture_output=True, text=True)
    bad = [line for line in r.stdout.splitlines() if "[error]" in line]
    if r.returncode and not bad:
        bad = [f"yamllint no ha podido revisar: {(r.stderr or r.stdout).strip()[:300]}"]
    return len(ym), bad
