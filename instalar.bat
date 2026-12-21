@echo off
REM Instala lo que necesita el agente dentro de tu entorno virtual (.venv). Solo una vez.
cd /d "%~dp0"
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if not exist ".env" copy "claves_ejemplo.txt" ".env"
echo.
echo Listo. Ahora abre el archivo .env con el Bloc de notas y pega tus claves.
pause
