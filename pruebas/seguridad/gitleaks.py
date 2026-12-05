"""gitleaks on the repo's tracked files: keys, tokens and passwords written in the code. The finding is reported by rule, file and line, never
by its value. A repo with no files passes with nothing to check. One test of the battery: run() -> (checks, failures), or None if its tool is
not installed."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile

from _comun import ROOT, files


def run() -> tuple[int, list[str]] | None:
    if not shutil.which("gitleaks"):
        return None
    every = [f for f in files("") if not f.endswith((".png", ".jpg", ".jpeg", ".gif", ".ico", ".woff", ".woff2", ".pdf"))]
    if not every:
        return 0, []
    with tempfile.TemporaryDirectory() as tmp:            # only the tracked files: not the battery's own checkout, not build output
        src = os.path.join(tmp, "src")
        for f in every:
            os.makedirs(os.path.dirname(os.path.join(src, f)), exist_ok=True)
            shutil.copy2(os.path.join(ROOT, f), os.path.join(src, f))
        report = os.path.join(tmp, "informe.json")
        r = subprocess.run(["gitleaks", "dir", src, "--no-banner", "--redact", "--exit-code", "0", "--report-format", "json",
                            "--report-path", report, "--log-level", "error"], capture_output=True, text=True)
        try:
            with open(report, encoding="utf-8") as h:
                found = json.load(h) or []
        except (OSError, ValueError):
            return len(every), [f"gitleaks no ha podido revisar: {(r.stderr or r.stdout).strip()[:300]}"]
    bad = [f"{os.path.relpath(x.get('File', '?'), src)}:{x.get('StartLine', '?')}: {x.get('RuleID', '?')}" for x in found]
    return len(every), sorted(set(bad))
