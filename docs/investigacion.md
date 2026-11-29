# Mezcla armónica — investigación profunda

Documento de trabajo para M4 (fundamentos musicales) y para el proyecto propio que quiere construir.
Fecha: 2026-11-29. Todas las cifras son de las fuentes listadas al final; las que marqué como
"cálculo propio" las verifiqué con aritmética de clases de altura (no están en ninguna fuente).

---

## 1. Qué es la rueda, en términos formales

La rueda Camelot no es una convención arbitraria de DJs: es el **círculo de quintas** con las 24
tonalidades de la práctica occidental mayor/menor numeradas para que la compatibilidad sea una
operación aritmética.

- 12 tónicas separadas por una quinta justa (7 semitonos): 12 pasos devuelven al origen.
- Cada tónica aparece dos veces: letra **A = menor**, letra **B = mayor** (Camelot).
- Consecuencia: toda relación es una suma o resta módulo 12 sobre el número.

Cálculo propio (referencia 8A = La menor, 7 notas por escala):

| Movimiento | Ejemplo | Notas compartidas | Qué cambia |
|---|---|---|---|
| misma key | 8A→8A | 7/7 | nada |
| +1 / −1 | 8A→9A / 7A | 6/7 | una nota (la 7ª o la 4ª) |
| relativa A↔B | 8A→8B | 7/7 | la tónica y el modo |
| +2 / −2 | 8A→10A / 6A | 5/7 | dos notas |
| diagonal ±1 | 8A→9B / 7B | 6/7 | una nota + cambio de modo |
| +7 / −7 (semitono) | 8A→3A | 2/7 | todo; el bajo sube un semitono |
| mismo tono, otro modo | 8A→11B | 4/7 | La menor → La mayor: cambian 3 notas, el bajo se queda |
| tritono | 8A→2A | 2/7 | choque |

Nota: 8A→3A es **B♭ menor**, o sea la paralela un semitono arriba. La "paralela" en sentido
estricto (misma tónica, otro modo) es **11B = La mayor**, y casi nunca se menciona en las guías
de DJ porque en la rueda queda lejos (3 pasos y de anillo).

---

## 2. El vocabulario real del ecosistema (Mixed In Key es el origen)

Mixed In Key (MIK) inventó la nomenclatura Camelot y publica la guía oficial. Su estructura:

- **Básico (la zona segura):** desde 8A → 8A, 7A, 9A, 8B. Cuatro opciones. MIK: primero el
  −1 / 0 / +1, porque "son más comunes y más útiles para tocar un set entero"; y aclara que
  ninguno garantiza que el par vaya a mezclar bien.
- **Energy Boost: +2.** 8A → 10A. "Subís un tono entero, sin tocar el tempo". Recomendación
  explícita de MIK: usarlo **cada 20–30 minutos, no siempre**.
- **Jaws Mix: −5.** 8A → 3A. Lo presentan como la variante de Armin van Buuren. Aritmética:
  −5 ≡ +7 (mod 12), o sea **es el mismo movimiento que el salto de semitono**, solo nombrado por
  el otro lado del círculo.
- **Pay Attention: −3 o +9.** 8A → 5A.
- **Power Block:** bloques de varios temas en la misma key con transiciones rápidas por cue points.
- **Mood swap:** mismo número, otra letra.

Reglas de uso que aparecen explícitas en las fuentes: los movimientos avanzados son **uno de cada
cuatro mixes como máximo**, se usan **sólo cuando la energía sube o se sostiene**, y piden
**solapamiento corto (8 compases o menos, o un corte)**. Una fuente lo formula bien: un lift sólo
se lee como lift contra un tramo que se quedó quieto.

---

## 3. Energía: el segundo eje, y no es la tonalidad

- MIK puntúa cada tema con **Energy Level 1–10**, independiente de BPM: dos temas al mismo tempo
  pueden ser 4 y 9.
- Regla de MIK: **moverse de a un nivel** por transición; saltos mayores se reservan para el pico.
- MIK combina key + BPM + energy como tres ejes separados. El "combo" que ellos destacan es
  Energy Boost de key **junto** con subida de Energy Level (ej.: 12A→7A y nivel 7→8).
- MIK no publica el detalle exacto del algoritmo de energía en las páginas revisadas; es una
  heurística de intensidad percibida, no una medida física.

---

## 4. Por qué el bajo choca: la física

La disonancia de un intervalo no es una propiedad del intervalo, es una propiedad del intervalo
**en un registro**. Fuente: modelo Plomp–Levelt / banda crítica.

- El oído analiza frecuencia con filtros solapados de ancho variable: la **banda crítica**.
- Dos componentes dentro de la misma banda no se separan: se suman y producen fluctuación de
  sonoridad = **rugosidad**.
