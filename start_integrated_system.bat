@echo off
echo ===============================================
echo PassivBot 통합 서비스 시스템 시작
echo ===============================================

cd /d "%~dp0"

REM Python 환경 확인
echo [1/4] Python 환경 확인 중...
C:\Users\dicap\anaconda3\python.exe -c "import streamlit; print('Streamlit 버전:', streamlit.__version__)" 2>nul
if errorlevel 1 (
    echo ❌ Python 환경 문제 발생
    echo 해결 방법: conda activate base 실행 후 다시 시도하세요
    pause
    exit /b 1
)
echo ✅ Python 환경 정상

REM 포트 정리
echo [2/4] 기존 서비스 정리 중...
taskkill /F /IM python.exe 2>nul
taskkill /F /IM streamlit.exe 2>nul
timeout /t 3 >nul

REM 서비스 런처 시작
echo [3/4] 서비스 관리자 시작 중...
start "PassivBot 서비스 관리자" C:\Users\dicap\anaconda3\python.exe -m streamlit run ui/service_launcher.py --server.port 8500

REM 잠시 대기
timeout /t 5 >nul

REM 메인 앱 시작
echo [4/4] 메인 애플리케이션 시작 중...
start "PassivBot 메인 앱" C:\Users\dicap\anaconda3\python.exe -m streamlit run ui/streamlit_app.py --server.port 8501

REM 안내 메시지
echo.
echo ===============================================
echo ✅ PassivBot 서비스 시스템이 시작되었습니다!
echo ===============================================
echo.
echo 🎮 서비스 관리자: http://localhost:8500
echo 🤖 메인 애플리케이션: http://localhost:8501
echo.
echo 📝 사용 방법:
echo 1. 서비스 관리자에서 필요한 서비스들을 시작하세요
echo 2. 메인 앱에서 각 서비스에 연결할 수 있습니다
echo 3. 모든 서비스를 한 번에 관리할 수 있습니다
echo.
echo 💡 팁: 서비스 관리자를 먼저 확인하시기 바랍니다!
echo ===============================================

timeout /t 10
exit /b 0
