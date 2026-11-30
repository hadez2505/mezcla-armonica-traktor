#!/usr/bin/env bash
# Verifica un respaldo de qml/CSI contra su manifiesto sha256. No escribe nada.
#
# Por qué existe: el desinstalador restaura el D2 desde el respaldo externo, y después
# compara con `cmp`. Eso prueba que la copia salió igual al respaldo, no que el respaldo
# sea el original. Sin esta comprobación, un respaldo corrupto se restaura "verificado".
#
# Acepta las dos formas de ruta que se ven en la práctica:
#   /Applications/…/qml/CSI/D2/D2.qml   (manifiesto hecho con find + shasum desde /)
#   ./D2/D2.qml                          (manifiesto hecho dentro de la carpeta)
#
# Uso:  bash tools/verificar-respaldo.sh <manifest.sha256> <carpeta qml/CSI>
# Sale: 0 si todo coincide · 1 si algo falta o difiere · 2 si no puede ni empezar
set -euo pipefail

die() { echo "ABORTA: $*" >&2; exit 2; }

[ $# -eq 2 ] || die "uso: bash tools/verificar-respaldo.sh <manifest.sha256> <carpeta qml/CSI>"
MANIFEST="$1"
CSI="$2"

[ -f "$MANIFEST" ] || die "no existe el manifiesto: $MANIFEST"
[ -d "$CSI" ] || die "no existe la carpeta del respaldo: $CSI"

ok=0
faltan=0
distintos=0

while IFS= read -r linea || [ -n "$linea" ]; do
  case "$linea" in
    ''|'#'*) continue ;;
  esac
  read -r hash ruta <<< "$linea" || continue
  [ -n "${hash:-}" ] && [ -n "${ruta:-}" ] || continue
  case "$ruta" in
    */qml/CSI/*) rel="${ruta#*/qml/CSI/}" ;;
    ./*)         rel="${ruta#./}" ;;
    *)           rel="$ruta" ;;
  esac
  archivo="$CSI/$rel"
  if [ ! -f "$archivo" ]; then
    echo "  FALTA      $rel" >&2
    faltan=$((faltan + 1))
  elif [ "$(shasum -a 256 "$archivo" | cut -d' ' -f1)" != "$hash" ]; then
    echo "  DISTINTO   $rel" >&2
    distintos=$((distintos + 1))
  else
    ok=$((ok + 1))
  fi
done < "$MANIFEST"

total=$((ok + faltan + distintos))
if [ "$total" -eq 0 ]; then
  echo "ABORTA: el manifiesto no tiene ninguna línea válida: $MANIFEST" >&2
  exit 1
fi

echo "respaldos verificados: $ok de $total (faltan $faltan, distintos $distintos)"
if [ "$faltan" -ne 0 ] || [ "$distintos" -ne 0 ]; then
  exit 1
fi
echo "el respaldo coincide con el manifiesto"