- El ancho de la banda crece en Hz con la frecuencia, pero **al convertirlo a semitonos se
  angosta**: en los graves abarca varios semitonos, en el medio agudo 2–3 semitonos.
- Consecuencia directa: un semitono a 55 Hz son ~3 Hz de diferencia (misma banda, rugosidad fuerte);
  el mismo intervalo dos octavas arriba es limpio. Esto explica la regla de orquestación
  ("no escribir terceras en el registro grave") y la regla de DJ: **los choques se oyen en el bajo
  y en las melodías sostenidas**.

---

## 5. Cuánto se puede confiar en la detección de tonalidad

Datos duros, benchmark público sobre GiantSteps / GiantSteps+ (EDM, extractos de 2 minutos):

| Motor | Key exacta | Ponderado (métrica MIREX) | Fuente |
|---|---|---|---|
| Kuartz (nov 2026) | 79,7 % | 84,2 % | benchmark propio, 566 temas, etiquetas revisadas por Faraldo |
| Mixed In Key 11 | 77,2 % | 82,8 % | mismo test |
| Traktor Pro 4.1 | 69,1 % | 76,6 % | mismo test |

Estado del arte académico (MIREX 2026, set GiantSteps Key, 604 extractos): mejor sistema
**72,19 % exacto**, 77,62 % ponderado. O sea: incluso los sistemas de investigación quedan en
~3 de cada 4 temas correctos.

La métrica MIREX define la jerarquía de errores tolerables: **1,0 key exacta · 0,5 quinta ·
0,3 relativa · 0,2 paralela · 0 el resto**. Es la formalización académica de la misma intuición
que la rueda: los errores de detección caen mayormente en quinta y relativa, que casualmente son
las relaciones "seguras" — por eso un error de detección a veces no arruina la mezcla.

Límite teórico (tesis doctoral de Ángel Faraldo, UPF, 2018): el modelo binario mayor/menor
hereda un vocabulario tonal clásico que **no cubre las prácticas modales y las configuraciones
ambivalentes de la música electrónica**. Propone etiquetas más abiertas. Consecuencia práctica:
hay temas que no tienen una sola key "correcta".

---

## 6. Notaciones y datos (relevante para construir algo)

- **Camelot** (MIK, adoptado por Rekordbox): 1A–12B, A menor / B mayor.
- **Open Key** (Native Instruments, el que usa **Traktor por defecto**): 1m–12d. Conversión:
  **número Camelot − 7 (mód 12), A→m, B→d**. 8A → 1m, 8B → 1d, 1A → 6m.
- **Notación musical**: Am, C, F♯m.
- Traktor permite elegir la notación mostrada en Preferences → Analyze Options → "Displayed in
  Traktor" (documentación oficial).
- **Dato clave para ingerir bibliotecas:** Traktor guarda en `collection.nml` un **código numérico
  0–23** en el elemento `MUSICAL_KEY`, no el texto de la tonalidad; por eso un NML crudo "parece
  no tener key". Rekordbox expone `Tonality` en su XML; MIK escribe tags en los archivos.
- **Key Lock** (Traktor): separa el tono de reproducción de la velocidad. Sin Key Lock,
  **+5,95 % de tempo = +1 semitono**. Traktor además permite transponer la key bloqueada por
  semitonos.

---

## 7. Tempo, tono y la cuantización de la etiqueta

El tono sube de forma continua con el tempo; **un semitono = 5,95 % de tempo** (2^(1/12)).
Pero la tonalidad que informa el software es una de 24 etiquetas discretas, así que **redondea
al semitono más cercano** y los cambios de etiqueta aparecen en las mitades:

| Semitonos | Tempo necesario (subiendo) | Tempo necesario (bajando) |
|---|---|---|
| 0,5 | +2,93 % | −2,85 % |
| 1,5 | +9,05 % | −8,30 % |
| 2,5 | +15,54 % | −13,45 % |
| 3,5 | +22,41 % | −18,30 % |

O sea: los cambios de etiqueta están espaciados 5,95 % entre sí, pero **la serie no arranca en
5,95 sino en 2,93**: el primer salto llega mucho antes de lo que sugiere "un semitono = 6 %".

Medido en Traktor Pro 4.5.1 con Key Lock apagado (deck A, tema en 1A):

```
tempo 1,0242 (+2,42 %) → +0,41 st → sin cambio      (etiqueta "~ 6m")
tempo 1,0800 (+8,00 %) → +1,33 st → cambia a "~ 1m"  (8A, +1)
tempo 0,9200 (−8,00 %) → −1,44 st → cambia a "~ 11m" (6A, −1)
```

Los tres puntos caen donde los pone el modelo de **redondeo**; el modelo de truncado (cambio
exacto al semitono, es decir en 5,95 %) habría dejado el +8 % todavía en la tonalidad original
del lado alto, y no explica un cambio observado alrededor del 4 %.

