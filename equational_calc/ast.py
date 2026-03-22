"""
Árbol sintáctico abstracto para el cálculo proposicional ecuacional (estilo Gries).

Precedencia (mayor número = más fuerte, se agrupa antes):
  4 — ¬
  3 — ∨, ∧
  2 — ⇒, ⇐
  1 — ≡, ≢
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import IntEnum
from typing import Iterator


class Prec(IntEnum):
    """Precedencia para impresión (valor alto = más prioritario)."""

    EQUIV = 10
    IMPL = 20
    OR_AND = 30
    NOT = 40


class Expr(ABC):
    """Expresión proposicional."""

    @abstractmethod
    def __repr__(self) -> str:
        ...

    def a_str(self, prec_padre: int = Prec.EQUIV, derecha: bool = False) -> str:
        """Cadena con paréntesis según precedencia del padre."""
        s = self._str_impl()
        if self._prec() < prec_padre or (
            self._prec() == prec_padre and derecha and self._asoc_derecha_estricta()
        ):
            return f"({s})"
        return s

    @abstractmethod
    def _str_impl(self) -> str:
        ...

    @abstractmethod
    def _prec(self) -> int:
        ...

    def _asoc_derecha_estricta(self) -> bool:
        return False

    def vars(self) -> set[str]:
        """Variables proposicionales libres."""
        out: set[str] = set()
        for sub in self.subexpressions_dfs():
            if isinstance(sub, Var):
                out.add(sub.name)
        return out

    def subexpressions_dfs(self) -> Iterator[Expr]:
        yield self
        for c in self.children():
            yield from c.subexpressions_dfs()

    @abstractmethod
    def children(self) -> tuple[Expr, ...]:
        ...

    def __str__(self) -> str:
        return self.a_str(Prec.EQUIV)


@dataclass(frozen=True)
class Const(Expr):
    """Constante True o False."""

    value: bool

    def _str_impl(self) -> str:
        return "True" if self.value else "False"

    def _prec(self) -> int:
        return Prec.NOT + 1

    def children(self) -> tuple[Expr, ...]:
        return ()


TRUE: Const = Const(True)
FALSE: Const = Const(False)


@dataclass(frozen=True)
class Var(Expr):
    """Variable proposicional."""

    name: str

    def _str_impl(self) -> str:
        return self.name

    def _prec(self) -> int:
        return Prec.NOT + 1

    def children(self) -> tuple[Expr, ...]:
        return ()


@dataclass(frozen=True)
class Not(Expr):
    """Negación ¬."""

    inner: Expr

    def _str_impl(self) -> str:
        return f"¬{self.inner.a_str(Prec.NOT)}"

    def _prec(self) -> int:
        return Prec.NOT

    def children(self) -> tuple[Expr, ...]:
        return (self.inner,)


@dataclass(frozen=True)
class Equiv(Expr):
    """Equivalencia ≡ (asociativa en el cálculo; binaria en el AST)."""

    left: Expr
    right: Expr

    def _str_impl(self) -> str:
        ld = self.left.a_str(Prec.EQUIV)
        rd = (
            f"({self.right._str_impl()})"
            if isinstance(self.right, Equiv)
            else self.right.a_str(Prec.EQUIV, derecha=True)
        )
        return f"{ld} ≡ {rd}"

    def _prec(self) -> int:
        return Prec.EQUIV

    def children(self) -> tuple[Expr, ...]:
        return (self.left, self.right)


@dataclass(frozen=True)
class NotEquiv(Expr):
    """Inequivalencia ≢."""

    left: Expr
    right: Expr

    def _str_impl(self) -> str:
        return f"{self.left.a_str(Prec.EQUIV)} ≢ {self.right.a_str(Prec.EQUIV, derecha=True)}"

    def _prec(self) -> int:
        return Prec.EQUIV

    def children(self) -> tuple[Expr, ...]:
        return (self.left, self.right)


@dataclass(frozen=True)
class Or(Expr):
    """Disyunción ∨."""

    left: Expr
    right: Expr

    def _str_impl(self) -> str:
        return f"{self.left.a_str(Prec.OR_AND)} ∨ {self.right.a_str(Prec.OR_AND, derecha=True)}"

    def _prec(self) -> int:
        return Prec.OR_AND

    def children(self) -> tuple[Expr, ...]:
        return (self.left, self.right)


@dataclass(frozen=True)
class And(Expr):
    """Conjunción ∧."""

    left: Expr
    right: Expr

    def _str_impl(self) -> str:
        return f"{self.left.a_str(Prec.OR_AND)} ∧ {self.right.a_str(Prec.OR_AND, derecha=True)}"

    def _prec(self) -> int:
        return Prec.OR_AND

    def children(self) -> tuple[Expr, ...]:
        return (self.left, self.right)


@dataclass(frozen=True)
class Implies(Expr):
    """Implicación ⇒."""

    left: Expr
    right: Expr

    def _str_impl(self) -> str:
        return f"{self.left.a_str(Prec.IMPL)} ⇒ {self.right.a_str(Prec.IMPL, derecha=True)}"

    def _prec(self) -> int:
        return Prec.IMPL

    def children(self) -> tuple[Expr, ...]:
        return (self.left, self.right)


@dataclass(frozen=True)
class Follows(Expr):
    """Consecuencia ⇐ (p ⇐ q significa q ⇒ p en semántica clásica)."""

    left: Expr
    right: Expr

    def _str_impl(self) -> str:
        return f"{self.left.a_str(Prec.IMPL)} ⇐ {self.right.a_str(Prec.IMPL, derecha=True)}"

    def _prec(self) -> int:
        return Prec.IMPL

    def children(self) -> tuple[Expr, ...]:
        return (self.left, self.right)


@dataclass(frozen=True)
class Equivalence:
    """
    Teorema o axioma: dos expresiones son equivalentes (P ≡ Q).
    No confundir con el conectivo Equiv.
    """

    left: Expr
    right: Expr
    nombre: str = ""

    def __str__(self) -> str:
        tag = f" [{self.nombre}]" if self.nombre else ""
        return f"{self.left} ≡ {self.right}{tag}"
