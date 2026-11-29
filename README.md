# mezcla-live

Sugerencias de mezcla armónica en vivo desde Traktor Pro 4: lee la tonalidad del deck
cargado y propone qué pinchar a continuación, agrupado por veredicto (rueda Camelot).

## Estado

- **Base construida**: motor de la rueda, veredicto en cuatro niveles, página interactiva
  e infografía por tonalidad. Ver `odd/tasks/harmonic-live.md`, specs S1–S5.
- **En curso**: detección en vivo del deck vía mod QML de Traktor (S6–S10).

## Estructura

```
src/    rueda-interactiva.html   página autocontenida, sin dependencias
tools/  gen_infografia_v2.py     póster por tonalidad: python3 tools/gen_infografia_v2.py 4A
docs/   investigacion.md         fuentes y teoría (círculo de quintas, MIK, detección)
        *.png *.svg              infografías generadas
odd/    tasks/harmonic-live.md   especificación y bitácora del feature
```

## Pruebas

    python3 tests/baseline.py

28 verificaciones de no regresión sobre la base construida: motor de la rueda,
reglas del veredicto, notaciones, el generador y —lo importante— la página real,
cuyo bloque de teoría se ejecuta en Node (`tests/page_engine.mjs`) y se compara
contra una implementación independiente. Sale con código 0 si todo pasa.

## Uso

Abrir `src/rueda-interactiva.html` con doble clic. Funciona sin servidor y sin internet.
El generador necesita `rsvg-convert` (brew install librsvg).

## La regla

Desde una tonalidad de referencia, cada paso de quinta quita una nota de las siete.
El veredicto combina dos datos: notas compartidas y distancia del bajo.
Los choques se oyen en el bajo y en las melodías sostenidas, no en la percusión.
