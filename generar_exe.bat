@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    py -3.12 -m venv .venv
    if errorlevel 1 goto fail
)
".venv\Scripts\python.exe" -m pip install -r requirements-build.txt
if errorlevel 1 goto fail
".venv\Scripts\python.exe" -m unittest discover -s tests -v
if errorlevel 1 goto fail
set "QT_QPA_PLATFORM=offscreen"
".venv\Scripts\python.exe" main.py --smoke-test
if errorlevel 1 goto fail
".venv\Scripts\python.exe" tests\ui_smoke.py
if errorlevel 1 goto fail
".venv\Scripts\python.exe" tests\ui_correction.py
if errorlevel 1 goto fail
".venv\Scripts\python.exe" tests\ui_startup.py
if errorlevel 1 goto fail
".venv\Scripts\python.exe" tests\ui_i18n.py
if errorlevel 1 goto fail
set "QT_QPA_PLATFORM="
".venv\Scripts\python.exe" -m PyInstaller --noconfirm --clean --windowed --onedir --name StickTuner --icon assets\sticktuner.ico --exclude-module PyQt5 --exclude-module PyQt6 --exclude-module PySide2 --exclude-module PySide6.QtWebEngineCore --exclude-module PySide6.QtWebEngineWidgets main.py
if errorlevel 1 goto fail
set "QT_QPA_PLATFORM=offscreen"
start "" /wait "dist\StickTuner\StickTuner.exe" --smoke-test --language es
if errorlevel 1 goto fail
start "" /wait "dist\StickTuner\StickTuner.exe" --smoke-test --language en
if errorlevel 1 goto fail
set "QT_QPA_PLATFORM="
echo.
echo Listo: dist\StickTuner\StickTuner.exe
echo Conserva toda la carpeta dist\StickTuner.
pause
exit /b 0
:fail
echo.
echo La compilacion fallo. Revisa los mensajes anteriores.
pause
exit /b 1
