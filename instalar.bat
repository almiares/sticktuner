@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    py -3.12 -m venv .venv
    if errorlevel 1 goto fail
)
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto fail
echo.
echo Instalacion lista. Ejecuta iniciar.bat o iniciar_demo.bat.
pause
exit /b 0
:fail
echo.
echo No se pudo instalar. Comprueba Python 3.12 de 64 bits, acceso a Internet y los mensajes anteriores.
pause
exit /b 1
