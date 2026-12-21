@echo off
REM Programa el agente para que corra solo todos los dias a las 8:00 a. m.
REM (tu computadora debe estar encendida y con tu sesion iniciada a esa hora)
schtasks /Create /SC DAILY /TN "JobHunterAgente" /TR "\"%~dp0ejecutar.bat\"" /ST 08:00 /F
echo.
echo Para quitarlo:  schtasks /Delete /TN "JobHunterAgente" /F
pause
