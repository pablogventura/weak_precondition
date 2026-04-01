# Instrucciones para agentes (IA y humanos)

Este archivo resume lo que otras herramientas suelen **repetir en cada chat**. Léelo antes de proponer cambios.

## Árbol del proyecto

| Ruta | Rol |
|------|-----|
| `weak_precondition/` | `wp`, `Stmt`, `verificar_ciclo`, `verificar_inicializacion_y_bucle`, `ProgramaConBucle`, `plantillas_bucle`, `verify_spec_json`, `smt_export`, `z3_runner` |
| `weak_precondition/demos/` | Demos instalables (swap, fibonacci) |
| `equational_calc/` | Cálculo ecuacional (Gries); `demos/caballeros.py` |
| `tests/` | `pytest`; `helpers.py` para equivalencias SymPy |
| `examples/` | Wrappers finos que delegan en `demos/` |
| `.cursor/rules/verificacion-formal-pocos-tokens.mdc` | Regla Cursor `alwaysApply` (stack, comandos, ahorro de tokens) |
| `docs/plantilla_prompt_ia.md` | Plantilla copiar/pegar para prompts cortos |

## Flujo local antes de la IA

1. Especificar con **SymPy** + **Stmt**; correr **pytest** si tocaste verificación.
2. Bucles: ``ProgramaConBucle`` / ``plantilla_bucle_contador`` o llamada directa a ``verificar_inicializacion_y_bucle``.
3. Si una obligación no cierra: ``volcar_fallas_smtlib_en=Path("…")`` y, si hace falta, ``intentar_z3_tras_volcar=True`` (requiere ``z3`` en PATH o ``pip install -e ".[smt]"``).
4. **Solo entonces** un mensaje corto a la IA con test rojo, ruta de ``.smt2`` o traza — no pedir código genérico sin intentar lo anterior.

## Comandos

```bash
pip install -e ".[dev]"
pip install -e ".[smt]"   # opcional: Z3 en Python para z3_runner
pytest tests/ -v
weak-precondition swap | fibonacci | caballeros | verify RUTA_SPEC.py|json
```

### Cálculo ecuacional vs wp

- **wp / bucles / SMT:** módulo ``weak_precondition`` (este es el flujo de ``verify`` y plantillas).
- **Ecuacional (Gries):** ``equational_calc``; mismas reglas de “probar en local primero”, distinta API.

## Convenciones

- Especificaciones con **SymPy** (`Eq`, `And`, `Implies`, …) y **AST** `Stmt` cuando el usuario pida verificación formal.
- Bucles: usar `verificar_inicializacion_y_bucle(inicial, P, B, cuerpo, Q, t)` con guarda entera `guarda_i_menor_que_n(i, n)` si aplica.
- **No** reescribir la teoría de Dijkstra en cada respuesta; enlazar a `stmt.py` / `verificar_ciclo.py`.

## Si SymPy no prueba una obligación

- Parámetro `volcar_fallas_smtlib_en=Path("…")` en `verificar_ciclo` / `verificar_inicializacion_y_bucle` / `ProgramaConBucle.verificar_todo` genera `.smt2` (contraejemplo `A ∧ ¬B`) para **Z3** / **cvc5**.
- Con `intentar_z3_tras_volcar=True` (y volcado sin error de traducción) se llama a Z3 automáticamente vía `weak_precondition.z3_runner` (extra `[smt]` o binario `z3`).
- `fibonacci(·)` en el SMT exportado es **no interpretada**; hace falta teoría o acotación manual.
- Módulo: `weak_precondition.smt_export` (`implicacion_a_smtlib_qf_lia`, `volcar_implicacion_smtlib`).

## Coste y CI

- `verificar_inicializacion_y_bucle(..., verbose=False)` reduce ruido; las pruebas SymPy pueden ser lentas en fórmulas grandes.
- Volcado SMT + Z3 opcional: reservar para depuración o jobs nocturnos si el tiempo importa.

## Spec JSON para `verify`

- Archivo con `wp_verify: 1`, `kind: plantilla_bucle_contador`, `symbols`, `inicial` / `cuerpo` (asignaciones secuenciales), `p` y `q` como cadenas SymPy. Ver `weak_precondition/verify_spec_json.py` y `demos/verify_spec_contador.json`.
- API: `programa_desde_verify_json(dict)` / `cargar_programa_desde_json(Path)` (exportadas en el paquete raíz).

## Límite de alcance (no es síntesis)

Obtener **cuerpo de bucle + invariante** únicamente a partir de la postcondición `Q` es **síntesis** (espacio de programas, CEGIS, búsqueda acotada o ayuda externa). El verificador asume que ya tenés `Stmt`, `P`, `B`, etc.; no sustituye ese diseño.

## Checklist breve antes de cerrar un cambio

1. `pytest tests/ -v`
2. Si tocaste CLI o demos: probar `weak-precondition …` o `wp-demo-*`
3. Tipado y estilo alineados con el archivo vecino

## Tercer pilar del flujo “pocos tokens”

Además de la regla Cursor y `docs/plantilla_prompt_ia.md`, este `AGENTS.md` evita que el usuario tenga que **re-explicar el repo** en cada sesión con un asistente que solo lea la raíz.
