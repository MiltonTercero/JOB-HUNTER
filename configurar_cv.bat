@echo off
REM Busca CV.pdf, CV.txt o CV.md en esta carpeta y crea cv_base.yaml y cv_base_en.yaml
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
".venv\Scripts\python.exe" preparar_cv.py %*
pause
