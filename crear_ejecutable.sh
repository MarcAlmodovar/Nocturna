#!/bin/sh
# Crea el ejecutable de Linux (un solo archivo) en dist/Nocturna. Necesita: .venv/bin/pip install pyinstaller
cd "$(dirname "$0")"
.venv/bin/python -m PyInstaller --onefile --windowed --name Nocturna --add-data "$PWD/icono.png:." \
    --distpath dist --workpath build --specpath build -y main.py
