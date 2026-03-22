"""
Cálculo proposicional ecuacional (estilo Dijkstra / Gries).

Sin tablas de verdad: sustitución, regla de Leibniz y transitividad sobre un AST.
"""

from equational_calc.ast import (
    FALSE,
    TRUE,
    And,
    Const,
    Equiv,
    Equivalence,
    Follows,
    Implies,
    Not,
    NotEquiv,
    Or,
    Var,
)
from equational_calc.axioms import axioma_por_nombre, catalogo_axiomas
from equational_calc.demostrador import Demostrador, Paso
from equational_calc.engine import (
    aplicar_sustitucion_a_equivalencia,
    igualdad_estructural,
    intentar_leibniz_todas_direcciones,
    regla_de_leibniz,
    sustitucion,
    transitividad,
    unificar,
)
from equational_calc.lemmas import (
    lema_caballeros_cierre,
    lema_por_nombre,
    lemas_estandar,
    todos_los_lemas,
)

__all__ = [
    "FALSE",
    "TRUE",
    "And",
    "Const",
    "Demostrador",
    "Equiv",
    "Equivalence",
    "Follows",
    "Implies",
    "Not",
    "NotEquiv",
    "Or",
    "Paso",
    "Var",
    "aplicar_sustitucion_a_equivalencia",
    "axioma_por_nombre",
    "catalogo_axiomas",
    "igualdad_estructural",
    "intentar_leibniz_todas_direcciones",
    "lema_caballeros_cierre",
    "lema_por_nombre",
    "lemas_estandar",
    "regla_de_leibniz",
    "sustitucion",
    "todos_los_lemas",
    "transitividad",
    "unificar",
]
