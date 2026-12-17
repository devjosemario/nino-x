@echo off
setlocal
cd /d "%~dp0"
set "NINO_PYTHON=python"
if exist "%~dp0.venv\Scripts\python.exe" set "NINO_PYTHON=%~dp0.venv\Scripts\python.exe"
if exist "C:\NinoX\.venv\Scripts\python.exe" set "NINO_PYTHON=C:\NinoX\.venv\Scripts\python.exe"
"%NINO_PYTHON%" -B nino_web_beta.py
pause
