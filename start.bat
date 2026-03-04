@echo off
setlocal

cd /d "%~dp0"

set API_PORT=8000
set FRONTEND_PORT=8501

:: Check Python
where python >nul 2>&1
if errorlevel 1 (
    echo Error: Python 3 is required but not found.
    echo Install Python 3.11+ from https://www.python.org/downloads/
    exit /b 1
)

:: Install dependencies if needed
python -c "import fastapi" >nul 2>&1
if errorlevel 1 (
    echo Installing dependencies (first run only^)...
    python -m pip install -e ".[dev]" --quiet
)

:: Create data directories
if not exist "data\uploads" mkdir "data\uploads"
if not exist "data\sample" mkdir "data\sample"

:: Generate sample contracts if sample dir is empty
dir /b "data\sample\*" >nul 2>&1
if errorlevel 1 (
    echo Generating sample contracts...
    python -m scripts.generate_sample_contracts
)

:: Start API server
echo Starting API server on port %API_PORT%...
start /b python -m uvicorn contract_analytics.main:app --host 127.0.0.1 --port %API_PORT%

:: Wait for API
echo Waiting for API...
:wait_loop
timeout /t 1 /nobreak >nul
curl -s "http://127.0.0.1:%API_PORT%/health" >nul 2>&1
if errorlevel 1 goto wait_loop
echo API is ready.

echo.
echo ============================================
echo   Contract Analytics is running!
echo   Frontend: http://localhost:%FRONTEND_PORT%
echo   API docs: http://localhost:%API_PORT%/docs
echo   Press Ctrl+C to stop
echo ============================================
echo.

:: Start Streamlit frontend (foreground)
python -m streamlit run ca_frontend/app.py --server.port %FRONTEND_PORT% --server.address 127.0.0.1 --server.headless false
