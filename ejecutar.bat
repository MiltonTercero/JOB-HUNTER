@echo off
REM Corre el agente una vez y guarda lo que pasa en registro.txt
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
echo ===== %date% %time% ===== >> registro.txt
".venv\Scripts\python.exe" agente.py %* >> registro.txt 2>&1
