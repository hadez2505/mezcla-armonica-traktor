# Auditoría del mod QML que se instala en Traktor (T3)

Fecha: 2026-11-29. Alcance: lo que efectivamente se copia dentro de Traktor y lo que el
instalador ejecuta. Commit auditado: `8a5ca2c2c792b222aee44c9d72fef8280a61fb39`
(2026-11-26, "docs: license project under BSD-3-Clause") de `abuzucom/1a2n-track-id`.

Método: lectura del código antes de instalarlo, en el commit fijado, no en la rama móvil.

## Qué se instala

9 archivos, 52 KB, en `Contents/Resources/qml/CSI/D2`:

```
D2.qml                    el mapping del Kontrol D2 con dos líneas agregadas
Api/ApiClient.js          la única pieza que hace la petición HTTP
Api/ApiDeck.qml           estado de los 4 decks
Api/ApiChannel.qml        estado de los 4 canales
Api/ApiMasterClock.qml    master clock
Api/ApiMixer.qml          mixer
Api/ApiModule.qml         agrupa los anteriores
LICENSE, Api/LICENSE      MIT, Erik Minekus
```

## Chequeos y resultado

| Chequeo | Resultado |
|---|---|
| URLs remotas o dominios externos | **ninguno** |
| WebSocket / fetch / eval / createQmlObject | **ninguno** |
| Acceso a archivos (FileIO, read/write) | **ninguno** |
| Ejecución de procesos (Process, exec, system) | **ninguno** |
| Imports fuera de CSI 1.0, QtQuick 2.0, relativos | **ninguno** |
| Endpoint de red | uno solo: `http://localhost:8080` (hardcodeado en ApiClient.js) |
| XHR | asíncrono (`open(..., true)`) |
| Hook de ciclo de vida en package.json | **ninguno** (sólo start/build/test) |
| Lo que ejecuta el instalador | **nada de terceros**: se reemplazó el validador en Node del repo por `tools/check_qml.py` (Python estándar, 14 pruebas propias). El validador original se leyó y se auditó antes de descartarlo: sólo leía archivos. |
| Licencia | mod MIT (Erik Minekus); repo BSD-3-Clause desde el commit auditado |

## Hallazgos

**Bajo — superficie mínima.** El mod no lee archivos ni ejecuta nada: lee propiedades del
motor QML de Traktor y las manda por POST a un puerto local. El `D2.qml` instalado es el
stock de esta versión (187 líneas de código idénticas) más `import "./Api"` y `ApiModule {}`.

**Resuelto — se eliminó la ejecución de código de terceros.** El validador del repo corría
con `node` sobre esta máquina; además Node no estaba en PATH, así que el instalador abortaba.
Se reescribió el chequeo estructural en `tools/check_qml.py` (Python estándar, mismas reglas,
14 pruebas) y el instalador ya no ejecuta JS de terceros. El validador original se auditó
igual: sólo leía archivos.

**Medio — el payload incluye la ruta completa del archivo.** `/deckLoaded` manda
`file_path`, o sea el árbol de carpetas donde vive la música. Cualquier proceso local que
escuche o lea el puerto 8080 conoce esa ruta. Mitigación aplicada: el instalador aborta si ya
hay algo escuchando en 8080, y el receptor se ata a 127.0.0.1.

**Medio — la firma de la app deja de verificar.** Se modifica un recurso dentro de un bundle
firmado con Developer ID y hardened runtime. El binario no se toca, así que Traktor sigue
abriendo, pero `codesign --verify` va a fallar. Mitigación: backup íntegro fuera del bundle,
manifiesto de hashes, estado de la firma antes y después registrados, y desinstalación
verificable.

**Medio — el paso con sudo.** El destino es root:wheel. El comando peligroso de toda la
operación no es la copia sino el `rm -rf` de la desinstalación. Mitigación: el instalador
calcula la ruta y la valida contra el patrón `*/qml/CSI/D2` antes de sugerir nada.

**Resuelto en T5 — CORS con lista blanca.** La página necesita leer el stream desde `file://`,
así que el receptor ya manda `Access-Control-Allow-Origin`, pero sólo cuando el origen es
`null` (archivo local) o `localhost`/`127.0.0.1` con cualquier puerto. Cualquier otro origen
recibe **403** y su POST **no se registra**, con lo que también queda cerrada la inyección de
eventos falsos. Hay cuatro pruebas dedicadas (origen local aceptado, externos rechazados,
POST externo no registrado, POST sin Origin —Traktor— aceptado).

**Info — nuestro repo no versiona contenido de NI ni secretos.** `.cache/`, `events.jsonl`,
`collection.nml` y `Traktor Settings.tsi` quedan fuera de git; el historial no contiene
claves ni tokens.

## Veredicto

Se instala. La superficie de riesgo está acotada a tres cosas concretas y todas tienen
mitigación aplicada: el puerto local, la firma del bundle y el paso con sudo.
