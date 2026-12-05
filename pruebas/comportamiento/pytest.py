"""Every test of tests/ passes (pytest finds them by itself), measured with coverage: if the repo's .bateria.json or the battery
(configuracion/cobertura.json) sets a minimum ("cobertura_minima", a percentage), the total coverage of the repo's own code below it fails.
A repo with no tests passes on the general ones. One test of the battery: run() -> (checks, failures), or None if its tool is not installed."""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

from _comun import ROOT, config

DEFAULT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "configuracion", "cobertura.json")


def minimum() -> float | None:
    """The repo's own minimum, else the battery's; None when nobody set one (then coverage is measured but nothing fails for it)."""
    own = config().get("cobertura_minima")
    if own is not None:
        return float(own)
    try:
        with open(DEFAULT, encoding="utf-8") as h:
            v = json.load(h).get("cobertura_minima")
        return None if v is None else float(v)
    except (OSError, ValueError):
        return None


def run() -> tuple[int, list[str]] | None:
    try:
        import coverage  # noqa: F401
        import pytest  # noqa: F401
    except ImportError:
        return None
    if not os.path.isdir(os.path.join(ROOT, "tests")):
        return 0, []                                  # a repo with no tests of its own passes on the general ones
    tmp = tempfile.mkdtemp(prefix="bateria-cobertura-")
    data = os.path.join(tmp, "datos")
    rc = os.path.join(tmp, "coveragerc")
    with open(rc, "w", encoding="utf-8") as h:            # also the code the tests start in a subprocess (python mi_script.py) counts
        h.write(f"[run]\nsource = .\nomit = tests/*,pruebas/*,.bateria/*,*/site-packages/*\nparallel = true\npatch = subprocess\n"
                f"data_file = {data}\n")
    env = {**os.environ, "COVERAGE_RCFILE": rc}
    r = subprocess.run([sys.executable, "-m", "coverage", "run", f"--rcfile={rc}", "-m", "pytest", "-q", "-p", "no:cacheprovider"],
                       cwd=ROOT, capture_output=True, text=True, env=env)
    subprocess.run([sys.executable, "-m", "coverage", "combine", f"--rcfile={rc}", "-q"], cwd=ROOT, capture_output=True, text=True, env=env)
    tail = r.stdout.strip().splitlines()[-1:] or [""]
    m = re.search(r"(\d+) passed", tail[0])
    failed = [line for line in r.stdout.splitlines() if line.startswith("FAILED")]
    bad = failed if r.returncode or failed else []
    if r.returncode and not failed and r.returncode != 5:  # 5: no tests collected
        bad = [f"pytest no ha podido correr: {(r.stdout or r.stderr).strip()[-300:]}"]
    n = int(m.group(1) if m else 0) + len(failed)
    low = minimum()
    if low is not None:
        t = subprocess.run([sys.executable, "-m", "coverage", "report", f"--rcfile={rc}", "--format=total"], cwd=ROOT, capture_output=True,
                           text=True, env=env)
        n += 1
        try:
            total = float(t.stdout.strip())
            if total < low:
                bad.append(f"cobertura {total:.0f} % por debajo del mínimo {low:.0f} %")
        except ValueError:
            bad.append(f"no se ha podido medir la cobertura: {(t.stderr or t.stdout).strip()[:200]}")
    shutil.rmtree(tmp, ignore_errors=True)
    return n, bad
