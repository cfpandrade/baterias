"""Trivy on the repo's files (fs): vulnerable dependencies and configuration mistakes (Dockerfiles, workflows, compose…), high and critical
only, and only what has a fix. One test of the battery: run() -> (checks, failures), or None if its tool is not installed."""
from __future__ import annotations

import json
import shutil
import subprocess

from _comun import ROOT


def run() -> tuple[int, list[str]] | None:
    if not shutil.which("trivy"):
        return None
    r = subprocess.run(["trivy", "fs", "--scanners", "vuln,misconfig", "--severity", "HIGH,CRITICAL", "--ignore-unfixed", "--format", "json",
                        "--quiet", "--skip-dirs", ".bateria", "--skip-dirs", ".git", "."], cwd=ROOT, capture_output=True, text=True)
    try:
        d = json.loads(r.stdout or "{}")
    except ValueError:
        return 1, [f"trivy no ha podido revisar: {(r.stderr or r.stdout).strip()[:300]}"]
    if r.returncode:
        return 1, [f"trivy no ha podido revisar: {r.stderr.strip()[:300]}"]
    bad, n = [], 0
    for res in d.get("Results") or []:
        n += 1
        for v in res.get("Vulnerabilities") or []:
            bad.append(f"{res['Target']}: {v['PkgName']} {v.get('InstalledVersion', '')}: {v['VulnerabilityID']} ({v['Severity']}), "
                       f"arreglado en {v.get('FixedVersion', '?')}")
        for m in res.get("Misconfigurations") or []:
            if m.get("Status") == "FAIL":
                bad.append(f"{res['Target']}: {m['ID']} ({m['Severity']}): {m.get('Title', '')}")
    return n, bad
