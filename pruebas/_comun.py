"""What every test of the battery shares: the repo it looks at, its files and how to read them."""
from __future__ import annotations

import json
import os
import re
import subprocess

ROOT = os.path.abspath(os.environ.get("BATERIA_REPO") or ".")      # the repo under test (correr.py --repo)


def config() -> dict:
    """The repo's own .bateria.json, optional: {"saltar": [regex, …], "rastro_desde": "<commit>"}."""
    try:
        with open(os.path.join(ROOT, ".bateria.json"), encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


SKIP = re.compile("|".join([r"^(?:\.git/|node_modules/|.*/__pycache__/|\.bateria/)", *config().get("saltar", [])]))


def files(*ext: str) -> list[str]:
    out = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.splitlines()
    return [f for f in out if f.endswith(ext) and not SKIP.match(f) and os.path.isfile(os.path.join(ROOT, f))]


def read(f: str) -> str:
    with open(os.path.join(ROOT, f), encoding="utf-8", errors="replace") as h:
        return h.read()
