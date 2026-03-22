# weak-precondition

Evaluador simbólico de la **precondición más débil** `wp(S, Q)` para un pequeño lenguaje imperativo, con predicados y expresiones en [SymPy](https://www.sympy.org/). La semántica sigue el estilo de Dijkstra (GCL).

## Requisitos

- Python 3.10+
- `sympy` (declarada en el proyecto)

## Instalación

### Con pipx (aplicación en el PATH)

Instala el proyecto y deja tres comandos disponibles:

```bash
pipx install /ruta/al/clon/weak_precondition
# o desde el directorio del repo:
pipx install .
```

Comandos:

- `weak-precondition swap` — demo de `wp` (intercambio)
- `weak-precondition caballeros` — demo del cálculo ecuacional (caballeros/pícaros)
- `wp-demo-swap` y `eq-demo-caballeros` — accesos directos a cada demo

### Entorno virtual (desarrollo)

```bash
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

## Uso rápido

```python
from sympy import Eq, symbols
from sympy.logic.boolalg import And

from weak_precondition import Assign, Seq, wp

x, y = symbols("x y")
swap = Seq(Assign(x, y), Assign(y, x))  # o tres asignaciones con temporal, etc.
post = Eq(x, 1)
pre = wp(swap, post)
```

La función pública es **`wp(comando, postcondición)`**, donde la postcondición es una expresión booleana SymPy (`Eq`, `And`, `Or`, `Not`, `Implies`, `Equivalent`, etc.).

## Comandos modelados

| Clase | Significado | Regla de `wp` |
|--------|-------------|----------------|
| `Skip` | no op | `Q` |
| `Abort` | fallo | `False` |
| `Assign(x, E)` | `x := E` | `Q` con `x` sustituido por `E` |
| `SimultAssign({x: E, ...})` | asignación **simultánea** | `Q.subs({...})` en un solo paso |
| `Seq(S, T)` | `S ; T` | `wp(S, wp(T, Q))` |
| `GuardedIf([(B0,S0), ...])` | `if B0→S0 [] … fi` | `(B0∨…) ∧ (B0⇒wp(S0,Q)) ∧ …` |

## Ejemplo incluido

Intercambio con variable temporal y constantes fantasma `x0`, `y0`:

```bash
python examples/swap.py
```

## Tests

```bash
pytest tests/ -v
```

Incluyen propiedades clásicas (exclusión de milagros, conjuntividad) y casos tipo libro (intercambio aritmético, lógica con `Equivalent`, asignación paralela, `if-fi` con varias guardas).

## Estructura del código

- `weak_precondition/stmt.py` — AST de comandos y `weakest_precondition`
- `weak_precondition/wp.py` — `wp(S, Q)`
- `weak_precondition/cli.py` — consola para pipx
- `equational_calc/` — cálculo proposicional ecuacional (Gries/Dijkstra)
- `tests/` — pruebas y `helpers.py` para equivalencia lógica con `simplify_logic`
