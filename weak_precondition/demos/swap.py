"""Demo: intercambio de variables y wp (instalable vía CLI / pipx)."""

from __future__ import annotations

from sympy import Eq, symbols
from sympy.logic.boolalg import And, Equivalent, simplify_logic, true

from weak_precondition import Assign, Seq, wp


def main() -> None:
    x, y, t, x0, y0 = symbols("x y t x0 y0")
    swap = Seq(Assign(t, x), Seq(Assign(x, y), Assign(y, t)))
    post = And(Eq(x, y0), Eq(y, x0))
    pre = wp(swap, post)
    expected = And(Eq(x, x0), Eq(y, y0))

    print("Programa: t := x ; x := y ; y := t")
    print("Postcondición Q:", post)
    print("wp(swap, Q):", pre)
    simplified = simplify_logic(pre)
    print("wp(swap, Q) simplificado:", simplified)
    print("Precondición esperada:", expected)
    equiv = simplify_logic(Equivalent(simplified, simplify_logic(expected)))
    print("¿Equivalente a la esperada?", equiv == true)


if __name__ == "__main__":
    main()
