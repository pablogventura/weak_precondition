"""
Plantillas para esquemas ``init ; do B → S od`` (verificación local, sin IA).

Sirven para no repetir el patrón guarda entera ``i < n`` ⇔ ``Le(i, n-1)`` y para
documentar extensiones: rellenar ``cuerpo``, ``P``, ``Q``, ``t`` y llamar a
:func:`weak_precondition.verificar_ciclo.verificar_inicializacion_y_bucle`.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from sympy import Basic
from sympy.core.symbol import Symbol

from weak_precondition.stmt import Stmt


def guarda_i_menor_que_n(i: Symbol, n: Symbol) -> Basic:
    """
    Guarda ``i < n`` para enteros, como predicado SymPy (misma convención que
    ``verificar_ciclo`` en las demos).
    """
    from sympy import Le

    return Le(i, n - 1)


def cota_contador_hasta_n(i: Symbol, n: Symbol) -> Basic:
    """Cota típica ``n - i`` para un contador que avanza hacia ``n``."""
    return n - i


@dataclass(frozen=True)
class ProgramaConBucle:
    """
    Agrupa inicialización + bucle ``do B → cuerpo od`` con invariante ``p``,
    postcondición ``q`` y cota ``t``.
    """

    inicial: Stmt
    p: Basic
    b: Basic
    cuerpo: Stmt
    q: Basic
    t: Basic

    def verificar_todo(
        self,
        *,
        verbose: bool = True,
        volcar_fallas_smtlib_en: Path | str | None = None,
        intentar_z3_tras_volcar: bool = False,
    ) -> tuple[bool, bool, bool]:
        """Delega en :func:`~weak_precondition.verificar_ciclo.verificar_inicializacion_y_bucle`."""
        from weak_precondition.verificar_ciclo import verificar_inicializacion_y_bucle

        return verificar_inicializacion_y_bucle(
            self.inicial,
            self.p,
            self.b,
            self.cuerpo,
            self.q,
            self.t,
            verbose=verbose,
            volcar_fallas_smtlib_en=volcar_fallas_smtlib_en,
            intentar_z3_tras_volcar=intentar_z3_tras_volcar,
        )


def plantilla_bucle_contador(
    *,
    inicial: Stmt,
    i: Symbol,
    n: Symbol,
    cuerpo: Stmt,
    p: Basic,
    q: Basic,
) -> ProgramaConBucle:
    """
    Patrón cerrado: guarda ``i < n`` (enteros) y cota ``n - i``.

    El llamador define la inicialización completa (p. ej. varias asignaciones en
    ``Seq``), el invariante, la postcondición y el cuerpo (que debe hacer decrecer
    la cota típicamente incrementando ``i``).
    """
    return ProgramaConBucle(
        inicial=inicial,
        p=p,
        b=guarda_i_menor_que_n(i, n),
        cuerpo=cuerpo,
        q=q,
        t=cota_contador_hasta_n(i, n),
    )


def plantilla_acumulador_i_n(
    *,
    inicial: Stmt,
    i: Symbol,
    n: Symbol,
    cuerpo: Stmt,
    p: Basic,
    q: Basic,
    t: Basic | None = None,
) -> ProgramaConBucle:
    """
    Misma guarda y convención de contador que :func:`plantilla_bucle_contador`,
    pero la **cota** la fija el llamador (p. ej. acumulación donde ``n - i`` no basta).

    Si ``t`` es ``None``, se usa ``cota_contador_hasta_n(i, n)``.
    """
    tt = t if t is not None else cota_contador_hasta_n(i, n)
    return ProgramaConBucle(
        inicial=inicial,
        p=p,
        b=guarda_i_menor_que_n(i, n),
        cuerpo=cuerpo,
        q=q,
        t=tt,
    )
