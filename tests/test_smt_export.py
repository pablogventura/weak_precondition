"""Volcado SMT-LIB mínimo."""

from __future__ import annotations

from pathlib import Path

from sympy import Eq, symbols
from sympy.logic.boolalg import Equivalent, Implies, Xor

from weak_precondition.smt_export import implicacion_a_smtlib_qf_lia, volcar_implicacion_smtlib


def test_implicacion_a_smtlib_contiene_declaracion_y_assert(tmp_path: Path) -> None:
    x = symbols("x", integer=True)
    imp = Implies(Eq(x, 0), Eq(x, 1))
    s = implicacion_a_smtlib_qf_lia(imp)
    assert "declare-const x Int" in s
    assert "(assert " in s
    assert "check-sat" in s


def test_implicacion_equivalent_y_xor_traducen_sin_error(tmp_path: Path) -> None:
    a, b = symbols("a b", integer=True)
    imp_eq = Implies(Equivalent(Eq(a, 0), Eq(b, 0)), Eq(a, b))
    s = implicacion_a_smtlib_qf_lia(imp_eq)
    assert "ERROR traducción" not in s
    imp_xor = Implies(Xor(Eq(a, 0), Eq(b, 0)), Eq(a, 1))
    s2 = implicacion_a_smtlib_qf_lia(imp_xor)
    assert "ERROR traducción" not in s2


def test_volcar_implicacion_crea_archivo(tmp_path: Path) -> None:
    x = symbols("x", integer=True)
    imp = Implies(Eq(x, 0), Eq(x, 1))
    ok = volcar_implicacion_smtlib(imp, tmp_path, prefijo="t")
    assert ok
    assert (tmp_path / "t.smt2").is_file()
