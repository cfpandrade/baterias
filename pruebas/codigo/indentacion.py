"""Spaces only in the indentation, never tabs, and consistent. One test of the battery: run() -> (checks, failures), or None if its tool is not installed."""
from __future__ import annotations

import os
import tokenize

from _comun import ROOT, files, read  # noqa: F401


def run() -> tuple[int, list[str]]:
    """Spaces only, never tabs, and a consistent indent (tokenize refuses an inconsistent one)."""
    bad = []
    py = files(".py")
    for f in py:
        try:
            with open(os.path.join(ROOT, f), "rb") as h:
                for tok in tokenize.tokenize(h.readline):
                    if tok.type == tokenize.INDENT and "\t" in tok.string:
                        bad.append(f"{f}:{tok.start[0]}: tabulador en la sangría")
                        break
        except (tokenize.TokenError, IndentationError, SyntaxError) as exc:
            bad.append(f"{f}: {exc}")
    return len(py), bad
