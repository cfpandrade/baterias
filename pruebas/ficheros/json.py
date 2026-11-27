"""Every JSON file loads. One test of the battery: run() -> (checks, failures), or None if its tool is not installed."""
from __future__ import annotations

import json

from _comun import ROOT, files, read  # noqa: F401


def run() -> tuple[int, list[str]]:
    bad = []
    js = files(".json")
    for f in js:
        try:
            json.loads(read(f))
        except ValueError as exc:
            bad.append(f"{f}: {exc}")
    return len(js), bad
