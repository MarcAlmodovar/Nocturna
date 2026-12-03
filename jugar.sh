#!/usr/bin/env bash
# Lanzador de Nocturna para Linux. Crea el entorno la primera vez.
cd "$(dirname "$0")"
PY=/usr/bin/python3
[ -x "$PY" ] || PY=python3
if [ ! -x .venv/bin/python ]; then
  echo "Preparando Nocturna (solo la primera vez)..."
  "$PY" -m venv .venv || { echo "Instala python3-venv:  sudo apt install python3-venv"; exit 1; }
  .venv/bin/pip install -q pygame-ce || exit 1
fi
exec .venv/bin/python main.py "$@"
