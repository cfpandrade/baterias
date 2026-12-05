"""mypy on the repo's Python: the types the code declares must agree. It uses the repo's own mypy settings if it has them, and otherwise the
battery's (configuracion/mypy.ini), which leave untyped code and libraries without types alone. A repo with no Python passes with nothing to
check. One test of the battery: run() -> (checks, failures), or None if its tool is not installed."""
from __future__ import annotations

import os
import shutil
import subprocess

from _comun import ROOT, files, read

CONFIG = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "configuracion", "mypy.ini")


def _own_config() -> bool:
    if any(os.path.isfile(os.path.join(ROOT, f)) for f in ("mypy.ini", ".mypy.ini")):
        return True
    return any(os.path.isfile(os.path.join(ROOT, f)) and marker in read(f) for f, marker in (("setup.cfg", "[mypy"), ("pyproject.toml", "[tool.mypy")))


def run() -> tuple[int, list[str]] | None:
    if not shutil.which("mypy"):
        return None
    py = [f for f in files(".py") if not f.startswith(("tests/", "pruebas/"))]
    if not py:
        return 0, []
    args = ["mypy", "--no-error-summary", "--hide-error-context", "--no-color-output", "--show-error-codes", "--no-incremental",
            "--cache-dir", os.devnull]
    if not _own_config():
        args += ["--config-file", CONFIG]
    r = subprocess.run([*args, *py], cwd=ROOT, capture_output=True, text=True)
    # a class keyword (class Flow(ConfigFlow, domain=DOMAIN)) on a base from a library without types: mypy blames object, a false alarm
    bad = [line for line in r.stdout.splitlines() if ": error:" in line and 'for "__init_subclass__" of "object"' not in line]
    if r.returncode and not bad and ": error:" not in r.stdout:
        bad = [f"mypy no ha podido revisar: {(r.stderr or r.stdout).strip()[:300]}"]
    return len(py), bad
