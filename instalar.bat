@echo off
REM Instala lo que necesita el agente dentro de tu entorno virtual (.venv). Solo una vez.
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo Creando entorno virtual...
    python -m venv .venv
)
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if not exist ".env" copy "claves_ejemplo.txt" ".env"
echo.
echo Listo.
echo 1. Abre el archivo .env con el Bloc de notas y pega tus claves.
echo 2. Coloca tu CV como CV.pdf o CV.txt en esta carpeta y ejecuta configurar_cv.bat.
pause
