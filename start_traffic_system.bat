@echo off
echo ===================================================
echo   Autonomous AI Traffic Control Center - Startup
echo ===================================================
echo.

:: 1. Ensure Mosquitto MQTT Broker is running
echo [1/3] Checking Mosquitto MQTT Broker...
netstat -ano | findstr :1883 >nul
if %errorlevel% neq 0 (
    echo Starting Mosquitto MQTT broker...
    start "Mosquitto MQTT" /min "C:\Program Files\mosquitto\mosquitto.exe" -v
) else (
    echo Mosquitto MQTT broker is already running on port 1883.
)

:: 2. Start Backend FastAPI Server
echo [2/3] Launching Python Backend on http://127.0.0.1:8000 ...
start "Traffic Backend (FastAPI)" cmd /k "cd /d C:\Traffic Project\traffic-control-center\backend && if exist .venv\Scripts\activate (call .venv\Scripts\activate) && uvicorn app.main:app --host 127.0.0.1 --port 8000"

:: 3. Start Frontend Vite Server
echo [3/3] Launching React Dashboard on http://localhost:3000 ...
start "Traffic Frontend (Vite)" cmd /k "cd /d C:\Traffic Project\traffic-control-center\frontend && npm run dev"

echo.
echo All services launched!
echo Dashboard will be available at: http://localhost:3000/
echo Backend API Docs at:           http://127.0.0.1:8000/docs
echo.
timeout /t 3 >nul
start http://localhost:3000/
pause
