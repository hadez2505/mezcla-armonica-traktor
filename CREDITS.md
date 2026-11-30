# Créditos y atribuciones

Este proyecto no existiría sin el trabajo de otros. Acá está **todo** lo que se usó, de dónde
sale, qué se tomó exactamente y bajo qué términos, para que la atribución no dependa de la
memoria de nadie.

Regla general del repositorio: **no se copia código ni texto de terceros dentro del proyecto**.
Lo que se tomó son ideas, fórmulas y datos, que están reescritos y citados. Las fuentes
originales conservan todos sus derechos.

---

## 1. Código de terceros que se instala en tu máquina

### 1a2n-track-id — el mod QML del Kontrol D2

- **Autor**: [abuzucom](https://github.com/abuzucom)
- **Repositorio**: https://github.com/abuzucom/1a2n-track-id
- **Licencia**: **MIT** el mod (`traktor-mod/D2`, Copyright (c) 2024 Erik Minekus); el
  repositorio upstream es **BSD-3-Clause** (Copyright (c) 2026 ABUZUCOM LLC). Los dos textos
  de licencia viajan dentro de `vendor/`.
- **Versión usada**: commit `8a5ca2c2c792b222aee44c9d72fef8280a61fb39` (26 de noviembre de 2026)
- **Qué hace por nosotros**: agrega al QML del Kontrol D2 un cliente HTTP que publica cada
  cambio de estado de Traktor (deck cargado, tempo, tonalidad, niveles) a un servidor local.
  Es el **emisor** de todo el sistema: sin él, la página no tendría de dónde leer.
- **Qué se toma**: el mod completo, sin modificarlo, **vendorizado** en
  `vendor/1a2n-track-id/` junto a su `MANIFEST.sha256`. `tools/install-traktor-mod.sh` verifica
  el manifiesto antes de copiar y **no usa red**: instalar no depende de GitHub ni de que el
  repositorio de un tercero siga existiendo. La procedencia completa está en
  [`vendor/README.md`](vendor/README.md).
- **Qué NO se hizo**: no se editó su código; se redistribuye bajo su licencia MIT con el aviso
  de copyright incluido (`traktor-mod/D2/LICENSE` y `Api/LICENSE`). No se usa su instalador ni
  su validador (ambos reescritos; ver `docs/auditoria-mod-traktor.md`).

El texto de la licencia MIT del mod aplica sólo a su código, no a este repositorio. Las
licencias de este repo y del mod son independientes.

---

## 2. Notaciones y marcas

### Rueda Camelot

- **Creador**: **Mark Davis**, DJ californiano, que la diseñó como una relectura del círculo de
  quintas en forma de esfera de reloj y la publicó con **Mixed In Key** (2006).
- **Estado legal**: *Camelot* es una **marca registrada de Mixed In Key**. Este proyecto usa la
  notación (los códigos `1A`–`12B`) como sistema de referencia descriptivo, no reclama ninguna
  titularidad sobre ella y no está afiliado ni respaldado por Mixed In Key.
- **Qué se tomó**: el sistema de numeración y las reglas de compatibilidad (mismo número, ±1,
  cambio de letra). Nada de su software, sus tablas ni sus gráficos.

### Notación Open Key

- **Origen**: sistema alternativo publicado por **Mixed In Key** como formato abierto y adoptado
  por Native Instruments para Traktor. Las letras `m`/`d` vienen de *moll*/*dur* (menor/mayor en
  alemán).
- **Relación con Camelot**: `Camelot = ((OpenKey − 1 + 7) mod 12) + 1`, con `A ↔ m` y `B ↔ d`.
  Es la misma información con otro punto de partida.
- **Qué se tomó**: la conversión aritmética y la terminología.

### Traktor, Kontrol y Native Instruments

**Traktor**, **Traktor Pro**, **Kontrol** y **Native Instruments** son marcas de
**Native Instruments GmbH**. Este proyecto las nombra para describir con qué funciona. No está
afiliado, patrocinado ni respaldado por Native Instruments. El manual de Traktor se cita como
fuente técnica, no se reproduce.

---

## 3. Teoría y datos que sostienen el proyecto

Todo lo de esta tabla está reescrito en [`docs/investigacion.md`](docs/investigacion.md), que
conserva las URLs completas. Ninguna fuente cedió texto ni gráficos: se citan como origen de las
ideas, las reglas y los números.

| Fuente | Qué se tomó | Enlace |
|---|---|---|
| Mixed In Key — *Official Harmonic Mixing Guide* | Las reglas de mezcla armónica y el vocabulario (Energy Boost, Jaws Mix, Power Block) | https://mixedinkey.com/harmonic-mixing-guide |
| Mixed In Key — *How to use the Camelot Wheel* | Los movimientos básicos y avanzados sobre la rueda | https://mixedinkey.com/workflows/how-to-use-the-camelot-wheel |
| Mixed In Key — *Energy Boost* | La regla de subir energía en saltos de +2 | https://mixedinkey.com/harmonic-mixing-guide/energy-boost-dj-mixing-tutorial |
| Mixed In Key — *Jaws Mix* | El movimiento de −5 (equivalente a +7) | https://mixedinkey.com/jaws-mix/ |
| Mixed In Key — *Energy Level Detection* | La independencia entre energía y tonalidad | https://mixedinkey.com/workflows/use-energy-level-detection |
| Mixed In Key — *Interactive Camelot Wheel* | La tabla de equivalencias entre notaciones | https://mixedinkey.com/camelot-wheel/ |
| Native Instruments — *Traktor Pro Manual, Global Concepts* | Open Key por defecto, Key Lock, 5,95 % por semitono | https://docs.native-instruments.com/online-guides/traktor-pro-manual/en/global-concepts |
| Faraldo, Á. (2018) — *Tonality Estimation in Electronic Dance Music* (tesis, UPF/MTG) | Cómo se estima tonalidad y por qué la evaluación es difícil | https://mtg.upf.edu/node/3897 |
| MIREX 2026 — *Audio Key Detection Results* | La métrica ponderada (1,0 exacta · 0,5 quinta · 0,3 relativa · 0,2 paralela) | https://music-ir.org/mirex/wiki/2026:Audio_Key_Detection_Results |
| Plomp & Levelt (1965) y la noción de banda crítica | Por qué los choques se oyen en el bajo y en las melodías sostenidas | https://acoustics-music-theory.com/essays/a-third-is-rougher-in-the-bass |
| Kuartz — *Key detection benchmark* (566 temas) | Las cifras de precisión de los detectores | https://kuartz.app/learn/key-detection-benchmark/ |
| SetFlow — *Energy Boost mixing* | Reglas de uso del mismo tono en otro modo | https://www.setflow.app/blog/energy-boost-mixing-camelot-wheel |
| Uncle Studio — *Energy first, key second* | El orden de prioridades al elegir el próximo tema | https://unclestudio.app/learn/energy-vs-key |
| MixGoat — *Camelot vs Open Key* | La regla de conversión y el código 0–23 en `collection.nml` | https://mixgoat.com/guides/dj-key-notation-camelot-open-key |
| Vibes DJ — *Harmonic Mixing Chart* | Tabla de 24 tonalidades (usada como contraste; su prosa tiene un error documentado en §9 de la investigación) | https://vibesdj.io/dj-tools/harmonic-mixing-chart |
| OpenKeyScan — *Open Key vs Camelot* | La historia de ambas notaciones y la titularidad de Camelot | https://www.openkeyscan.com/open-key-vs-camelot |

Los datos de **precisión de detección** (Traktor Pro 4.1: 69,1 % exacta / 76,6 % ponderada)
provienen del benchmark de Kuartz y se citan como contexto: este proyecto **no** evalúa
detectores, usa el resultado que Traktor ya calculó.

---

## 4. Herramientas de construcción

No se ejecutan en tiempo de uso: sólo hacen falta para desarrollar o regenerar material.

| Herramienta | Para qué | Licencia |
|---|---|---|
| **Python 3** | El receptor y las pruebas | PSF License 2.0 |
| **Node.js** | `tests/page_engine.mjs` ejecuta el HTML real | MIT |
| **librsvg** (`rsvg-convert`) | Convierte las infografías SVG a PNG | LGPL-2.1-or-later |
| **Chrome / Edge / Firefox** | Document Picture-in-Picture, nativo del navegador | software propietario / MPL 2.0 |

La página no carga ninguna fuente, icono ni librería externa: todo el CSS y el JavaScript están
escritos acá, y hay una prueba que verifica que no haga ninguna petición fuera de
`localhost`/`127.0.0.1`.

---

## 5. Contenido de ejemplo

Las capturas del README muestran títulos reales de la biblioteca del autor (por ejemplo
*Sunset*), como prueba de que la detección funciona. Los títulos y las grabaciones pertenecen a
sus autores y sellos; aparecen como dato fáctico de la captura y no se distribuyen.

Las pruebas usan nombres de temas ficticios o genéricos como relleno de payloads; no contienen
audio, portadas ni metadatos de terceros.

---

## 6. Qué no se usó

Para que no queden dudas de lo que este repositorio contiene:

- **Ningún fragmento de código de terceros** en la página, el receptor o los scripts. El único
  código ajeno es el mod QML, que se versiona **sin modificar** en `vendor/1a2n-track-id/` con su
  licencia (MIT) y su manifiesto de hashes.
- **Ningún texto, tabla ni gráfico de Mixed In Key, Native Instruments ni de los blogs citados.**
  La teoría está reescrita; las tablas de este repositorio se calcularon con código propio
  (`tools/gen_infografia_v2.py`, `src/rueda-interactiva.html`).
- **Ningún contenido de Traktor**: ni QML de fábrica, ni manuales, ni ajustes, ni la colección.
  El respaldo de los archivos originales vive fuera del repositorio.
- **Ninguna librería de análisis de audio**: no se analiza audio en ninguna parte.

---

## 7. Cómo citar este proyecto

Si lo usás, lo mejorás o lo mostrás, citá el repositorio y, si te sirvió la parte teórica, las
fuentes primarias de la tabla de arriba: son las que hicieron el trabajo difícil.

---

## 8. Licencia de este repositorio

El código propio está bajo **MIT** (ver [`LICENSE`](LICENSE)): podés usar, modificar y
redistribuir el proyecto manteniendo el aviso de copyright. Es la misma licencia del mod del que
depende, así que no agrega fricción de compatibilidad.

Eso cubre **sólo el código y los textos propios de este repositorio**. El mod QML conserva su
licencia MIT original con su autor; la notación Camelot es una marca registrada de Mixed In Key;
y las fuentes citadas en la sección 3 conservan todos sus derechos.
