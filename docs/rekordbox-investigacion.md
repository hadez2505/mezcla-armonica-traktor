# Rekordbox — investigación de integración (2026-11-30)

Estado: **investigado, no implementado**. Se cierra por falta de hardware. Este documento
existe para retomarlo sin repetir la investigación.

## La pregunta

¿Se puede aplicar la misma lógica que `mezcla-live` usa con Traktor —leer el estado del deck
**cargado** y sugerir tonalidades en vivo— a Rekordbox?

## La respuesta

**Con hardware: sí. Sin hardware: no existe el dato.**

Rekordbox no expone ninguna API de estado en vivo, igual que Traktor. Pero el camino que sí
funciona en Traktor —un mod QML que corre dentro de la app— **no tiene equivalente**:

| | Traktor | Rekordbox |
|---|---|---|
| UI | QML en archivos sueltos (`Contents/Resources/qml/CSI/`) | Electron dentro de `app.asar`, con `ElectronAsarIntegrity` |
| Extensión | cualquiera: es texto plano | ninguna. Parchear exige romper la verificación de integridad |
| Mapping | QML modificable, con lógica | MIDI plano: 1 entrada = 1 acción |
| Estado en vivo | no hay API (por eso el mod) | no hay API |

## El hecho técnico que decide todo

El tema cargado **no** está en la metadata de broadcast ni en la base de datos. Está en los
paquetes de estado de **Pro DJ Link**, y esos paquetes son **unicast a los dispositivos que se
anunciaron**:

> *"The loaded track, the play state and the tempo master are published only in status packets,
> which a player unicasts to peers that have announced themselves."*
> — `usr-ein/prolink` (Rust, MIT)

O sea: no alcanza con escuchar el tráfico. Hay que **anunciarse como un dispositivo más** en la
red, o capturar los paquetes por debajo del socket.

Y si no hay ningún dispositivo en la red —ni CDJ, ni XDJ, ni all-in-one— **no hay paquetes**.
No es una limitación de librería: es que nadie emite el dato.

## Qué trae el paquete de estado (por deck)

De `EvanPurkhiser/prolink-go` (`status.go`) y `fidow/prolink-monitor`:

- `TrackID` y de qué dispositivo/slot viene (`TrackSlot`: `cd`, `sd`, `usb`, **`rekordbox`**)
- **Estado**: `empty`, `loading`, `playing`, `looping`, `paused`, **`cued`**, `cuing`,
  `searching`, `spun_down`, `ended` — distingue el deck en cue
- `TrackBPM`, `EffectivePitch` (el fader aplicado) y `SliderPitch` por separado
- **Tonalidad musical** en los campos extendidos
- `IsOnAir`, `IsSync`, `IsMaster`, `BeatInMeasure`, `BeatsUntilCue`, `Beat`

Es prácticamente el mismo conjunto que entrega el mod de Traktor. Con `key` + `EffectivePitch`
se puede calcular la tonalidad que suena igual que la página ya hace con `resultingKey`.

## Las dos formas de leerlo, con su bloqueo

**A · Anunciarse como dispositivo virtual** (`--mode vcdj`)
Te sumás a la red con un número de dispositivo libre y los reproductores te mandan el estado.
**Bloqueo:** Rekordbox reclama los puertos UDP 50000-50002 en exclusiva; `prolink-monitor`
documenta que el modo virtual **necesita Rekordbox cerrado**. Si Rekordbox es el reproductor,
esto no sirve tal cual.

**B · Sniffer pasivo** (`--mode sniffer`)
Captura por debajo del socket (Npcap en Windows, BPF en macOS), sin abrir puertos. Convive con
Rekordbox.
**Bloqueo:** requiere permisos de captura y **requiere que haya tráfico de link**; sin
dispositivos en la red, el link está mudo.

## Puertos de Pro DJ Link

| Puerto | Contenido |
|---|---|
| 50000 UDP | keep-alive: quién está en la red (broadcast) |
| 50001 UDP | beats: llega en el beat, con tempo y posición en el compás |
| 50002 UDP | estado detallado de cada player (**unicast**) |
| 50004 UDP | paquete de mixer, tipo `0x20`, 44 bytes a ~140 Hz |

## Librerías evaluadas

- **`fidow/prolink-monitor`** — el más completo para este caso: track cargado, posición, BPM
  efectivo, tonalidad, estado y flags, con modos `vcdj` y `sniffer`.
- **`chrisle/alphatheta-connect`** (TS, MIT) — consume estados y metadata; soporta OneLibrary
  de Rekordbox 7.x con SQLCipher. Es la base de la app comercial *Now Playing*.
- **`usr-ein/prolink`** (Rust, MIT) — `--announce` documentado; consume y sirve.
- **`EvanPurkhiser/prolink-go`** — el struct de estado, útil como referencia de campos.
- **`vynulldev/vynull`** (Go, Linux) — emula una fuente rekordbox; demuestra el lado servidor.
- **`gabek/supbox`** (Go, MIT, **archivado**) — metadata de reproducción para Rekordbox **v6**.
  Precedente de que el camino de broadcast existió y murió con esa versión.
- **`rogeraabbccdd/Rekordbox-NowPlaying`** — OCR de pantalla. Sólo 1920×1080 en el monitor 1,
  a pantalla completa. Plan B frágil.

## Por qué se cierra

1. Sin hardware no hay red de link, y sin red de link no hay estado del deck cargado.
2. Sin el deck cargado, la página mostraría sugerencias de un tema que ya no es el que está
   puesto — **sin error visible**. Es peor que no tener la herramienta.
3. Los caminos que no requieren hardware (metadata de broadcast, OCR) no entregan tonalidad por
   deck, que es justamente lo que la página necesita.
4. Rekordbox sin hardware es herramienta de preparación, no de performance. Para pinchar en vivo
   ya está Traktor con el mod QML resolviéndolo de punta a punta.

## Cómo se retomaría, si aparece hardware

El diseño no necesita tocar nada de lo hecho: el receptor es un HTTP ciego y la página acepta
eventos con una forma fija. **Lo único nuevo es un segundo emisor** que lea del link y postee los
mismos eventos (`deckLoaded/<deck>`, `updateDeck/<deck>`) al mismo receptor.

Orden sugerido el día que haya un CDJ, un XDJ o un mixer con link:

1. Con Rekordbox abierto y el dispositivo en red, comprobar que el link existe:
   `lsof -nP -iUDP:50000-50004` y `sudo tcpdump -i any -c 5 port 50002`.
2. Arrancar con el **sniffer** (no compite con Rekordbox por los puertos).
3. Verificar que el paquete trae `TrackID`, `PlayState` y la tonalidad antes de escribir código.
4. Mapear esos campos a la forma de evento que ya usa la página.
5. Si el sniffer no alcanza, evaluar el dispositivo virtual en una máquina sin Rekordbox corriendo.

## Lo que NO se verificó

No hay Rekordbox instalado en esta máquina (ni `~/Library/Pioneer`, ni dispositivos Pioneer en el
sistema), así que **no se probó ningún endpoint ni puerto**. Todo el documento sale de
documentación y repositorios de terceros. La vigencia del camino de broadcast en Rekordbox 7 no
está confirmada: `supbox` está archivado contra la v6.
