"""
Verificación de bucles ``do B → S od`` mediante el teorema de invariante + cota.

Comprueba cuatro implicaciones usando ``wp`` y razonamiento simbólico en SymPy
(``simplify_logic``, propagación de igualdades y, cuando aplica,
``reduce_inequalities`` sobre la negación para detectar insatisfactibilidad).

**Ampliar automatización (sin IA)** — línea natural de mejora:

1. *Hecho:* :func:`verificar_inicializacion_y_bucle` agrupa init + obligaciones del bucle.
2. *Plantillas* para esquemas frecuentes (contador ``i:=0; do i<n → …``,
   búsqueda lineal, acumulador) que rellenan ``Stmt`` + predicados y llaman a esta API.
3. *Hecho:* volcado SMT-LIB opcional si una obligación falla — :func:`verificar_ciclo`
   con ``volcar_fallas_smtlib_en``; ver :mod:`weak_precondition.smt_export`.  Z3 opcional
   con ``intentar_z3_tras_volcar`` (:mod:`weak_precondition.z3_runner`) o CVC5 externo.
4. *Metavariables* para el cuerpo del bucle y búsqueda acotada (CEGIS) sobre un espacio
   finito de programas — investigación, no incluido aquí.
5. *Comando AST* ``While(invariante, cota, guarda, cuerpo)`` solo como documentación
   de pruebas; el ``wp`` clásico del ``while`` sigue siendo el teorema de invariante.
"""

from __future__ import annotations

import re
from pathlib import Path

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


def _slug_titulo_obligacion(titulo: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9]+", "_", titulo.lower()).strip("_")
    return (s[:60] if s else "obligacion")


def verificar_ciclo(
    p: Basic,
    b: Basic,
    s: Stmt,
    q: Basic,
    t: Basic,
    *,
    verbose: bool = True,
    volcar_fallas_smtlib_en: Path | str | None = None,
    intentar_z3_tras_volcar: bool = False,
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

    Si ``volcar_fallas_smtlib_en`` es un directorio, cada obligación que falle genera un
    ``.smt2`` para Z3/CVC5 (:mod:`weak_precondition.smt_export`).

    Con ``intentar_z3_tras_volcar=True`` (y volcado exitoso, sin error de traducción),
    se invoca Z3 vía :mod:`weak_precondition.z3_runner` (ejecutable ``z3`` o extra
    ``pip install z3-solver``) y se imprime el resultado si ``verbose``.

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

    dump_dir = Path(volcar_fallas_smtlib_en) if volcar_fallas_smtlib_en else None
    if dump_dir is not None:
        from weak_precondition.smt_export import volcar_implicacion_smtlib
        from weak_precondition.z3_runner import ejecutar_z3_sobre_smt2

    for idx, (titulo, implicacion) in enumerate(checks, start=1):
        ok, simp, metodo = _implicacion_es_tautologia(implicacion)
        resultados.append(ok)
        if not ok and dump_dir is not None:
            pref = f"{idx:02d}_{_slug_titulo_obligacion(titulo)}"
            smt_path = dump_dir / f"{pref}.smt2"
            trad_ok = volcar_implicacion_smtlib(implicacion, dump_dir, prefijo=pref)
            if verbose:
                print(f"  [Volcado SMT-LIB: {smt_path}]\n")
            if intentar_z3_tras_volcar and trad_ok:
                zr = ejecutar_z3_sobre_smt2(smt_path)
                if verbose:
                    print(f"  [Z3: {zr}]\n")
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


def verificar_inicializacion_y_bucle(
    inicial: Stmt,
    p: Basic,
    b: Basic,
    cuerpo: Stmt,
    q: Basic,
    t: Basic,
    *,
    verbose: bool = True,
    volcar_fallas_smtlib_en: Path | str | None = None,
    intentar_z3_tras_volcar: bool = False,
) -> tuple[bool, bool, bool]:
    """
    Encapsula el esquema ``inicialización ; do b → cuerpo od`` frente a invariante
    ``p``, postcondición ``q`` y cota ``t``.

    Comprueba:

    1. **Inicialización**: ``wp(inicial, p)`` es tautología (el invariante queda
       establecido sin precondición más fuerte que ``True``).
    2. **Bucle**: las cuatro obligaciones de :func:`verificar_ciclo`.

    Returns:
        ``(ok_bucle, ok_init, ok_ambos)``.

    Esto reduce trabajo manual al encadenar ``wp`` + ``verificar_ciclo`` (p. ej.
    demos tipo Fibonacci) y es el punto de enganche natural para plantillas o
    generadores de obligaciones más adelante.
    """
    if verbose:
        print("=== Inicialización → invariante P ===\n")
    wp_init_p = wp(inicial, p)
    ok_init, simp_init, met_init = _implicacion_es_tautologia(Implies(true, wp_init_p))
    dump_dir = Path(volcar_fallas_smtlib_en) if volcar_fallas_smtlib_en else None
    if not ok_init and dump_dir is not None:
        from weak_precondition.smt_export import volcar_implicacion_smtlib
        from weak_precondition.z3_runner import ejecutar_z3_sobre_smt2

        init_path = dump_dir / "00_init_wp.smt2"
        trad_init = volcar_implicacion_smtlib(Implies(true, wp_init_p), dump_dir, prefijo="00_init_wp")
        if verbose:
            print(f"  [Volcado SMT-LIB: {init_path}]\n")
        if intentar_z3_tras_volcar and trad_init:
            zr = ejecutar_z3_sobre_smt2(init_path)
            if verbose:
                print(f"  [Z3: {zr}]\n")
    if verbose:
        estado = "OK (tautología)" if ok_init else "FALLA"
        print(f"wp(inicial, P) = {wp_init_p}")
        print(f"  Simplificado: {simp_init}")
        if ok_init and met_init:
            print(f"  Verificación: {met_init}")
        print(f"  Resultado: {estado}\n")

    if verbose:
        print()

    ok_bucle = verificar_ciclo(
        p,
        b,
        cuerpo,
        q,
        t,
        verbose=verbose,
        volcar_fallas_smtlib_en=volcar_fallas_smtlib_en,
        intentar_z3_tras_volcar=intentar_z3_tras_volcar,
    )

    ok_ambos = ok_bucle and ok_init
    if verbose:
        print()
        print(
            f"--- Programa (init + bucle): {'éxito' if ok_ambos else 'fallo'} "
            f"(bucle={'ok' if ok_bucle else 'fallo'}, init={'ok' if ok_init else 'fallo'}) ---"
        )

    return ok_bucle, ok_init, ok_ambos
