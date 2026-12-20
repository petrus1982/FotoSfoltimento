@echo off
setlocal
cd /d "%~dp0"
title FotoSfoltimento - Installazione
if exist ".venv\Scripts\python.exe" goto deps
py -3 -c "import sys,tkinter; assert sys.version_info >= (3,10)" >nul 2>nul
if not errorlevel 1 (
 py -3 -m venv .venv
 if errorlevel 1 goto fail
 goto deps
)
python -c "import sys,tkinter; assert sys.version_info >= (3,10)" >nul 2>nul
if not errorlevel 1 (
 python -m venv .venv
 if errorlevel 1 goto fail
 goto deps
)
echo Installa Python 3.10+ / Install Python 3.10+ from https://www.python.org/downloads/windows/
echo Includi Tcl/Tk e il launcher Python / Include Tcl/Tk and the Python launcher.
pause
exit /b 1
:deps
echo Installazione librerie / Installing image libraries. Internet is required for this step.
".venv\Scripts\python.exe" -m pip install -r "%~dp0requirements.txt"
if errorlevel 1 goto fail
".venv\Scripts\python.exe" -c "import tkinter,PIL; print('Installazione completata / Installation complete.')"
if errorlevel 1 goto fail
exit /b 0
:fail
echo Installazione fallita / Installation failed. Check Python, internet and folder permissions.
pause
exit /b 1
