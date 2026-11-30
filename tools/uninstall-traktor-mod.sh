#!/usr/bin/env bash
# Desinstala el mod QML del Kontrol D2 (T3/T7): restaura el D2 original desde el backup
# externo y verifica archivo por archivo con hashes.
#
# Por qué desde el backup externo y no desde el D2.stock-backup del bundle:
#   · el del bundle lo creó el instalador del repo y no está verificado con hashes
#   · el nuestro tiene manifest-CSI.sha256 y se validó contra los 105 archivos originales
#
# Uso:  bash tools/uninstall-traktor-mod.sh --dry-run    (no toca nada, sólo informa)
#       bash tools/uninstall-traktor-mod.sh              (pide sudo)
set -euo pipefail

DRY=0
[ "${1:-}" = "--dry-run" ] && DRY=1

cd "$(dirname "$0")/.." || exit 2
ROOT="$PWD"
LOG_DIR="$ROOT/odd/backups"
mkdir -p "$LOG_DIR"

die() { echo "ABORTA: $*" >&2; exit 1; }

if pgrep -f "Traktor Pro 4.app/Contents/MacOS/Traktor Pro 4" >/dev/null 2>&1; then
  die "Traktor está corriendo. Cerralo y volvé a intentar."
fi

BK=$(ls -d "$HOME"/Backups/mezcla-live/T3-* 2>/dev/null | tail -1)
[ -n "$BK" ] && [ -d "$BK/qml-CSI/D2" ] || die "no encuentro el backup en ~/Backups/mezcla-live/ (se necesita la carpeta qml-CSI/D2)"
ORIGEN="$BK/qml-CSI/D2"
echo "origen: $ORIGEN"

CSI=""
for cand in \
  "/Applications/Native Instruments/Traktor Pro 4/Traktor Pro 4.app/Contents/Resources/qml/CSI" \
  "/Applications/Native Instruments/Traktor Pro 4/Traktor.app/Contents/Resources/qml/CSI" ; do
  [ -d "$cand" ] && CSI="$cand" && break
done
[ -n "$CSI" ] || die "no encuentro la carpeta qml/CSI de Traktor"
TARGET="$CSI/D2"
[ -d "$TARGET" ] || die "no existe $TARGET"
case "$TARGET" in
  */qml/CSI/D2) : ;;
  *) die "ruta inesperada: $TARGET" ;;
esac
echo "destino: $TARGET"

# ---------- ¿hace falta hacer algo? ----------
distintos=0
while IFS= read -r -d '' f; do
  rel="${f#"$ORIGEN"/}"
  if ! cmp -s "$f" "$TARGET/$rel" 2>/dev/null; then
    distintos=$((distintos + 1))
  fi
done < <(find "$ORIGEN" -type f -print0)

sueltos=0
while IFS= read -r -d '' f; do
  rel="${f#"$TARGET"/}"
  [ -f "$ORIGEN/$rel" ] || sueltos=$((sueltos + 1))
done < <(find "$TARGET" -type f -print0)

echo "archivos que difieren del original: $distintos"
echo "archivos en el destino que no están en el original: $sueltos"

if [ "$distintos" -eq 0 ] && [ "$sueltos" -eq 0 ]; then
  echo "el D2 ya está como el original: no hay nada que restaurar"
  exit 0
fi

if [ "$DRY" -eq 1 ]; then
  echo "--dry-run: restauraría el D2 desde $ORIGEN y no toca nada"
  exit 0
fi

# ---------- restaurar ----------
STAMP=$(date +%Y%m%d-%H%M%S)
RESPALDO_ANTES="$HOME/Backups/mezcla-live/uninstall-$STAMP"
mkdir -p "$RESPALDO_ANTES"
cp -R "$TARGET" "$RESPALDO_ANTES/D2-mod" || die "no pude respaldar el D2 actual"
echo "respaldo del mod actual: $RESPALDO_ANTES/D2-mod"

sudo rm -rf "$TARGET" || die "no pude borrar $TARGET"
sudo cp -R "$ORIGEN" "$TARGET" || die "no pude copiar el original"

# ---------- verificar ----------
fails=0
while IFS= read -r -d '' f; do
  rel="${f#"$ORIGEN"/}"
  if ! cmp -s "$f" "$TARGET/$rel"; then
    echo "  DIFIERE: $rel" >&2
    fails=$((fails + 1))
  fi
done < <(find "$ORIGEN" -type f -print0)

REG="$LOG_DIR/t7-uninstall-$STAMP.txt"
{
  echo "fecha: $(date -u +%FT%TZ)"
  echo "origen: $ORIGEN"
  echo "destino: $TARGET"
  echo "archivos verificados: $(find "$ORIGEN" -type f | wc -l | tr -d ' ')"
  echo "diferencias: $fails"
  echo "respaldo del mod: $RESPALDO_ANTES/D2-mod"
} > "$REG"
echo "registro: $REG"

if [ "$fails" -ne 0 ]; then
  die "$fails archivo(s) no coinciden con el original"
fi
echo "D2 restaurado y verificado ($(find "$ORIGEN" -type f | wc -l | tr -d ' ') archivos)"
echo "abrí Traktor y confirmá que el Kontrol D2 funciona; después podés borrar el controlador del Controller Manager si lo agregaste"
