from __future__ import annotations

import re

from sympy import Basic
from sympy.logic.boolalg import Equivalent, simplify_logic, true


def normalize_verificar_ciclo_stdout(text: str) -> str:
    """
    Normaliza la salida de ``verificar_ciclo(..., verbose=True)`` para comparar con
    un golden file: las líneas ``φ simplificada`` varían con SymPy y se sustituyen
    por un marcador fijo.
    """
    out: list[str] = []
    for line in text.splitlines():
        if "φ simplificada:" in line:
            out.append(re.sub(r"φ simplificada:.*", "φ simplificada: …", line).rstrip())
        else:
            out.append(line.rstrip())
    return "\n".join(out) + "\n"


def assert_predicates_equivalent(a: Basic, b: Basic) -> None:
    eq = simplify_logic(Equivalent(a, b))
    assert eq == true, (
        f"No equivalentes tras simplify_logic:\n  {a!r}\n  {b!r}\n  Equivalent simplificado: {eq!r}"
    )
