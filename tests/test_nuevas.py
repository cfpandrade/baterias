"""The checks added later: each one passes with nothing to check when the repo has no files of its kind, and fails on a real finding."""
import json
import pathlib
import shutil
import subprocess
import sys

import pytest

HERE = pathlib.Path(__file__).resolve().parents[1]


def _run(tmp_path, files, solo):
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    for name, text in files.items():
        p = tmp_path / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
    subprocess.run(["git", "-C", str(tmp_path), "add", "-A"], check=True)
    return subprocess.run([sys.executable, str(HERE / "correr.py"), "--repo", str(tmp_path), "--solo", solo], capture_output=True, text=True)


@pytest.mark.parametrize("solo", ["yamllint", "mypy", "dependencias", "pytest"])
def test_sin_ficheros_de_su_tipo_pasa(tmp_path, solo):
    r = _run(tmp_path, {"README.md": "nada\n"}, solo)
    assert r.returncode == 0 and "0 comprobaciones" in r.stdout, r.stdout


@pytest.mark.skipif(not shutil.which("yamllint"), reason="yamllint")
def test_yamllint_un_error(tmp_path):
    r = _run(tmp_path, {"a.yml": "a: 1\na: 2\n"}, "yamllint")
    assert r.returncode == 1 and "duplication" in r.stdout, r.stdout


@pytest.mark.skipif(not shutil.which("mypy"), reason="mypy")
def test_mypy_un_tipo_que_no_cuadra(tmp_path):
    r = _run(tmp_path, {"a.py": "def f(x: int) -> int:\n    return x\n\n\nf('a')\n"}, "mypy")
    assert r.returncode == 1 and "arg-type" in r.stdout, r.stdout


@pytest.mark.skipif(not shutil.which("gitleaks"), reason="gitleaks")
def test_gitleaks_una_clave_sin_mostrarla(tmp_path):
    key = "ghp_" + "Ab3dE6gH9jK2mN5pQ8sT1vW4yZ7bC0eF3hJ6"
    r = _run(tmp_path, {"conf.py": f'TOKEN = "{key}"\n'}, "gitleaks")
    assert r.returncode == 1 and "conf.py:1" in r.stdout and key not in r.stdout, r.stdout


def test_cobertura_por_debajo_del_minimo(tmp_path):
    files = {
        "m.py": "def a():\n    return 1\n\n\ndef b():\n    return 2\n\n\ndef c():\n    return 3\n",
        "tests/test_m.py": "from m import a\n\n\ndef test_a():\n    assert a() == 1\n",
        "tests/conftest.py": "import sys, os\nsys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))\n",
        ".bateria.json": json.dumps({"cobertura_minima": 90}),
    }
    r = _run(tmp_path, files, "pytest")
    assert r.returncode == 1 and "por debajo del mínimo 90" in r.stdout, r.stdout
