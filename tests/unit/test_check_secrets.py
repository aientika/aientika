# Copyright 2026 the Aientika contributors. Licensed under the Apache License, Version 2.0 (see LICENSE).
"""R1: scripts/check-secrets.sh detecta un secreto en lo que agrega un rango de commits.

Control positivo (R60): la clave falsa se arma en tiempo de ejecución, así este archivo no la trae
escrita. Si el modo --rango no revisara nada (como pasaba en el CI, que no tiene índice), la
prueba del secreto quedaría en verde y falla.
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

_SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "check-secrets.sh"

pytestmark = pytest.mark.skipif(
    shutil.which("bash") is None or shutil.which("git") is None, reason="necesita bash y git"
)


def _git(repo: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "config", "user.email", "qa@example.invalid")
    _git(tmp_path, "config", "user.name", "qa")
    (tmp_path / "scripts").mkdir()
    shutil.copy(_SCRIPT, tmp_path / "scripts" / "check-secrets.sh")
    (tmp_path / "app.py").write_text("x = 1\n", encoding="utf-8")
    _git(tmp_path, "add", ".")
    _git(tmp_path, "commit", "-qm", "base")
    return tmp_path


def _correr(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["bash", "scripts/check-secrets.sh", *args], cwd=repo, capture_output=True, text=True
    )


def _commit(repo: Path, nombre: str, texto: str) -> None:
    (repo / nombre).write_text(texto, encoding="utf-8")
    _git(repo, "add", nombre)
    _git(repo, "commit", "-qm", f"agrega {nombre}")


def test_rango_con_clave_falla(repo):
    clave_falsa = "AI" + "za" + "0" * 35
    _commit(repo, "config.py", f'GOOGLE = "{clave_falsa}"\n')
    r = _correr(repo, "--rango", "HEAD~1..HEAD")
    assert r.returncode == 1, r.stdout + r.stderr
    assert "config.py" in r.stderr


def test_rango_con_env_falla(repo):
    _commit(repo, ".env", "DB=1\n")
    assert _correr(repo, "--rango", "HEAD~1..HEAD").returncode == 1


def test_rango_limpio_pasa(repo):
    _commit(repo, "otro.py", "y = 2\n")
    r = _correr(repo, "--rango", "HEAD~1..HEAD")
    assert r.returncode == 0, r.stdout + r.stderr


def test_rango_que_no_existe_es_no_pude_verificar(repo):
    assert _correr(repo, "--rango", "noexiste..HEAD").returncode == 2


def test_indice_con_clave_falla(repo):
    clave_falsa = "sk-" + "ant-" + "x" * 30
    (repo / "k.py").write_text(f'K = "{clave_falsa}"\n', encoding="utf-8")
    _git(repo, "add", "k.py")
    assert _correr(repo).returncode == 1
