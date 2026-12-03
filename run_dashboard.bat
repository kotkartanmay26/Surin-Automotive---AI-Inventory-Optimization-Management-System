@echo off
setlocal
cd /d "%~dp0"
title SURIN ONE Dashboard Server

if not exist ".venv\Scripts\python.exe" (
    echo ERROR: Project Python environment was not found.
    echo Expected: %CD%\.venv\Scripts\python.exe
    pause
    exit /b 1
)

echo Starting SURIN ONE Dashboard...
echo Open http://localhost:8501 in your browser.
echo Keep this window open while using the application.
echo.
".venv\Scripts\python.exe" -m streamlit run dashboard\app.py --server.address localhost --server.port 8501 --server.headless true

echo.
echo Dashboard server stopped or could not start.
pause
endlocal
