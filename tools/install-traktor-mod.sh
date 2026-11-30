#!/usr/bin/env bash
# Instala el mod QML de Traktor Pro 4 (T3) de forma verificable.
#
# Por qué no se corre el install.sh del repo tal cual:
#   · detecta la app como ".../Traktor Pro 4/Traktor.app" y en esta máquina es
#     ".../Traktor Pro 4/Traktor Pro 4.app" → aborta con "Traktor Pro was not found"
#   · el backup que hace queda dentro del bundle; el nuestro está afuera y con hashes
#
# Qué hace este script:
#   1. exige Traktor cerrado y un backup previo
#   2. verifica el mod vendorizado contra su manifiesto (sin red, sin git)
#   3. valida el QML con el validador propio (Traktor descarta en silencio lo que no compila)
#   4. copia con sudo, verifica archivo por archivo con cmp
#   5. registra hashes y el estado de la firma después del cambio
#
# Uso:  bash tools/install-traktor-mod.sh --dry-run     (no toca nada)
#       bash tools/install-traktor-mod.sh               (pide sudo)
#       bash tools/install-traktor-mod.sh --backup ~/Backups/mezcla-live/T3-20261129-1744
#             (respaldo en otra ruta: por defecto usa el T3-* más nuevo de
#              ~/Backups/mezcla-live, o MEZCLA_BACKUP_ROOT si está definida)
set -euo pipefail

# Procedencia del código vendorizado en vendor/1a2n-track-id/ (BSD-3-Clause el repo,
# MIT el mod; ver vendor/README.md). Sólo informativo: la integridad la da el manifiesto.
MOD_REPO="https://github.com/abuzucom/1a2n-track-id"
MOD_SHA="8a5ca2c2c792b222aee44c9d72fef8280a61fb39"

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

# ---------- 1. precondiciones ----------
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
echo "backup de referencia: $BK"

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

# El mod manda los datos a un puerto fijo: si ya hay alguien escuchando ahí,
# los eventos irían a otro proceso y nuestro receptor no podría tomar el puerto.
if lsof -nP -iTCP:8080 -sTCP:LISTEN >/dev/null 2>&1; then
  echo "OCUPADO: algo ya escucha en 8080:"
  lsof -nP -iTCP:8080 -sTCP:LISTEN | sed 's/^/  /'
  die "liberá el puerto 8080 antes de instalar (el mod lo tiene fijo)"
fi
echo "puerto 8080: libre"

# ---------- 2. código del mod, verificado contra el manifiesto ----------
# Ya no se clona nada: los archivos viven en vendor/. Se comprueba byte por byte
# antes de validar, para que una edición local en vendor/ no llegue a Traktor.
MOD_DIR="$ROOT/vendor/1a2n-track-id/traktor-mod/D2"
MANIFEST_DIR="$ROOT/vendor/1a2n-track-id"
[ -d "$MOD_DIR" ] || die "falta vendor/1a2n-track-id/traktor-mod/D2"
[ -f "$MANIFEST_DIR/MANIFEST.sha256" ] || die "falta vendor/1a2n-track-id/MANIFEST.sha256"

echo "verificando el código del mod contra el manifiesto ..."
if ! ( cd "$MANIFEST_DIR" && shasum -c MANIFEST.sha256 >/dev/null 2>&1 ); then
  ( cd "$MANIFEST_DIR" && shasum -c MANIFEST.sha256 2>&1 | grep -v ': OK$' >&2 ) || true
  die "vendor/ no coincide con MANIFEST.sha256: no se copia nada"
fi
echo "mod verificado: $(grep -c . "$MANIFEST_DIR/MANIFEST.sha256") archivos"

# ---------- 3. validación del QML ----------
# Validador propio en Python: mismo chequeo estructural, sin Node y sin ejecutar
# el validador del repo (código de terceros) en esta máquina.
echo "validando el mod ..."
if ! python3 "$ROOT/tools/check_qml.py" "$MOD_DIR"; then
  die "el validador rechazó el mod: no se copia nada"
fi

# ---------- 4. copia ----------
if [ "$DRY" = "1" ]; then
  echo "--- DRY RUN: no se copia nada ---"
  echo "archivos que se copiarían a $TARGET:"
  (cd "$MOD_DIR" && find . -type f | sort | sed 's/^/  /')
  echo "hace falta sudo porque el destino es: $(stat -f '%Su:%Sg %Sp' "$TARGET")"
  exit 0
fi

if [ ! -d "$TARGET.stock-backup" ]; then
  sudo cp -R "$TARGET" "$TARGET.stock-backup"
  echo "backup dentro del bundle: $TARGET.stock-backup (lo usa el uninstall del repo)"
fi
sudo cp -R "$MOD_DIR/." "$TARGET/"

# ---------- 5. verificación ----------
fail=0
while IFS= read -r f; do
  rel="${f#"$MOD_DIR/"}"
  if ! cmp -s "$f" "$TARGET/$rel"; then
    echo "  DISTINTO: $rel"; fail=1
  fi
done < <(find "$MOD_DIR" -type f)
[ "$fail" -eq 0 ] || die "la copia no quedó igual al origen: restaurá con tu backup"

STAMP=$(date +%Y%m%d-%H%M%S)
{
  echo "Instalación del mod QML — $STAMP"
  echo "commit: $MOD_SHA"
  echo "destino: $TARGET"
  echo
  echo "-- archivos instalados (sha256):"
  (cd "$TARGET" && find . -type f -print0 | xargs -0 shasum -a 256 | sort -k2)
  echo
  echo "-- validador usado: tools/check_qml.py (sha256):"
  shasum -a 256 "$ROOT/tools/check_qml.py" | sed 's/^/  /'
  echo
  echo "-- firma después del cambio:"
  APP="${CSI%/Contents/Resources/qml/CSI}"
  codesign --verify --strict "$APP" 2>&1 || true
  codesign -dv --verbose=2 "$APP" 2>&1 | grep -E 'Identifier|Authority|flags' || true
} > "$LOG_DIR/t3-post-install-$STAMP.txt"

echo
echo "listo. registro: odd/backups/t3-post-install-$STAMP.txt"
echo
echo "Ahora:"
echo "  1. abrí Traktor Pro 4"
echo "  2. Preferences > Controller Manager > Add... > Traktor > Kontrol D2"
echo "  3. en otra terminal: python3 tools/receiver.py --port 8080"
echo "  4. cargá un tema y mirá: curl -s localhost:8080/stats"
echo
cat <<EOF
desinstalar (verificá que la ruta sea la de Traktor antes de correrlo):
  T='$TARGET'
  case "\$T" in */qml/CSI/D2) sudo rm -rf "\$T" && sudo cp -R "$TARGET.stock-backup" "\$T" ;; \
    *) echo "ruta inesperada, no hago nada" ;; esac
EOF
