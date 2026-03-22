"""
Propiedades de wp verificadas con equivalencia lógica (simplify_logic).

Las comparaciones no usan == directo sobre las expresiones SymPy porque la forma
canónica puede variar; se usa Equivalent + simplify_logic.
"""

from __future__ import annotations

import pytest
from sympy import Eq, Gt, Symbol, symbols
from sympy.logic.boolalg import And, Implies, false, simplify_logic, true

from helpers import assert_predicates_equivalent

from weak_precondition import (
    Abort,
    Assign,
    GuardedIf,
    Seq,
    SimultAssign,
    Skip,
    wp,
)


def sample_statements(x: Symbol, y: Symbol, p: Basic, q: Basic) -> list:
    """Variedad de comandos para propiedades universales (sobre la batería)."""
    return [
        Skip(),
        Abort(),
        Assign(x, y + 1),
        Seq(Skip(), Assign(x, 3)),
        Seq(Assign(x, y), Assign(y, x)),
        GuardedIf([(Gt(x, 0), Assign(x, x - 1)), (Eq(x, 0), Skip())]),
        GuardedIf([(p, Skip()), (q, Abort())]),
        SimultAssign({x: x + 1, y: y - 1}),
    ]


def test_excluded_miracle() -> None:
    x, y = symbols("x y", integer=True)
    p, q = symbols("p q")
    for stmt in sample_statements(x, y, p, q):
        assert_predicates_equivalent(wp(stmt, false), false)


def test_conjunctivity() -> None:
    x, y = symbols("x y", integer=True)
    p, q = symbols("p q")
    p_pred = Eq(x, y)
    q_pred = Gt(x, 0)

    for stmt in sample_statements(x, y, p, q):
        left = wp(stmt, And(p_pred, q_pred))
        right = And(wp(stmt, p_pred), wp(stmt, q_pred))
        assert_predicates_equivalent(left, right)


def test_wp_definitions_direct() -> None:
    x, y = symbols("x y")
    post = Eq(x, 1)
    assert_predicates_equivalent(wp(Skip(), post), post)
    assert_predicates_equivalent(wp(Abort(), post), false)
    assert_predicates_equivalent(wp(Assign(x, y), post), Eq(y, 1))

    # wp( x:=y ; y:=x, Eq(x,1) & Eq(y,2) ) = wp(x:=y, wp(y:=x, ...)) = Eq(y,1) & Eq(y,2)
    s = Seq(Assign(x, y), Assign(y, x))
    assert_predicates_equivalent(wp(s, And(Eq(x, 1), Eq(y, 2))), And(Eq(y, 1), Eq(y, 2)))

    bif = GuardedIf([(Eq(x, 0), Assign(x, 1)), (Gt(x, 0), Skip())])
    w = wp(bif, Eq(x, 1))
    expected = And(
        Eq(x, 0) | Gt(x, 0),
        Implies(Eq(x, 0), Eq(1, 1)),
        Implies(Gt(x, 0), Eq(x, 1)),
    )
    assert_predicates_equivalent(w, expected)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
