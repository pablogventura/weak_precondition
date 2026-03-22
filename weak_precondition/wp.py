from __future__ import annotations

from sympy import Basic

from weak_precondition.stmt import Stmt


def wp(stmt: Stmt, q: Basic) -> Basic:
    """
    Precondición más débil: wp(S, Q).

    S es un comando (Stmt) y Q el predicado de postcondición (expresión booleana SymPy).
    """
    return stmt.weakest_precondition(q)
