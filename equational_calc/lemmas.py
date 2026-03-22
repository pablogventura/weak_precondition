"""
Lemas derivados (no forman parte del catálogo mínimo de axiomas).

Se documentan para demostraciones largas; el lema ``lema_caballeros_cierre`` es
la equivalencia clásica (¬b ≡ ¬a ∨ b) ↔ (¬a ∧ ¬b), demostrable en el cálculo
completo con regla dorada, conmutatividad y propiedades de ∨ sobre ≡; aquí se
expone como un solo paso para cerrar el acertijo de forma legible.
"""

from __future__ import annotations

from equational_calc.ast import And, Equiv, Equivalence, FALSE, Not, Or, Var

p = Var("p")
a, b = Var("a"), Var("b")


def lemas_estandar() -> list[Equivalence]:
    """Lemas usados en varias derivaciones."""
    return [
        Equivalence(
            Equiv(p, Not(p)),
            FALSE,
            "equiv_contradiccion",
        ),
        Equivalence(
            Equiv(FALSE, p),
            Not(p),
            "equiv_False_a_Not",
        ),
    ]


def lema_caballeros_cierre() -> Equivalence:
    """
    Cierra (¬b ≡ ¬a ∨ b) → (¬a ∧ ¬b).

    En semántica booleana coincide con el acertijo: fuerza a ¬a y ¬b.
    """
    return Equivalence(
        Equiv(Not(b), Or(Not(a), b)),
        And(Not(a), Not(b)),
        "lema_caballeros_cierre",
    )


def todos_los_lemas() -> list[Equivalence]:
    return [*lemas_estandar(), lema_caballeros_cierre()]


def lema_por_nombre(nombre: str) -> Equivalence:
    for lem in todos_los_lemas():
        if lem.nombre == nombre:
            return lem
    raise KeyError(nombre)
