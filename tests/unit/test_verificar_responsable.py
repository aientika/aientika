# Copyright 2026 the Aientika contributors. Licensed under the Apache License, Version 2.0 (see LICENSE).
"""Regla A3: el renglón `Responsable:` se exige en todo commit que toca código.

Pieza Q1 del estándar de desarrollo.

Cada prueba falla sin el verificador. La 3 y la del alias son el control positivo (R60): un
verificador que rechaza todo también «bloquea los commits sin responsable».
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

_RUTA = Path(__file__).resolve().parents[2] / "scripts" / "verificar_responsable.py"
_spec = importlib.util.spec_from_file_location("verificar_responsable", _RUTA)
vr = importlib.util.module_from_spec(_spec)
sys.modules["verificar_responsable"] = vr
_spec.loader.exec_module(vr)

PERSONAS = vr.cargar_personas()
_BIEN = "fix(x): algo\n\nResponsable: Alejandro (founder), 28/11/2026, «si, dale»\n"


def test_con_renglon_completo_pasa():
    assert vr.evaluar_mensaje(_BIEN, PERSONAS).ok


def test_sin_renglon_no_pasa():
    v = vr.evaluar_mensaje("fix(x): algo\n\nsin nada mas\n", PERSONAS)
    assert not v.ok and "falta el renglón" in v.motivo


@pytest.mark.parametrize("ia", ["Claude", "Fable", "Opus (revisión)", "la sesión c7", "sub-agente"])
def test_una_ia_nunca_es_responsable(ia):
    v = vr.evaluar_mensaje(f"Responsable: {ia}, 28/11/2026, «lo propuse»", PERSONAS)
    assert not v.ok and "IA" in v.motivo


def test_persona_fuera_de_la_lista_no_pasa():
    v = vr.evaluar_mensaje("Responsable: Fulano, 28/11/2026, «ok»", PERSONAS)
    assert not v.ok and "responsables.txt" in v.motivo


@pytest.mark.parametrize("persona", ["Alejandro", "Alejandro Herrera", "founder", "alejandro herrera"])
def test_el_founder_y_sus_alias_pasan(persona):
    assert vr.evaluar_mensaje(f"Responsable: {persona}, 01/12/2026, «aceptado»", PERSONAS).ok


def test_sin_fecha_o_sin_cita_no_pasa():
    assert not vr.evaluar_mensaje("Responsable: Alejandro", PERSONAS).ok
    assert not vr.evaluar_mensaje("Responsable: Alejandro, 28/11/2026, me dijo que si", PERSONAS).ok


def test_sin_responsable_pasa_el_hook_pero_queda_marcado_para_frenar_el_deploy():
    v = vr.evaluar_mensaje("feat: x\n\nResponsable: sin responsable (espera OK)\n", PERSONAS)
    assert v.ok and v.sin_responsable


def test_solo_docs_o_tests_no_exige_renglon():
    prefijos = ("src/",)
    assert not vr.toca_codigo(["docs/PENDIENTES.md", "tests/unit/test_x.py"], prefijos)
    assert vr.toca_codigo(["docs/a.md", "src/paquete/x.py"], prefijos)
    assert vr.toca_codigo(["src\\paquete\\prompts\\v1\\a.md"], prefijos)


def test_rutas_de_codigo_del_repo(tmp_path):
    archivo = tmp_path / "rutas.txt"
    archivo.write_text("# comentario\nbackend/\npwa/\nmain.py\n", encoding="utf-8")
    prefijos = vr.cargar_rutas(archivo)
    assert prefijos == ("backend/", "pwa/", "main.py")
    assert vr.toca_codigo(["pwa/js/app.js"], prefijos)
    assert not vr.toca_codigo(["docs/specs/x.md"], prefijos)


def test_sin_archivo_de_rutas_es_src(tmp_path):
    assert vr.cargar_rutas(tmp_path / "no_existe.txt") == ("src/",)


def test_rutas_vacias_es_error(tmp_path):
    vacia = tmp_path / "r.txt"
    vacia.write_text("# nada\n", encoding="utf-8")
    with pytest.raises(SystemExit):
        vr.cargar_rutas(vacia)


def test_las_rutas_del_repo_se_leen_y_no_estan_vacias():
    assert vr.cargar_rutas()


def test_lista_vacia_es_error_no_nadie(tmp_path):
    vacia = tmp_path / "r.txt"
    vacia.write_text("# solo comentarios\n", encoding="utf-8")
    with pytest.raises(SystemExit):
        vr.cargar_personas(vacia)


def test_el_hook_commit_msg_queda_instalado_por_instalar_hooks():
    texto = (_RUTA.parent / "instalar_hooks.sh").read_text(encoding="utf-8")
    assert "commit-msg" in texto and "verificar_responsable.py --mensaje" in texto


def _rango_falso(monkeypatch, mensaje, fecha_commit=200):
    """Un rango de un solo commit que toca código, sin git de verdad (corte en la fecha 100)."""
    monkeypatch.setattr(vr, "_corte", lambda: "c" * 40)
    monkeypatch.setattr(vr, "_es_ancestro", lambda a, b: False)
    monkeypatch.setattr(vr, "_fecha", lambda sha: 100 if sha == "c" * 40 else fecha_commit)
    monkeypatch.setattr(vr, "toca_codigo", lambda rutas, prefijos=None: True)

    def git(*args):
        if args[0] == "rev-list":
            return "a" * 40 + "\n"
        if args[:2] == ("show", "--name-only"):
            return "src/x.py\n"
        return mensaje

    monkeypatch.setattr(vr, "_git", git)


def test_en_el_pr_sin_responsable_espera_y_no_falla(monkeypatch):
    _rango_falso(monkeypatch, "feat: x\n\nResponsable: sin responsable (espera OK)\n")
    assert vr.modo_rango("A..B", PERSONAS, permitir_sin_responsable=True) == 0


def test_en_el_deploy_sin_responsable_frena(monkeypatch):
    _rango_falso(monkeypatch, "feat: x\n\nResponsable: sin responsable (espera OK)\n")
    assert vr.modo_rango("A..B", PERSONAS) == 1


def test_en_el_pr_sin_renglon_falla_igual(monkeypatch):
    _rango_falso(monkeypatch, "feat: x\n\nsin renglon\n")
    assert vr.modo_rango("A..B", PERSONAS, permitir_sin_responsable=True) == 1


def test_un_commit_anterior_al_corte_en_otra_rama_no_se_revisa(monkeypatch):
    _rango_falso(monkeypatch, "feat: x\n\nsin renglon\n", fecha_commit=50)
    assert vr.modo_rango("A..B", PERSONAS, permitir_sin_responsable=True) == 0
