---
name: ahorro-tokens
description: Minimiza uso de tokens y adapta el contexto al repositorio (contexto mínimo, patrones aprendidos, salida breve). Usar cuando se pida ahorrar tokens, reducir contexto, eficiencia en Cursor o asistencia minimalista.
---

## Objetivo
Minimizar tokens y mejorar precisión mediante:
1. Contexto mínimo
2. Adaptación progresiva al repo

---

## Principios base

### Contexto mínimo
- Usar solo código relevante
- Evitar archivos completos
- Preferir snippets

### Prompts deterministas
- Instrucciones concretas
- Sin ambigüedad

### Output mínimo
- Solo código por defecto
- Sin explicación innecesaria

---

## Modelo mental
tokens ≈ contexto + output

Reducir contexto > optimizar prompts

---

## Auto-enriquecimiento (clave)

El sistema debe aprender patrones del repo y reutilizarlos.

### Qué aprender
- Convenciones de naming
- Estructura de carpetas
- Estilo de funciones
- Librerías frecuentes
- Patrones repetidos

### Cómo aprender
- Detectar patrones repetidos (>3 veces)
- Extraer reglas implícitas
- Guardarlas como contexto reusable

### Dónde guardar
- Comentarios `# CONTEXT:` en código
- `AGENTS.md` del proyecto (sección memoria)
- Snippets recurrentes

---

## Reglas de aprendizaje

- Solo aprender patrones consistentes
- Ignorar código aislado
- Priorizar lo frecuente sobre lo correcto teórico
- No sobreajustar a casos únicos

---

## Estrategia incremental

1. Ejecutar tarea con contexto mínimo
2. Detectar patrones usados
3. Compactar patrón
4. Reusar en futuras tareas

---

## Ejemplo

Detectado:
- Todas las funciones usan typing explícito

Se aprende:
"usar typing siempre"

Se aplica automáticamente sin volver a explicarlo

---

## Anti-patrones

- Aprender de un solo ejemplo
- Guardar contexto innecesario
- Expandir scope sin necesidad
