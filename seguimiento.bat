@echo off
REM Guarda los botones que tocaste en Telegram y abre seguimiento.csv
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
".venv\Scripts\python.exe" agente.py --seguimiento
if exist seguimiento.csv start "" seguimiento.csv
pause
