"""
Motor ecuacional: sustitución, regla de Leibniz y transitividad.
Sin tablas de verdad ni enumeración de modelos.
"""

from __future__ import annotations

from typing import Optional

from equational_calc.ast import (
    And,
    Const,
    Equivalence,
    Expr,
    Follows,
    Implies,
    Not,
    NotEquiv,
    Or,
    Equiv,
    Var,
)


def sustitucion(expr: Expr, var: str, reemplazo: Expr) -> Expr:
    """Sustituye todas las ocurrencias de la variable ``var`` por ``reemplazo``."""
    if isinstance(expr, Var):
        return reemplazo if expr.name == var else expr
    if isinstance(expr, Const):
        return expr
    if isinstance(expr, Not):
        return Not(sustitucion(expr.inner, var, reemplazo))
    if isinstance(expr, Equiv):
        return Equiv(
            sustitucion(expr.left, var, reemplazo),
            sustitucion(expr.right, var, reemplazo),
        )
    if isinstance(expr, NotEquiv):
        return NotEquiv(
            sustitucion(expr.left, var, reemplazo),
            sustitucion(expr.right, var, reemplazo),
        )
    if isinstance(expr, Or):
        return Or(
            sustitucion(expr.left, var, reemplazo),
            sustitucion(expr.right, var, reemplazo),
        )
    if isinstance(expr, And):
        return And(
            sustitucion(expr.left, var, reemplazo),
            sustitucion(expr.right, var, reemplazo),
        )
    if isinstance(expr, Implies):
        return Implies(
            sustitucion(expr.left, var, reemplazo),
            sustitucion(expr.right, var, reemplazo),
        )
    if isinstance(expr, Follows):
        return Follows(
            sustitucion(expr.left, var, reemplazo),
            sustitucion(expr.right, var, reemplazo),
        )
    raise TypeError(type(expr))


def aplicar_sustitucion_a_equivalencia(eq: Equivalence, var: str, reemplazo: Expr) -> Equivalence:
    return Equivalence(
        sustitucion(eq.left, var, reemplazo),
        sustitucion(eq.right, var, reemplazo),
        eq.nombre,
    )


def igualdad_estructural(a: Expr, b: Expr) -> bool:
    """Igualdad sintáctica (no lógica)."""
    if type(a) is not type(b):
        return False
    if isinstance(a, Const):
        return a.value == b.value  # type: ignore[union-attr]
    if isinstance(a, Var):
        return a.name == b.name  # type: ignore[union-attr]
    if isinstance(a, Not):
        return igualdad_estructural(a.inner, b.inner)  # type: ignore[union-attr]
    if isinstance(a, (Equiv, NotEquiv, Or, And, Implies, Follows)):
        return igualdad_estructural(a.left, b.left) and igualdad_estructural(a.right, b.right)  # type: ignore[union-attr]
    raise TypeError(type(a))


def unificar(pat: Expr, expr: Expr, env: Optional[dict[str, Expr]] = None) -> Optional[dict[str, Expr]]:
    """
    Unificación: ``pat`` usa variables como metapatrones (solo ``Var``).
    Devuelve mapeo nombre→expresión o None.
    """
    env = {} if env is None else dict(env)
    return _unificar_impl(pat, expr, env)


def _unificar_impl(pat: Expr, expr: Expr, env: dict[str, Expr]) -> Optional[dict[str, Expr]]:
    if isinstance(pat, Var):
        n = pat.name
        if n in env:
            return env if igualdad_estructural(env[n], expr) else None
        env[n] = expr
        return env
    if isinstance(pat, Const):
        return env if isinstance(expr, Const) and pat.value == expr.value else None
    if type(pat) is not type(expr):
        return None
    if isinstance(pat, Not):
        return _unificar_impl(pat.inner, expr.inner, env)  # type: ignore[union-attr]
    if isinstance(pat, (Equiv, NotEquiv, Or, And, Implies, Follows)):
        e1 = _unificar_impl(pat.left, expr.left, env)  # type: ignore[union-attr]
        if e1 is None:
            return None
        return _unificar_impl(pat.right, expr.right, env)  # type: ignore[union-attr]
    raise TypeError(type(pat))


