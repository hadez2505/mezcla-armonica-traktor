# mezcla-live — sugerencias armónicas en vivo desde Traktor

Objetivo: que la rueda Camelot sugiera qué pinchar a continuación usando la tonalidad del deck **cargado** en Traktor Pro 4, sin listas de set ni carga manual.
Rama: `main` (scaffold) · entrega `ask-on-risk` · runner: `bash tests/run.sh` (base construida + receptor; sale con 0 o 1, y sin Node omite la página salvo que `MEZCLA_REQUIRE_NODE=1`, que lo vuelve falla).

---

## Specs

### Ya construido (base del proyecto, no se rediseña)

**S1 · Motor de la rueda — ✅ hecho**
Desde una tonalidad de referencia calcula, para las 24 casillas: notas compartidas (0–7 sobre las siete notas de la escala), distancia de la tónica en semitonos (−6..+6) y veredicto.
Implementado en `src/rueda-interactiva.html` (funciones `tonic`, `scale`, `tier`) y en `tools/gen_infografia_v2.py`.
Criterio de no regresión: 8A→8B = 7/7, 8A→9A = 6/7, 8A→10A = 5/7, 8A→11B = 4/7, 8A→3A = 2/7.

**S2 · Veredicto en cuatro niveles — ✅ hecho**
Regla exacta ya implementada:
- **Conviene siempre**: ≥6 notas compartidas.
- **Conviene con intención**: 5 notas, o 4 con el bajo quieto (distancia 0).
- **Sólo sin el bajo**: 3 o 4 notas con el bajo lejos.
- **No conviene**: 2 notas.
Textos de tarjeta vigentes: "6 de 7 notas o más · el bajo se mueve una quinta o una cuarta", "5 de 7 notas, o 4/7 con el bajo quieto", "3 o 4 de 7, con el bajo yéndose lejos", "2 de 7: choque de todo el material".

**S3 · Infografía por tonalidad — ✅ hecho**
`python3 tools/gen_infografia_v2.py 4A` genera `mezclas-desde-4a.png` y `.svg` (3000×2125) con la referencia como argumento y los 23 destinos recalculados.

**S4 · Página interactiva — ✅ hecho**
`src/rueda-interactiva.html`: clic en cualquier casilla, cuatro tarjetas con los destinos, tabla de los 12 pasos, calculadora de Key Lock, selector Camelot / Open Key / Musical, atajos ←→↑↓.
Comportamiento verificado: 128 → 135 BPM devuelve +5,47 % = +92 cents = +0,92 semitonos; 4B muestra 4A como 7/7.

**S5 · Investigación con fuentes — ✅ hecho**
`docs/investigacion.md`: círculo de quintas, vocabulario Mixed In Key, energía, banda crítica, precisión de detección (Mixed In Key 77,2 % / Traktor 69,1 % sobre GiantSteps+).

### Por construir

**S6 · Detección en vivo del deck — ✅ hecho (T3 emisor, T2 receptor, T5 página)**
El sistema recibe del deck cargado de Traktor Pro 4, como dato: título, artista, tonalidad y BPM. Sin OCR y sin huella de audio.
Fuente: mod QML (`traktor-api-client`, adaptación TP4), que publica por POST a `http://localhost:8080`:
`/deckLoaded/<deck>`, `/updateDeck/<deck>`, `/updateMasterClock`, `/updateChannel`.
Campos relevantes verificados en el código del mod: `content.title`, `content.artist`, `content.musical_key`, `content.legacy_key`, `tempo.base_bpm`, `track.content.file_path`.
Aceptación: cargar un tema en el deck A y ver llegar el POST con tonalidad y BPM correctos.

**S7 · Sin listas ni carga manual — ✅ hecho**
Ningún paso manual por tema: la app sabe qué está cargado porque Traktor se lo informa.
Aceptación: 30 minutos cambiando de tema sin tocar nada más que Traktor.

**S8 · Sugerencia priorizada — ⛔ descartada el 2026-11-29 por decisión del usuario**
Texto original: "Para la tonalidad del deck cargado, muestra los destinos agrupados por veredicto y, dentro de cada grupo, ordena por cercanía de BPM al master clock".
Por qué se cae: los destinos son tonalidades, no temas, y una tonalidad no tiene BPM. Ordenarlas por tempo no significa nada. La versión que sí tenía sentido exigía exportar la biblioteca a un JSON y cruzarla en la página; el usuario decidió no hacerlo.
Consecuencia: la vista sigue ordenada por veredicto armónico solamente, y el modo mini de S11 muestra tonalidades, no temas concretos.

