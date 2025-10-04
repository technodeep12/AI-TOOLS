@echo off
echo.
echo ================================================
echo    AI-Powered Accessibility Tools
echo ================================================
echo.
echo Features:
echo • Speech-to-text ^& text-to-speech for hearing/speech impaired
echo • Image-to-audio descriptions for visually impaired
echo • Real-time subtitle generator for videos
echo • Text processing and analysis tools
echo • Impact: Inclusivity, social good
echo.
echo ================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

echo Installing requirements...
pip install -r requirements.txt

echo.
echo Starting AI Accessibility Tools...
echo.

REM Start the main application
python start_all.py

pause
