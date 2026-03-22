from __future__ import annotations

from sympy import Basic
from sympy.logic.boolalg import Equivalent, simplify_logic, true


def assert_predicates_equivalent(a: Basic, b: Basic) -> None:
    eq = simplify_logic(Equivalent(a, b))
    assert eq == true, (
        f"No equivalentes tras simplify_logic:\n  {a!r}\n  {b!r}\n  Equivalent simplificado: {eq!r}"
    )
