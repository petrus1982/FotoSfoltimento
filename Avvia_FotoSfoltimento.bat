@echo off
setlocal
cd /d "%~dp0"
title FotoSfoltimento - Avvio
if exist ".venv\Scripts\python.exe" (
 ".venv\Scripts\python.exe" -c "import tkinter,PIL" >nul 2>nul
 if not errorlevel 1 goto run
)
call "%~dp0Installa_FotoSfoltimento.bat"
if errorlevel 1 exit /b 1
:run
".venv\Scripts\python.exe" "%~dp0FotoSfoltimento.py"
if errorlevel 1 (
 echo.
 echo Errore / Error. Keep the error message for support.
 pause
)