def aplicar_mapeo(expr: Expr, mapeo: dict[str, Expr]) -> Expr:
    """Instancia variables según ``mapeo`` (cada Var(name) se reemplaza si name está en mapeo)."""
    if isinstance(expr, Var):
        return mapeo.get(expr.name, expr)
    if isinstance(expr, Const):
        return expr
    if isinstance(expr, Not):
        return Not(aplicar_mapeo(expr.inner, mapeo))
    if isinstance(expr, Equiv):
        return Equiv(aplicar_mapeo(expr.left, mapeo), aplicar_mapeo(expr.right, mapeo))
    if isinstance(expr, NotEquiv):
        return NotEquiv(aplicar_mapeo(expr.left, mapeo), aplicar_mapeo(expr.right, mapeo))
    if isinstance(expr, Or):
        return Or(aplicar_mapeo(expr.left, mapeo), aplicar_mapeo(expr.right, mapeo))
    if isinstance(expr, And):
        return And(aplicar_mapeo(expr.left, mapeo), aplicar_mapeo(expr.right, mapeo))
    if isinstance(expr, Implies):
        return Implies(aplicar_mapeo(expr.left, mapeo), aplicar_mapeo(expr.right, mapeo))
    if isinstance(expr, Follows):
        return Follows(aplicar_mapeo(expr.left, mapeo), aplicar_mapeo(expr.right, mapeo))
    raise TypeError(type(expr))


def obtener_subexpr(expr: Expr, ruta: tuple[int, ...]) -> Expr:
    """0 = hijo izquierdo / único; 1 = derecho en binarios."""
    if not ruta:
        return expr
    head, *tail = ruta
    ch = expr.children()
    if head >= len(ch):
        raise IndexError("Ruta fuera del árbol")
    return obtener_subexpr(ch[head], tuple(tail))


def reemplazar_subexpr(expr: Expr, ruta: tuple[int, ...], nuevo: Expr) -> Expr:
    if not ruta:
        return nuevo
    head, *tail = ruta
    ch = expr.children()
    if head >= len(ch):
        raise IndexError("Ruta fuera del árbol")
    actualizado = list(ch)
    actualizado[head] = reemplazar_subexpr(ch[head], tuple(tail), nuevo)
    return _reconstruir(expr, actualizado)


def _reconstruir(expr: Expr, hijos: list[Expr]) -> Expr:
    if isinstance(expr, Not):
        return Not(hijos[0])
    if isinstance(expr, Equiv):
        return Equiv(hijos[0], hijos[1])
    if isinstance(expr, NotEquiv):
        return NotEquiv(hijos[0], hijos[1])
    if isinstance(expr, Or):
        return Or(hijos[0], hijos[1])
    if isinstance(expr, And):
        return And(hijos[0], hijos[1])
    if isinstance(expr, Implies):
        return Implies(hijos[0], hijos[1])
    if isinstance(expr, Follows):
        return Follows(hijos[0], hijos[1])
    if isinstance(expr, (Const, Var)):
        raise ValueError("No se puede reconstruir hoja con hijos")
    raise TypeError(type(expr))


def iter_rutas(expr: Expr, prefijo: tuple[int, ...] = ()) -> list[tuple[int, ...]]:
    """Todas las rutas (prefijo primero: raíz)."""
    out = [prefijo]
    for i, c in enumerate(expr.children()):
        out.extend(iter_rutas(c, prefijo + (i,)))
    return out


def regla_de_leibniz(
    e: Expr,
    teorema: Equivalence,
    ruta: tuple[int, ...],
    *,
    izquierda_a_derecha: bool = True,
) -> Optional[Expr]:
    """
    Si el subárbol en ``ruta`` unifica con ``teorema.left`` (o ``.right`` si L→R es False),
    sustitúyelo por la otra parte instanciada.
    """
    sub = obtener_subexpr(e, ruta)
    lado_a = teorema.left
    lado_b = teorema.right
    if not izquierda_a_derecha:
        lado_a, lado_b = lado_b, lado_a
    m = unificar(lado_a, sub)
    if m is None:
        return None
    nuevo_sub = aplicar_mapeo(lado_b, m)
    return reemplazar_subexpr(e, ruta, nuevo_sub)


def intentar_leibniz_todas_direcciones(
    e: Expr, teorema: Equivalence
) -> list[tuple[tuple[int, ...], Expr]]:
    """Lista (ruta, expresión resultante) para cada aplicación posible del teorema."""
    resultados: list[tuple[tuple[int, ...], Expr]] = []
    for ruta in iter_rutas(e):
        for l2r in (True, False):
            ne = regla_de_leibniz(e, teorema, ruta, izquierda_a_derecha=l2r)
            if ne is not None and not igualdad_estructural(ne, e):
                resultados.append((ruta, ne))
    return resultados


def transitividad(eq1: Equivalence, eq2: Equivalence) -> Optional[Equivalence]:
    """
    Si ``eq1.right`` y ``eq2.left`` coinciden estructuralmente, devuelve ``eq1.left ≡ eq2.right``.
    """
    if not igualdad_estructural(eq1.right, eq2.left):
        return None
    return Equivalence(eq1.left, eq2.right, f"trans({eq1.nombre},{eq2.nombre})")


def equivalencia_reflexiva(e: Expr) -> Equivalence:
    """P ≡ P (útil como ancla)."""
    return Equivalence(e, e, "reflexividad")
