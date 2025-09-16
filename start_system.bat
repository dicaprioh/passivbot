@echo off
echo ====================================
echo 🚀 PassivBot 시스템 시작 스크립트
echo ====================================

cd /d "c:\Users\dicap\Github\passivbot"

echo.

echo 📊 포트 초기화 중...
for %%P in (8007 8008 8509) do (
    for /f "tokens=5" %%A in ('netstat -ano ^| findstr :%%P ^| findstr LISTENING') do (
        echo 🔪 포트 %%P 사용 중인 PID: %%A 종료 시도...
        taskkill /F /PID %%A
    )
)
echo 포트 초기화 완료.
echo.
echo 📊 현재 포트 상태 확인 중...
netstat -ano | findstr "800[0-9]" | findstr "LISTENING"

echo.
echo 🔧 시스템 시작 중...

echo.
echo 1️⃣ 백테스트 서버 시작 (포트 8007)...
REM Start in background (no new visible console) where possible
start "BacktestServer" /B C:\Windows\System32\cmd.exe /c "cd /d c:\Users\dicap\Github\passivbot && C:\Users\dicap\anaconda3\python.exe api/backtest_server.py > logs\backtest_stdout.log 2> logs\backtest_stderr.log"

echo 대기 중... (1초)
timeout /t 1 /nobreak > nul

echo.
echo 2️⃣ API 서버 시작 (포트 8008)...
start "APIServer" /B C:\Windows\System32\cmd.exe /c "cd /d c:\Users\dicap\Github\passivbot && C:\Users\dicap\anaconda3\python.exe api/server.py > logs\api_stdout.log 2> logs\api_stderr.log"

echo 대기 중... (1초)
timeout /t 1 /nobreak > nul

echo.
echo 3️⃣ Streamlit UI 시작 (포트 8509)...
REM Start Streamlit in background but keep it attached in a visible window; if you prefer background remove the /B
start "StreamlitUI" C:\Windows\System32\cmd.exe /c "cd /d c:\Users\dicap\Github\passivbot && C:\Users\dicap\anaconda3\python.exe -m streamlit run ui/streamlit_app.py --server.port 8509 > logs\streamlit_stdout.log 2> logs\streamlit_stderr.log"

echo.
echo ✅ 모든 서비스 시작 완료!
echo.
echo 📱 접속 URL:
echo    - Streamlit UI: http://localhost:8509
echo    - API 서버: http://localhost:8008/status  
echo    - 백테스트 서버: http://localhost:8007/status
echo.
echo 🌐 5초 후 Streamlit UI를 브라우저에서 엽니다...
timeout /t 5 /nobreak > nul
start http://localhost:8509

echo.
echo ⚠️  종료하려면 각 터미널에서 Ctrl+C를 누르세요.
pause

REM Set up Python environment
call "C:\Users\dicap\anaconda3\Scripts\activate.bat"

REM Install required Python packages
pip install -r requirements.txt

REM Start background services
call start_background_services.bat

REM Find a free port for Streamlit UI
set free_port=
for /l %%p in (8501,1,8600) do (
    netstat -ano | findstr :%%p >nul
    if errorlevel 1 (
        set free_port=%%p
        goto :found_port
    )
)
echo No free port found in range 8501-8600
exit /b 1
:found_port

echo Found free port: %free_port%

REM Start Streamlit UI
start "Streamlit UI" cmd /c "python -m streamlit run ui/streamlit_app.py --server.port=%free_port% --server.headless=true"

REM Start Passivbot
start "Passivbot" cmd /c "python start_bot.py"

REM Run tests to verify setup
python -m pytest -q tests/

REM Notify user
pause
