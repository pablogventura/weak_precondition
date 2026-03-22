from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Mapping
from typing import Sequence

from sympy import Basic
from sympy.core.symbol import Symbol
from sympy.logic.boolalg import And, Implies, Or, false


class Stmt(ABC):
    """Comando imperativo abstracto para el cálculo de wp."""

    @abstractmethod
    def weakest_precondition(self, post: Basic) -> Basic:
        """Devuelve wp(self, post) según la semántica de Dijkstra."""


class Skip(Stmt):
    """skip: sin efecto sobre el estado."""

    def weakest_precondition(self, post: Basic) -> Basic:
        return post

    def __repr__(self) -> str:
        return "Skip()"


class Abort(Stmt):
    """abort: programa erróneo que no termina con éxito."""

    def weakest_precondition(self, post: Basic) -> Basic:
        return false

    def __repr__(self) -> str:
        return "Abort()"


class Assign(Stmt):
    """Asignación x := E."""

    def __init__(self, target: Symbol, expr: Basic) -> None:
        self.target = target
        self.expr = expr

    def weakest_precondition(self, post: Basic) -> Basic:
        return post.subs({self.target: self.expr})

    def __repr__(self) -> str:
        return f"Assign({self.target!r}, {self.expr!r})"


class SimultAssign(Stmt):
    """
    Asignación simultánea (paralela): varias variables en un solo paso.

    wp usa sustitución simultánea: todas las rhs se evalúan en el estado previo
    (comportamiento de ``post.subs(mapping)`` en SymPy).
    """

    def __init__(self, mapping: Mapping[Symbol, Basic]) -> None:
        if not mapping:
            raise ValueError("SimultAssign requiere al menos una asignación")
        self.mapping = dict(mapping)

    def weakest_precondition(self, post: Basic) -> Basic:
        return post.subs(self.mapping)

    def __repr__(self) -> str:
        return f"SimultAssign({self.mapping!r})"


class Seq(Stmt):
    """Composición secuencial S ; T."""

    def __init__(self, first: Stmt, second: Stmt) -> None:
        self.first = first
        self.second = second

    def weakest_precondition(self, post: Basic) -> Basic:
        return self.first.weakest_precondition(self.second.weakest_precondition(post))

    def __repr__(self) -> str:
        return f"Seq({self.first!r}, {self.second!r})"


class GuardedIf(Stmt):
    """
    if B0 -> S0 [] B1 -> S1 [] ... fi

    wp = (B0 | B1 | ...) & (B0 => wp(S0,Q)) & (B1 => wp(S1,Q)) & ...
    """

    def __init__(self, branches: Sequence[tuple[Basic, Stmt]]) -> None:
        if not branches:
            raise ValueError("GuardedIf requiere al menos una rama (Bi, Si)")
        self.branches = list(branches)

    def weakest_precondition(self, post: Basic) -> Basic:
        guards = [b for b, _ in self.branches]
        wps = [s.weakest_precondition(post) for _, s in self.branches]
        disj = Or(*guards)
        imps = [Implies(g, w) for g, w in zip(guards, wps, strict=True)]
        return And(disj, *imps)

    def __repr__(self) -> str:
        return f"GuardedIf({self.branches!r})"
