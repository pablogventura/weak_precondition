"""
Demostrador paso a paso: registra transformaciones por Leibniz (y transitividad).
"""

from __future__ import annotations

from dataclasses import dataclass, field

from equational_calc.ast import Equivalence, Expr
from equational_calc.engine import igualdad_estructural, regla_de_leibniz


@dataclass
class Paso:
    descripcion: str
    expresion: Expr
    teorema: str | None = None
    ruta: tuple[int, ...] | None = None
    izq_a_der: bool | None = None


@dataclass
class Demostrador:
    """Secuencia de estados de una expresión bajo reglas ecuacionales."""

    inicial: Expr
    pasos: list[Paso] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.pasos.append(Paso("Expresión inicial", self.inicial))

    @property
    def actual(self) -> Expr:
        return self.pasos[-1].expresion

    def leibniz(
        self,
        teorema: Equivalence,
        ruta: tuple[int, ...],
        *,
        izquierda_a_derecha: bool = True,
        descripcion: str = "",
    ) -> Expr:
        """Aplica la regla de Leibniz con el teorema dado en la subexpresión ``ruta``."""
        nueva = regla_de_leibniz(
            self.actual,
            teorema,
            ruta,
            izquierda_a_derecha=izquierda_a_derecha,
        )
        if nueva is None:
            raise ValueError(
                f"Leibniz no aplicable: teorema={teorema.nombre!r}, ruta={ruta!r}, "
                f"expresión={self.actual!r}"
            )
        if igualdad_estructural(nueva, self.actual):
            raise ValueError("Leibniz no cambió la expresión (¿misma instancia?)")
        desc = descripcion or f"Leibniz: {teorema.nombre}"
        self.pasos.append(
            Paso(
                desc,
                nueva,
                teorema=teorema.nombre,
                ruta=ruta,
                izq_a_der=izquierda_a_derecha,
            )
        )
        return nueva

    def imprimir_traza(self) -> None:
        for i, paso in enumerate(self.pasos):
            extra = ""
            if paso.teorema is not None:
                extra = f"  [{paso.teorema}"
                if paso.ruta is not None:
                    extra += f", ruta={paso.ruta}"
                if paso.izq_a_der is not None:
                    extra += f", L→R={paso.izq_a_der}"
                extra += "]"
            print(f"Paso {i}: {paso.descripcion}")
            print(f"  {paso.expresion}")
            if extra:
                print(extra)
            print()