**Consecuencia práctica.** Sin Key Lock, entre +2,93 % y +9,05 % el audio está un semitono
arriba pero en un punto intermedio: a +4 % son 68 cents, no 100. La etiqueta se desvía hasta
medio semitono en cualquier dirección, y medio semitono es justamente el borde donde una mezcla
empieza a raspar. La etiqueta es una guía, no una garantía.

**Consecuencia para el producto.** `resultingKey` viene cuantizada, así que una sugerencia puede
estar hasta 50 cents corrida respecto del audio real. El dato para corregirlo ya está en cada
evento (`tempo`), de modo que se puede calcular el desvío exacto en cents y marcar la tonalidad
como "cercana" cuando supere un umbral. Queda como mejora pendiente, no implementada.

---

## 8. Cuándo la regla no aplica (el principio que ordena todo)

Formulación que atraviesa las fuentes y es la más útil para diseñar reglas:

> Un choque de key es el sonido de dos conjuntos de material tonal sonando **al mismo tiempo** en
> keys que se raspan. No es una incompatibilidad entre archivos. Las etiquetas describen temas
> completos; el oído sólo escucha el solapamiento.

Consecuencias operativas:

1. Solapamiento de percusión (intro/outro de batería) → **cualquier salto es válido**.
2. Solapamiento melódico largo (16–32 compases de pads, voces, arpegios) → la rueda manda.
3. Bajo + bajo → el caso peor. Filtrar el bajo compra 4–8 compases de libertad.
4. Fraseo: un cambio de key se percibe en el límite de frase (8/16 compases).
5. Energía primero: "ningún público se vació por un salto de key bien puesto; muchos se fueron por
   una meseta".

---

## 9. Inconsistencias detectadas en las fuentes (para no copiar errores)

- **Vibes DJ** afirma en prosa que "8A y 8m están en la misma posición", pero su propia tabla
  muestra 1A = 6m, que es lo correcto según la regla −7. Su prosa se contradice con su tabla.
- La primera infografía de este proyecto rotuló "+7" como "paralela". Es impreciso: es la paralela
  **un semitono arriba**; la paralela estricta (misma tónica, otro modo) es la relación 8A→11B.
- MIK llama "Energy Boost" al +2 (un tono) y "Jaws" al −5 (≡ +7, un semitono), lo que hace parecer
  dos técnicas distintas cuando una es el complemento aritmético de la otra.

---

## 10. Fuentes

Primarias / oficiales
- Mixed In Key — *Official Harmonic Mixing Guide*: https://mixedinkey.com/harmonic-mixing-guide
- Mixed In Key — *How to use the Camelot Wheel* (básicos + avanzados): https://mixedinkey.com/workflows/how-to-use-the-camelot-wheel
- Mixed In Key — *Energy Boost mixing tutorial*: https://mixedinkey.com/harmonic-mixing-guide/energy-boost-dj-mixing-tutorial
- Mixed In Key — *Jaws Mix*: https://mixedinkey.com/jaws-mix/
- Mixed In Key — *Use Energy Level Detection*: https://mixedinkey.com/workflows/use-energy-level-detection
- Mixed In Key — *Interactive Camelot Wheel* (tabla de equivalencias): https://mixedinkey.com/camelot-wheel/
- Native Instruments — *Traktor Pro Manual, Global Concepts* (Harmonic Mixing, Open Key, Key Lock): https://docs.native-instruments.com/online-guides/traktor-pro-manual/en/global-concepts

Académicas
- Faraldo, Á. (2018) — *Tonality Estimation in Electronic Dance Music*, tesis, UPF/MTG: https://mtg.upf.edu/node/3897
- MIREX 2026 — *Audio Key Detection Results* (métrica y resultados GiantSteps): https://music-ir.org/mirex/wiki/2026:Audio_Key_Detection_Results
- Plomp & Levelt (1965) y banda crítica — síntesis accesible y gráficos: https://acoustics-music-theory.com/essays/a-third-is-rougher-in-the-bass

Benchmarks y práctica
- Kuartz — *Key detection benchmark* (Kuartz vs MIK 11 vs Traktor Pro 4, 566 temas): https://kuartz.app/learn/key-detection-benchmark/
- SetFlow — *Energy Boost mixing* (reglas de uso, mismo tono otro modo): https://www.setflow.app/blog/energy-boost-mixing-camelot-wheel
- Uncle Studio — *Energy first, key second*: https://unclestudio.app/learn/energy-vs-key
- MixGoat — *Camelot vs Open Key* (regla −7, código 0–23 en NML): https://mixgoat.com/guides/dj-key-notation-camelot-open-key
- Vibes DJ — *Harmonic Mixing Chart* (tabla 24 keys; prosa inconsistente): https://vibesdj.io/dj-tools/harmonic-mixing-chart
