"""Every YAML file loads (Home Assistant's own tags allowed). One test of the battery: run() -> (checks, failures), or None if its tool is not installed."""
from __future__ import annotations

from _comun import ROOT, files, read  # noqa: F401


def run() -> tuple[int, list[str]] | None:
    try:
        import yaml
    except ImportError:
        return None

    class Loader(yaml.SafeLoader):
        pass
    Loader.add_multi_constructor("!", lambda loader, suffix, node: None)      # Home Assistant's own tags (!include, !secret…)
    bad = []
    ys = files(".yaml", ".yml")
    for f in ys:
        try:
            list(yaml.load_all(read(f), Loader=Loader))
        except yaml.YAMLError as exc:
            bad.append(f"{f}: {str(exc).splitlines()[0]}")
    return len(ys), bad
