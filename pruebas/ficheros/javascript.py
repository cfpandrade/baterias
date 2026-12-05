"""The JavaScript of www parses: the .js files and the pages' inline scripts. One test of the battery: run() -> (checks, failures), or None if its tool is not installed."""
from __future__ import annotations

import os
import re
import shutil
import subprocess

from _comun import ROOT, files, read  # noqa: F401

_SCRIPT = re.compile(r"<script(?![^>]*\bsrc=)(?![^>]*type=[\"'](?:module|application/(?:ld\+)?json|text/template)[\"'])[^>]*>(.*?)</script[^>]*>", re.S | re.I)


def run() -> tuple[int, list[str]] | None:
    """The JavaScript of www parses: the .js files and every inline <script> of the pages (node --check)."""
    node = shutil.which("node")
    if not node:
        return None
    import tempfile
    bad, n = [], 0
    for f in files(".js", ".html"):
        bodies = [read(f)] if f.endswith(".js") else _SCRIPT.findall(read(f))
        for i, body in enumerate(bodies):
            n += 1
            with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as t:
                t.write(body)
            r = subprocess.run([node, "--check", t.name], capture_output=True, text=True)
            os.unlink(t.name)
            if r.returncode:
                msg = next((line for line in r.stderr.splitlines() if "Error" in line), r.stderr.strip()[:160])
                bad.append(f"{f}{f' (script {i + 1})' if not f.endswith('.js') else ''}: {msg}")
    return n, bad
