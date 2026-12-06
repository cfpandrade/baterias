"""pip-audit on the Python dependencies the repo declares: every requirements*.txt, and the requirements of a Home Assistant integration's
manifest.json. Any known vulnerability fails. A repo that declares none passes with nothing to check. One test of the battery:
run() -> (checks, failures), or None if its tool is not installed."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile

from _comun import ROOT, files, read


def _manifest_requirements() -> list[str]:
    out = []
    for f in files("manifest.json"):
        if f.startswith("custom_components/"):
            try:
                out += [r for r in json.loads(read(f)).get("requirements", []) if isinstance(r, str)]
            except ValueError:
                pass                                      # a broken manifest is the JSON test's and hassfest's to report
    return out


def run() -> tuple[int, list[str]] | None:
    if not shutil.which("pip-audit"):
        return None
    reqs = [f for f in files(".txt") if os.path.basename(f).startswith("requirements")]
    manifest = _manifest_requirements()
    if not reqs and not manifest:
        return 0, []
    bad: list[str] = []
    with tempfile.TemporaryDirectory() as tmp:
        if manifest:
            p = os.path.join(tmp, "manifest-requirements.txt")
            with open(p, "w", encoding="utf-8") as h:
                h.write("\n".join(manifest) + "\n")
            reqs_paths = [(f, os.path.join(ROOT, f)) for f in reqs] + [("manifest.json", p)]
        else:
            reqs_paths = [(f, os.path.join(ROOT, f)) for f in reqs]
        for name, path in reqs_paths:
            r = subprocess.run(["pip-audit", "-r", path, "--format", "json", "--progress-spinner", "off"], cwd=ROOT, capture_output=True, text=True)
            try:
                d = json.loads(r.stdout or "{}")
            except ValueError:
                bad.append(f"{name}: pip-audit no ha podido revisar: {(r.stderr or r.stdout).strip()[-300:]}")
                continue
            for dep in d.get("dependencies", []):
                for v in dep.get("vulns", []):
                    fix = ", ".join(v.get("fix_versions") or []) or "sin arreglo"
                    bad.append(f"{name}: {dep['name']} {dep.get('version', '')}: {v['id']} (arreglado en {fix})")
    return len(reqs_paths), bad
