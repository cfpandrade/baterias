"""The runner finds every test, the general ones and the repo's own, and every one is compulsory."""
import os
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parents[1]


def _repo(tmp_path, own=None):
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    (tmp_path / "a.py").write_text("x = 1\n")
    if own:
        (tmp_path / "pruebas" / "mio").mkdir(parents=True)
        (tmp_path / "pruebas" / "mio" / "propia.py").write_text(own)
    subprocess.run(["git", "-C", str(tmp_path), "add", "-A"], check=True)
    return subprocess.run([sys.executable, str(HERE / "correr.py"), "--repo", str(tmp_path), "--solo", "sintaxis,mio"], capture_output=True, text=True)


def test_las_generales_y_las_propias(tmp_path):
    r = _repo(tmp_path, "def run():\n    return 2, []\n")
    assert r.returncode == 0 and "codigo/sintaxis" in r.stdout and "propias/mio/propia" in r.stdout, r.stdout


def test_una_propia_que_falla_para_todo(tmp_path):
    r = _repo(tmp_path, "def run():\n    return 1, ['no pega la imagen']\n")
    assert r.returncode == 1 and "no pega la imagen" in r.stdout


def test_una_prueba_que_se_rompe_es_un_fallo(tmp_path):
    r = _repo(tmp_path, "def run():\n    raise ValueError('rota')\n")
    assert r.returncode == 1 and "la prueba misma falla" in r.stdout
