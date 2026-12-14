# Copyright 2026 the Aientika contributors. Licensed under the Apache License, Version 2.0 (see LICENSE).
"""Regla A3: todo commit que toca código lleva el renglón `Responsable:` con una persona real.

Pieza Q1 del estándar de desarrollo (docs/metodologia/ESTANDAR_DESARROLLO.md). Qué cuenta como
«código» lo dice `docs/reglas/rutas_codigo.txt` (un prefijo por línea); si no existe, es `src/`.
Una IA puede proponer un cambio, pero nunca es su responsable.

- `--mensaje <archivo>` (hook commit-msg): bloquea el commit sin el renglón. Se salta con
  `--no-verify`, por eso existe la segunda capa.
- `--rango BASE..HEAD` (despliegue): recorre lo que trae la salida y falla si algún commit que
  toca código no tiene responsable o dice «sin responsable».
- `--rango BASE..HEAD --permitir-sin-responsable` (CI de cada PR): falla solo si falta el renglón o
  está mal escrito; «sin responsable (espera OK)» es un estado válido mientras el PR espera.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import unicodedata
from dataclasses import dataclass
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

ROOT = Path(__file__).resolve().parents[1]
LISTA = ROOT / "docs" / "reglas" / "responsables.txt"
RUTAS = ROOT / "docs" / "reglas" / "rutas_codigo.txt"
# El commit que agrega este archivo marca el corte: lo anterior no se re-etiqueta (spec, A3 punto 5).
ESTE_ARCHIVO = "scripts/verificar_responsable.py"
FORMATO = "Responsable: <persona>, <dd/mm/aaaa>, «<cita de lo que pidió o aceptó>»"

_RENGLON = re.compile(r"^Responsable:\s*(.+?)\s*$", re.MULTILINE | re.IGNORECASE)
_CON_PERSONA = re.compile(r"^([^,]+),\s*(\d{1,2}/\d{1,2}/\d{4}),\s*(.+)$")
_SIN_RESPONSABLE = re.compile(r"^sin responsable\b", re.IGNORECASE)
# Una IA propone; nunca es la responsable.
_IA = re.compile(
    r"\b(claude|fable|opus|sonnet|haiku|gemini|gpt|ia|ai|sesion|agente|sub-?agente|bot)\b"
)


def _normal(texto: str) -> str:
    """Minúsculas, sin tildes, sin paréntesis y con espacios simples."""
    sin_tildes = "".join(
        c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn"
    )
    sin_paren = re.sub(r"\([^)]*\)", " ", sin_tildes.lower())
    return " ".join(sin_paren.split())


def cargar_personas(ruta: Path = LISTA) -> set[str]:
    """Alias normalizados de las personas habilitadas. Una lista vacía es un error, no un «nadie»."""
    alias: set[str] = set()
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        if linea.strip() and not linea.lstrip().startswith("#"):
            alias.update(_normal(a) for a in linea.split(",") if a.strip())
    if not alias:
        raise SystemExit(
            f"[responsable] {ruta} no tiene ninguna persona: no hay contra qué validar."
        )
    return alias


@dataclass(frozen=True)
class Veredicto:
    """`ok` dice si el mensaje pasa; `sin_responsable` lo marca para que el deploy lo frene."""

    ok: bool
    motivo: str
    sin_responsable: bool = False


def evaluar_mensaje(mensaje: str, personas: set[str]) -> Veredicto:
    """Lee el renglón `Responsable:` de un mensaje de commit. Pura: no toca git."""
    encontrados = _RENGLON.findall(mensaje)
    if not encontrados:
        return Veredicto(False, f"falta el renglón «{FORMATO}»")
    valor = encontrados[-1]
    if _SIN_RESPONSABLE.match(valor):
        return Veredicto(True, "sin responsable: espera OK (frena el deploy a prod)", True)
    partes = _CON_PERSONA.match(valor)
    if not partes:
        return Veredicto(False, f"el renglón no tiene la forma «{FORMATO}»: {valor!r}")
    persona, _fecha, cita = partes.groups()
    nombre = _normal(persona)
    if _IA.search(nombre):
        return Veredicto(False, f"una IA no puede ser responsable: {persona.strip()!r}")
    if nombre not in personas:
        return Veredicto(
            False, f"{persona.strip()!r} no está en {LISTA.relative_to(ROOT).as_posix()}"
        )
    if not re.search(r"[«\"“].+[»\"”]", cita):
        return Veredicto(
            False, "falta la cita textual entre comillas («...») de lo que pidió o aceptó"
        )
    return Veredicto(True, f"responsable: {persona.strip()}")


def cargar_rutas(ruta: Path = RUTAS) -> tuple[str, ...]:
    """Prefijos que cuentan como código en este repo. Sin archivo, `src/`."""
    if not ruta.exists():
        return ("src/",)
    prefijos = tuple(
        linea.strip().replace("\\", "/")
        for linea in ruta.read_text(encoding="utf-8").splitlines()
        if linea.strip() and not linea.lstrip().startswith("#")
    )
    if not prefijos:
        raise SystemExit(f"[responsable] {ruta} no tiene ningún prefijo: no sé qué es código.")
    return prefijos


def toca_codigo(rutas: list[str], prefijos: tuple[str, ...] | None = None) -> bool:
    """El renglón se exige solo si el cambio toca código (prompts, plantillas y migraciones incluidos)."""
    prefijos = cargar_rutas() if prefijos is None else prefijos
    return any(r.replace("\\", "/").startswith(prefijos) for r in rutas)


def toca_src(rutas: list[str]) -> bool:
    """Alias: equivale a `toca_codigo` con las rutas del repo."""
    return toca_codigo(rutas)


def _git(*args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True
    ).stdout


def _en_merge() -> bool:
    return Path(_git("rev-parse", "--git-path", "MERGE_HEAD").strip()).exists()


def modo_mensaje(archivo: Path, personas: set[str]) -> int:
    """Hook commit-msg: el mensaje aún no es commit; las rutas salen del índice."""
    if _en_merge():
        return 0  # los commits que trae el merge se revisan uno por uno en el deploy
    rutas = _git("diff", "--cached", "--name-only").splitlines()
    if not toca_codigo(rutas):
        return 0
    veredicto = evaluar_mensaje(archivo.read_text(encoding="utf-8", errors="replace"), personas)
    if veredicto.ok:
        print(f"[responsable] {veredicto.motivo}")
        return 0
    print(f"[responsable] commit BLOQUEADO: {veredicto.motivo}")
    print("[responsable] el cambio toca código: nombrá a la persona que lo pidió o lo aceptó.")
    return 1


def _corte() -> str | None:
    """El commit que agregó este verificador: él y sus ancestros quedan fuera del control."""
    salida = _git("log", "--diff-filter=A", "--format=%H", "--", ESTE_ARCHIVO).split()
    return salida[-1] if salida else None


def _fecha(sha: str) -> int:
    """Fecha de commit (segundos) de `sha`."""
    return int(_git("show", "-s", "--format=%ct", sha).strip() or 0)


def _es_ancestro(a: str, b: str) -> bool:
    return subprocess.run(["git", "merge-base", "--is-ancestor", a, b], cwd=ROOT).returncode == 0


def modo_rango(rango: str, personas: set[str], permitir_sin_responsable: bool = False) -> int:
    """Cada commit sin merge del rango que toca código necesita responsable real.

    En el deploy, «sin responsable» frena. En el CI de un PR (`permitir_sin_responsable`), solo
    frena la falta del renglón: el PR puede estar esperando el OK.
    """
    corte = _corte()
    if corte is None:
        print(
            "[responsable] NO PUDE VERIFICAR: no encuentro el commit de corte (¿clon superficial?)."
        )
        return 2
    malos: list[str] = []
    revisados = 0
    fecha_corte = _fecha(corte)
    for sha in _git("rev-list", "--no-merges", rango).split():
        # Lo anterior al corte no se re-etiqueta: ni sus ancestros ni lo que se commiteó antes en
        # otra rama (un PR abierto antes de adoptar el estándar no queda en rojo por eso).
        if _es_ancestro(sha, corte) or _fecha(sha) < fecha_corte:
            continue
        rutas = _git("show", "--name-only", "--format=", sha).splitlines()
        if not toca_codigo(rutas):
            continue
        revisados += 1
        mensaje = _git("show", "-s", "--format=%B", sha)
        veredicto = evaluar_mensaje(mensaje, personas)
        if not veredicto.ok or (veredicto.sin_responsable and not permitir_sin_responsable):
            titulo = mensaje.splitlines()[0] if mensaje else ""
            malos.append(f"  {sha[:8]} {titulo[:70]} -> {veredicto.motivo}")
    print(
        f"[responsable] rango {rango}: {revisados} commit(s) que tocan código desde el corte {corte[:8]}"
    )
    if malos:
        print("[responsable] FRENADO: commits sin responsable humano:")
        print("\n".join(malos))
        return 1
    print("[OK] todos los commits que tocan código tienen responsable.")
    return 0


def main(argv: list[str] | None = None) -> int:
    """Entrada de línea de comandos: `--mensaje <archivo>` o `--rango BASE..HEAD`."""
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    grupo = p.add_mutually_exclusive_group(required=True)
    grupo.add_argument("--mensaje", type=Path, help="archivo del mensaje (hook commit-msg)")
    grupo.add_argument("--rango", help="BASE..HEAD de los commits a revisar")
    p.add_argument(
        "--permitir-sin-responsable",
        action="store_true",
        help="con --rango: «sin responsable (espera OK)» no falla (CI de un PR, no deploy)",
    )
    args = p.parse_args(argv)
    personas = cargar_personas()
    if args.mensaje:
        return modo_mensaje(args.mensaje, personas)
    return modo_rango(args.rango, personas, args.permitir_sin_responsable)


if __name__ == "__main__":
    sys.exit(main())
