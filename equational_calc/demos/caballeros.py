"""Demo caballeros y pícaros (instalable vía CLI / pipx)."""

from __future__ import annotations

from equational_calc import (
    And,
    Demostrador,
    Equiv,
    Not,
    Var,
    axioma_por_nombre,
)
from equational_calc.lemmas import lema_caballeros_cierre, lema_por_nombre


def main() -> None:
    a, b = Var("a"), Var("b")
    inicial = Equiv(a, And(Not(a), b))

    print("=" * 64)
    print("Caballeros y pícaros — cálculo ecuacional (Gries / Dijkstra)")
    print("=" * 64)
    print()
    print("Ecuación inicial (A caballero ssi su frase es verdadera):")
    print(f"  {inicial}")
    print()
    print("Objetivo: reducir a ¬a ∧ ¬b (ambos pícaros).")
    print()

    d = Demostrador(inicial)

    d.leibniz(
        axioma_por_nombre("regla_dorada"),
        (1,),
        izquierda_a_derecha=True,
        descripcion="Regla dorada sobre ¬a ∧ b",
    )
    d.leibniz(
        axioma_por_nombre("asociatividad_equiv"),
        (),
        izquierda_a_derecha=False,
        descripcion="Asociatividad de ≡ (derecha → izquierda) en la raíz",
    )
    d.leibniz(
        axioma_por_nombre("asociatividad_equiv"),
        (0,),
        izquierda_a_derecha=False,
        descripcion="Asociatividad de ≡ en el subárbol izquierdo",
    )
    d.leibniz(
        lema_por_nombre("equiv_contradiccion"),
        (0, 0),
        izquierda_a_derecha=True,
        descripcion="Sustituir a ≡ ¬a por False (contradicción p ≡ ¬p)",
    )
    d.leibniz(
        lema_por_nombre("equiv_False_a_Not"),
        (0,),
        izquierda_a_derecha=True,
        descripcion="False ≡ b → ¬b (lema F≡p≡¬p)",
    )
    d.leibniz(
        lema_caballeros_cierre(),
        (),
        izquierda_a_derecha=True,
        descripcion="Cierre algebraico: (¬b ≡ ¬a ∨ b) ≡ (¬a ∧ ¬b)",
    )

    d.imprimir_traza()

    meta = And(Not(a), Not(b))
    assert str(d.actual) == str(meta), f"Esperado {meta}, obtenido {d.actual}"
    print("Conclusión demostrada:", d.actual)
    print()
    print("Interpretación: A y B son pícaros (¬a ∧ ¬b).")


if __name__ == "__main__":
    main()
