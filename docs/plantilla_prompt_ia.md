# Plantilla de prompt (pocos tokens)

Copia y rellena **un solo bloque**; la regla de Cursor ya aporta el contexto del repo.

**Antes de escribir aquí:** en local, `pytest`, y si hay bucle, `ProgramaConBucle` / `verificar_inicializacion_y_bucle` o `weak-precondition verify spec.py` / `spec.json` (`wp_verify` v1). Si falla una obligación, adjunta el `.smt2` o el error concreto.

---

**Tarea:** implementar

```python
def NOMBRE(ARG: TIPO) -> TIPO:
    ...
```

**Especificación (elige una):**

- Postcondición simbólica: `Q ≡` … (SymPy / texto matemático corto)
- O: equivalente al programa GCL / `Stmt`: …

**Criterio de éxito:**

```python
# pegar test(s) o aserciones mínimas
```

**Restricciones:** código mínimo; no explicar teoría de `wp` ni repetir la descripción del proyecto.

---

### Variante “solo verificar”

Ya tengo `Stmt` / invariante / `Q`. Comprueba con `verificar_inicializacion_y_bucle` o `verificar_ciclo` y dime si falla alguna obligación; no generes tutorial.
