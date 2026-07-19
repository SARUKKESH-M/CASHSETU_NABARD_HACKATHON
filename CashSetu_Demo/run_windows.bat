@echo off
title CashSetu Demo Server
cd /d "%~dp0"

echo ================================================
echo   CashSetu - setting up (first run only)...
echo ================================================

where python >nul 2>nul
if errorlevel 1 (
    echo Python was not found on this machine.
    echo Install Python 3.10+ from https://www.python.org/downloads/
    echo and make sure "Add python.exe to PATH" is checked during install.
    pause
    exit /b 1
)

if not exist venv (
    python -m venv venv
)

call venv\Scripts\activate.bat
pip install --quiet --upgrade pip
pip install --quiet -r backend\requirements.txt

echo.
echo ================================================
echo   Starting CashSetu... browser will open shortly
echo   Press CTRL+C in this window to stop the server
echo ================================================
python backend\main.py

pause
