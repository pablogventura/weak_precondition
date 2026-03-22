"""
Punto de entrada para pipx / consola: subcomandos para las demos del proyecto.
"""

from __future__ import annotations

import argparse
import sys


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

    args = parser.parse_args(argv)
    args._fn()


def _run_swap() -> None:
    from weak_precondition.demos.swap import main as run

    run()


def _run_caballeros() -> None:
    from equational_calc.demos.caballeros import main as run

    run()


if __name__ == "__main__":
    main()
