"""Tests del cálculo ecuacional (sustitución, Leibniz, transitividad)."""

from __future__ import annotations

from equational_calc import (
    And,
    Equiv,
    Equivalence,
    Implies,
    Not,
    Or,
    TRUE,
    Var,
    axioma_por_nombre,
    igualdad_estructural,
    regla_de_leibniz,
    sustitucion,
    transitividad,
    unificar,
)
from equational_calc.ast import Follows, NotEquiv


def test_sustitucion() -> None:
    p, q = Var("p"), Var("q")
    e = Implies(p, And(p, q))
    assert str(sustitucion(e, "p", Not(q))) == "¬q ⇒ ¬q ∧ q"


def test_unificar_y_leibniz_neutro() -> None:
    e = Equiv(TRUE, Var("x"))
    ax = axioma_por_nombre("neutro_True")
    m = unificar(ax.left, e)
    assert m is not None
    ne = regla_de_leibniz(e, ax, (), izquierda_a_derecha=True)
    assert str(ne) == "x"


def test_transitividad() -> None:
    p, q, r = Var("p"), Var("q"), Var("r")
    t = transitividad(
        Equivalence(p, q, "t1"),
        Equivalence(q, r, "t2"),
    )
    assert t is not None
    assert igualdad_estructural(t.left, p)
    assert igualdad_estructural(t.right, r)


def test_precedencia_impresion() -> None:
    p, q, r = Var("p"), Var("q"), Var("r")
    s = str(Equiv(Or(p, q), r))
    assert s == "p ∨ q ≡ r"
    s2 = str(Implies(p, Equiv(q, r)))
    assert s2 == "p ⇒ (q ≡ r)"


def test_follows_not_equiv_ast() -> None:
    p, q = Var("p"), Var("q")
    assert str(Follows(p, q)) == "p ⇐ q"
    assert str(NotEquiv(p, q)) == "p ≢ q"


def test_regla_de_leibniz_falla_sin_coincidencia() -> None:
    e = Var("a")
    ax = axioma_por_nombre("regla_dorada")
    assert regla_de_leibniz(e, ax, (), izquierda_a_derecha=True) is None
