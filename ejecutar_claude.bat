@echo off
REM Corre el agente una vez usando CLAUDE y guarda lo que pasa en registro.txt
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
echo ===== %date% %time% (Claude) ===== >> registro.txt
".venv\Scripts\python.exe" agente.py --claude %* >> registro.txt 2>&1
