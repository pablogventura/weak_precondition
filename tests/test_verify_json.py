"""Spec JSON ``wp_verify`` v1."""

from __future__ import annotations

from pathlib import Path

from sympy import And, Eq, Ge, Le, symbols

from weak_precondition import Assign
from weak_precondition.plantillas_bucle import plantilla_bucle_contador
from weak_precondition.verify_spec_json import cargar_programa_desde_json

ROOT = Path(__file__).resolve().parents[1]
JSON_SPEC = ROOT / "weak_precondition" / "demos" / "verify_spec_contador.json"


def test_json_spec_igual_a_plantilla_manual() -> None:
    prog_json = cargar_programa_desde_json(JSON_SPEC)
    i, n = symbols("i n", integer=True, nonnegative=True)
    prog_py = plantilla_bucle_contador(
        inicial=Assign(i, 0),
        i=i,
        n=n,
        cuerpo=Assign(i, i + 1),
        p=And(Ge(i, 0), Le(i, n)),
        q=Eq(i, n),
    )
    assert prog_json.verificar_todo(verbose=False) == prog_py.verificar_todo(verbose=False)
