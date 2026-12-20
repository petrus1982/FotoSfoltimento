@echo off
setlocal
cd /d "%~dp0"
title FotoSfoltimento - Windows x64 build
echo Questo comando crea il file EXE autonomo. Internet serve per installare gli strumenti di compilazione.
echo This command builds the standalone EXE. Internet is required to install build tools.
py -3.12 -c "import struct,tkinter; assert struct.calcsize('P')==8" >nul 2>nul
if errorlevel 1 (
 echo Installa Python 3.12 x64 con Tcl/Tk da https://www.python.org/downloads/windows/
 echo Install Python 3.12 x64 with Tcl/Tk from the official website.
 goto fail
)
py -3.12 -m venv .buildenv
if errorlevel 1 goto fail
".buildenv\Scripts\python.exe" -m pip install -r requirements-build.txt
if errorlevel 1 goto fail
".buildenv\Scripts\python.exe" build_windows.py
if errorlevel 1 goto fail
echo.
echo Build completed. Open the release folder.
pause
exit /b 0
:fail
echo Build failed. Read the console output. No verified release was created.
pause
exit /b 1
