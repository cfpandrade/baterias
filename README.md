# baterias

One test battery for all my repos. The general tests live here, one file per test in `pruebas/<layer>/`; every repo runs them against its own
code and adds only its own tests, in its own `pruebas/` folder with the same shape (a file with a `run()` that returns `(checks, failures)`, or
`None` if its tool is missing). Every file found runs, and every test is compulsory.

- Run it locally: `python correr.py --repo ../my-repo` (`--solo name,name` for some; `--ci` to fail when a tool is missing).
- In a repo: copy `ejemplo/.github/workflows/ciclo.yml`. On a push to `dev` the battery runs; with it green, `dev` goes to
  `main` by itself, with a tag and a release.
- Optional `.bateria.json` in the repo: `{"saltar": ["regex", …], "rastro_desde": "<commit>", "cobertura_minima": 80}`.

Layers: `codigo` (syntax, indentation, pyflakes, ruff with `configuracion/ruff.toml`, mypy with the repo's settings or
`configuracion/mypy.ini`, shellcheck), `ficheros` (YAML, JSON, JavaScript, yamllint with `configuracion/yamllint.yml`), `seguridad` (secrets with
the battery's rules and with gitleaks, no AI trace, pip-audit on `requirements*.txt` and a Home Assistant manifest's requirements, Semgrep with the
fixed rules of `configuracion/semgrep.yml`, Trivy on the files for high and critical), `comportamiento` (the repo's `tests/` with pytest, measured
with coverage: under `cobertura_minima`, the repo's or `configuracion/cobertura.json`, it fails; a repo with no `tests/` folder is not measured and passes).

Every test checks only the files of its kind: a repo with none passes it with 0 checks (no YAML, yamllint passes; no Python, mypy passes).

Besides the tests, `bateria.yml` runs CodeQL when the calling repo is public, and hassfest, plus the HACS validation when the repo is public, when it has
`custom_components/*/manifest.json`. Each job is a check `bateria / …` of the commit; the gate (`puerta.yml`) needs every one green or skipped,
and when it does not promote it fails and says why. `bateria_ref` (input) picks the version of this repo's tests
(`dev` to try a change); `prueba.yml` does that on every push to `dev`, with the gate in trial mode, which never pushes.
