"""No key, token or password in any file (fake ones in the tests carry «clave falsa de prueba»). One test of the battery: run() -> (checks, failures), or None if its tool is not installed."""
from __future__ import annotations

import re

from _comun import ROOT, files, read  # noqa: F401

_SECRET = re.compile(r"eyJ[\w-]{15,}\.eyJ[\w-]{10,}\.[\w-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY-----|\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}|\bgithub_pat_[A-Za-z0-9_]{30,}"
                     r"|\bxox[abp]-[A-Za-z0-9-]{20,}|\bAKIA[0-9A-Z]{16}\b|\bsk-[A-Za-z0-9]{32,}|\bAIza[0-9A-Za-z_-]{35}\b")


def run() -> tuple[int, list[str]]:
    bad = []
    every = files("")
    for f in every:
        if f.endswith((".png", ".jpg", ".jpeg", ".gif", ".ico", ".webp", ".woff", ".woff2", ".ttf", ".mp3", ".wav", ".pdf", ".zip", ".tgz")):
            continue
        for i, line in enumerate(read(f).splitlines(), 1):
            if _SECRET.search(line) and "clave falsa de prueba" not in line:      # (the tests that check the filter carry fake ones, marked)
                bad.append(f"{f}:{i}: parece una clave")
    return len(every), bad
