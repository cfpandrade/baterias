# baterias

One test battery for all my repos. The general tests live here, one file per test in `pruebas/<layer>/`; every repo runs them against its own
code and adds only its own tests, in its own `pruebas/` folder with the same shape (a file with a `run()` that returns `(checks, failures)`, or
`None` if its tool is missing). Every file found runs, and every test is compulsory.

- Run it locally: `python correr.py --repo ../my-repo` (`--solo name,name` for some; `--ci` to fail when a tool is missing).
- In a repo: copy `ejemplo/.github/workflows/ciclo.yml`. On a push to `dev` the battery runs; with it green and the security review
  (`seguridad/revision` status) green, `dev` goes to `main` by itself, with a tag and a release.
- Optional `.bateria.json` in the repo: `{"saltar": ["regex", …], "rastro_desde": "<commit>"}`.

Layers: `codigo` (syntax, indentation, pyflakes, ruff with `configuracion/ruff.toml`, shellcheck), `ficheros` (YAML, JSON, JavaScript),
`seguridad` (secrets, no AI trace, Semgrep with the fixed rules of `configuracion/semgrep.yml`, Trivy on the files for high and critical),
`comportamiento` (the repo's `tests/` with pytest).

Besides the tests, `bateria.yml` runs CodeQL when the calling repo is public, and hassfest and the HACS validation when it has
`custom_components/*/manifest.json`. Each job is a check `bateria / …` of the commit; the gate (`puerta.yml`) needs every one green or skipped
plus `seguridad/revision`, and when it does not promote it fails and says why. `bateria_ref` (input) picks the version of this repo's tests
(`dev` to try a change); `prueba.yml` does that on every push to `dev`, with the gate in trial mode, which never pushes.
