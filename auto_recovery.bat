@echo off
title PassivBot Auto Recovery System

echo ======================================
echo PassivBot Auto Recovery System
echo ======================================

echo Step 1: Cleaning up problem processes...
taskkill /F /IM python.exe 2>nul
taskkill /F /IM streamlit.exe 2>nul
timeout 3 > nul

echo Step 2: Clearing port conflicts...
for %%p in (8003 8501 8523 8532 8540) do (
    echo Cleaning port %%p...
    for /f "tokens=5" %%i in ('netstat -ano ^| findstr :%%p ^| findstr LISTENING') do (
        taskkill /F /PID %%i 2>nul
    )
)

timeout 5 > nul

echo Step 3: Starting core services...
echo Starting API Server...
start /B C:\Users\dicap\anaconda3\python.exe -m uvicorn api.server:app --host 0.0.0.0 --port 8003
timeout 3 > nul

echo Starting Main UI...
start /B C:\Users\dicap\anaconda3\python.exe -m streamlit run ui/streamlit_app.py --server.port 8501
timeout 3 > nul

echo Starting Investment Config Manager...
start /B C:\Users\dicap\anaconda3\python.exe -m streamlit run ui/investment_config_manager.py --server.port 8523
timeout 3 > nul

echo Starting Symbol Manager...
start /B C:\Users\dicap\anaconda3\python.exe -m streamlit run ui/symbol_manager.py --server.port 8532
timeout 3 > nul

echo Starting System Monitor...
start /B C:\Users\dicap\anaconda3\python.exe -m streamlit run ui/system_monitoring_dashboard.py --server.port 8540
timeout 3 > nul

echo Step 4: Checking service status...
echo Active ports:
netstat -ano | findstr "800[0-9]" | findstr "LISTENING"

echo.
echo ======================================
echo Auto Recovery Complete!
echo ======================================
echo.
echo Services should be available at:
echo - Main UI: http://localhost:8501
echo - API Server: http://localhost:8003  
echo - Investment Config: http://localhost:8523
echo - Symbol Manager: http://localhost:8532
echo - System Monitor: http://localhost:8540
echo.
pause
