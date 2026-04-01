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
- `weak-precondition fibonacci` — Fibonacci iterativo (invariante, cota, `ProgramaConBucle`)
- `weak-precondition caballeros` — demo del cálculo ecuacional (caballeros/pícaros)
- `weak-precondition verify RUTA/spec.py|json` — spec **Python** (`PROGRAMA` / `build_program`) o **JSON** (`wp_verify` v1, `plantilla_bucle_contador`); flags `--smt-dir`, `--z3`, `-q`. Ejemplo JSON: [`weak_precondition/demos/verify_spec_contador.json`](weak_precondition/demos/verify_spec_contador.json).
- `wp-demo-swap`, `wp-demo-fibonacci` y `eq-demo-caballeros` — accesos directos

### Entorno virtual (desarrollo)

```bash
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

## Trabajar con IA gastando pocos tokens

1. **Regla de Cursor** (contexto persistente): [`.cursor/rules/verificacion-formal-pocos-tokens.mdc`](.cursor/rules/verificacion-formal-pocos-tokens.mdc) — evita repetir stack, comandos y API en cada chat.
2. **Plantilla de prompt** (copiar y rellenar): [`docs/plantilla_prompt_ia.md`](docs/plantilla_prompt_ia.md).
3. **`AGENTS.md`**: manual corto del repo, comandos, SMT y checklist (para asistentes que solo lean la raíz).

Idea: un solo mensaje con **firma + tests + postcondición**; la regla ya describe `wp`, `verificar_inicializacion_y_bucle` y el CLI.

### Spec JSON (`verify`)

Esquema acotado documentado en [`weak_precondition/verify_spec_json.py`](weak_precondition/verify_spec_json.py): hoy solo `wp_verify: 1` y `kind: plantilla_bucle_contador` (símbolos, `inicial` / `cuerpo` como listas de asignaciones, `p` y `q` como texto SymPy). El parseo usa `sympy.parsing.sympy_parser.parse_expr`: tratar el JSON como **origen confiable** (equivalente en práctica a ejecutar un `.py` local).

### Límite de alcance (síntesis)

Este repo **verifica** programas e invariantes ya dados; **no** inventa cuerpo de bucle ni invariante solo a partir de `Q` (eso es síntesis / búsqueda acotada o CEGIS, fuera de alcance razonable aquí).

### Obligaciones que no cierra SymPy

`verificar_ciclo(..., volcar_fallas_smtlib_en=Path("tmp/smt"))` escribe `.smt2` por cada fallo (y `verificar_inicializacion_y_bucle` / `ProgramaConBucle.verificar_todo` lo propagan). Ejecuta con **z3** o **cvc5** sobre esos archivos, o usa `intentar_z3_tras_volcar=True` (binario `z3` en PATH o extra **`pip install -e ".[smt]"`** con `z3-solver`). Detalle: `weak_precondition.smt_export`, `weak_precondition.z3_runner`.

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
