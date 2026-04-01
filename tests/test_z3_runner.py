"""Z3 opcional sobre archivos SMT generados."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest
from sympy import Eq, symbols
from sympy.logic.boolalg import Implies

from weak_precondition.smt_export import implicacion_a_smtlib_qf_lia

z3_spec = importlib.util.find_spec("z3")


@pytest.mark.skipif(z3_spec is None, reason="z3-solver no instalado")
def test_ejecutar_z3_sobre_smt2_sat_y_unsat(tmp_path: Path) -> None:
    from weak_precondition.z3_runner import ejecutar_z3_sobre_smt2

    x = symbols("x", integer=True)
    p1 = tmp_path / "fail.smt2"
    p1.write_text(implicacion_a_smtlib_qf_lia(Implies(Eq(x, 0), Eq(x, 1))))
    assert ejecutar_z3_sobre_smt2(p1) == "sat"

    p2 = tmp_path / "ok.smt2"
    p2.write_text(implicacion_a_smtlib_qf_lia(Implies(Eq(x, 0), Eq(x, 0))))
    assert ejecutar_z3_sobre_smt2(p2) == "unsat"
