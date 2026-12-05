"""No trace of any AI: in the files, and in the commits (after the repo's «rastro_desde» in .bateria.json, if it has one). One test of the battery: run() -> (checks, failures), or None if its tool is not installed."""
from __future__ import annotations

import re
import subprocess

from _comun import ROOT, config, files, read  # noqa: F401

_VENDOR = re.compile("|".join(("cl" + "aude", "anth" + "ropic")), re.I)


def run() -> tuple[int, list[str]]:
    """No trace of any AI: in the files and in the commit messages and authors."""
    every = files("")
    bad = [f for f in every if _VENDOR.search(f) or not f.endswith((".png", ".jpg", ".gif", ".ico", ".woff2", ".pdf")) and _VENDOR.search(read(f))]
    # older commits, from before the rule, can be left out with «rastro_desde» in the repo's .bateria.json: rewriting them is the owner's call
    log = subprocess.run(["git", "log", "--format=%H %an %ae%n%B", *([f"{config()['rastro_desde']}..HEAD"] if config().get("rastro_desde") else [])], cwd=ROOT, capture_output=True, text=True).stdout
    bad += [f"commit: {line[:80]}" for line in log.splitlines() if _VENDOR.search(line)]
    return len(every) + log.count("\n"), bad
