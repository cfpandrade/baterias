"""Every Python file parses. One test of the battery: run() -> (checks, failures), or None if its tool is not installed."""
from __future__ import annotations

import ast

from _comun import ROOT, files, read  # noqa: F401


def run() -> tuple[int, list[str]]:
    bad = []
    py = files(".py")
    for f in py:
        try:
            ast.parse(read(f), f)
        except SyntaxError as exc:
            bad.append(f"{f}:{exc.lineno}: {exc.msg}")
    return len(py), bad
