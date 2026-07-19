@echo off
title Build CashSetu.exe
cd /d "%~dp0"

echo ================================================================
echo   This builds a standalone CashSetu.exe using PyInstaller.
echo   Run this ONCE on a Windows machine with Python installed.
echo   The .exe it produces will be in the "dist" folder afterwards.
echo ================================================================

if not exist venv (
    python -m venv venv
)
call venv\Scripts\activate.bat
pip install --quiet --upgrade pip
pip install --quiet -r backend\requirements.txt
pip install --quiet pyinstaller

pyinstaller --noconfirm --onefile --name CashSetu ^
    --add-data "frontend;frontend" ^
    backend\main.py

echo.
echo ================================================================
echo   Done. Find CashSetu.exe inside the "dist" folder.
echo   Double-click it to launch the demo (it will open your browser).
echo ================================================================
pause
