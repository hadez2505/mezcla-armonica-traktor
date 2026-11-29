#!/usr/bin/env bash
# Runner del proyecto: pruebas de la base construida + pruebas del receptor.
# Uso: bash tests/run.sh
set -uo pipefail
cd "$(dirname "$0")/.." || exit 2
fail=0
echo "== baseline (base construida) =="
python3 tests/baseline.py || fail=1
echo
echo "== receptor (T2) =="
python3 -m unittest discover -s tests -p 'test_*.py' || fail=1
echo
if [ "$fail" -eq 0 ]; then echo "TODO VERDE"; else echo "HAY FALLAS"; fi
exit "$fail"
