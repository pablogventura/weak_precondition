"""Regresión de forma estable de la salida verbose de ``verificar_ciclo``."""

from __future__ import annotations

from io import StringIO
from pathlib import Path

import contextlib

from sympy import And, Eq, Ge, Le, symbols

from weak_precondition import Assign, verificar_ciclo

from helpers import normalize_verificar_ciclo_stdout

FIXTURES = Path(__file__).resolve().parent / "fixtures"
GOLDEN = FIXTURES / "verificar_ciclo_contador_verbose.golden.txt"


def test_verificar_ciclo_salida_verbose_normalizada_coincide_golden() -> None:
    i, n = symbols("i n", integer=True, nonnegative=True)
    p = And(Ge(i, 0), Le(i, n))
    b = Le(i, n - 1)
    s = Assign(i, i + 1)
    q = Eq(i, n)
    t = n - i
    buf = StringIO()
    with contextlib.redirect_stdout(buf):
        assert verificar_ciclo(p, b, s, q, t, verbose=True) is True
    got = normalize_verificar_ciclo_stdout(buf.getvalue())
    expected = GOLDEN.read_text(encoding="utf-8")
    assert got == expected, (
        "Si SymPy cambia títulos o métodos de verificación, actualiza el golden "
        f"en {GOLDEN} tras revisar el diff."
    )
