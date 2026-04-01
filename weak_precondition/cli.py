"""
Punto de entrada para pipx / consola: subcomandos para las demos del proyecto.
"""

from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path
from typing import Any


def main(argv: list[str] | None = None) -> None:
    argv = argv if argv is not None else sys.argv[1:]
    parser = argparse.ArgumentParser(
        prog="weak-precondition",
        description="Herramientas de verificación formal (wp con SymPy, cálculo ecuacional).",
    )
    sub = parser.add_subparsers(dest="comando", required=True)

    p_swap = sub.add_parser("swap", help="Demo wp: intercambio con variable temporal")
    p_swap.set_defaults(_fn=_run_swap)

    p_cab = sub.add_parser(
        "caballeros",
        help="Demo cálculo ecuacional: acertijo caballeros y pícaros",
    )
    p_cab.set_defaults(_fn=_run_caballeros)

    p_fib = sub.add_parser(
        "fibonacci",
        help="Demo wp: derivación/verificación de Fibonacci iterativo (invariante + cota)",
    )
    p_fib.set_defaults(_fn=_run_fibonacci)

    p_ver = sub.add_parser(
        "verify",
        help="Cargar spec (.py o .json) y ejecutar verificación de bucle",
    )
    p_ver.add_argument(
        "spec",
        type=Path,
        help="Archivo .py (PROGRAMA / build_program) o .json (esquema wp_verify v1)",
    )
    p_ver.add_argument(
        "-q",
        "--quiet",
        action="store_true",
        help="Sin traza detallada (solo código de salida)",
    )
    p_ver.add_argument(
        "--smt-dir",
        type=Path,
        default=None,
        metavar="DIR",
        help="Volcar obligaciones fallidas como .smt2 en este directorio",
    )
    p_ver.add_argument(
        "--z3",
        action="store_true",
        help="Tras volcar SMT (si hay fallo), intentar Z3 sobre cada .smt2",
    )
    p_ver.set_defaults(_fn=_run_verify)

    args = parser.parse_args(argv)
    args._fn(args)


def _run_swap(_args: argparse.Namespace) -> None:
    from weak_precondition.demos.swap import main as run

    run()


def _run_caballeros(_args: argparse.Namespace) -> None:
    from equational_calc.demos.caballeros import main as run

    run()


def _run_fibonacci(_args: argparse.Namespace) -> None:
    from weak_precondition.demos.fibonacci import main as run

    run()


def _cargar_programa_desde_spec(ruta: Path) -> Any:
    """Devuelve ``ProgramaConBucle`` desde ``.json`` (esquema acotado) o ``.py``."""
    ruta = Path(ruta).resolve()
    if not ruta.is_file():
        raise SystemExit(f"No existe el archivo: {ruta}")

    if ruta.suffix.lower() == ".json":
        from weak_precondition.verify_spec_json import cargar_programa_desde_json

        return cargar_programa_desde_json(ruta)

    nombre = "wp_verify_spec_" + ruta.stem.replace(".", "_")
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    if spec is None or spec.loader is None:
        raise SystemExit(f"No se pudo cargar: {ruta}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    if hasattr(mod, "PROGRAMA"):
        return mod.PROGRAMA
    for name in ("build_program", "construir_programa", "programa_con_bucle"):
        fn = getattr(mod, name, None)
        if callable(fn):
            return fn()
    raise SystemExit(
        "El spec debe definir PROGRAMA (ProgramaConBucle) o una función callable "
        "build_program() / construir_programa() / programa_con_bucle() que lo devuelva."
    )


def _run_verify(args: argparse.Namespace) -> None:
    from weak_precondition.plantillas_bucle import ProgramaConBucle

    prog = _cargar_programa_desde_spec(args.spec)
    if not isinstance(prog, ProgramaConBucle):
        raise SystemExit(
            f"PROGRAMA debe ser instancia de ProgramaConBucle, no {type(prog).__name__}"
        )

    _ok_b, _ok_i, ok = prog.verificar_todo(
        verbose=not args.quiet,
        volcar_fallas_smtlib_en=args.smt_dir,
        intentar_z3_tras_volcar=bool(args.z3),
    )
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