**S9 · Todo local — ✅ hecho**
Nada sale a internet. Todo en 127.0.0.1.
Aceptación: con la red desconectada la app funciona igual.

**S10 · Instalación reversible del mod — ✅ hecho (instalador y desinstalador verificados)**
Backup de la carpeta D2 antes de tocar, script de desinstalación, y verificación de que Traktor compiló el mapping (Traktor descarta en silencio un mapping que no compila).
Aceptación: desinstalar deja Traktor exactamente como estaba.

**S11 · Modo mini flotante (guía sobre Traktor) — ✅ hecho, con un límite: no flota sobre Traktor en macOS**
Una ventana chica, siempre visible y sin estorbar, con lo mínimo para decidir la próxima mezcla.
- Botón «mini» en la página. Abre una ventana flotante con **Document Picture-in-Picture** (Chrome/Edge 116+). Verificado en esta máquina: desde `file://` el contexto es seguro y `'documentPictureInPicture' in window` es `true` (Chrome 156).
- Tamaño inicial ~280×200, redimensionable; el contenido se adapta al ancho, sin scroll.
- Contenido mínimo: tonalidad del deck seguido en grande, tiempo, **dos filas de tres destinos** —nivel 1 «conviene siempre» en verde y nivel 2 «con intención» en ámbar, con los colores de la rueda— y la relación con el otro deck. **Sin temas concretos**: la biblioteca no se carga en la página.
- **Volver a la versión grande**: el botón «mini» alterna (un clic abre, otro cierra) y la ventana chica tiene una × que la cierra y devuelve el foco a la página. Las dos salidas, porque cerrar una ventana flotante con el mouse no siempre es evidente.
- Si el navegador se niega a abrir la ventana (sin gesto del usuario), el botón lo dice en vez de quedarse en silencio.
- Se actualiza con los mismos eventos del receptor: **no abre una segunda conexión**.
- Si el navegador no soporta Document PiP, abre una ventana chica normal y avisa que no quedará encima.
- Todo local, sin dependencias.
Aceptación: con Traktor en ventana maximizada, el mini queda visible por encima y se actualiza al cargar un tema.

**Verificado y NO cumple el objetivo (2026-11-29, por el usuario en macOS 27.2.1):** la ventana flotante **no queda encima de Traktor en el Mac**, ni con Traktor maximizado ni en pantalla completa. La ventana de Document Picture-in-Picture existe y funciona como ventana compacta, pero el sistema no la mantiene por encima de otra app. O sea: el mini **no cumple** hoy el «ponelo sobre Traktor y que no estorbe».

Lo que queda disponible, sin decidir todavía:
- segunda pantalla (por ejemplo un iPad con Sidecar) y el mini ahí;
- dejarlo detrás y traerlo con Cmd+Tab cuando haga falta;
- un panel nativo siempre-arriba, que es una app de macOS aparte y otro trabajo.

**Supuestos (marcados como supuestos, a verificar en T3)**
- La adaptación a TP4 expone los mismos paths de propiedades que la versión de TP3.
- La tonalidad de la biblioteca de merengue vive en la base de Traktor, no solo en tags externos.

---

## Tasks

| ID | Tarea | Specs | Ruta | Estado | Commit |
|----|-------|-------|------|--------|--------|
| T0 | Pruebas iniciales de la base construida: motor, veredicto, notaciones, página y generador | S1–S5 | inline | **hecho** | `d11c7db` |
| T1 | Scaffold del repo y migración de lo construido | S1–S5 | inline | **hecho** | `d11c7db` |
| T2 | Receptor HTTP local que registra los POST de Traktor y los publica por SSE | S6 | inline | **hecho** | `ad95949` |
| T3 | Instalar el mod QML en TP4 y verificar eventos reales de la biblioteca | S6, S10 | inline | **hecho** | `0f383c1` + instalación del 2026-11-29 18:02 |
| T4 | Puente receptor → página (SSE con CORS local) | S6, S9 | inline | **hecho** | ver T5 |
| T5 | Conectar la página existente a la fuente en vivo | S6, S7, S8 | inline | **hecho** | `4c63926` + `e77dbd4` + `dffc60c` |
| T6 | Orden por BPM contra master clock | S8 | inline | **descartada** (S8 sin efecto) | — |
| T7 | Empaquetado para bolo y desinstalador | S9, S10 | inline | **hecha** | — |
| T8 | Modo mini flotante sobre Traktor | S11 | inline | **hecha** (ventana compacta sí; encima de Traktor no, verificado por el usuario) | `ba8e95d`, `858b77c` |

