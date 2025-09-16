@echo off
echo ====================================
echo 🚀 PassivBot 시스템 시작 스크립트 (수정버전)
echo ====================================

cd /d "c:\Users\dicap\Github\passivbot"

echo.
echo 📊 현재 포트 상태 확인 중...
netstat -ano | findstr "800[0-9]" | findstr "LISTENING"

echo.
echo 🔧 시스템 시작 중...

echo.
echo 1️⃣ 고도화 백테스트 서버 시작 (포트 8009)...
start "EnhancedBacktestServer" cmd /k "cd /d c:\Users\dicap\Github\passivbot && C:\Users\dicap\anaconda3\python.exe api/test_backtest_server.py"

echo 대기 중... (3초)
timeout /t 3 /nobreak > nul

echo.
echo 2️⃣ API 서버 시작 (포트 8008)...
start "APIServer" cmd /k "cd /d c:\Users\dicap\Github\passivbot && C:\Users\dicap\anaconda3\python.exe api/server.py"

echo 대기 중... (3초)
timeout /t 3 /nobreak > nul

echo.
echo 3️⃣ Enhanced Backtest UI 시작 (포트 8513)...
start "EnhancedBacktestUI" cmd /k "cd /d c:\Users\dicap\Github\passivbot && C:\Users\dicap\anaconda3\python.exe -m streamlit run ui/enhanced_backtest_ui.py --server.port 8513"

echo.
echo ✅ 모든 서비스 시작 완료!
echo.
echo 📱 접속 URL:
echo    - Enhanced Backtest UI: http://localhost:8513
echo    - API 서버: http://localhost:8008/status  
echo    - 백테스트 서버: http://localhost:8009/health
echo.
echo 🌐 5초 후 Enhanced Backtest UI를 브라우저에서 엽니다...
timeout /t 5 /nobreak > nul
start http://localhost:8513

echo.
echo ⚠️  종료하려면 각 터미널에서 Ctrl+C를 누르세요.
pause
