"""
Ejecución opcional de Z3 sobre archivos ``.smt2`` (binario en PATH o paquete ``z3-solver``).

Se usa tras un fallo de SymPy en ``verificar_ciclo`` cuando se volcó una obligación
y se pidió ``intentar_z3_tras_volcar=True``.
"""

from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path
from typing import Literal

Z3Salida = Literal["sat", "unsat", "unknown", "error", "skipped"]


def _z3_con_api_python(ruta: Path, *, timeout_ms: int) -> Z3Salida | None:
    """
    Devuelve resultado, ``None`` si no hay módulo ``z3`` o hubo excepción al parsear.
    """
    try:
        import z3
    except ImportError:
        return None
    try:
        solver = z3.Solver()
        if timeout_ms > 0:
            solver.set("timeout", timeout_ms)
        asts = z3.parse_smt2_file(str(ruta))
        for a in asts:
            solver.add(a)
        r = solver.check()
        if r == z3.sat:
            return "sat"
        if r == z3.unsat:
            return "unsat"
        return "unknown"
    except Exception:
        return None


def _z3_con_subprocess(binario: str, ruta: Path, *, timeout_s: int) -> Z3Salida:
    try:
        proc = subprocess.run(
            [binario, str(ruta)],
            capture_output=True,
            text=True,
            timeout=timeout_s,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return "error"
    out = (proc.stdout or "") + "\n" + (proc.stderr or "")
    matches = re.findall(r"\b(sat|unsat|unknown)\b", out, flags=re.IGNORECASE)
    if not matches:
        return "error"
    return matches[-1].lower()  # type: ignore[return-value]


def ejecutar_z3_sobre_smt2(
    ruta: Path,
    *,
    timeout_ms: int = 30_000,
) -> Z3Salida:
    """
    Evalúa el fragmento SMT del archivo (aserciones parseables).

    Returns:
        ``sat`` / ``unsat`` / ``unknown`` / ``error``, o ``skipped`` si no hay Z3.
    """
    ruta = Path(ruta)
    if not ruta.is_file():
        return "error"

    py = _z3_con_api_python(ruta, timeout_ms=timeout_ms)
    if py is not None:
        return py

    exe = shutil.which("z3")
    if exe:
        sec = max(1, (timeout_ms + 999) // 1000)
        sub = _z3_con_subprocess(exe, ruta, timeout_s=sec)
        if sub != "error":
            return sub

    return "skipped"


def z3_disponible() -> bool:
    """True si hay API ``z3-solver`` instalada o ejecutable ``z3`` en PATH."""
    try:
        import z3  # noqa: F401
    except ImportError:
        pass
    else:
        return True
    return shutil.which("z3") is not None
