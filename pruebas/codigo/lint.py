"""No undefined names (pyflakes): what would break when the code runs. One test of the battery: run() -> (checks, failures), or None if its tool is not installed."""
from __future__ import annotations

from _comun import ROOT, files, read  # noqa: F401


def run() -> tuple[int, list[str]] | None:
    """Undefined names (pyflakes): what would break when the code runs."""
    try:
        from pyflakes import api, reporter as rep
    except ImportError:
        return None
    import io
    bad = []
    py = files(".py")
    for f in py:
        out = io.StringIO()
        api.check(read(f), f, rep.Reporter(out, out))
        bad += [line for line in out.getvalue().splitlines() if "undefined name" in line]
    return len(py), bad
