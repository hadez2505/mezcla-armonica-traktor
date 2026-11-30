# Código de terceros — 1a2n-track-id

Esta carpeta **no es parte de mezcla-live**. Es el mod QML del Kontrol D2 que se copia
dentro de Traktor, vendorizado tal cual desde su repositorio original.

## Procedencia

| Dato | Valor |
|---|---|
| Repositorio | https://github.com/abuzucom/1a2n-track-id |
| Commit | `8a5ca2c2c792b222aee44c9d72fef8280a61fb39` |
| Fecha del commit | autor 2026-11-24 · commit 2026-11-26 |
| Mensaje | *docs: license project under BSD-3-Clause* |
| Autor del mod | Erik Minekus (2024) |
| Licencia del mod (`traktor-mod/D2`) | **MIT** — el texto viaja en `D2/LICENSE` y `D2/Api/LICENSE` |
| Licencia del repositorio upstream | **BSD-3-Clause** — Copyright (c) 2026 ABUZUCOM LLC |
| Qué se copia | `traktor-mod/D2/` completo: 7 archivos de código + 2 de licencia, 9 en total |

## Por qué está copiado y no se descarga

Hasta la versión anterior, `tools/install-traktor-mod.sh` clonaba el repositorio en un
commit fijo, dentro de `.cache/`, y copiaba lo que encontrara ahí. Eso tenía dos problemas:

1. **Sin verificación de bytes:** una edición local en el cache sobrevivía al
   `git checkout` del mismo commit y se copiaba dentro de la app. Lo único que la frenaba
   era el validador estructural, que acepta cualquier archivo con sintaxis balanceada.
2. **Dependencia de red y de un tercero:** instalar requería que GitHub respondiera y que
   el repositorio siguiera existiendo.

Con los archivos en el repo, la instalación **no usa red** y la integridad la garantiza
`MANIFEST.sha256`, que se comprueba antes de copiar nada.

## Regla: no se modifica

Estos archivos se copian **byte a byte** del commit indicado. No se corrigen, no se
adaptan, no se traducen.

Si hace falta cambiar el comportamiento, el lugar es el receptor (que es propio) o un fork
declarado aparte con su propio README explicando cada diferencia. Tocar estos archivos
rompería dos cosas: la comparación contra upstream y la posibilidad de traer mejoras.

## Cómo verificarlo

```bash
cd vendor/1a2n-track-id && shasum -c MANIFEST.sha256
```

Los 9 archivos tienen que decir `OK`. `tests/test_vendor_manifest.py` lo comprueba en cada
corrida de la suite, y `tools/install-traktor-mod.sh` aborta si no coincide.

## Cómo actualizar a otro commit

1. Bajar el commit nuevo y **revisar el diff** contra este: es código que corre dentro de
   Traktor con sus privilegios.
2. Reemplazar `traktor-mod/D2/` completo.
3. Regenerar el manifiesto:
   `find . -type f ! -name MANIFEST.sha256 -print0 | xargs -0 shasum -a 256 | sort -k2 > MANIFEST.sha256`
4. Actualizar la tabla de procedencia de este archivo y `CREDITS.md`.
5. Correr `bash tests/run.sh`.
