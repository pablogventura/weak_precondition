"""
Verificación de bucles ``do B → S od`` mediante el teorema de invariante + cota.

Comprueba cuatro implicaciones usando ``wp`` y razonamiento simbólico en SymPy
(``simplify_logic``, propagación de igualdades y, cuando aplica,
``reduce_inequalities`` sobre la negación para detectar insatisfactibilidad).
"""

from __future__ import annotations

from sympy import And, Basic, Dummy, Eq, Ge, Lt, simplify
from sympy.logic.boolalg import Implies, Not, false, simplify_logic, true

from weak_precondition.stmt import Stmt
from weak_precondition.wp import wp


def _propagar_igualdades_en_and(expr: Basic) -> Basic:
    """Propaga ecuaciones ``Eq(x, …)`` con ``x`` símbolo dentro de una conjunción."""
    e = expr
    for _ in range(64):
        if not isinstance(e, And):
            return e
        parts = list(e.args)
        subs: dict[Basic, Basic] = {}
        for p in parts:
            if isinstance(p, Eq):
                if p.lhs.is_Symbol and p.lhs not in subs and not p.rhs.has(p.lhs):
                    subs[p.lhs] = p.rhs
                elif p.rhs.is_Symbol and p.rhs not in subs and not p.lhs.has(p.rhs):
                    subs[p.rhs] = p.lhs
        if not subs:
            return e
        e = And(*(p.subs(subs) for p in parts))
        e = simplify_logic(e, force=True)
        e = simplify(e)
        if e in (false, False):
            return false
    return e


def _negacion_insatisfiable(neg: Basic) -> bool:
    """True si ``neg`` es insatisfacible (no hay contraejemplo a la implicación original)."""
    if neg in (false, False):
        return True
    n = simplify_logic(neg, force=True)
    if n == false or n in (False,):
        return True
    n = simplify(n)
    if n == false or n in (False,):
        return True
    n = _propagar_igualdades_en_and(n)
    if n == false or n in (False,):
        return True
    n = simplify_logic(n, force=True)
    if n == false:
        return True

    from sympy.solvers.inequalities import reduce_inequalities

    for s in n.free_symbols:
        try:
            r = reduce_inequalities(n, s)
            if r is False or r == false:
                return True
        except (NotImplementedError, TypeError, ValueError):
            continue
    return False


def _implicacion_es_tautologia(imp: Basic) -> tuple[bool, Basic, str]:
    """
    Devuelve (éxito, forma simplificada de φ, método breve).

    Se considera tautología si φ simplifica a ``true``, o bien si ``Not(φ)``
    es insatisfacible.
    """
    simp = simplify_logic(imp, force=True)
    if simp == true:
        return True, simp, "simplify_logic(φ) → True"

    neg = simplify_logic(Not(imp), force=True)
    if neg == false:
        return True, simp, "simplify_logic(¬φ) → False"

    if _negacion_insatisfiable(neg):
        return True, simp, "¬φ insatisfacible (reduce_inequalities / igualdades)"

    return False, simp, ""


def verificar_ciclo(
    p: Basic,
    b: Basic,
    s: Stmt,
    q: Basic,
    t: Basic,
    *,
    verbose: bool = True,
) -> bool:
    """
    Verifica corrección parcial y total de un ciclo ``do b → s od`` respecto a:

    - **p**: invariante
    - **b**: guarda
    - **s**: cuerpo
    - **q**: postcondición al salir
    - **t**: función de cota (expresión entera, debe decrecer estrictamente)

    Condiciones (tautologías):

    1. Mantenimiento: ``p ∧ b ⇒ wp(s, p)``
    2. Postcondición: ``p ∧ ¬b ⇒ q``
    3. Cota no negativa: ``p ∧ b ⇒ (t ≥ 0)``
    4. Cota decrece: ``p ∧ b ∧ (t = T₀) ⇒ wp(s, t < T₀)`` con ``T₀`` fresca

    Returns:
        ``True`` solo si las cuatro comprobaciones tienen éxito.
    """
    t0 = Dummy("T_inicial", integer=True)

    checks: list[tuple[str, Basic]] = [
        (
            "1. Mantenimiento del invariante (P ∧ B ⇒ wp(S, P))",
            Implies(And(p, b), wp(s, p)),
        ),
        (
            "2. Cumplimiento de la postcondición (P ∧ ¬B ⇒ Q)",
            Implies(And(p, Not(b)), q),
        ),
        (
            "3. Cota acotada inferiormente (P ∧ B ⇒ t ≥ 0)",
            Implies(And(p, b), Ge(t, 0)),
        ),
        (
            "4. Decrecimiento estricto de la cota (P ∧ B ∧ (t = T₀) ⇒ wp(S, t < T₀))",
            Implies(And(p, b, Eq(t, t0)), wp(s, Lt(t, t0))),
        ),
    ]

    resultados: list[bool] = []
    if verbose:
        print("=== Verificación de ciclo (teorema de invariante + cota) ===\n")

    for titulo, implicacion in checks:
        ok, simp, metodo = _implicacion_es_tautologia(implicacion)
        resultados.append(ok)
        if verbose:
            estado = "OK (tautología)" if ok else "FALLA"
            print(f"{titulo}")
            print(f"  φ simplificada: {simp}")
            if ok and metodo:
                print(f"  Verificación: {metodo}")
            print(f"  Resultado: {estado}\n")

    exito = all(resultados)
    if verbose:
        print(f"--- Resultado global: {'éxito' if exito else 'fallo'} ---")

    return exito
