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
#       bash tools/uninstall-traktor-mod.sh --backup ~/Backups/mezcla-live/T3-20261129-1744
#             (respaldo en otra ruta: por defecto usa el T3-* más nuevo de
#              ~/Backups/mezcla-live, o MEZCLA_BACKUP_ROOT si está definida)
set -euo pipefail

die() { echo "ABORTA: $*" >&2; exit 1; }

DRY=0
BACKUP_ROOT="${MEZCLA_BACKUP_ROOT:-$HOME/Backups/mezcla-live}"
BACKUP_DIR=""
while [ $# -gt 0 ]; do
  case "$1" in
    --dry-run) DRY=1 ;;
    --backup)
      shift
      BACKUP_DIR="${1:-}"
      [ -n "$BACKUP_DIR" ] || die "--backup necesita una ruta"
      ;;
    *) die "opción desconocida: $1 (acepta --dry-run y --backup <ruta>)" ;;
  esac
  shift
done

cd "$(dirname "$0")/.." || exit 2
ROOT="$PWD"
LOG_DIR="$ROOT/odd/backups"
mkdir -p "$LOG_DIR"

if pgrep -f "Traktor Pro 4.app/Contents/MacOS/Traktor Pro 4" >/dev/null 2>&1; then
  die "Traktor está corriendo. Cerralo y volvé a intentar."
fi

BK=""
if [ -n "$BACKUP_DIR" ]; then
  BK="$BACKUP_DIR"
else
  # `|| true`: sin respaldos, ls sale 1 y con pipefail + set -e el script moriría
  # en silencio en vez de dar el mensaje de abajo
  BK=$(ls -d "$BACKUP_ROOT"/T3-* 2>/dev/null | tail -1) || true
fi
if [ -z "$BK" ] || [ ! -d "$BK/qml-CSI/D2" ]; then
  die "no encuentro el respaldo (se necesita <ruta>/qml-CSI/D2).
       Busqué: ${BACKUP_DIR:-$BACKUP_ROOT/T3-*}
       Pasá --backup <ruta> o creá el respaldo como explica el README, Instalación paso 1."
fi
ORIGEN="$BK/qml-CSI/D2"
echo "origen: $ORIGEN"

# Antes de restaurar hay que probar que el respaldo ES el original, no sólo que la copia
# salga igual a él. El `cmp` del final compara destino contra este mismo ORIGEN: si el
# respaldo estuviera corrupto, restauraría corrupción y la verificación pasaría.
MANIFEST="$BK/manifest-CSI.sha256"
if [ ! -f "$MANIFEST" ]; then
  die "el respaldo no tiene manifest-CSI.sha256 ($MANIFEST).
       Sin el manifiesto no puedo probar que ese respaldo sea el original del D2.
       Restaurá a mano desde un respaldo verificado, o generá el manifiesto antes."
fi
echo "verificando el respaldo contra el manifiesto ..."
bash "$ROOT/tools/verificar-respaldo.sh" "$MANIFEST" "$BK/qml-CSI" \
  || die "el respaldo NO coincide con el manifiesto: no restauro nada"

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
RESPALDO_ANTES="$BACKUP_ROOT/uninstall-$STAMP"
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
