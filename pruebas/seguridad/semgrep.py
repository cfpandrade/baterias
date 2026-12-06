"""Semgrep with the battery's own rules (configuracion/semgrep.yml), the same every run: no registry, no network, no metrics. One test of the
battery: run() -> (checks, failures), or None if its tool is not installed."""
from __future__ import annotations

import json
import os
import shutil
import subprocess

from _comun import ROOT, files

RULES = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "configuracion", "semgrep.yml")


def run() -> tuple[int, list[str]] | None:
    if not shutil.which("semgrep"):
        return None
    src = files(".py", ".js", ".ts", ".mjs")
    if not src:
        return 0, []
    r = subprocess.run(["semgrep", "scan", "--config", RULES, "--json", "--metrics=off", "--disable-version-check", "--quiet", *src],
                       cwd=ROOT, capture_output=True, text=True)
    try:
        d = json.loads(r.stdout or "{}")
    except ValueError:
        return len(src), [f"semgrep no ha podido revisar: {(r.stderr or r.stdout).strip()[:300]}"]
    bad = [f"{x['path']}:{x['start']['line']}: {x['check_id'].rsplit('.', 1)[-1]}: {x['extra']['message']}" for x in d.get("results", [])]
    bad += [f"semgrep: {e.get('message', e)}"[:300] for e in d.get("errors", []) if e.get("level") == "error"]
    return len(src), bad
