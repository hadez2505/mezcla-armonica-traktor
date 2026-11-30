# mezcla-live

Asistente local de mezcla armónica para Traktor Pro 4. Sabe qué tema está cargado en cada
deck sin listas ni carga manual, muestra qué tonalidades convienen para la próxima mezcla
—agrupadas en cuatro veredictos sobre la rueda Camelot— y funciona **entero en tu máquina**:
nada sale a internet.

![La página con la rueda, los cuatro veredictos y el deck en vivo](docs/pantalla.png)

---

## Índice

1. [Qué hace y por qué](#qué-hace-y-por-qué)
2. [Cómo funciona](#cómo-funciona)
3. [Requisitos](#requisitos)
4. [Instalación](#instalación)
5. [Uso](#uso)
6. [La lógica armónica](#la-lógica-armónica)
7. [Decisiones de diseño](#decisiones-de-diseño)
8. [Alcance: lo que hace y lo que no](#alcance-lo-que-hace-y-lo-que-no)
9. [Estado por especificación](#estado-por-especificación)
10. [Pruebas](#pruebas)
11. [Datos medidos](#datos-medidos)
12. [Seguridad](#seguridad)
13. [Estructura del repositorio](#estructura-del-repositorio)
14. [Portar a Windows](#portar-a-windows)
15. [Limitaciones conocidas y cómo seguir](#limitaciones-conocidas-y-cómo-seguir)
16. [Créditos y licencias](#créditos-y-licencias) — atribuciones completas en [CREDITS.md](CREDITS.md)

---

## Qué hace y por qué

Mezclar dos temas en tonalidades incompatibles produce un choque audible: las melodías
sostenidas y los bajos pelean. La rueda Camelot resuelve eso con una regla simple —los
vecinos convienen, los lejanos no—, pero en vivo nadie tiene tiempo de consultar una tabla.

Este proyecto cierra esa distancia: **mirás la pantalla y ya sabés qué pinchar**. La página
escucha a Traktor por una vía local, detecta el tema que cargaste y dibuja la rueda entera
coloreada por conveniencia, con el veredicto entre los dos decks.

El objetivo de fondo es estudiar y usar los fundamentos armónicos con material real: los
cuatro niveles de veredicto no son un semáforo arbitrario, son la cuenta de notas compartidas
y la distancia del bajo, explicadas en [`docs/investigacion.md`](docs/investigacion.md).

**Lo que este proyecto no es**: no analiza audio, no detecta tonalidades por su cuenta y no
recomienda temas de tu biblioteca. Usa la tonalidad que Traktor ya calculó, y trabaja sobre
tonalidades, no sobre archivos. El porqué está en [Alcance](#alcance-lo-que-hace-y-lo-que-no).

---

## Cómo funciona

```
┌─────────────────────┐
│  Traktor Pro 4      │   El Kontrol D2 declara sus propiedades en QML.
│  + Kontrol D2 (QML) │   El mod le agrega un cliente HTTP que publica cada cambio.
└──────────┬──────────┘
           │  POST http://127.0.0.1:8080/deckLoaded/A   (JSON, sin respuesta)
           ▼
┌─────────────────────┐
│  tools/receiver.py  │   Python 3, sólo biblioteca estándar.
│                     │   Responde 204 antes de trabajar, guarda en un buffer
│                     │   circular de 500 eventos y lo reemite por SSE.
└──────────┬──────────┘
           │  GET /events  (text/event-stream)
           ▼
┌─────────────────────┐
│ src/rueda-          │   Un HTML suelto, sin build ni dependencias.
│ interactiva.html    │   Dibuja la rueda, los cuatro veredictos y la guía flotante.
└─────────────────────┘
```

Tres piezas, ninguna con dependencias externas:

- **Emisor** — el mod QML [abuzucom/1a2n-track-id](https://github.com/abuzucom/1a2n-track-id),
  que se instala dentro de la app de Traktor (ver [Instalación](#instalación)). Publica
  `deckLoaded`, `updateDeck`, `updateMasterClock`, `updateChannel` y `updateMixer`.
- **Receptor** — `tools/receiver.py`, un `ThreadingHTTPServer` en `127.0.0.1`. Acepta los
  POST, responde 204 y reemite por SSE a las pestañas abiertas.
- **Cliente** — la página. Consume el stream, mantiene el estado de los dos decks y dibuja.

### Endpoints del receptor

| Método | Ruta | Para qué |
|---|---|---|
| POST | `/<evento>/<deck>` | Recibe un evento de Traktor. Responde 204 sin cuerpo. |
| GET | `/health` | `ok` en texto plano. Lo usa el lanzador. |
| GET | `/stats` | Totales, errores, p50/p99 en microsegundos, últimos eventos. |
| GET | `/recent` | Los últimos 500 eventos. La página lo usa para hidratarse al abrir. |
| GET | `/events` | Stream SSE para la página. |

Límites: cuerpo máximo 1 MB, 4 suscriptores SSE simultáneos (si se llena, **desaloja al más
viejo**), cola de 100 eventos por cliente, buffer circular de 500, latido cada 15 s.

### Campos que manda el mod

De `/deckLoaded/<deck>`: `title`, `keyText` (Camelot, p. ej. `10A`), `key` (Open Key, `3m`),
`resultingKey` (la tonalidad que suena; cambia al mover el tempo con Key Lock apagado),
`bpm`, `tempo`, `isKeyLockOn`, `comment`, `nextCueName`, `gridOffset`, `trackLength`,
`filePath`, `elapsedTime`.

### Por qué el receptor es tan defensivo

El mod emite ~5 eventos por segundo, de los cuales el 74 % son `updateMixer` (niveles de canal
y máster) que la página no usa. Con un servidor de un solo hilo y un SSE abierto, la primera
pestaña lenta bloquearía a Traktor. De ahí las reglas: un hilo por conexión, respuesta 204
**antes** de procesar, un hilo escritor aparte que no hace `fsync`, y descarte del cliente
atrasado en lugar de acumular.

---

## Requisitos

- **macOS** (probado en macOS 27.2.1). Windows: ver [Portar a Windows](#portar-a-windows).
- **Traktor Pro 4** con un **Kontrol D2** declarado en Controller Manager. El mod se instala
  sobre el QML del D2.
- **Python 3.9 o superior**. Sólo biblioteca estándar, sin `pip install`.
- **Chrome, Edge o Firefox 151+**. La guía flotante usa Document Picture-in-Picture, que
  Safari no tiene (ni Safari 27): ahí la página abre una ventana normal y avisa que no
  quedará encima. El resto de la página funciona en cualquier navegador.
- **Node 18+** para la suite de pruebas completa: `tests/page_engine.mjs` ejecuta el HTML
  real. Sin Node la suite **no falla**: avisa en pantalla que la página quedó sin verificar y
  sigue con las 31 verificaciones que no la necesitan. Con `MEZCLA_REQUIRE_NODE=1` esa omisión
  pasa a ser una falla — es lo que corresponde en CI.
- **librsvg** para generar y verificar las infografías (`brew install librsvg` en macOS,
  `apt install librsvg2-bin` en Linux). `tools/gen_infografia_v2.py` lo usa para pasar SVG a
  PNG, y `tests/run.sh` lo invoca al comprobar el generador: sin él esa parte de la suite
  falla, así que no es opcional si querés la suite entera en verde.

---

## Instalación

### 1. Respaldo antes de tocar nada

Nada de este proyecto modifica tu colección, pero sí reemplaza archivos **dentro de la app de
Traktor**. Antes de eso:

- Cerrá Traktor. Al salir compacta `collection.nml` (en este caso pasó de 10.950.375 a
  9.718.297 bytes); respaldar con la app abierta guarda estado inconsistente.
- Copiá la carpeta `qml/CSI` completa (105 archivos), `Traktor Settings.tsi` y
  `collection.nml`, y guardá un `manifest` de hashes.

Los scripts esperan este layout exacto —carpeta `qml-CSI/D2` y manifiesto al lado— porque
los dos verifican el respaldo antes de usarlo:

```bash
CSI="/Applications/Native Instruments/Traktor Pro 4/Traktor Pro 4.app/Contents/Resources/qml/CSI"
BK="$HOME/Backups/mezcla-live/T3-$(date +%Y%m%d-%H%M)"
mkdir -p "$BK"
cp -R "$CSI" "$BK/qml-CSI"                                     # los 105 archivos
find "$CSI" -type f -print0 | xargs -0 shasum -a 256 > "$BK/manifest-CSI.sha256"
shasum -a 256 "$CSI/../Traktor Settings.tsi" > "$BK/manifest-config.sha256" 2>/dev/null || true
cp "$HOME/Documents/Native Instruments/Traktor 4/collection.nml" "$BK/" 2>/dev/null || true
```

Si guardás el respaldo en otro lado, pasale la ruta a los scripts con `--backup <carpeta>`
(o definí `MEZCLA_BACKUP_ROOT`, que es la carpeta que contiene los `T3-*`). El respaldo de
referencia de este desarrollo quedó en `~/Backups/mezcla-live/T3-<fecha>/`, con
`manifest-CSI.sha256` para verificar los 105 archivos uno por uno:

```bash
bash tools/verificar-respaldo.sh "$BK/manifest-CSI.sha256" "$BK/qml-CSI"
```

### 2. Instalar el mod

```bash
bash tools/install-traktor-mod.sh --dry-run   # no toca nada: muestra qué haría
bash tools/install-traktor-mod.sh             # pide sudo
```

El script:

1. exige Traktor cerrado y un respaldo previo;
2. verifica el mod **vendorizado** en `vendor/1a2n-track-id/` contra su `MANIFEST.sha256`, byte
   por byte y **sin red**: instalar hoy o en seis meses da lo mismo, y no depende de que el
   repositorio de un tercero siga existiendo;
3. valida el QML con un validador propio —Traktor descarta en silencio lo que no compila;
   quedarse sin eventos y sin error visible es el peor final posible—;
4. copia con `sudo` y **verifica archivo por archivo con `cmp`**;
5. registra hashes y el estado de la firma en `odd/backups/`.

**No se usa el `install.sh` del repo del mod**, por dos motivos concretos: busca la app como
`Traktor Pro 4/Traktor.app` (en esta máquina es `Traktor Pro 4/Traktor Pro 4.app`) y su
respaldo queda **dentro** del bundle. El nuestro vive afuera y está verificado con hashes.

### 3. Declarar el controlador

En Traktor: **Preferences → Controller Manager → Add… → Traktor → Kontrol D2**.

### 4. Abrir

```bash
./mezcla-live.sh
```

Levanta el receptor si no está corriendo y abre la página en Chrome o Edge (los que el
lanzador busca primero; Firefox 151+ también sirve abriéndola a mano).

### Desinstalar

```bash
bash tools/uninstall-traktor-mod.sh --dry-run   # informa, no toca nada
bash tools/uninstall-traktor-mod.sh             # pide sudo
```

Antes de restaurar comprueba el respaldo contra `manifest-CSI.sha256` con
`tools/verificar-respaldo.sh`: si un solo archivo no coincide, **no restaura nada**. Sin ese
paso, el `cmp` del final probaría que la copia salió igual al respaldo, no que el respaldo sea
el original. Después restaura el D2 desde el respaldo externo verificado —no desde el
`D2.stock-backup` que dejó el instalador del repo dentro del bundle, que no tiene hashes—,
guardando antes una copia del mod actual. Verifica cada archivo con `cmp` y se niega a correr
con Traktor abierto. Con `--backup <carpeta>` usa un respaldo en otra ruta.

---

## Uso

```bash
./mezcla-live.sh              # receptor + página
./mezcla-live.sh --sin-abrir  # sólo el receptor (si ya tenés la página abierta)
PORT=8090 ./mezcla-live.sh    # otro puerto; la página lo recibe en ?port=8090
```

Para apagar sólo el receptor, matá el proceso de `tools/receiver.py`; el lanzador imprime el
comando exacto al terminar.

Sin Traktor, la página igual funciona: abrila con doble clic y hace todos los cálculos sobre
la tonalidad que elijas. El modo en vivo es un agregado, no un requisito.

### Qué muestra la página

- **La rueda** con las 24 tonalidades, coloreadas por veredicto. Un clic en cualquier casilla
  fija esa tonalidad como referencia y calcula todo desde ahí.
- **Cuatro tarjetas de veredicto** con los destinos de cada nivel, cuántas notas comparten y
  cuánto se mueve el bajo. Los conteos son datos, no adjetivos.
- **La tabla de la matemática**: cada paso de quinta quita una nota de las siete.
- **La calculadora de Key Lock**: qué porcentaje de tempo hace falta para un cambio dado, y
  cuántos cents implica.
- **La barra en vivo**: qué tema suena en cada deck, con tonalidad, BPM y tiempo. La
  referencia sigue al deck cuyo tema cambió; los chips A y B la fijan a mano.
- **El modo mini**: una ventana compacta con la tonalidad del deck en grande, el tiempo, tres
  destinos del nivel 1 (verde) y tres del nivel 2 (ámbar).

### Notación

La página puede mostrar Camelot (`8A`), Open Key (`1m`), nombres musicales (`La m`) o la
notación mínima. Traktor guarda Open Key por defecto; la conversión es
`Camelot = ((OpenKey − 1 + 7) mod 12) + 1`, con `A ↔ m` y `B ↔ d`.

---

## La lógica armónica

### Los cuatro niveles

Cada tonalidad comparte entre 2 y 7 de las 7 notas de la escala de referencia. Con eso y la
distancia del bajo se arma el veredicto:

| Nivel | Condición | Color | Qué significa |
|---|---|---|---|
| 1 · conviene siempre | 6 o 7 notas compartidas | `#7CD44A` | Aguanta 32 compases de solapamiento. |
| 2 · con intención | 5 notas, o 4 con el bajo quieto | `#F0B429` | Sirve como lift: 8 compases o menos. |
| 3 · sólo sin el bajo | 4 o 3 notas | `#F2762E` | Break de batería, corte en frase, graves filtrados. |
| 4 · no conviene | 2 notas | `#E0453E` | Sólo como sorpresa deliberada sobre percusión. |

Desde 8A (La menor) el reparto es 5 destinos en el nivel 1, 5 en el 2, 7 en el 3 y 6 en el 4.

### El orden de las sugerencias

Cuando hay que elegir tres, no se ordena por notas compartidas: se ordena por la regla
clásica, porque la relativa comparte las 7 notas pero no es lo primero que conviene tocar.

1. la misma tonalidad
2. ±1 quinta
3. la relativa (misma armadura, otro modo)
4. ±2 quintas
5. la paralela (misma tónica, otro modo)
6. la diagonal (±1 con cambio de modo)
7. el resto (tritono, semitono)

Esto no es teoría decorativa: la primera versión ordenaba por notas compartidas y **la
diagonal (6/7) le ganaba a la relativa (7/7)**, porque el desempate era el semitono del bajo.
Hay una prueba que fija el orden para que no vuelva a pasar.

### Tempo, tono y la etiqueta

Un semitono equivale a **5,95 % de tempo**. Pero la tonalidad que informa el software es una
de 24 etiquetas, así que redondea al semitono más cercano y los cambios aparecen en las
mitades: **+2,93 %**, **+9,05 %**, **+15,54 %**…

Medido en Traktor 4.5.1 con Key Lock apagado: a +2,42 % no cambia la etiqueta (`~ 6m`);
a +8,00 % pasa a `~ 1m` (8A, un semitono arriba); a −8,00 % a `~ 11m` (6A, uno abajo).
O sea: la etiqueta puede desviarse hasta medio semitono respecto del audio real. La tabla
completa y la cuenta están en `docs/investigacion.md` §7.

---

## Decisiones de diseño

Cada una tiene su porqué y, cuando hubo, la alternativa que se descartó.

**Python de biblioteca estándar para el receptor.** Cero dependencias: se levanta con un
comando y no hay `pip` que se rompa. Descartado Node, que además obligaba a un runtime extra
en la máquina que pincha.

**SSE en vez de WebSocket.** El flujo es unidireccional (receptor → página) y `EventSource`
viene en el navegador: unas 30 líneas contra una librería en cada extremo.

**`ThreadingHTTPServer`, respuesta 204 antes de procesar, hilo escritor sin `fsync`.**
La latencia la decide el diseño, no el lenguaje: el techo real son los `Timer` de 250 ms del
mod. El riesgo estaba en bloquear a Traktor, no en Python.

**Lista blanca de CORS.** La página se abre desde `file://` (origen `null`), así que se
permiten `null` y `localhost`/`127.0.0.1` en cualquier puerto, y se rechaza todo lo demás con
403. Un POST cross-origin inyectaría eventos falsos en tu pantalla.

**Desalojar al suscriptor SSE más viejo en vez de responder 503.** Con el cupo de 2 y dos
pestañas olvidadas, la tercera recibía 503, y **el navegador cierra el stream para siempre**
ante un 503 —no reintenta—. Una pestaña olvidada dejaba la página muerta sin explicación.

**Instalador y validador propios, no los del repo del mod.** El `install.sh` aborta por la
ruta de la app y deja el respaldo dentro del bundle. El validador del repo era un `.mjs` de
Node que además rechazaba el `D2.qml` de stock de 4.5.1 por una coma final. Se reescribieron:
el instalador con hashes y el validador en Python, estructural.

**Commit fijo del mod.** Instalar «lo último que haya» hace que dos máquinas tengan
comportamientos distintos sin que se note. `8a5ca2c` es reproducible.

**Sólo cuentan las cargas reales.** El mod re-emite `deckLoaded` cada ~7 segundos aunque no
pase nada (se midieron 250 repeticiones en 6 combinaciones distintas, alternando decks). Tomar
«el último evento» como «el deck en uso» hacía que la rueda saltara entre las dos tonalidades
sola. Ahora se compara título y ruta: si no cambió, se actualizan los datos pero no se mueve
la referencia.

**`resultingKey` manda sobre `keyText`.** Es la tonalidad que **suena**, y cambia al mover el
tempo con Key Lock apagado. Traktor la prefija con `~` cuando la deduce (`"~ 1m"`), y esa
tilde rompía los parsers: la página se caía al `keyText` y mostraba una tonalidad mientras
sonaba otra, sin ningún error visible.

**El tiempo se muestra crudo.** `elapsedTime` y `trackLength` tal como llegan, formateados a
`m:ss` y nada más: sin offsets ni corrección de grid. Si el tiempo está mal, se arregla en
Traktor y la página lo refleja.

**La página se hidrata al abrir.** El receptor guarda 500 eventos; la página los pide a
`/recent` al conectar. Sin eso había que esperar hasta 7 segundos a que Traktor repitiera el
aviso, con la pantalla vacía justo cuando la mirás.

**Document Picture-in-Picture para el mini.** Da una ventana flotante con HTML propio sin
instalar nada: no hay app nativa ni permisos. Tiene el límite que se explica abajo.

**El desinstalador restaura desde el respaldo externo.** El `D2.stock-backup` del bundle lo
creó el instalador del repo y no está verificado; el nuestro tiene 105 hashes comprobados
contra el original.

**El puerto viaja en la URL.** `?port=8090` en la página y `PORT=` en el lanzador. Sin eso,
arrancar en otro puerto dejaba la página conectando a la nada.

---

## Alcance: lo que hace y lo que no

### Hace

- Detecta el tema cargado en los decks **A y B** sin listas ni carga manual.
- Muestra tonalidad, BPM y tiempo real de cada deck.
- Calcula los 23 destinos de la rueda desde la referencia, agrupados en cuatro veredictos con
  colores y conteo de notas.
- Sigue en vivo al deck cuyo tema cambió; permite fijar la referencia a mano.
- Funciona entero en local: el receptor escucha en `127.0.0.1` y la página no hace ninguna
  petición externa (hay una prueba que lo verifica).
- Se instala y se desinstala de forma verificable, con respaldos con hashes.

### No hace

- **No recomienda temas de tu biblioteca.** Se evaluó y se descartó explícitamente: exigía
  exportar la colección a JSON y cruzarla en la página. Se trabaja sobre tonalidades.
- **No analiza audio ni detecta tonalidades propias.** Usa la de Traktor.
- **No entiende los decks C y D.** Si pinchás con cuatro decks, C y D son invisibles.
- **El mini no flota sobre Traktor en macOS.** Ver abajo.
- **No tiene autenticación ni acceso remoto.** Escucha sólo en loopback, a propósito.
- **No hay builds, ni instalador `.app`, ni firma de código.** Es un script y un HTML.

### El límite del mini, tal cual

La ventana flotante existe y funciona como ventana compacta, pero **macOS no la mantiene por
encima de Traktor**: ni maximizado ni en pantalla completa. Verificado por el usuario en
macOS 27.2.1. No es un defecto del código: es cómo el sistema trata las ventanas de otra app.

Salidas posibles, ninguna implementada: una segunda pantalla (un iPad con Sidecar), dejarla
detrás y traerla con Cmd+Tab, o un panel nativo siempre-arriba —que es una app de macOS
aparte y otro trabajo—.

---

## Estado por especificación

La especificación completa, con tareas, decisiones y bitácora, vive en
[`odd/tasks/harmonic-live.md`](odd/tasks/harmonic-live.md). Resumen:

| Spec | Qué pide | Estado |
|---|---|---|
| S1 | Motor de la rueda: 23 destinos, notas compartidas, semitonos del bajo | ✅ |
| S2 | Veredicto en cuatro niveles | ✅ |
| S3 | Infografía por tonalidad | ✅ |
| S4 | Página interactiva | ✅ |
| S5 | Investigación con fuentes | ✅ |
| S6 | Detección en vivo del deck | ✅ |
| S7 | Sin listas ni carga manual | ✅ |
| S8 | Ordenar las sugerencias por cercanía de BPM | ⛔ descartada |
| S9 | Todo local | ✅ |
| S10 | Instalación reversible del mod | ✅ |
| S11 | Modo mini flotante | ✅ con el límite de macOS |

**S8 se descartó** porque los destinos son tonalidades y una tonalidad no tiene BPM:
ordenarlas por tempo no significa nada. La versión que sí tenía sentido —listar temas
concretos de la biblioteca— se evaluó y el usuario decidió no hacerla.

| Tarea | Qué hizo | Commit |
|---|---|---|
| T0 | Pruebas iniciales de la base construida | `d11c7db` |
| T1 | Scaffold del repo y migración | `d11c7db` |
| T2 | Receptor HTTP local con SSE | `ad95949` |
| T3 | Mod QML instalado y eventos reales verificados | `0f383c1` |
| T4 | Puente receptor → página (SSE + CORS) | `4c63926` |
| T5 | Página conectada a la fuente en vivo | `4c63926`, `e77dbd4`, `dffc60c` |
| T6 | Orden por BPM | ⛔ descartada con S8 |
| T7 | Lanzador y desinstalador | `49b8a3a` |
| T8 | Modo mini flotante | `ba8e95d`, `858b77c` |

---

## Pruebas

```bash
bash tests/run.sh                                       # todo
python3 tests/baseline.py                               # 68 verificaciones de la base y la página
MEZCLA_REQUIRE_NODE=1 bash tests/run.sh                 # sin Node falla en vez de omitir (CI)
python3 -m unittest discover -s tests -p 'test_*.py'    # 48 pruebas de unidad
```

Qué cubren, y por qué así:

- **La página real, no una copia.** `tests/page_engine.mjs` extrae los bloques puros del HTML
  publicado y los ejecuta en Node; `tests/baseline.py` compara el resultado contra una
  implementación independiente de la teoría. Si alguien edita la fórmula en el HTML, la
  prueba lo ve.
- **Regresión de constantes**: los 23 destinos desde 8A con sus notas compartidas, el reparto
  por niveles, las conversiones de notación, los cuatro veredictos.
- **El receptor de verdad**: se levanta en un puerto libre, se le pegan POST —cuerpo grande,
  JSON inválido, origen externo, SSE, no bloqueo— y se verifica la respuesta.
- **El orden de las sugerencias**, que es lo que se rompe en silencio.
- **El puerto configurable**: `?port=8090` y el valor por defecto.
- **Localidad**: la página no contiene ninguna URL que no sea `localhost`/`127.0.0.1`.
- **El generador de imágenes**: cada corrida tiene que producir un archivo nuevo, para que no
  pase validando una salida vieja.
- **Que la suite diga qué no probó.** Las 37 verificaciones de la página necesitan Node: sin él
  se omiten y el resultado lo dice en la última línea en vez de cantar verde a secas.
  `tests/test_baseline_node.py` fija las dos conductas —omitir con aviso, fallar con
  `MEZCLA_REQUIRE_NODE=1`— para que la omisión no vuelva a esconderse detrás de un `NameError`.
- **El verificador de respaldo**: un respaldo íntegro pasa, uno con un archivo alterado o
  faltante falla nombrando el archivo. Es lo que impide restaurar corrupción como si fuera el
  original.
- **Que el repo no vuelva a filtrar datos personales.** El repo es público y un correo y las
  rutas `/Users/<usuario>` se filtraron una vez: `tests/test_privacidad.py` falla si un archivo
  versionado trae un correo que no sea de GitHub, una ruta de usuario real, o si el correo
  personal aparece en los metadatos de algún commit.
- **Que el mod vendorizado sea el auditado.** `tests/test_vendor_manifest.py` recalcula el
  sha256 de los 9 archivos de `vendor/` y falla si alguno cambió o si apareció uno sin declarar.
  Es lo que impide que una edición local en `vendor/` llegue a Traktor: el instalador verifica
  lo mismo con `shasum -c` antes de copiar.

---

## Datos medidos

Del ensayo real con la biblioteca, en esta máquina:

| Dato | Valor |
|---|---|
| Eventos del mod | 731 en la muestra inicial; 10.737 acumulados, 0 errores |
| Ritmo | ~5,3 eventos/s (74 % `updateMixer`, 13 % `updateDeck`, 9 % `updateChannel`) |
| Latencia del receptor | p50 76 µs · p99 462 µs · peor caso 5,7 ms |
| Repetición de `deckLoaded` | cada ~7 s, aunque no se cargue nada |
| `collection.nml` | 4.737 temas · 9,7 MB |
| Precisión de detección (contexto) | Traktor Pro 4.1: 69,1 % exacta / 76,6 % ponderada |

Que el 74 % del tráfico sea `updateMixer` —que la página no usa— es la mejora de rendimiento
más obvia que queda pendiente: descartarlo en el receptor bajaría el tráfico a una cuarta
parte sin perder nada visible.

---

## Seguridad

El mod se instala **dentro de la app de Traktor**, así que se auditó antes de usarlo. El
informe completo está en [`docs/auditoria-mod-traktor.md`](docs/auditoria-mod-traktor.md).

- **Superficie mínima**: sin URLs externas, sin `exec`, sin lectura de archivos, sin `eval`.
  La única dirección de red es `http://localhost:8080`.
- **El validador del repo ejecutaba QML**; se reemplazó por uno estructural propio en Python
  que no evalúa nada.
- **La ruta de tus archivos viaja en el payload** (`filePath`). No sale de la máquina, pero
  queda en `events.jsonl` si activás el registro.
- **La firma de la app deja de verificar** después de instalar el mod: se modifica un recurso
  dentro del bundle. El binario no se toca y Traktor abre igual, pero macOS puede avisar.
- **El paso con `sudo`** es el único privilegio que se pide, y el destino es `root:wheel`.
- **CORS con lista blanca**: sin ella, cualquier página abierta en tu navegador podría
  inyectar eventos falsos.
- **Este repo no versiona contenido de Native Instruments ni secretos.** `.cache/`
  (el checkout del mod), `events.jsonl` y `.atl/` están ignorados.

Nada de esto sale a internet: el receptor se ata a `127.0.0.1` y la página no hace peticiones
externas.

---

## Estructura del repositorio

```
mezcla-live.sh              lanzador: receptor + página (T7)
src/
  rueda-interactiva.html    página autocontenida: rueda, veredictos, en vivo, mini
tools/
  receiver.py               receptor HTTP + SSE (Python stdlib)
  install-traktor-mod.sh    instalación verificable del mod QML
  uninstall-traktor-mod.sh  restauración verificable desde el respaldo externo
  verificar-respaldo.sh     comprueba un respaldo contra su manifiesto sha256
  check_qml.py              validador estructural de QML (sin ejecutar nada)
  gen_infografia_v2.py      póster por tonalidad: python3 tools/gen_infografia_v2.py 4A
  gen_infografia_v1.py      primera versión del póster (se conserva por historia)
docs/
  investigacion.md          teoría y fuentes: círculo de quintas, MIK, detección, Key Lock
  auditoria-mod-traktor.md  auditoría de seguridad del mod de terceros
  pantalla.png              captura de la página en vivo
  *.png *.svg               infografías generadas
tests/
  run.sh                    corre todo
  baseline.py               68 verificaciones sobre la base y la página real
  page_engine.mjs           extrae y ejecuta los bloques puros del HTML
  test_receiver.py          15 pruebas del receptor
  test_check_qml.py         14 pruebas del validador
  test_baseline_node.py     2 pruebas del contrato sin Node
  test_verificar_respaldo.py 5 pruebas del verificador de respaldo
  test_privacidad.py        8 pruebas de la guardia de privacidad
  test_vendor_manifest.py    4 pruebas del mod vendorizado
vendor/
  1a2n-track-id/            el mod QML del Kontrol D2, byte a byte del commit 8a5ca2c
    MANIFEST.sha256         sha256 de los 9 archivos; el instalador lo verifica antes de copiar
  README.md                 procedencia, licencias y cómo actualizar
odd/
  tasks/harmonic-live.md    especificación, tareas y bitácora (S1–S11, T0–T8, L1–L19)
  backups/                  evidencia de la instalación del mod
```

---

## Portar a Windows

El motor es portable; el paquete no. Concretamente, hay **tres** puntos que dependen del
sistema, y están aislados a propósito:

1. **Abrir el navegador.** En `mezcla-live.sh`, la función `abrir_pagina()` usa `open -a` en
   macOS y `xdg-open` en Linux. En Windows hace falta un `.bat` o un `.ps1` que haga
   `start chrome "file:///…?port=8080"`.
2. **La ruta del QML de Traktor.** En Windows el `qml/CSI` no está dentro de
   `/Applications/…`: suele colgar de `ProgramData` o de los Documentos del usuario. Los dos
   scripts buscan la ruta en una lista de candidatas; agregar la de Windows es una línea.
3. **Los comandos de respaldo y permisos.** `sudo cp -R` y `cmp` no existen tal cual; hay que
   usar `robocopy` o `Copy-Item` con `Get-FileHash`, y la elevación es por UAC.

Lo demás —el receptor, la página, la teoría, las pruebas— no cambia.

**No está escrito ni probado**: no hay dónde probarlo desde este desarrollo, y un script que
toca el bundle de una app sin haberse ejecutado es exactamente lo que no hay que publicar.

---

## Limitaciones conocidas y cómo seguir

Ordenadas por relación entre valor y esfuerzo. Cualquiera de estas es un buen primer aporte.

1. **Descartar `updateMixer` en el receptor.** Es el 74 % del tráfico y la página no lo usa.
   Bajaría la carga a una cuarta parte. Hay que cuidar que `/stats` siga teniendo sentido.
2. **Aviso por cents.** `resultingKey` viene redondeada al semitono, así que puede estar hasta
   50 cents corrida. El dato exacto está en `tempo` (`1200·log2(tempo)` = cents), y permitiría
   marcar la tonalidad como «cercana» al pasar un umbral. Ver `docs/investigacion.md` §7.
3. **Decks C y D.** Hoy se ignoran. La barra y el mini tendrían que aceptar cuatro.
4. **Portar a Windows** (los tres puntos de arriba).
5. **Panel nativo siempre-arriba** para el mini, si el límite de macOS molesta lo suficiente:
   es una app Swift aparte que lee el mismo `/events`.
6. **Integración con la biblioteca** (la S8 descartada): exportar `collection.nml` a un JSON
   liviano con título, artista, tonalidad y BPM, y cruzarlo en la página para sugerir temas
   concretos ordenados por veredicto y ajuste de tempo. Se decidió no hacerlo por ahora; el
   diseño quedó escrito en la spec.
7. **Pruebas del DOM del mini**: hoy se verifica en el navegador a mano; los bloques puros sí
   tienen pruebas automáticas.
8. **CI**: las pruebas no necesitan Traktor ni el mod, así que corren en un runner estándar.
   Un workflow de GitHub Actions con `bash tests/run.sh` alcanza.

### Cómo retomar el proyecto

El estado real no está en este README: está en `odd/tasks/harmonic-live.md`, que mantiene la
especificación con sus `S#`, la tabla de tareas con commits y una bitácora (`L1`…`L15`) donde
cada corrección del usuario quedó textual, con su motivo. Si vas a tocar algo, leé ese archivo
primero: dice qué se probó, qué se descartó y por qué.

Para verificar el estado en un minuto:

```bash
bash tests/run.sh                      # 116 verificaciones (79 si no hay Node)
curl -s localhost:8080/health          # receptor arriba
curl -s localhost:8080/stats | head -c 400
```

---

## Créditos y licencias

Todo lo que se usó de otros está en **[CREDITS.md](CREDITS.md)**, con la fuente, lo que se tomó
y sus términos. Resumen:

- El mod QML es [abuzucom/1a2n-track-id](https://github.com/abuzucom/1a2n-track-id), **MIT**.
  No se redistribuye: `tools/install-traktor-mod.sh` lo descarga en un commit fijo y lo valida
  antes de copiarlo.
- La **rueda Camelot** la creó **Mark Davis** y es una marca registrada de **Mixed In Key**;
  **Open Key** es la notación alternativa que adoptó Traktor. Usamos la notación, no su
  software ni sus tablas, y este proyecto **no está afiliado** a Mixed In Key.
- **Traktor**, **Kontrol** y **Native Instruments** son marcas de Native Instruments GmbH. No
  hay afiliación ni respaldo.
- La teoría se apoya en el manual de Traktor, la guía de Mixed In Key, la tesis de Faraldo
  (UPF), MIREX y la literatura sobre banda crítica; las URLs están en `docs/investigacion.md` §10.
- El código propio está bajo **MIT**: ver [`LICENSE`](LICENSE). Podés usarlo, modificarlo y
  redistribuirlo manteniendo el aviso de copyright.
