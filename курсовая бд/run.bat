@echo off
setlocal
cd /d "%~dp0"

set "PYTHON=%~dp0venv\Scripts\python.exe"
if not exist "%PYTHON%" (
    echo Create a virtual environment and install requirements.txt first.
    exit /b 1
)

"%PYTHON%" manage.py runserver 127.0.0.1:8000
