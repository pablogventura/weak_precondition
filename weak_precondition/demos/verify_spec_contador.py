"""
Spec mínimo para ``weak-precondition verify``: contador ``i`` hasta ``n``.

Equivale al test ``test_verificar_ciclo_contador_hasta_n`` más inicialización explícita.
"""

from __future__ import annotations

from sympy import And, Eq, Ge, Le, symbols

from weak_precondition import Assign
from weak_precondition.plantillas_bucle import plantilla_bucle_contador


def build_program():
    i, n = symbols("i n", integer=True, nonnegative=True)
    p = And(Ge(i, 0), Le(i, n))
    q = Eq(i, n)
    inicial = Assign(i, 0)
    cuerpo = Assign(i, i + 1)
    return plantilla_bucle_contador(
        inicial=inicial,
        i=i,
        n=n,
        cuerpo=cuerpo,
        p=p,
        q=q,
    )


PROGRAMA = build_program()
