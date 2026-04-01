"""
Volcado de obligaciones lógicas a SMT-LIB (fragmento entero + booleanos).

Si SymPy no cierra una prueba en ``verificar_ciclo``, puedes inspeccionar el
contraejemplo con Z3/CVC5.  Una implicación ``Implies(A, B)`` es tautología ssi
``A ∧ ¬B`` es **insatisfacible**; el archivo generado afirma ``A ∧ ¬B`` y llama
a ``check-sat`` (sat = la obligación falla desde el punto de vista SMT).

Las llamadas tipo ``fibonacci(n)`` se declaran como función no interpretada;
sin axiomas de Fibonacci el resultado SMT puede ser espurio: sirve como
esqueleto para añadir teoría o acotar ``n``.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sympy import Basic
from sympy.core.numbers import Integer, Rational
from sympy.core.relational import Eq, Ge, Gt, Le, Lt, Ne
from sympy.core.symbol import Symbol
from sympy.logic.boolalg import (
    And,
    Implies,
    Not,
    Or,
    Xor,
    Equivalent,
    false as sympy_false,
    true as sympy_true,
)


class SmtExportError(Exception):
    """Subexpresión no soportada para el traductor mínimo."""


def _nombre_smt(sym: Symbol) -> str:
    n = sym.name
    if not n.replace("_", "").isalnum():
        return f"|{n}|"
    return n


def _term(e: Basic) -> str:
    if isinstance(e, Integer):
        return str(int(e))
    if isinstance(e, Rational) and e.is_Integer:
        return str(int(e))
    if isinstance(e, Symbol):
        return _nombre_smt(e)
    if e.is_Add:
        args = list(e.args)
        if len(args) == 0:
            return "0"
        head, *rest = args
        parts = [_term(head)]
        for r in rest:
            c = -r if r.is_Mul and r.args[0] == -1 else None
            if c is not None:
                parts.append(f"(- {_term(c)})")
            elif r.is_Number and r < 0:
                parts.append(f"(- {abs(int(r))})")
            else:
                parts.append(f"(+ {_term(r)})")
        if len(parts) == 1:
            return parts[0]
        return "(+ " + " ".join(parts) + ")"
    if e.is_Mul:
        args = [_term(a) for a in e.args]
        if len(args) == 0:
            return "1"
        if len(args) == 1:
            return args[0]
        return "(* " + " ".join(args) + ")"
    if e.is_Pow and e.exp.is_Integer and int(e.exp) >= 0:
        base = _term(e.base)
        exp = int(e.exp)
        if exp == 0:
            return "1"
        if exp == 1:
            return base
        return "(* " + " ".join([base] * exp) + ")"
    if getattr(e, "func", None) is not None and hasattr(e, "args"):
        name = getattr(e.func, "__name__", str(e.func))
        if name in ("fibonacci", "Fibonacci"):
            inner = _term(e.args[0])
            return f"(fibonacci {inner})"
    raise SmtExportError(f"Término no soportado: {e!r}")


def _fmla(e: Basic) -> str:
    if e in (True, sympy_true):
        return "true"
    if e in (False, sympy_false):
        return "false"
    if isinstance(e, Eq):
        return f"(= {_term(e.lhs)} {_term(e.rhs)})"
    if isinstance(e, Ne):
        return f"(distinct {_term(e.lhs)} {_term(e.rhs)})"
    if isinstance(e, Lt):
        return f"(< {_term(e.lhs)} {_term(e.rhs)})"
    if isinstance(e, Le):
        return f"(<= {_term(e.lhs)} {_term(e.rhs)})"
    if isinstance(e, Gt):
        return f"(> {_term(e.lhs)} {_term(e.rhs)})"
    if isinstance(e, Ge):
        return f"(>= {_term(e.lhs)} {_term(e.rhs)})"
    if isinstance(e, Not):
        return f"(not {_fmla(e.args[0])})"
    if isinstance(e, And):
        if len(e.args) == 0:
            return "true"
        if len(e.args) == 1:
            return _fmla(e.args[0])
        return "(and " + " ".join(_fmla(a) for a in e.args) + ")"
    if isinstance(e, Or):
        if len(e.args) == 0:
            return "false"
        if len(e.args) == 1:
            return _fmla(e.args[0])
        return "(or " + " ".join(_fmla(a) for a in e.args) + ")"
    if isinstance(e, Implies):
        a, c = e.args
        return f"(=> {_fmla(a)} {_fmla(c)})"
    if isinstance(e, Equivalent):
        args = e.args
        if len(args) == 0:
            return "true"
        if len(args) == 1:
            return _fmla(args[0])
        cur = _fmla(args[0])
        for nxt in args[1:]:
            fn = _fmla(nxt)
            cur = f"(and (=> {cur} {fn}) (=> {fn} {cur}))"
        return cur
    if isinstance(e, Xor):
        args = e.args
        if len(args) == 0:
            return "false"
        if len(args) == 1:
            return _fmla(args[0])
        acc = _fmla(args[0])
        for nxt in args[1:]:
            fn = _fmla(nxt)
            acc = f"(or (and {acc} (not {fn})) (and (not {acc}) {fn}))"
        return acc
    raise SmtExportError(f"Fórmula no soportada: {e!r}")


def _contraejemplo_de_implicacion(imp: Basic) -> Basic:
    """``A ⇒ B`` → ``A ∧ ¬B`` (insatisfacible si la implicación es tautología)."""
    if isinstance(imp, Implies):
        return And(imp.args[0], Not(imp.args[1]))
    return Not(imp)


def _simbolos_y_fib(e: Basic) -> tuple[set[Symbol], bool]:
    syms: set[Symbol] = set()
    usa_fib = False

    def walk(x: Any) -> None:
        nonlocal usa_fib
        if isinstance(x, Symbol):
            syms.add(x)
        if getattr(x, "func", None) is not None:
            name = getattr(x.func, "__name__", "")
            if name in ("fibonacci", "Fibonacci"):
                usa_fib = True
        for a in getattr(x, "args", ()) or ():
            walk(a)

    walk(e)
    return syms, usa_fib


def implicacion_a_smtlib_qf_lia(imp: Basic) -> str:
    """
    Genera un archivo SMT-LIB (lógica ``QF_LIA`` + ``fibonacci`` opcional UF)
    que afirma el contraejemplo ``A ∧ ¬B``.
    """
    ce = _contraejemplo_de_implicacion(imp)
    syms, usa_fib = _simbolos_y_fib(ce)
    lines: list[str] = [
        "; Obligación fallida: si (check-sat) → sat, hay contraejemplo.",
        "; Si unsat, la implicación original sería válida en este fragmento.",
        "(set-logic QF_UFLIA)",
        "",
    ]
    if usa_fib:
        lines.append("; fibonacci como función no interpretada (añade axiomas si hace falta)")
        lines.append("(declare-fun fibonacci (Int) Int)")
        lines.append("")

    for s in sorted(syms, key=lambda z: z.name):
        lines.append(f"(declare-const {_nombre_smt(s)} Int)")
    lines.append("")
    try:
        body = _fmla(ce)
    except SmtExportError as ex:
        lines.append(f"; ERROR traducción: {ex}")
        lines.append(f"; SymPy: {imp}")
        lines.append("(assert true)")
    else:
        lines.append(f"(assert {body})")
    lines.extend(["", "(check-sat)", "(get-model)"])
    return "\n".join(lines) + "\n"


def volcar_implicacion_smtlib(imp: Basic, ruta: Path, *, prefijo: str = "falla") -> bool:
    """
    Escribe ``ruta / {prefijo}.smt2``.  Devuelve ``True`` si la traducción fue
    completa (sin comentario de error en el cuerpo).
    """
    ruta = Path(ruta)
    ruta.mkdir(parents=True, exist_ok=True)
    texto = implicacion_a_smtlib_qf_lia(imp)
    out = ruta / f"{prefijo}.smt2"
    out.write_text(texto, encoding="utf-8")
    return "ERROR traducción" not in texto
