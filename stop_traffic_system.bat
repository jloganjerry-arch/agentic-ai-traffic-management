@echo off
echo ===================================================
echo   Stopping Traffic Control Center Services
echo ===================================================
echo.
echo Terminating running Python, Uvicorn, and Node dev processes...
taskkill /F /IM uvicorn.exe /T 2>nul
taskkill /F /IM python.exe /FI "WINDOWTITLE eq Traffic Backend*" 2>nul
taskkill /F /IM node.exe /FI "WINDOWTITLE eq Traffic Frontend*" 2>nul
powershell -Command "Get-Process -Name python, uvicorn -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue"
echo.
echo All services stopped cleanly.
pause
