#!/usr/bin/env bash
# Lanzador de mezcla-live (T7): levanta el receptor si hace falta y abre la página.
#
# No hace nada que no puedas deshacer: el receptor es un proceso que se puede cerrar
# en cualquier momento y la página es un archivo suelto.
#
# Uso:  ./mezcla-live.sh
#       PORT=8090 ./mezcla-live.sh
#
# Portabilidad: el receptor y la página son independientes del sistema (Python 3 +
# navegador Chromium). Lo único específico de cada sistema es cómo se abre la ventana
# del navegador; está aislado en abrir_pagina().

set -euo pipefail
cd "$(dirname "$0")"

SIN_ABRIR=0
[ "${1:-}" = "--sin-abrir" ] && SIN_ABRIR=1

PORT="${PORT:-8080}"
PAGINA="$PWD/src/rueda-interactiva.html"
RECEPTOR="$PWD/tools/receiver.py"
LOG="${TMPDIR:-/tmp}/mezcla-live-receptor.log"

[ -f "$PAGINA" ] || { echo "ABORTA: no encuentro $PAGINA" >&2; exit 2; }
[ -f "$RECEPTOR" ] || { echo "ABORTA: no encuentro $RECEPTOR" >&2; exit 2; }
command -v python3 >/dev/null 2>&1 || { echo "ABORTA: falta python3" >&2; exit 2; }

# ---------- 1. receptor ----------
if curl -s -m 1 "http://127.0.0.1:$PORT/health" 2>/dev/null | grep -q ok; then
  echo "receptor: ya estaba corriendo en el puerto $PORT"
else
  if lsof -nP -iTCP:"$PORT" -sTCP:LISTEN >/dev/null 2>&1; then
    echo "ABORTA: el puerto $PORT está ocupado por otro proceso:" >&2
    lsof -nP -iTCP:"$PORT" -sTCP:LISTEN | sed 's/^/  /' >&2
    exit 1
  fi
  echo "receptor: arrancando en el puerto $PORT (registro: $LOG)"
  nohup python3 "$RECEPTOR" --port "$PORT" >"$LOG" 2>&1 &
  echo "$!" > "${TMPDIR:-/tmp}/mezcla-live-receptor.pid"
  for _ in $(seq 1 40); do
    sleep 0.1
    curl -s -m 1 "http://127.0.0.1:$PORT/health" 2>/dev/null | grep -q ok && break
  done
  if ! curl -s -m 1 "http://127.0.0.1:$PORT/health" 2>/dev/null | grep -q ok; then
    echo "ABORTA: el receptor no respondió. Mirá $LOG" >&2
    exit 1
  fi
  echo "receptor: listo"
fi

# ---------- 2. página ----------
abrir_pagina() {
  local url="file://$PAGINA?port=$PORT"
  case "$(uname -s)" in
    Darwin)
      # Chrome o Edge: son los únicos con Document Picture-in-Picture para el mini
      for app in "Google Chrome" "Microsoft Edge"; do
        if [ -d "/Applications/$app.app" ]; then
          open -a "$app" "$url" && return 0
        fi
      done
      echo "aviso: no encontré Chrome ni Edge; abro el navegador por defecto (el mini no va a flotar)"
      open "$url" && return 0
      ;;
    Linux)
      command -v xdg-open >/dev/null 2>&1 && xdg-open "$url" && return 0
      ;;
    *)
      ;;
  esac
  echo "abrí esta dirección en Chrome o Edge:" >&2
  echo "  file://$PAGINA?port=$PORT" >&2
}

if [ "$SIN_ABRIR" -eq 1 ]; then
  echo "página: no la abro (--sin-abrir). La dirección es file://$PAGINA?port=$PORT"
else
  echo "página: abriendo"
  abrir_pagina || echo "no pude abrirla sola; la dirección es file://$PAGINA?port=$PORT" >&2
fi

cat <<FIN

listo. Para apagar el receptor:
  kill \$(cat ${TMPDIR:-/tmp}/mezcla-live-receptor.pid 2>/dev/null) 2>/dev/null || pkill -f tools/receiver.py
FIN