**T7 hecha (2026-11-29)** — Dos comandos, en la raíz y en `tools/`:

- `./mezcla-live.sh` — levanta el receptor si no está corriendo (idempotente: si `/health` responde, no arranca otro), avisa si el puerto está ocupado por otra cosa, y abre la página en Chrome o Edge (los únicos con Document PiP). `--sin-abrir` deja el receptor listo sin tocar ventanas. Verificado en los dos caminos: con el receptor ya arriba y en frío (puerto 8099, apagado después).
- `tools/uninstall-traktor-mod.sh` — restaura el D2 original **desde el backup externo verificado**, no desde el `D2.stock-backup` del bundle (ese lo creó el instalador del repo y no tiene hashes). Respeta el guardia de Traktor cerrado y verifica cada archivo con `cmp` contra el original. Probado: con Traktor abierto se niega; con el guardia simulado, el `--dry-run` informa **1 archivo distinto y 8 sobrantes**, que son exactamente los 9 que instaló T3.

**Portabilidad**: el receptor (Python stdlib) y la página son independientes del sistema. Lo específico de cada SO es cómo se abre la ventana del navegador; está aislado en `abrir_pagina()`, con rama para macOS, Linux y un mensaje con la dirección para el resto. Para Windows haría falta un `.bat` equivalente (Traktor también corre ahí) y otra ruta de instalación del QML; no está escrito.

**L19 (2026-11-30)** — El mod QML se vendoriza (rama `vendor/mod-qml`).

→ (1) **Por qué.** El instalador clonaba el repo de terceros en `.cache/` y copiaba lo que hubiera ahí. Verificado con un experimento: una edición local en el checkout **sobrevive al `git checkout` del mismo commit** y se instala, y el único filtro era el validador estructural, que acepta cualquier archivo con sintaxis balanceada. (2) **Ahora** los 9 archivos viven en `vendor/1a2n-track-id/`, extraídos con `git archive` del commit `8a5ca2c` (verificado idéntico con `diff -r`), con un `MANIFEST.sha256` que el instalador comprueba con `shasum -c` **antes** de validar y copiar. Instalar ya no usa red ni depende de que el repo de un tercero siga existiendo. (3) **Licencias**: el mod es **MIT** (Erik Minekus, 2024) y el repo upstream **BSD-3-Clause** (ABUZUCOM LLC, 2026); los dos textos viajan dentro de `vendor/`. `CREDITS.md` decía sólo "MIT" y afirmaba que el mod no se versionaba: corregido en los dos puntos. (4) **No se editó ni una línea**: si hace falta cambiar comportamiento, va en el receptor o en un fork declarado con su propio README.

