"""
Spec de verificación en JSON (esquema acotado).

Solo se soporta un subconjunto explícito: no sustituye a un módulo Python con
``Stmt`` arbitrarios. Las cadenas ``p`` y ``q`` se parsean con ``sympy.sympify``:
usar solo en specs **confiables** (mismo riesgo que ejecutar un ``.py`` local).

Esquema ``wp_verify`` versión ``1``, ``kind``: ``plantilla_bucle_contador``.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from sympy.core.symbol import Symbol
from sympy.parsing.sympy_parser import parse_expr

from weak_precondition.stmt import Assign, Seq
from weak_precondition.plantillas_bucle import plantilla_bucle_contador


def _symap_desde_declaraciones(decls: list[dict[str, Any]]) -> dict[str, Symbol]:
    out: dict[str, Symbol] = {}
    for d in decls:
        name = d["name"]
        if not isinstance(name, str) or not name.isidentifier():
            raise ValueError(f"nombre de símbolo inválido: {name!r}")
        kw: dict[str, Any] = {}
        if d.get("integer", True):
            kw["integer"] = True
        if d.get("nonnegative", False):
            kw["nonnegative"] = True
        out[name] = Symbol(name, **kw)
    return out


def _locales_sympy(symap: dict[str, Symbol]) -> dict[str, Any]:
    from sympy import And, Eq, Ge, Gt, Le, Lt, Ne, Not, Or, false, true
    from sympy.logic.boolalg import Implies, Xor, Equivalent

    base: dict[str, Any] = {
        "And": And,
        "Or": Or,
        "Not": Not,
        "Eq": Eq,
        "Ne": Ne,
        "Ge": Ge,
        "Gt": Gt,
        "Le": Le,
        "Lt": Lt,
        "Implies": Implies,
        "Xor": Xor,
        "Equivalent": Equivalent,
        "true": true,
        "false": false,
    }
    base.update(symap)
    return base


def _parse_pred(s: str, symap: dict[str, Symbol]) -> Any:
    loc = _locales_sympy(symap)
    return parse_expr(s, local_dict=loc, transformations="all")


def _stmt_desde_asignaciones(items: list[dict[str, Any]], symap: dict[str, Symbol]) -> Stmt:
    if not items:
        raise ValueError("se requiere al menos una asignación en inicial/cuerpo")
    loc = _locales_sympy(symap)

    def one(it: dict[str, Any]) -> Assign:
        v = it["var"]
        if v not in symap:
            raise ValueError(f"variable desconocida en asignación: {v!r}")
        ex = parse_expr(str(it["expr"]), local_dict=loc, transformations="all")
        return Assign(symap[v], ex)

    cur: Stmt = one(items[0])
    for it in items[1:]:
        cur = Seq(cur, one(it))
    return cur


def programa_desde_verify_json(data: dict[str, Any]) -> Any:
    """
    Construye :class:`~weak_precondition.plantillas_bucle.ProgramaConBucle` desde un dict.
    """
    if data.get("wp_verify") != 1:
        raise ValueError('el campo "wp_verify" debe ser 1')
    kind = data.get("kind")
    if kind != "plantilla_bucle_contador":
        raise ValueError(f'kind no soportado: {kind!r} (solo plantilla_bucle_contador)')

    counter = data["counter"]
    bound = data["bound"]
    decls = data.get("symbols")
    if not isinstance(decls, list) or not decls:
        raise ValueError('"symbols" debe ser una lista no vacía')
    symap = _symap_desde_declaraciones(decls)
    if counter not in symap or bound not in symap:
        raise ValueError("counter y bound deben aparecer en symbols")

    inicial = _stmt_desde_asignaciones(data["inicial"], symap)
    cuerpo = _stmt_desde_asignaciones(data["cuerpo"], symap)
    p = _parse_pred(str(data["p"]), symap)
    q = _parse_pred(str(data["q"]), symap)

    return plantilla_bucle_contador(
        inicial=inicial,
        i=symap[counter],
        n=symap[bound],
        cuerpo=cuerpo,
        p=p,
        q=q,
    )


def cargar_programa_desde_json(ruta: Path) -> Any:
    ruta = Path(ruta)
    data = json.loads(ruta.read_text(encoding="utf-8"))
    return programa_desde_verify_json(data)
