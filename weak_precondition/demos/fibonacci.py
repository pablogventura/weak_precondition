"""
Derivación / verificación del programa imperativo iterativo para Fibonacci.

Especificación (índices como en SymPy ``fibonacci``: F(0)=0, F(1)=1):
  Dado ``n >= 0``, al terminar se cumple ``a = fibonacci(n)``.

Programa (estilo GCL, cuerpo del bucle con asignación simultánea sobre el estado previo)::

    a, b := 0, 1
    i := 0
    do i < n →
        a, b := b, a + b
        i := i + 1
    od

Invariante ``P``::
    0 <= i <= n  ∧  a = F(i)  ∧  b = F(i+1)

Guarda (como en otras demos, ``i <= n-1`` equivale a ``i < n`` en enteros).
Postcondición ``Q``:: ``i = n ∧ a = F(n)``.
Cota:: ``n - i``.

El script usa :class:`~weak_precondition.plantillas_bucle.ProgramaConBucle` vía
``plantilla_bucle_contador`` (obligaciones del ``do`` más ``wp(init, P) ≡ True``).
"""

from __future__ import annotations

from sympy import And, Eq, Ge, Le, symbols
from sympy.functions.combinatorial.numbers import fibonacci
from sympy.logic.boolalg import simplify_logic

from weak_precondition import Assign, Seq, SimultAssign, wp
from weak_precondition.plantillas_bucle import plantilla_bucle_contador


def main() -> None:
    n, i, a, b = symbols("n i a b", integer=True, nonnegative=True)

    P = And(
        Ge(i, 0),
        Le(i, n),
        Eq(a, fibonacci(i)),
        Eq(b, fibonacci(i + 1)),
    )
    Q = And(Eq(i, n), Eq(a, fibonacci(n)))

    cuerpo = Seq(
        SimultAssign({a: b, b: a + b}),
        Assign(i, i + 1),
    )
    inicializacion = Seq(
        SimultAssign({a: 0, b: 1}),
        Assign(i, 0),
    )

    programa = plantilla_bucle_contador(
        inicial=inicializacion,
        i=i,
        n=n,
        cuerpo=cuerpo,
        p=P,
        q=Q,
    )

    print("=" * 68)
    print("Fibonacci iterativo — verificación con wp + teorema de invariante")
    print("=" * 68)
    print()
    print("Postcondición deseada Q:", Q)
    print("Invariante P:", P)
    print("Guarda B (i < n para enteros):", programa.b)
    print("Cota t:", programa.t)
    print()
    print("Cuerpo S:  a,b := b, a+b ; i := i+1")
    print()

    pre_inv = wp(inicializacion, P)
    simp_pre = simplify_logic(pre_inv)
    print("wp(init, P) (referencia):", pre_inv, "→", simp_pre)
    print()

    ok_bucle, ok_init, ok = programa.verificar_todo(verbose=True)
    print()

    if ok:
        print(
            "Conclusión: init + bucle verificados (invariante, cota, wp(init,P) tautología)."
        )
        print(f"  (detalle: bucle={'ok' if ok_bucle else 'fallo'}, init={'ok' if ok_init else 'fallo'})")
        print()
        print("Código Python directo equivalente al GCL anterior:")
        print(
            """
def fib(n: int) -> int:
    a, b = 0, 1
    i = 0
    while i < n:
        a, b = b, a + b
        i = i + 1
    return a
""".strip("\n")
        )


if __name__ == "__main__":
    main()
