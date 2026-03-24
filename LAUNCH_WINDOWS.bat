@echo off
echo ============================================
echo   LinkedIn Bot - One-Click Setup (Windows)
echo ============================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found!
    echo Please install Python from https://python.org/downloads
    echo Make sure to check "Add Python to PATH" during install.
    pause
    exit /b 1
)

echo [1/3] Python found. Installing dependencies...
pip install selenium webdriver-manager --quiet

echo [2/3] Dependencies installed!
echo.
echo [3/3] Launching the GUI...
echo.
python gui_launcher.py

pause
