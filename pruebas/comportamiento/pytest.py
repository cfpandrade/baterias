"""Every test of tests/ passes (pytest finds them by itself). One test of the battery: run() -> (checks, failures), or None if its tool is not installed."""
from __future__ import annotations

import re
import subprocess
import sys

from _comun import ROOT, files, read  # noqa: F401


def run() -> tuple[int, list[str]] | None:
    try:
        import pytest  # noqa: F401
    except ImportError:
        return None
    import os
    if not os.path.isdir(os.path.join(ROOT, "tests")):
        return 0, []                                  # a repo with no tests of its own passes on the general ones
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"], cwd=ROOT, capture_output=True, text=True)
    tail = r.stdout.strip().splitlines()[-1:] or [""]
    m = re.search(r"(\d+) passed", tail[0])
    failed = [line for line in r.stdout.splitlines() if line.startswith("FAILED")]
    return int(m.group(1) if m else 0) + len(failed), failed if r.returncode or failed else []
