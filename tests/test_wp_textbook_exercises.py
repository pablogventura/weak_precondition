"""
Tests inspirados en ejercicios típicos (composición, lógica, asignación paralela, if-fi).

Las comprobaciones usan ``simplify_logic`` / ``Equivalent`` como en test_wp_properties.
"""

from __future__ import annotations

import pytest
from sympy import Eq, symbols
from sympy.logic.boolalg import And, Equivalent, Not, Or, simplify_logic, true

from helpers import assert_predicates_equivalent

from weak_precondition import Assign, GuardedIf, Seq, SimultAssign, wp


def test_exercise_swap_arithmetic_no_temp() -> None:
    """x := x - y ; y := x + y ; x := y - x con Q ≡ (x = B) ∧ (y = A) → (x = A) ∧ (y = B)."""
    x, y, A, B = symbols("x y A B")
    prog = Seq(Assign(x, x - y), Seq(Assign(y, x + y), Assign(x, y - x)))
    post = And(Eq(x, B), Eq(y, A))
    pre = wp(prog, post)
    expected = And(Eq(x, A), Eq(y, B))
    assert_predicates_equivalent(pre, expected)


def test_exercise_boolean_equiv_swap() -> None:
    """a := a ≡ b ; b := a ≡ b ; a := a ≡ b con Q ≡ (a ≡ B) ∧ (b ≡ A)."""
    a, b, A, B = symbols("a b A B", bool=True)

    prog = Seq(
        Assign(a, Equivalent(a, b)),
        Seq(Assign(b, Equivalent(a, b)), Assign(a, Equivalent(a, b))),
    )
    post = And(Equivalent(a, B), Equivalent(b, A))
    pre = wp(prog, post)
    expected = And(Equivalent(a, A), Equivalent(b, B))
    assert_predicates_equivalent(pre, expected)


def test_exercise_simultaneous_assignment_division_step() -> None:
    """q, r := q + 1, r - y con Q ≡ q * y + r = x → (q+1)*y + (r-y) = x ≡ q*y + r = x."""
    q, r, y, x = symbols("q r y x")
    stmt = SimultAssign({q: q + 1, r: r - y})
    post = Eq(q * y + r, x)
    pre = wp(stmt, post)
    expected = Eq(q * y + r, x)
    assert_predicates_equivalent(pre, expected)


def test_exercise_guarded_if_max_clauses() -> None:
    """if ¬a ∨ b → a := ¬a [] a ∨ ¬b → b := ¬b fi con Q ≡ a ∨ b → tautología."""
    a, b = symbols("a b", bool=True)
    g1 = Or(Not(a), b)
    g2 = Or(a, Not(b))
    stmt = GuardedIf([(g1, Assign(a, Not(a))), (g2, Assign(b, Not(b)))])
    pre = wp(stmt, Or(a, b))
    assert simplify_logic(pre) is true


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
