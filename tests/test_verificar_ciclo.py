"""
Verificación del teorema de invariante + cota sobre un ciclo documentado.

Ciclo (estilo GCL): ``do i < n → i := i + 1 od`` modelado para SymPy con
``B ≡ (i ≤ n - 1)``, equivalente a ``i < n`` cuando ``i`` y ``n`` son enteros.

Invariante ``P ≡ 0 ≤ i ≤ n``, postcondición ``Q ≡ i = n``, cota ``t = n - i``.
"""

from __future__ import annotations

from sympy import And, Eq, Ge, Le, symbols

from weak_precondition import Assign, verificar_ciclo


def test_verificar_ciclo_contador_hasta_n() -> None:
    """
    Cuerpo: ``i := i + 1``. Tras el ciclo se desea ``i = n`` habiendo mantenido
    ``0 ≤ i ≤ n`` y decreciendo estrictamente ``n - i`` en cada iteración.
    """
    i, n = symbols("i n", integer=True, nonnegative=True)
    p = And(Ge(i, 0), Le(i, n))
    b = Le(i, n - 1)
    s = Assign(i, i + 1)
    q = Eq(i, n)
    t = n - i

    assert verificar_ciclo(p, b, s, q, t, verbose=False) is True


def test_verificar_ciclo_contador_imprime_salida(capsys) -> None:
    """Smoke test: la salida detallada se genera sin error."""
    i, n = symbols("i n", integer=True, nonnegative=True)
    p = And(Ge(i, 0), Le(i, n))
    b = Le(i, n - 1)
    s = Assign(i, i + 1)
    q = Eq(i, n)
    t = n - i

    assert verificar_ciclo(p, b, s, q, t, verbose=True) is True
    out = capsys.readouterr().out
    assert "Mantenimiento del invariante" in out
    assert "Resultado global: éxito" in out
