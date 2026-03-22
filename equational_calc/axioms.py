"""
Catálogo de axiomas del cálculo ecuacional (Gries / Dijkstra).

Las letras p, q, r son esquemáticos (metavariables representadas como Var).
"""

from __future__ import annotations

from equational_calc.ast import (
    FALSE,
    TRUE,
    And,
    Equiv,
    Equivalence,
    Implies,
    Not,
    Or,
    Var,
)

p, q, r = Var("p"), Var("q"), Var("r")


def catalogo_axiomas() -> list[Equivalence]:
    """Lista nominal de axiomas base."""
    return [
        Equivalence(
            Equiv(Equiv(p, q), r),
            Equiv(p, Equiv(q, r)),
            "asociatividad_equiv",
        ),
        Equivalence(
            Equiv(p, q),
            Equiv(q, p),
            "conmutatividad_equiv",
        ),
        Equivalence(
            Equiv(TRUE, p),
            p,
            "neutro_True",
        ),
        Equivalence(
            Equiv(p, TRUE),
            p,
            "neutro_True_conmut",
        ),
        Equivalence(
            Equiv(p, p),
            TRUE,
            "reflexividad_equiv",
        ),
        Equivalence(
            Not(Equiv(p, q)),
            Equiv(Not(p), q),
            "definicion_negacion",
        ),
        Equivalence(
            FALSE,
            Not(TRUE),
            "definicion_False",
        ),
        Equivalence(
            Not(TRUE),
            FALSE,
            "Not_True",
        ),
        Equivalence(
            Not(FALSE),
            TRUE,
            "Not_False",
        ),
        Equivalence(
            Or(Or(p, q), r),
            Or(p, Or(q, r)),
            "asociatividad_Or",
        ),
        Equivalence(
            Or(p, q),
            Or(q, p),
            "conmutatividad_Or",
        ),
        Equivalence(
            Or(p, p),
            p,
            "idempotencia_Or",
        ),
        Equivalence(
            Or(p, Equiv(q, r)),
            Equiv(Or(p, q), Or(p, r)),
            "distributividad_Or_sobre_equiv",
        ),
        Equivalence(
            Or(p, Not(p)),
            TRUE,
            "tercero_excluido",
        ),
        Equivalence(
            And(p, q),
            Equiv(Equiv(p, q), Or(p, q)),
            "regla_dorada",
        ),
        Equivalence(
            Implies(p, q),
            Equiv(Or(p, q), q),
            "definicion_implicacion",
        ),
    ]


def axioma_por_nombre(nombre: str) -> Equivalence:
    for a in catalogo_axiomas():
        if a.nombre == nombre:
            return a
    raise KeyError(f"Axioma desconocido: {nombre!r}")
