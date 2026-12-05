#!/usr/bin/env python3
"""The battery for all my repos: ONE place with the general tests, one file per test in pruebas/<layer>/; every repo runs it
against its own code, and adds only its own tests, in its own pruebas/ folder with the same shape. Every file found runs; every test is compulsory.
Deterministic and with no model. The security review is the battery's test at GitHub's side (the commit status «seguridad/revision»).

Usage: python correr.py [--repo PATH] [--ci] [--solo nombre,nombre]
  --repo: the repo under test (by default, the current folder).
  --ci: a test whose tool is not installed fails (in the CI everything is installed); without it, it is skipped and said.
"""
from __future__ import annotations

import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(sys.argv[sys.argv.index("--repo") + 1]) if "--repo" in sys.argv else os.getcwd()
CI = "--ci" in sys.argv
ONLY = set(sys.argv[sys.argv.index("--solo") + 1].split(",")) if "--solo" in sys.argv else set()


def tests(folder: str) -> list[str]:
    """Every test file of a folder, in order: <layer>/<test>.py (files starting with «_» are shared helpers)."""
    out = []
    for f, dirs, names in os.walk(folder):
        dirs[:] = sorted(d for d in dirs if not d.startswith(("_", ".")))
        out += [os.path.join(f, n) for n in sorted(names) if n.endswith(".py") and not n.startswith("_")]
    return out


def main() -> int:
    os.environ["BATERIA_REPO"] = REPO
    general = os.path.join(HERE, "pruebas")
    own = os.path.join(REPO, "pruebas")
    sys.path.insert(0, general)
    total, failed = 0, 0
    found = [(general, p) for p in tests(general)] + ([(own, p) for p in tests(own)] if os.path.isdir(own) and own != general else [])
    for base, path in found:
        rel = ("" if base == general else "propias/") + os.path.relpath(path, base)[:-3]
        if ONLY and not ONLY & {rel, *rel.split(os.sep)}:          # a test's file, its layer's folder, or «propias»
            continue
        spec = importlib.util.spec_from_file_location(f"bateria_{rel.replace(os.sep, '_')}", path)
        try:
            if spec is None or spec.loader is None:
                raise ImportError(f"no se puede cargar {path}")
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            r = mod.run()
        except Exception as exc:                      # noqa: BLE001  (a test that breaks is a test that fails)
            r = (1, [f"la prueba misma falla: {type(exc).__name__}: {exc}"])
        if r is None:
            print(f"{rel:32} {'FALLA' if CI else 'se salta'}: su herramienta no está instalada")
            failed += CI
            continue
        n, bad = r
        total += n
        print(f"{rel:32} {n:6} comprobaciones  {'bien' if not bad else f'{len(bad)} MAL'}")
        for b in bad[:20]:
            print(f"    {b}")
        if bad and os.environ.get("GITHUB_ACTIONS"):      # all of them in ONE annotation (GitHub keeps few per step): readable with the API
            text = "\n".join(bad)[:60000].replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
            print(f"::error title={rel}::{text}")
        failed += bool(bad)
    print(f"{os.path.basename(REPO)}: {total} comprobaciones; {'TODO BIEN' if not failed else f'{failed} pruebas con fallos'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