**L18 (2026-11-30)** — Los tres hallazgos restantes de la auditoría (PR #2: `5b79fa8`, `5915904`).

→ (1) **Respaldo verificado.** El desinstalador restauraba y después comparaba con `cmp` contra el mismo respaldo: un respaldo corrupto se restauraba "verificado". El manifiesto de 105 hashes existía pero ningún script lo leía (el único `shasum` del repo servía para *escribir* hashes). Nuevo `tools/verificar-respaldo.sh`: compara manifiesto contra carpeta, normaliza el sufijo `/qml/CSI/` de las rutas absolutas del bundle y acepta `./x`, nombra cada archivo que falta o difiere y no escribe nada. Corre **antes** de tocar el bundle; si un solo archivo no coincide, no restaura. Probado contra el respaldo real: 105 de 105, 0 distintos.
(2) **`--backup`.** La ruta estaba clavada en `~/Backups/mezcla-live/T3-*`: es el layout de este desarrollo, no una instrucción del README, así que a cualquiera que clone el repo el paso 2 le abortaba sin forma de deducir qué hacer. Ahora `--backup <carpeta>` y `MEZCLA_BACKUP_ROOT` en los dos scripts, el error dice qué ruta buscó y el README trae los comandos que arman el respaldo. Al probarlo apareció otro defecto: `BK=$(ls -d glob | tail -1)` con `set -euo pipefail` **mataba el script en silencio** cuando no había ningún respaldo — justo el caso de un tercero.
(3) **Cierre de conexión.** El drenado del receptor se corta en `MAX_BODY * 10`, así que un cuerpo declarado más grande dejaba bytes sin leer y, con keep-alive, el request siguiente de ese socket se parseaba a mitad del cuerpo anterior. El diagnóstico inicial ("siempre descuadra") era más amplio que el defecto real; medido, sólo ocurre por encima de los 10 MB. Un 403 o un 413 ahora cierran la conexión.
**Sin ejecutar**: el instalador y el desinstalador no se corrieron de verdad —modifican el bundle de Traktor—; se verificaron con `--dry-run`, `bash -n` y el verificador contra los 105 archivos reales.

**L17 (2026-11-30)** — El contrato de la suite sin Node (PR #1: `48e718c`).

→ `tests/baseline.py` definía `payload` dentro del `try` que corre Node y lo usaba después, fuera: sin Node la corrida imprimía `OMITIDO ... corre sin fallar` y moría tres líneas más abajo con `NameError`. En esta máquina no hay Node del sistema (L10), así que el camino roto era el propio, no el de un tercero. El README afirmaba además que la suite *fallaba* sin Node: era cierto sólo por accidente, vía traceback. Ahora: sin Node avisa qué quedó sin verificar y lo repite en la última línea; `MEZCLA_REQUIRE_NODE=1` convierte la omisión en falla (lo que corresponde en CI); `MEZCLA_NODE` permite apuntar a otro binario. El bloque del puerto y el S11 del mini quedaron bajo `if payload is None`: no se evalúa lo que no se pudo verificar. `tests/test_baseline_node.py` fija las dos conductas. Contadores corregidos: 68 verificaciones de baseline y 36 de unidad (antes decía 67 y 28).

**L16 (2026-11-30)** — Auditoría técnica pedida por el usuario, literal:
> Auditoría técnica: código, tests, estructura y arquitectura

→ Cuatro hallazgos, tres en los scripts que tocan el bundle de Traktor; el detalle está en L17 y L18. Lo que salió bien y conviene no perder: `baseline.py` ejecuta el HTML **publicado** (no una copia), las decisiones de diseño del receptor están implementadas y no sólo escritas (desalojo del suscriptor más viejo en vez de 503, drenado antes del 413, lista blanca de CORS, títulos por `textContent`), y el manifiesto del respaldo tiene los 105 archivos con sus hashes. Corrección del usuario en el medio, literal:
> Espera, quiero trabajar por ramas, estás tomando el proyecto.

→ Desde ahí todo el trabajo fue en ramas —`fix/suite-sin-node`, `fix/hallazgos-auditoria`, `docs/bitacora-l16-l18`— con PR y sin commits directos a `main`.

**L15 (2026-11-29)** — Corrección del usuario, literal:
> primero, no hay forma de volver a la version grande y segundo quiero que se vea no solo hasta lo seguro sino el segundo nivel, conlos colores correspondientes. dime que entendiste antes de hacerlo

→ Dos defectos aceptados: (1) el mini no tenía salida; ahora el botón alterna y hay × en la ventana; (2) el mini mostraba sólo tres del nivel 1. Se acordó **tres y tres**: tres del nivel 1 en verde y tres del nivel 2 en ámbar, con los colores de la rueda. Dato que apareció al revisarlo: cada nivel tiene cinco destinos, no tres (desde 8A, nivel 1 = 7A, 7B, 8B, 9A, 9B; nivel 2 = 6A, 6B, 10A, 10B, 11B), así que mostrar todo eran diez recuadros; el usuario eligió el recorte a tres por nivel.

**T8 hecha (2026-11-29)** — El botón «mini» abre una ventana flotante real con Document Picture-in-Picture (verificado en Chrome 156: `documentPictureInPicture.window` existe y `MINI.flotante === true`). Contenido probado con una carga real del deck B (Give Me Everything, 5A, 129 bpm): el mini mostró `deck B`, `5A`, `129 bpm · 0:00 / 4:26` y los destinos `4A, 6A, 5B`, que es exactamente Fa menor, Sol menor y Mib mayor desde Do menor. Se actualiza con los mismos eventos: no abre una segunda conexión.

Al elegir los tres destinos apareció un error propio que valía la pena: ordenaba por notas compartidas, y así la diagonal (9B, 6/7) le ganaba a la relativa (8B, 7/7) porque el desempate era el semitono del bajo. Se reemplazó por el orden clásico —misma key, ±1 quinta, relativa, ±2, paralela, diagonal, resto— en `reglaDeMezcla()`, que ahora es una función pura con pruebas: desde 8A sugiere 7A, 9A, 8B; desde 5A, 4A, 6A, 5B.

**Queda sin verificar** lo anotado en S11: si la ventana flota sobre Traktor en pantalla completa de macOS (Space propio). No se puede probar sin una app en pantalla completa; el usuario tiene que confirmarlo.

**L14 (2026-11-29)** — Decisión del usuario, literal:
> no lo hagamos

→ Se descarta T6 (orden por BPM) y queda sin efecto S8. Se conserva el texto original de S8 y la razón del descarte: ordenar tonalidades por tempo no tiene sentido, y la alternativa (exportar la biblioteca a JSON y cruzarla en la página) no se hace. **No se exporta `collection.nml`.** Lo que sigue vigente: T7 (empaquetado y desinstalador) y T8 (modo mini), con el mini mostrando tonalidades en vez de temas.

**L13 (2026-11-29)** — Pedido nuevo del usuario, literal:
> agrega algo mas a las especificaciones, necesito un modo, como decirlo, peque;o, que me permita ponerlo sobre el traktor de manera que si no tengo espacio, normalmente el traktos se pone a full pantalla, lo pueda poner sobre el traktor pero que no estorbe, y que me sirva de guia

→ Se agrega **S11 · Modo mini flotante** y la tarea **T8**. Decisión técnica: Document Picture-in-Picture, que da una ventana flotante real con HTML propio sin instalar nada. Queda como supuesto a verificar si esa ventana flota sobre una app de macOS en pantalla completa (Space propio); si no, la salida es ventana maximizada o mini en otra pantalla.

**L12 (2026-11-29)** — Decisión del usuario: no implementar por ahora el aviso por cents; queda **documentado** en `docs/investigacion.md` §7 (tempo, tono y cuantización de la etiqueta), con la tabla de fronteras, los tres puntos medidos en su Traktor y la consecuencia práctica (la etiqueta se desvía hasta medio semitono). Se registra como mejora pendiente: calcular el desvío en cents desde `tempo` y marcar la tonalidad como "cercana" pasando un umbral.

**Ensayo de Key Lock (2026-11-29)** — con Key Lock apagado en el deck A, la tonalidad **sí** cambia y el mod lo informa:

```
tempo 1.000  → resultingKey "6m"     (= 1A, la del archivo)
tempo 1.075  → resultingKey "~ 1m"   (= 8A, +1 semitono)
tempo 0.920  → resultingKey "~ 11m"  (= 6A, −1 semitono)
```

Dos hallazgos de formato que rompían la página:

1. **Traktor prefija con `~`** la tonalidad deducida al mover el tempo (`"~ 1m"`). Nuestros parsers exigían el texto limpio, así que devolvían nulo y la página seguía mostrando la tonalidad del archivo en vez de la que suena. Ahora `cleanKeyText()` quita el prefijo, marca `aprox` y el chip muestra `~8A`.
2. **`resultingKey` manda sobre `keyText`**, ahora en un solo lugar (`camelotFromEvent`) y no en dos sitios distintos. Los tests fijaron esa prioridad: `{resultingKey:'~ 1m', keyText:'1A'}` → 8A aproximada.

También se confirmó el control: el deck B, con Key Lock activo, mantuvo `10m` sin cambios durante todo el ensayo.

**Corrección de T5 (2026-11-29)** — el usuario reportó que la rueda saltaba entre las dos tonalidades. Causa: el mod **re-emite `deckLoaded` cada ~7 s** aunque nadie cargue nada (250 eventos, 6 combinaciones distintas, alternando deck A y deck B). El código tomaba "último evento llegado" como "deck que el usuario está trabajando". Arreglado en tres piezas:
1. **`isNewLoad()`**: sólo cuenta como carga si cambió el título o la ruta respecto de lo último visto en ese deck, y si el aviso trae tema. Los repetidos actualizan datos del deck pero no mueven la rueda. La primera aparición de un deck tampoco se roba la referencia si ya hay una.
2. **Modos explícitos**: `auto` (sigue al deck cuyo tema cambió), `A` o `B` (fijado por clic en el chip) y `manual`. `syncRefFromMode()` alinea la referencia con el modo en un solo lugar, antes de dibujar.
3. **Tiempo crudo**: se muestra `elapsedTime` / `trackLength` tal como llegan, sólo formateados a m:ss. Sin offsets ni corrección de grid: el ajuste lo hace el usuario en Traktor.

Otros dos defectos encontrados al probar: (a) fijar un deck cambiaba el modo pero no movía la rueda, porque la referencia sólo se recalculaba al llegar un evento; (b) con dos pestañas olvidadas el receptor devolvía 503 en al abrir una tercera, y el navegador **cierra el stream para siempre** ante un 503 — ahora desaloja al cliente más viejo y el cupo es 4.

**Evidencia de T5** — la página abre `http://127.0.0.1:8080/events` con `EventSource` y sigue el deck cargado. Verificado en navegador real con eventos POSTeados al receptor:

```
barra         en vivo · siguiendo deck B
deck A        Sugar Mama… · 10A · 168 bpm
deck B        Give Me Everything · 5A · 129 bpm
referencia    5A   (la tomó del evento, sin tocar nada)
relación      contra 5A · deck A 10A → no conviene · 2/7 · -1 st
clic en rueda en vivo · manual, referencia 4A   (el clic manda)
```

Decisiones tomadas en el camino:

- **CORS con origen controlado.** La página se abre desde `file://` (Origin `null`), así que sin cabecera CORS no podía leer el stream. Se aceptan `null` y `localhost`/`127.0.0.1` con cualquier puerto; cualquier otro origen recibe 403 y sus POST no se registran. Cierra el residual de la auditoría.
- **Se usa `keyText` (Camelot) y no `key` (Open Key)**, con respaldo en `key`, y último recurso el comentario del archivo. Con el payload real los tres coinciden.
- **`resultingKey` manda sobre la tonalidad del archivo**, porque es la que suena cuando el tempo movió el tono.
- **BPM plegado a la ventana 70–180.** Primer intento con umbral fijo en 160 partía un 168 real en 84; se corrigió a plegado por rango. Antídoto: 198 → 99, 168 → 168, 85 → 85.
- `tempoGap` compara tolerando doble y mitad, para no descartar candidatos por un tema analizado al doble.

**Evidencia de T3** — 731 eventos reales del mod, cero errores, 5,34 eventos/s (updateMixer 74 %, updateDeck 13 %, updateChannel 9 %, updateMasterClock 2,5 %, deckLoaded 1 %). Latencia p50 76 µs · p99 462 µs · un outlier de 5,7 ms en un payload de 263 bytes (scheduling, no tamaño).

Payload real de `/deckLoaded`, campos que importan:

```
"title": "Sugar Mama…", "keyText": "10A", "key": "3m", "resultingKey": "3m",
"bpm": 168.0, "tempo": 1.0, "isKeyLockOn": true, "comment": "10A - 5 - Energy 5 | [Puntuador]…",
"nextCueName": "Energy 4", "gridOffset": 0.0278, "trackLength": 186.1, "filePath": "/Users/dj/…"
```

Tres temas en dos decks confirmaron la notación: 4A→9m, 10A→3m, 5A→10m. Las tres coinciden con la regla Camelot − 7 (mód 12), así que **la matemática del motor queda validada contra el aparato real**. Con Key Lock activo `resultingKey` == `key`, como corresponde.

Hallazgos para T5: el BPM llega como float y con dobles (ANTIDOTO 198,00 = 2 × 99) → hay que normalizar medio/doble antes de comparar tempo; `updateMixer` es el 74 % del tráfico y no se usa (primera palanca si hay que bajar carga); `filePath` llega completo, como anticipó la auditoría.

**Evidencia de T2** — receptor real corriendo en 8099, no solo tests:

```
POST /deckLoaded/A            -> 204 en 1,20 ms (el tiempo incluye arrancar curl)
5 POST seguidos               -> p50 11 µs · p99 16 µs · máx 16 µs (medido en el servidor)
GET /events (SSE)             -> ": receptor listo" + data: {"path":"/updateDeck/B","body":{"resultingKey":"5B"}}
events.jsonl                  -> un objeto por línea: t, path, deck, us, bytes, body
pruebas                       -> 9/9 ok, incluida "un SSE abierto no bloquea 20 POST" (peor caso < 150 ms)
```

Diseño aplicado, y por qué: `ThreadingHTTPServer` (un hilo por conexión, porque el stream SSE en un servidor de un solo hilo bloquearía los POST — head-of-line); respuesta 204 antes de procesar; escritura a disco en un hilo aparte sin `fsync`; máximo 2 suscriptores SSE y descarte del que se atrasa.

Orden deliberado: T0 antes de cualquier cosa nueva, para saber que la base no está rota antes de apoyarse en ella. Después T2 antes que cualquier interfaz, porque no se construye sobre un evento que no se vio: primero se mira qué manda Traktor desde la biblioteca real.

**Evidencia de T0** — `python3 tests/baseline.py`, salida real:

```
S1 · motor de la rueda desde 8A          ok  23 destinos, 8B=7/7, 9A/7A/9B/7B=6/7, 10A/6A=5/7, 11B=4/7, 3A/2A=2/7
S2 · reglas del veredicto                ok  reparto {1:5, 2:5, 3:7, 4:6}
S1b · notaciones                         ok  8A=1m, 8B=1d, 1A=6m, 4B=9d
Key Lock                                 ok  128->135 = 92 cents · un semitono = 5,95 %
S4 · página contra referencia            ok  23 destinos idénticos, 0 diferencias
S3 · generador por tonalidad             ok  8A y 4A generan PNG y SVG
S5 · investigación y localidad           ok  docs/investigacion.md · la página no hace peticiones de red
RESULTADO: todo pasa (exit 0)
```

`tests/page_engine.mjs` extrae el bloque de teoría del HTML publicado y lo ejecuta en Node: no compara contra una copia, compara contra la página que se abre con doble clic.

---

## Log

**L1 (2026-11-29)** — Pedido original, literal:
> trabajo con pro 4, quiero que empecemos el proyecto con la opcion a, pero utilicemos gentleman para iniciarlo, se que tiene un modo de inicio de proyectos, dime como lo inicio con gentleman

**L2 (2026-11-29)** — Corrección del usuario, literal:
> me gusta la ubicacion y el nombre de la carpeta pero no veo que en las especificaciones este lo que ya construimos

→ Se agrega la sección "Ya construido" como **S1–S5** numerados, con archivos, criterios de no regresión y comportamiento verificado. Las specs nuevas pasan a S6–S10.

**L4 (2026-11-29)** — Corrección del usuario, literal:
> espera, no veo la parte de hacer las pruebas iniciales y no veo que haya quedado lo que ya construimos en algun lado, o lo moviste a la carpeta del proyecto, lo puedes mover ahi

→ Dos cambios: (a) se agrega **T0 · Pruebas iniciales** con su evidencia real, y el runner pasa a ser `tests/baseline.py`; (b) los artefactos se **mueven** definitivamente a `~/Projects/mezcla-live` (antes eran copia y quedaba el original en `dj-hibrido/mezcla-armonica`), dejando un puntero en la carpeta de estudio.

**L11 (2026-11-29)** — T3 cerrado. Instalación verificada por fuera del script: los 9 archivos copiados son byte a byte iguales al origen, `D2.stock-backup` coincide con nuestro backup externo, y la firma de la app quedó como se predijo ("a sealed resource is missing or invalid") sin impedir que Traktor abra. Primeros eventos reales: 3 temas, 2 decks, tonalidades en Camelot y Open Key coherentes entre sí. Queda pendiente para T5 un ensayo con Key Lock apagado para confirmar que `resultingKey` cambia con el tempo.

**L10 (2026-11-29)** — La primera corrida real del instalador abortó: `node no está en PATH`. El único Node de la máquina es el que trae Hermes, no uno del sistema. En vez de pedirle instalar Node, se reemplazó el validador: `tools/check_qml.py` implementa el mismo chequeo estructural en Python estándar (delimitadores, strings, comentarios, con desambiguación regex/división), con 14 pruebas propias. Verifica el mismo mod con el mismo veredicto (`checked 7 files, no structural faults`) y elimina la ejecución de código de terceros del proceso de instalación.

**L9 (2026-11-29)** — Auditoría de seguridad del mod antes de instalarlo (`docs/auditoria-mod-traktor.md`). Superficie mínima: sin URLs remotas, sin acceso a archivos ni procesos, sin eval; único endpoint `http://localhost:8080` con XHR asíncrono; sin hooks de ciclo de vida; validador auditado (sólo lee). Hallazgos con mitigación: payload con `file_path` (se aborta si algo ocupa el 8080, bind a 127.0.0.1), firma del bundle invalidada (backup + hashes + desinstalación verificable), `rm -rf` de la desinstalación (ruta validada por patrón). Residual para T4: un POST simple cross-origin puede inyectar eventos falsos → validar `Origin` o token.

**L8 (2026-11-29)** — T3 en curso. Backup completo hecho ANTES de tocar nada, con Traktor cerrado por pedido del usuario. Hallazgo que justifica el orden: al cerrar Traktor, `collection.nml` pasó de 10.950.375 a 9.718.297 bytes (Traktor lo reescribe y compacta al salir), así que una copia con la app abierta habría guardado un estado inconsistente. Biblioteca: 4.737 temas en la colección.
Verificación de compatibilidad estructural: el `D2.qml` del mod tiene las mismas 187 líneas de código que el `D2.qml` stock de este 4.5.1, más `import "./Api"` y `ApiModule {}`. No reemplaza nada de la versión instalada.
El instalador del repo no sirve tal cual: detecta `.../Traktor Pro 4/Traktor.app` y acá la app es `Traktor Pro 4.app`. Se escribió `tools/install-traktor-mod.sh`, que detecta la ruta real, baja el mod en el commit `8a5ca2c`, valida con el validador del repo (`checked 7 files, no structural faults`) y verifica la copia con `cmp`. Dry run pasado. La copia necesita sudo (destino root:wheel).

**L7 (2026-11-29)** — T2 implementado y verificado. Stack elegido por el usuario tras la comparación: Python stdlib (sin dependencias) y SSE en vez de WebSocket, porque el flujo es de una sola dirección y así la página sigue siendo un archivo sin dependencias. Latencia medida p99 = 16 µs, muy por debajo del umbral de 5 ms fijado como criterio. Commit `ad95949`.

**L6 (2026-11-29)** — Identidad de git y primeros commits. El usuario dio nombre y correo. Se configuró **solo en este repo** (`git config user.name/user.email`), no globalmente, para no tocar el resto de la máquina. Antes de publicar se cambió el correo a un `@users.noreply.github.com` y se reescribió el historial, porque el correo de cada commit se publica con el repo.
- `d11c7db` — scaffold: 19 archivos, 2.796 líneas (página, generadores, investigación, imágenes, specs, pruebas).
- `950e805` — corrección encontrada al commitear: el generador escribía las imágenes junto al script, así que las corridas de prueba dejaban `.svg` sueltos en `tools/` y `baseline.py` validaba una copia vieja de `docs/` (falso positivo). Ahora escribe en `docs/` y la prueba exige archivo recién generado y `tools/` limpio.

**L5 (2026-11-29)** — Verificación de T0 ejecutada: `python3 tests/baseline.py` → 28 comprobaciones, todas ok, exit 0. Se crearon `tests/baseline.py` y `tests/page_engine.mjs`, que corre la teoría del HTML real en Node y la compara contra una implementación independiente en Python.

**L3 (2026-11-29)** — Decisiones de arranque:
- Ubicación `~/Projects/mezcla-live`, git desde el primer commit.
- Los artefactos de estudio quedan en `~/Projects/dj-hibrido/mezcla-armonica`; acá se copian como base.
- `gentle-ai codegraph init` falló: el binario `codegraph` no está en PATH. Se retoma cuando esté instalado; no bloquea.
