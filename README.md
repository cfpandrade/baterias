# baterias

One test battery for all my repos. The general tests live here, one file per test in `pruebas/<layer>/`; every repo runs them against its own
code and adds only its own tests, in its own `pruebas/` folder with the same shape (a file with a `run()` that returns `(checks, failures)`, or
`None` if its tool is missing). Every file found runs, and every test is compulsory.

- Run it locally: `python correr.py --repo ../my-repo` (`--solo name,name` for some; `--ci` to fail when a tool is missing).
- In a repo: copy `ejemplo/.github/workflows/ciclo.yml`. On a push to `dev` the battery runs; with it green and the security review
  (`seguridad/revision` status) green, `dev` goes to `main` by itself, with a tag and a release.
- Optional `.bateria.json` in the repo: `{"saltar": ["regex", …], "rastro_desde": "<commit>"}`.

Layers: `codigo` (syntax, indentation, lint), `ficheros` (YAML, JSON, JavaScript), `seguridad` (secrets, no AI trace), `comportamiento` (the
repo's `tests/` with pytest).
