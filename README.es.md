# Agent Memory Boundary

[English](README.md) | [Español](README.es.md)

Una capa pequeña de políticas que clasifica recuerdos candidatos y decide si pueden persistirse, conservarse solo durante la sesión, requieren confirmación o no deben almacenarse.

## Qué hace

- Separa hechos de sesión, hechos temporales, preferencias del usuario y contenido sensible.
- Admite vencimiento y eliminación por sujeto.
- Produce decisiones explícitas antes de escribir memoria.

## Inicio rápido

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
agent-memory-boundary "Remember that I prefer written reports" --explicit-persist
```

## Ejemplo

```text
Clasificación: preference
Decisión: PERSIST
Vencimiento: ninguno
```

## Diseño

El proyecto expone un núcleo determinista en Python y una interfaz de línea de comandos pequeña. No requiere servicios externos y puede ampliarse mediante adaptadores sin modificar su lógica de decisión.

## Límites

- La detección por patrones es conservadora y no constituye un clasificador completo de datos personales.
- Los almacenes persistentes deben agregar cifrado y control de acceso.

## Pruebas

```bash
python -m unittest discover -s tests -v
```

## Autor

Carlos Perasso

## Licencia

MIT
