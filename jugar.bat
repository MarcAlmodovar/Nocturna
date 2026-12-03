@echo off
REM Lanzador de Nocturna para Windows (necesita Python 3.10+ de python.org)
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  echo Preparando Nocturna (solo la primera vez)...
  py -3 -m venv .venv || python -m venv .venv
  .venv\Scripts\pip install -q pygame-ce
)
.venv\Scripts\python main.py %*
pause
