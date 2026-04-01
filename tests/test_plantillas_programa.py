"""ProgramaConBucle y plantillas de bucle."""

from __future__ import annotations

from sympy import And, Eq, Ge, Le, symbols

from weak_precondition import Assign
from weak_precondition.plantillas_bucle import (
    ProgramaConBucle,
    plantilla_acumulador_i_n,
    plantilla_bucle_contador,
)
from weak_precondition.verificar_ciclo import verificar_inicializacion_y_bucle


def test_plantilla_bucle_contador_coincide_con_verificar_directo() -> None:
    i, n = symbols("i n", integer=True, nonnegative=True)
    p = And(Ge(i, 0), Le(i, n))
    q = Eq(i, n)
    inicial = Assign(i, 0)
    cuerpo = Assign(i, i + 1)
    prog = plantilla_bucle_contador(
        inicial=inicial,
        i=i,
        n=n,
        cuerpo=cuerpo,
        p=p,
        q=q,
    )
    ok_b, ok_i, ok = prog.verificar_todo(verbose=False)
    ok_b2, ok_i2, ok2 = verificar_inicializacion_y_bucle(
        inicial, p, prog.b, cuerpo, q, prog.t, verbose=False
    )
    assert (ok_b, ok_i, ok) == (ok_b2, ok_i2, ok2)
    assert ok is True


def test_plantilla_acumulador_cota_explicita() -> None:
    i, n = symbols("i n", integer=True, nonnegative=True)
    p = And(Ge(i, 0), Le(i, n))
    q = Eq(i, n)
    inicial = Assign(i, 0)
    cuerpo = Assign(i, i + 1)
    prog = plantilla_acumulador_i_n(
        inicial=inicial,
        i=i,
        n=n,
        cuerpo=cuerpo,
        p=p,
        q=q,
        t=n - i,
    )
    assert prog.verificar_todo(verbose=False)[2] is True


def test_programa_con_bucle_dataclass_campos() -> None:
    i, n = symbols("i n", integer=True, nonnegative=True)
    p = And(Ge(i, 0), Le(i, n))
    q = Eq(i, n)
    inicial = Assign(i, 0)
    cuerpo = Assign(i, i + 1)
    b = plantilla_bucle_contador(
        inicial=inicial, i=i, n=n, cuerpo=cuerpo, p=p, q=q
    ).b
    t = n - i
    prog = ProgramaConBucle(
        inicial=inicial,
        p=p,
        b=b,
        cuerpo=cuerpo,
        q=q,
        t=t,
    )
    assert prog.verificar_todo(verbose=False)[2] is True
