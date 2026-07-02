@echo off
REM Color setup - Windows doesn't support ANSI colors in cmd by default
setlocal enabledelayedexpansion

REM Configuration
set API_PORT=8000
set STREAMLIT_PORT=8501

echo.
echo ========================================
echo   PDF ^& Image Converter Pro
echo   Startup Script
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    pause
    exit /b 1
)

for /f "tokens=*" %%i in ('python --version') do set PYTHON_VERSION=%%i
echo [OK] %PYTHON_VERSION% found
echo.

REM Check if virtual environment exists
if not exist "venv\" (
    echo [SETUP] Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo [SETUP] Activating virtual environment...
call venv\Scripts\activate.bat

REM Install/upgrade dependencies
echo [SETUP] Checking dependencies...
python -m pip install -q -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo [OK] Environment ready!
echo.

REM Create necessary directories
if not exist "uploads\" mkdir uploads
if not exist "downloads\" mkdir downloads

echo ========================================
echo   Starting Services
echo ========================================
echo.

echo [INFO] FastAPI Backend
echo        URL: http://localhost:%API_PORT%
echo        Docs: http://localhost:%API_PORT%/docs
echo.

echo [INFO] Streamlit Frontend
echo        URL: http://localhost:%STREAMLIT_PORT%
echo.

echo [SETUP] Starting FastAPI backend in background...
start "API Server" python api\main.py
timeout /t 3 /nobreak

echo [OK] API started
echo.

echo [SETUP] Starting Streamlit frontend...
streamlit run app.py --logger.level=info

pause
